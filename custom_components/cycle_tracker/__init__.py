"""Local, account-scoped Cycle Tracker."""
from pathlib import Path
import asyncio
from copy import deepcopy
from datetime import timedelta
from uuid import uuid4

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.event import async_track_time_change, async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import CARD_URL, DOMAIN, EVENT_UPDATE, SAVE_PROTOCOL, STORAGE_KEY, STORAGE_VERSION
from .dashboard import async_register_dashboard_resource
from .model import InvalidProfile, empty_profile, summarize, validate_profile


class ProfileStore:
    """Serializes writes and scopes records using authenticated user IDs."""

    def __init__(self, hass):
        self.hass = hass
        self.store = Store(hass, STORAGE_VERSION, STORAGE_KEY, private=True)
        self.records = {}
        self.lock = asyncio.Lock()
        self.sensor_manager = None

    async def load(self):
        data = await self.store.async_load()
        if data is not None:
            if not isinstance(data, dict) or not isinstance(data.get("records"), dict):
                raise ValueError("Invalid Cycle Tracker storage format")
            self.records = data["records"]

    def snapshot(self, user_id):
        record = self.records.get(user_id)
        profile = deepcopy(record["profile"]) if record else empty_profile()
        # Add optional fields to older stored profiles without rewriting storage.
        profile["settings"].setdefault("show_weight", False)
        profile["settings"].setdefault("weight_unit", "kg")
        profile["settings"].setdefault("temperature_unit", "c")
        profile["settings"].setdefault("countdown_sensor", False)
        for log in profile["logs"].values():
            log.setdefault("weight_kg", None)
        return {"profile": profile, "revision": record["revision"] if record else 0,
                "automation_id": record["automation_id"] if record else None,
                "summary": summarize(profile, dt_util.now().date()),
                "sensor_entity_id": self.sensor_manager.entity_id(record["automation_id"])
                if record and profile["settings"]["countdown_sensor"] and self.sensor_manager else None}

    async def replace(self, user_id, revision, raw, reset_sharing=False):
        async with self.lock:
            old = self.records.get(user_id)
            if revision != (old["revision"] if old else 0):
                raise InvalidProfile("conflict")
            profile = validate_profile(raw, dt_util.now().date())
            # Explicit import/erase must never enable public states.
            if reset_sharing:
                profile["settings"]["countdown_sensor"] = False
                profile["settings"]["automations"] = False
            recipients = [] if reset_sharing or not profile["periods"] or not old else list(old.get("shared_with", []))
            new = {"revision": revision+1,
                   "automation_id": old["automation_id"] if old else uuid4().hex,
                   "profile": profile,
                   "shared_with": recipients}
            # Persist before exposing the new state; never overwrite another account.
            updated = {**self.records, user_id: new}
            await self.store.async_save({"records": updated})
            self.records = updated
            if self.sensor_manager:
                await self.sensor_manager.refresh()
            return self.snapshot(user_id)

    async def _personal_user(self, user_id):
        user = await self.hass.auth.async_get_user(user_id)
        return user if user and user.is_active and not user.system_generated else None

    async def view(self, user_id):
        """Own profile plus the minimum forecast data explicitly shared with this account."""
        async with self.lock:
            result = self.snapshot(user_id)
            own = self.records.get(user_id, {})
            result["share_recipients"] = []
            result["shared_forecasts"] = []
            for recipient_id in own.get("shared_with", []):
                recipient = await self._personal_user(recipient_id)
                result["share_recipients"].append({
                    "id": recipient_id,
                    "name": getattr(recipient, "name", None) if recipient else None,
                })
            if await self._personal_user(user_id) is None:
                return result
            for owner_id, record in self.records.items():
                if owner_id == user_id or user_id not in record.get("shared_with", []):
                    continue
                owner = await self._personal_user(owner_id)
                if owner is None:
                    continue
                summary = summarize(record["profile"], dt_util.now().date())
                days = summary["days_until_period"]
                next_period = summary["next_period"]
                # Do not imply a new missed period when the recorded period is still active.
                if summary["status"] == "period" and days is not None and days <= 0:
                    days = next_period = None
                result["shared_forecasts"].append({
                    "name": getattr(owner, "name", None),
                    "next_period": next_period,
                    "days_until_period": days,
                })
            return result

    async def share(self, owner_id, recipient_id, enabled):
        """Change only the logged-in owner's grants; identifiers are not access tokens."""
        if not isinstance(recipient_id, str) or not 1 <= len(recipient_id) <= 64 or recipient_id == owner_id:
            raise InvalidProfile("invalid_recipient")
        async with self.lock:
            if await self._personal_user(owner_id) is None:
                raise InvalidProfile("unauthorized")
            old = self.records.get(owner_id)
            if not old or (enabled and not old["profile"]["periods"]):
                raise InvalidProfile("share_no_period")
            recipients = list(old.get("shared_with", []))
            if enabled:
                if await self._personal_user(recipient_id) is None:
                    raise InvalidProfile("invalid_recipient")
                if recipient_id not in recipients:
                    if len(recipients) >= 20:
                        raise InvalidProfile("share_limit")
                    recipients.append(recipient_id)
            else:
                recipients = [uid for uid in recipients if uid != recipient_id]
            # Grant metadata is stored outside the exported/imported profile; ordinary
            # profile edits cannot inject it or restore a revoked grant.
            updated = {**self.records, owner_id: {**old, "shared_with": recipients}}
            await self.store.async_save({"records": updated})
            self.records = updated
        return await self.view(owner_id)

    async def refresh_sensors(self, *_):
        async with self.lock:
            if self.sensor_manager:
                await self.sensor_manager.refresh()

    async def publish(self, *_):
        """Opt-in automation summary at local 00:01, not emitted for private profiles."""
        async with self.lock:
            for user_id, record in self.records.items():
                if not record["profile"]["settings"]["automations"]:
                    continue
                user = await self.hass.auth.async_get_user(user_id)
                if not user or not user.is_active or user.system_generated:
                    continue
                summary = summarize(record["profile"], dt_util.now().date())
                self.hass.bus.async_fire(EVENT_UPDATE, {
                    "profile_id": record["automation_id"],
                    "days_until_period": summary["days_until_period"],
                })


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Register static application code and authenticated WS endpoints once."""
    await hass.http.async_register_static_paths([
        StaticPathConfig(CARD_URL, str(Path(__file__).parent / "frontend" / "cycle-tracker-card.js"), False)
    ])
    websocket_api.async_register_command(hass, ws_get)
    websocket_api.async_register_command(hass, ws_save)
    websocket_api.async_register_command(hass, ws_share)
    await async_register_dashboard_resource(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    runtime = ProfileStore(hass)
    await runtime.load()
    hass.data[DOMAIN] = runtime
    try:
        await hass.config_entries.async_forward_entry_setups(entry, ["sensor"])
    except Exception:
        hass.data.pop(DOMAIN, None)
        raise
    entry.async_on_unload(async_track_time_change(hass, runtime.publish, hour=0, minute=1, second=0))
    entry.async_on_unload(async_track_time_interval(hass, runtime.refresh_sensors, timedelta(minutes=1)))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if not await hass.config_entries.async_unload_platforms(entry, ["sensor"]):
        return False
    hass.data.pop(DOMAIN, None)
    return True


def _runtime(hass, connection, msg):
    runtime = hass.data.get(DOMAIN)
    user = connection.user
    if runtime is None:
        connection.send_error(msg["id"], "not_loaded", "Cycle Tracker is not configured")
        return None
    if user is None or not user.is_active or user.system_generated:
        connection.send_error(msg["id"], "unauthorized", "An active personal HA account is required")
        return None
    return runtime


@websocket_api.websocket_command({vol.Required("type"): DOMAIN + "/get"})
@websocket_api.async_response
async def ws_get(hass, connection, msg):
    runtime = _runtime(hass, connection, msg)
    if runtime:
        connection.send_result(msg["id"], await runtime.view(connection.user.id))


@websocket_api.websocket_command({
    vol.Required("type"): DOMAIN + "/save",
    vol.Required("revision"): vol.All(int, vol.Range(min=0)),
    vol.Required("profile"): dict,
    vol.Optional("reset_sharing"): bool,
    vol.Optional("save_protocol"): int,
})
@websocket_api.async_response
async def ws_save(hass, connection, msg):
    runtime = _runtime(hass, connection, msg)
    if not runtime:
        return
    try:
        # A stale frontend may omit consent fields or confuse an import with
        # an ordinary edit. Reject it before changing anything, rather than
        # silently revoking existing grants or restoring a disabled sensor.
        if msg.get("save_protocol") != SAVE_PROTOCOL or "reset_sharing" not in msg:
            connection.send_error(msg["id"], "outdated_client",
                                  "Reload the dashboard page before saving. No changes were made.")
            return
        settings = msg["profile"].get("settings")
        if not msg["reset_sharing"] and (
            not isinstance(settings, dict)
            or not {"automations", "countdown_sensor"} <= settings.keys()
        ):
            raise InvalidProfile("invalid_settings")
        await runtime.replace(connection.user.id, msg["revision"], msg["profile"], msg["reset_sharing"])
        result = await runtime.view(connection.user.id)
    except InvalidProfile as exc:
        connection.send_error(msg["id"], str(exc), "Cycle Tracker data could not be saved")
    else:
        connection.send_result(msg["id"], result)

@websocket_api.websocket_command({
    vol.Required("type"): DOMAIN + "/share",
    vol.Required("recipient_id"): str,
    vol.Required("enabled"): bool,
})
@websocket_api.async_response
async def ws_share(hass, connection, msg):
    runtime = _runtime(hass, connection, msg)
    if not runtime:
        return
    try:
        result = await runtime.share(connection.user.id, msg["recipient_id"], msg["enabled"])
    except InvalidProfile as exc:
        connection.send_error(msg["id"], str(exc), "Cycle Tracker sharing could not be changed")
    else:
        connection.send_result(msg["id"], result)
