"""Local, account-scoped Cycle Tracker."""
from pathlib import Path
import asyncio
from copy import deepcopy
from uuid import uuid4

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import CARD_URL, DOMAIN, EVENT_UPDATE, STORAGE_KEY, STORAGE_VERSION
from .model import InvalidProfile, empty_profile, summarize, validate_profile


class ProfileStore:
    """Serializes writes and scopes records using authenticated user IDs."""

    def __init__(self, hass):
        self.hass = hass
        self.store = Store(hass, STORAGE_VERSION, STORAGE_KEY, private=True)
        self.records = {}
        self.lock = asyncio.Lock()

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
        for log in profile["logs"].values():
            log.setdefault("weight_kg", None)
        return {"profile": profile, "revision": record["revision"] if record else 0,
                "automation_id": record["automation_id"] if record else None,
                "summary": summarize(profile, dt_util.now().date())}

    async def replace(self, user_id, revision, raw):
        async with self.lock:
            old = self.records.get(user_id)
            if revision != (old["revision"] if old else 0):
                raise InvalidProfile("conflict")
            profile = validate_profile(raw, dt_util.now().date())
            new = {"revision": revision+1,
                   "automation_id": old["automation_id"] if old else uuid4().hex,
                   "profile": profile}
            # Persist before exposing the new state; never overwrite another account.
            updated = {**self.records, user_id: new}
            await self.store.async_save({"records": updated})
            self.records = updated
            return self.snapshot(user_id)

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
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    runtime = ProfileStore(hass)
    await runtime.load()
    hass.data[DOMAIN] = runtime
    entry.async_on_unload(async_track_time_change(hass, runtime.publish, hour=0, minute=1, second=0))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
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
        connection.send_result(msg["id"], runtime.snapshot(connection.user.id))


@websocket_api.websocket_command({
    vol.Required("type"): DOMAIN + "/save",
    vol.Required("revision"): vol.All(int, vol.Range(min=0)),
    vol.Required("profile"): dict,
})
@websocket_api.async_response
async def ws_save(hass, connection, msg):
    runtime = _runtime(hass, connection, msg)
    if not runtime:
        return
    try:
        result = await runtime.replace(connection.user.id, msg["revision"], msg["profile"])
    except InvalidProfile as exc:
        connection.send_error(msg["id"], str(exc), "Cycle Tracker data could not be saved")
    else:
        connection.send_result(msg["id"], result)
