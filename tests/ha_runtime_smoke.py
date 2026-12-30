"""Run against the official HA 2025.7.0 container, not the unit-test stubs.

Exercises actual HA auth, storage, HTTP/WS registration, event bus and daily
timer registration. Invokes the timer callback directly rather than waiting
until midnight. No live HA or real user data is accessed.
"""
import asyncio
import logging
from copy import deepcopy
from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from homeassistant.auth import auth_manager_from_config
from homeassistant.components.http import HomeAssistantHTTP
from homeassistant.components.lovelace.dashboard import LovelaceStorage
from homeassistant.components.lovelace.resources import ResourceStorageCollection, ResourceYAMLCollection
from homeassistant.core import HomeAssistant, callback
from homeassistant.config_entries import ConfigEntries
from homeassistant.helpers import device_registry, entity_registry
from homeassistant.helpers.entity_platform import EntityPlatform
from homeassistant.util import dt as dt_util

from custom_components import cycle_tracker as integration
from custom_components.cycle_tracker import sensor
from custom_components.cycle_tracker.dashboard import _resource_url, async_register_dashboard_resource


async def run():
    with TemporaryDirectory() as directory:
        hass = HomeAssistant(directory)
        hass.auth = await auth_manager_from_config(hass, [], [])
        unload = []
        events = []
        listener = None
        hass.config_entries = ConfigEntries(hass, {})
        await device_registry.async_get(hass).async_load()
        await entity_registry.async_get(hass).async_load()
        platform = EntityPlatform(
            hass=hass, logger=logging.getLogger(__name__), domain="sensor",
            platform_name=integration.DOMAIN, platform=sensor,
            scan_interval=timedelta(seconds=30), entity_namespace=None,
        )

        async def forward(entry, platforms):
            assert platforms == ["sensor"]
            await sensor.async_setup_entry(
                hass, entry, lambda entities: hass.async_create_task(platform.async_add_entities(entities))
            )

        async def unload_platforms(entry, platforms):
            assert platforms == ["sensor"]
            await platform.async_reset()
            return True

        try:
            # Register the actual static file and websocket commands with HA.
            hass.http = HomeAssistantHTTP(
                hass, ssl_certificate=None, ssl_peer_certificate=None,
                ssl_key=None, server_host=["127.0.0.1"], server_port=0,
                trusted_proxies=[], ssl_profile="modern",
            )
            await hass.http.async_initialize(
                cors_origins=[], use_x_forwarded_for=False,
                login_threshold=-1, is_ban_enabled=False,
                use_x_frame_options=True,
            )
            # Exercise the actual HA collection loading persisted resources before
            # migration: on 2025.7, listing an unloaded collection is unsafe.
            resources = ResourceStorageCollection(hass, LovelaceStorage(hass, None))
            other = {"id": "other", "url": "/local/example.js", "type": "module"}
            old = {"id": "tracker", "url": integration.CARD_URL + "?v=1.2.0", "type": "module"}
            duplicate = {"id": "tracker-duplicate", "url": integration.CARD_URL, "type": "js"}
            await resources.store.async_save({"items": [other, old, duplicate]})
            assert not resources.loaded
            hass.data["lovelace"] = SimpleNamespace(resources=resources)
            assert await integration.async_setup(hass, {})
            current = {**old, "url": _resource_url()}
            assert resources.loaded and resources.async_items() == [other, current], resources.async_items()
            await async_register_dashboard_resource(hass)
            assert resources.async_items() == [other, current]
            yaml = ResourceYAMLCollection([other, old])
            hass.data["lovelace"] = SimpleNamespace(resources=yaml)
            await async_register_dashboard_resource(hass)
            assert yaml.async_items() == [other, old]
            hass.data["lovelace"] = SimpleNamespace(resources=resources)
            print("Real HA Lovelace resource migration, duplicate cleanup, idempotency and YAML fallback passed.", flush=True)
            assert {"cycle_tracker/get", "cycle_tracker/save", "cycle_tracker/share"} <= set(hass.data["websocket_api"])
            assert any(r.resource.canonical == integration.CARD_URL for r in hass.http.app.router.routes())

            # The entry shell only collects cleanup callbacks. The scheduler,
            # ProfileStore, actual disk storage, event bus and auth are real HA.
            entry = SimpleNamespace(async_on_unload=unload.append)
            with (
                patch.object(integration, "async_track_time_change", wraps=integration.async_track_time_change) as timer,
                patch.object(hass.config_entries, "async_forward_entry_setups", side_effect=forward),
            ):
                assert await integration.async_setup_entry(hass, entry)
                timer.assert_called_once()
                assert timer.call_args.kwargs == {"hour": 0, "minute": 1, "second": 0}
            runtime = hass.data[integration.DOMAIN]
            alice = await hass.auth.async_create_user("Fictional A")
            bob = await hass.auth.async_create_user("Fictional B")
            charlie = await hass.auth.async_create_user("Fictional C")

            today = dt_util.now().date()
            profile = integration.empty_profile()
            profile["periods"] = [{
                "start": (today - timedelta(days=12)).isoformat(),
                "end": (today - timedelta(days=8)).isoformat(),
            }]
            day = today.isoformat()
            profile["logs"][day] = {"weight_kg": 64.25, "temperature": 36.5}
            profile["settings"].update(show_weight=True, weight_unit="lb", temperature_unit="f")
            saved = await runtime.replace(alice.id, 0, profile)
            assert not runtime.snapshot(bob.id)["profile"]["periods"]
            assert runtime.snapshot(bob.id)["profile"]["logs"] == {}
            # Read back from HA Store on disk using a new runtime.
            loaded = integration.ProfileStore(hass)
            await loaded.load()
            assert loaded.snapshot(alice.id)["profile"] == saved["profile"]
            assert loaded.snapshot(bob.id)["profile"]["logs"] == {}
            assert (Path(directory) / ".storage" / integration.STORAGE_KEY).is_file()
            print("Real HA auth, disk storage, registration, and profile isolation passed.", flush=True)

            assert (await runtime.view(bob.id))["shared_forecasts"] == []
            assert (await runtime.view(charlie.id))["shared_forecasts"] == []
            await runtime.share(alice.id, bob.id, True)
            expected = [{"name": "Fictional A", "next_period": (today + timedelta(days=16)).isoformat(),
                         "days_until_period": 16}]
            received = await runtime.view(bob.id)
            assert received["shared_forecasts"] == expected
            assert received["profile"]["periods"] == [] and received["profile"]["logs"] == {}
            assert (await runtime.view(charlie.id))["shared_forecasts"] == []
            loaded = integration.ProfileStore(hass)
            await loaded.load()
            assert (await loaded.view(bob.id))["shared_forecasts"] == expected
            await runtime.share(alice.id, bob.id, False)
            assert (await runtime.view(bob.id))["shared_forecasts"] == []
            print("Real HA account grant, minimal forecast, third-account isolation, disk persistence and revocation passed.", flush=True)

            @callback
            def record_event(event):
                events.append(dict(event.data))

            listener = hass.bus.async_listen(integration.EVENT_UPDATE, record_event)
            # Call the same coroutine used by the registered daily timer.
            await runtime.publish()
            await hass.async_block_till_done()
            assert not events

            sharing = deepcopy(saved["profile"])
            sharing["settings"]["automations"] = True
            shared = await runtime.replace(alice.id, saved["revision"], sharing)
            await runtime.publish()
            await hass.async_block_till_done()
            assert events == [{"profile_id": shared["automation_id"], "days_until_period": 16}], events

            sharing["settings"]["automations"] = False
            await runtime.replace(alice.id, shared["revision"], sharing)
            events.clear()
            await runtime.publish()
            await hass.async_block_till_done()
            assert not events
            print("Real HA event delivery, payload, opt-in and opt-out passed.", flush=True)

            assert not platform.entities
            current = runtime.snapshot(alice.id)
            opted = deepcopy(current["profile"])
            opted["settings"]["countdown_sensor"] = True
            saved = await runtime.replace(alice.id, current["revision"], opted)
            await hass.async_block_till_done()
            entity_id = runtime.snapshot(alice.id)["sensor_entity_id"]
            assert entity_id and entity_id.startswith("sensor.cycle_tracker_days_until_period")
            assert entity_registry.async_get(hass).async_get(entity_id) is not None
            state = hass.states.get(entity_id)
            assert state.state == "16", state
            assert not {"profile_id", "periods", "logs", "next_period"} & set(state.attributes)
            assert runtime.snapshot(bob.id)["sensor_entity_id"] is None
            opted["settings"]["cycle_length"] = 30
            saved = await runtime.replace(alice.id, saved["revision"], opted)
            assert hass.states.get(entity_id).state == "18"
            opted["settings"]["countdown_sensor"] = False
            saved = await runtime.replace(alice.id, saved["revision"], opted)
            assert hass.states.get(entity_id).state == "unavailable"
            assert runtime.snapshot(alice.id)["sensor_entity_id"] is None
            opted["settings"]["countdown_sensor"] = True
            await runtime.replace(alice.id, saved["revision"], opted)
            assert hass.states.get(entity_id).state == "18"
            print("Real HA registered countdown sensor, state refresh and revocation passed.", flush=True)
        finally:
            if listener is not None:
                listener()
            for cancel in reversed(unload):
                cancel()
            with patch.object(hass.config_entries, "async_unload_platforms", side_effect=unload_platforms):
                await integration.async_unload_entry(hass, None)
            await hass.async_stop(force=True)


if __name__ == "__main__":
    asyncio.run(run())
