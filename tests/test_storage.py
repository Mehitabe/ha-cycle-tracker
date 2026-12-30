"""Integration logic smoke tests using HA API stubs, NOT a real HA runtime."""
import asyncio
from copy import deepcopy
from datetime import datetime, timezone
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path
from types import ModuleType, SimpleNamespace
import sys
import unittest
from unittest.mock import patch


def _module(name, **attrs):
    obj = ModuleType(name)
    obj.__dict__.update(attrs)
    return obj


class FakeStore:
    data = None
    def __init__(self, *args, **kwargs):
        self.private = kwargs.get("private")
    async def async_load(self):
        return deepcopy(type(self).data)
    async def async_save(self, data):
        await asyncio.sleep(0)
        type(self).data = deepcopy(data)


def identity_decorator(*args, **kwargs):
    return lambda fn: fn


ws = SimpleNamespace(websocket_command=identity_decorator, async_response=lambda f:f)
vol = _module("voluptuous",Required=lambda k:k,Optional=lambda k,**kw:k,All=lambda *x:x,Range=lambda **x:x)
class FakeSensor:
    entity_id = None
    async def async_added_to_hass(self): pass
    async def async_will_remove_from_hass(self): pass
    def async_write_ha_state(self): pass

stubs={
    "voluptuous":vol,
    "homeassistant":_module("homeassistant"),
    "homeassistant.components":_module("homeassistant.components",websocket_api=ws),
    "homeassistant.components.sensor":_module("homeassistant.components.sensor",SensorEntity=FakeSensor),
    "homeassistant.const":_module("homeassistant.const",UnitOfTime=SimpleNamespace(DAYS="d")),
    "homeassistant.components.http":_module("homeassistant.components.http",StaticPathConfig=object),
    "homeassistant.config_entries":_module("homeassistant.config_entries",ConfigEntry=object),
    "homeassistant.core":_module("homeassistant.core",HomeAssistant=object),
    "homeassistant.helpers":_module("homeassistant.helpers"),
    "homeassistant.helpers.event":_module("homeassistant.helpers.event",async_track_time_change=lambda *a,**k:None,async_track_time_interval=lambda *a,**k:None),
    "homeassistant.helpers.storage":_module("homeassistant.helpers.storage",Store=FakeStore),
    "homeassistant.util":_module("homeassistant.util",dt=SimpleNamespace(now=lambda:datetime(2026,12,22,tzinfo=timezone.utc))),
}
path=Path(__file__).parents[1]/"custom_components/cycle_tracker/__init__.py"
with patch.dict(sys.modules,stubs):
    spec=spec_from_file_location("_cycle_integration_test",path,submodule_search_locations=[str(path.parent)])
    integration=module_from_spec(spec)
    sys.modules[spec.name]=integration
    spec.loader.exec_module(integration)
    from _cycle_integration_test.sensor import CountdownSensors


class Connection:
    def __init__(self, uid, active=True, system=False):
        self.user=SimpleNamespace(id=uid,is_active=active,system_generated=system)
        self.result=None
        self.error=None
    def send_result(self, mid, result):
        self.result=result
    def send_error(self, mid, code, message):
        self.error=code


class StorageTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        FakeStore.data=None
        self.events=[]
        self.users={uid:SimpleNamespace(is_active=True,system_generated=False,name=uid.upper()) for uid in ("a","b","c")}
        async def auth(uid):
            return self.users.get(uid)
        self.hass=SimpleNamespace(data={},bus=SimpleNamespace(async_fire=lambda t,p:self.events.append((t,p))),
                                  auth=SimpleNamespace(async_get_user=auth))
        self.runtime=integration.ProfileStore(self.hass)
        self.hass.data[integration.DOMAIN]=self.runtime

    async def test_account_scoping_and_persistence(self):
        a,b=Connection("a"),Connection("b")
        profile=integration.empty_profile()
        profile["periods"]=[{"start":"2026-12-10","end":"2026-12-14"}]
        await integration.ws_save(self.hass,a,{"id":1,"revision":0,"profile":profile,"user_id":"b","save_protocol":1,"reset_sharing":False})
        await integration.ws_get(self.hass,b,{"id":2,"user_id":"a"})
        self.assertEqual(len(a.result["profile"]["periods"]),1)
        self.assertEqual(b.result["profile"]["periods"],[])
        new=integration.ProfileStore(self.hass)
        await new.load()
        self.assertEqual(new.snapshot("a")["profile"],a.result["profile"])
        self.assertTrue(new.store.private)

    async def test_weight_migration_scoping_and_persistence(self):
        legacy=integration.empty_profile()
        del legacy["settings"]["show_weight"]
        del legacy["settings"]["weight_unit"]
        del legacy["settings"]["temperature_unit"]
        del legacy["settings"]["countdown_sensor"]
        legacy["logs"]["2026-12-20"]={"flow":"none","mood":"none","pain":0,"symptoms":[],"note":"","temperature":None}
        FakeStore.data={"records":{"a":{"profile":legacy,"revision":0,"automation_id":"legacy"}}}
        await self.runtime.load()
        current=self.runtime.snapshot("a")["profile"]
        self.assertFalse(current["settings"]["show_weight"])
        self.assertFalse(current["settings"]["countdown_sensor"])
        self.assertIsNone(current["logs"]["2026-12-20"]["weight_kg"])
        self.assertEqual(current["settings"]["weight_unit"],"kg")
        self.assertEqual(current["settings"]["temperature_unit"],"c")
        current["settings"]["temperature_unit"]="f"
        current["logs"]["2026-12-20"]["temperature"]=36.7611
        current["settings"]["weight_unit"]="lb"
        current["settings"]["show_weight"]=True
        current["logs"]["2026-12-20"]["weight_kg"]=64.12
        await self.runtime.replace("a",0,current)
        current["settings"]["show_weight"]=False
        await self.runtime.replace("a",1,current)
        new=integration.ProfileStore(self.hass)
        await new.load()
        self.assertFalse(new.snapshot("a")["profile"]["settings"]["show_weight"])
        self.assertEqual(new.snapshot("a")["profile"]["settings"]["weight_unit"],"lb")
        self.assertEqual(new.snapshot("b")["profile"]["settings"]["weight_unit"],"kg")
        self.assertEqual(new.snapshot("a")["profile"]["settings"]["temperature_unit"],"f")
        self.assertEqual(new.snapshot("b")["profile"]["settings"]["temperature_unit"],"c")
        self.assertEqual(new.snapshot("a")["profile"]["logs"]["2026-12-20"]["temperature"],36.7611)
        self.assertEqual(new.snapshot("a")["profile"]["logs"]["2026-12-20"]["weight_kg"],64.12)
        self.assertEqual(new.snapshot("b")["profile"]["logs"],{})

    async def test_conflict_and_parallel_users(self):
        p=integration.empty_profile()
        await asyncio.gather(self.runtime.replace("a",0,p),self.runtime.replace("b",0,p))
        self.assertEqual(set(self.runtime.records),{"a","b"})
        with self.assertRaises(integration.InvalidProfile):
            await self.runtime.replace("a",0,p)
        self.assertEqual(self.runtime.snapshot("a")["revision"],1)

    async def test_events_opt_in_and_deactivated_account(self):
        p=integration.empty_profile()
        await self.runtime.replace("a",0,p)
        p["settings"]["automations"]=True
        p["settings"]["show_weight"]=True
        p["logs"]["2026-12-20"]={"weight_kg": 64.12}
        p["periods"]=[{"start":"2026-12-10","end":"2026-12-14"}]
        await self.runtime.replace("b",0,p)
        await self.runtime.replace("deleted",0,p)
        await self.runtime.publish()
        self.assertEqual(len(self.events),1)
        event,payload=self.events[0]
        self.assertEqual(event,"cycle_tracker_update")
        self.assertEqual(set(payload),{"profile_id","days_until_period"})
        self.assertEqual(payload["days_until_period"],16)

    async def test_shared_forecast_scope_persistence_and_revocation(self):
        a,b,c=Connection("a"),Connection("b"),Connection("c")
        p=integration.empty_profile()
        p["periods"]=[{"start":"2026-12-10","end":"2026-12-14"}]
        p["logs"]["2026-12-20"]={"weight_kg":64.12,"temperature":37.1,"note":"Private diary"}
        p["shared_with"]=["c"]  # import/profile data must never inject grants.
        await integration.ws_save(self.hass,a,{"id":1,"revision":0,"profile":p,"save_protocol":1,"reset_sharing":False})
        await integration.ws_get(self.hass,b,{"id":2,"user_id":"a"})
        self.assertEqual(b.result["shared_forecasts"],[])
        self.assertEqual(b.result["profile"]["periods"],[])
        self.assertEqual(a.result["share_recipients"],[])
        await integration.ws_share(self.hass,a,{"id":3,"recipient_id":"b","enabled":True})
        self.assertEqual(a.result["share_recipients"],[{"id":"b","name":"B"}])
        await integration.ws_get(self.hass,b,{"id":4,"user_id":"a"})
        self.assertEqual(b.result["shared_forecasts"],[{"name":"A","next_period":"2027-01-07","days_until_period":16}])
        self.assertEqual(b.result["profile"]["periods"],[])
        self.assertEqual(b.result["profile"]["logs"],{})
        self.assertEqual(b.result["share_recipients"],[])
        self.assertNotIn("Private diary",str(b.result))
        await integration.ws_get(self.hass,c,{"id":5,"user_id":"a"})
        self.assertEqual(c.result["shared_forecasts"],[])
        # A recipient cannot grant access to somebody else's forecast.
        await integration.ws_share(self.hass,b,{"id":6,"owner_id":"a","recipient_id":"c","enabled":True})
        self.assertEqual(b.error,"share_no_period")
        # Save another period setting; preserve the grant outside the profile.
        p["settings"]["cycle_length"]=30
        await integration.ws_save(self.hass,a,{"id":7,"revision":1,"profile":p,"save_protocol":1,"reset_sharing":False})
        await integration.ws_get(self.hass,b,{"id":8})
        self.assertEqual(b.result["shared_forecasts"][0]["days_until_period"],18)
        new=integration.ProfileStore(self.hass);await new.load()
        self.assertEqual((await new.view("b"))["shared_forecasts"],b.result["shared_forecasts"])
        await self.runtime.publish()
        self.assertEqual(self.events,[])
        # Disabled owners and deleted/disabled recipients do not receive data.
        self.users["a"].is_active=False
        self.assertEqual((await new.view("b"))["shared_forecasts"],[])
        self.users["a"].is_active=True
        self.users["b"].is_active=False
        self.assertEqual((await new.view("b"))["shared_forecasts"],[])
        self.users["b"].is_active=True
        await integration.ws_share(self.hass,a,{"id":9,"recipient_id":"b","enabled":False})
        await integration.ws_get(self.hass,b,{"id":10})
        self.assertEqual(b.result["shared_forecasts"],[])
        self.assertEqual((await self.runtime.view("a"))["share_recipients"],[])

    async def test_share_rejects_bad_recipient_and_reset_revokes(self):
        a=Connection("a")
        p=integration.empty_profile()
        p["periods"]=[{"start":"2026-12-10","end":"2026-12-14"}]
        await self.runtime.replace("a",0,p)
        self.users["c"].system_generated=True
        for uid in ("a","c","deleted","", "x"*65):
            a.error=None
            await integration.ws_share(self.hass,a,{"id":1,"recipient_id":uid,"enabled":True})
            self.assertEqual(a.error,"invalid_recipient")
        await self.runtime.share("a","b",True)
        # Import or erase removes grants, regardless of the incoming data.
        await integration.ws_save(self.hass,a,{"id":2,"revision":1,"profile":p,"save_protocol":1,"reset_sharing":True})
        self.assertEqual((await self.runtime.view("b"))["shared_forecasts"],[])
        await self.runtime.share("a","b",True)
        await self.runtime.replace("a",2,integration.empty_profile())
        self.assertEqual((await self.runtime.view("b"))["shared_forecasts"],[])
        await self.runtime.replace("a",3,p)
        self.assertEqual((await self.runtime.view("b"))["shared_forecasts"],[])
        await self.runtime.share("a","b",True)
        await integration.ws_save(self.hass,a,{"id":3,"revision":4,"profile":p})
        self.assertEqual(a.error,"outdated_client")
        self.assertEqual(len((await self.runtime.view("b"))["shared_forecasts"]),1)

    async def test_stale_frontend_saves_never_change_consent_data_or_revision(self):
        a,b=Connection("a"),Connection("b")
        additions=[]
        self.runtime.sensor_manager=CountdownSensors(self.runtime,additions.extend)
        p=integration.empty_profile()
        p["periods"]=[{"start":"2026-12-10","end":"2026-12-14"}]
        p["settings"].update(automations=True,countdown_sensor=True)
        await self.runtime.replace("a",0,p)
        await self.runtime.share("a","b",True)
        before=deepcopy(self.runtime.records)
        stored=deepcopy(FakeStore.data)
        edited=deepcopy(p)
        edited["settings"]["cycle_length"]=30
        edited["settings"]["countdown_sensor"]=False
        # Both truly old clients (no intent) and 1.2.0 (explicit intent but
        # no save protocol) must fail without modifying anything.
        for flags in ({},{"reset_sharing":False},{"reset_sharing":True},
                      {"save_protocol":0,"reset_sharing":False},{"save_protocol":1}):
            a.error=None
            await integration.ws_save(self.hass,a,{"id":1,"revision":1,"profile":edited,**flags})
            self.assertEqual(a.error,"outdated_client")
            self.assertEqual(self.runtime.records,before)
            self.assertEqual(FakeStore.data,stored)
            self.assertEqual(additions[0]._attr_native_value,16)
        # An incomplete current client may not silently turn off consent.
        incomplete=deepcopy(p)
        del incomplete["settings"]["countdown_sensor"]
        a.error=None
        await integration.ws_save(self.hass,a,{"id":2,"revision":1,"profile":incomplete,
                                                "save_protocol":1,"reset_sharing":False})
        self.assertEqual(a.error,"invalid_settings")
        self.assertEqual(self.runtime.records,before)
        self.assertEqual(FakeStore.data,stored)
        # A normal save by the new frontend keeps sharing and sensor settings.
        p["settings"]["cycle_length"]=30
        a.error=None
        await integration.ws_save(self.hass,a,{"id":3,"revision":1,"profile":p,
                                                "save_protocol":1,"reset_sharing":False})
        self.assertIsNone(a.error)
        self.assertTrue(a.result["profile"]["settings"]["countdown_sensor"])
        self.assertTrue(a.result["profile"]["settings"]["automations"])
        self.assertEqual(additions[0]._attr_native_value,18)
        await integration.ws_get(self.hass,b,{"id":4})
        self.assertEqual(b.result["shared_forecasts"][0]["days_until_period"],18)
        # Explicit import still revokes all sharing, even with imported opt-ins.
        await integration.ws_save(self.hass,a,{"id":5,"revision":2,"profile":p,
                                                "save_protocol":1,"reset_sharing":True})
        self.assertFalse(a.result["profile"]["settings"]["countdown_sensor"])
        self.assertFalse(a.result["profile"]["settings"]["automations"])
        self.assertEqual(a.result["share_recipients"],[])
        self.assertIsNone(additions[0]._attr_native_value)
        self.assertEqual((await self.runtime.view("b"))["shared_forecasts"],[])

    async def test_countdown_sensor_opt_in_refresh_revoke_and_restore(self):
        additions = []
        manager = CountdownSensors(self.runtime, additions.extend)
        self.runtime.sensor_manager = manager
        p = integration.empty_profile()
        p["periods"] = [{"start":"2026-12-10","end":"2026-12-14"}]
        await self.runtime.replace("a",0,p)
        self.assertEqual(additions, [])
        p["settings"]["countdown_sensor"] = True
        saved = await self.runtime.replace("a",1,p)
        self.assertEqual(len(additions),1)
        entity = additions[0]
        self.assertEqual(entity._attr_native_value,16)
        self.assertTrue(entity._attr_available)
        entity.entity_id="sensor.cycle_tracker_test"
        await entity.async_added_to_hass()
        self.assertEqual(self.runtime.snapshot("a")["sensor_entity_id"],entity.entity_id)
        self.assertIsNone(self.runtime.snapshot("b")["sensor_entity_id"])
        p["settings"]["cycle_length"]=30
        await self.runtime.replace("a",2,p)
        self.assertEqual(entity._attr_native_value,18)
        # Another account has its own independent sensor.
        other = integration.empty_profile()
        other["settings"]["countdown_sensor"]=True
        await self.runtime.replace("b",0,other)
        self.assertEqual(len(additions),2)
        self.assertIsNone(additions[1]._attr_native_value)
        self.assertNotEqual(entity._attr_unique_id,additions[1]._attr_unique_id)
        self.users["a"].is_active=False
        await self.runtime.refresh_sensors()
        self.assertFalse(entity._attr_available)
        self.assertIsNone(entity._attr_native_value)
        self.users["a"].is_active=True
        await self.runtime.refresh_sensors()
        self.assertEqual(entity._attr_native_value,18)
        # Imported opt-in settings are ignored even if a malformed client sends true.
        saved = await self.runtime.replace("a",3,p,reset_sharing=True)
        self.assertFalse(saved["profile"]["settings"]["countdown_sensor"])
        self.assertFalse(entity._attr_available)
        self.assertIsNone(entity._attr_native_value)
        self.assertIsNone(saved["sensor_entity_id"])
        restored = integration.ProfileStore(self.hass)
        await restored.load()
        restarted=[]
        restored.sensor_manager=CountdownSensors(restored,restarted.extend)
        await restored.refresh_sensors()
        self.assertEqual(len(restarted),1)
        self.assertEqual(restarted[0]._attr_unique_id,additions[1]._attr_unique_id)

    async def test_inactive_and_system_users(self):
        for connection in (Connection("a",active=False),Connection("b",system=True)):
            await integration.ws_get(self.hass,connection,{"id":1})
            self.assertEqual(connection.error,"unauthorized")


if __name__=="__main__":
    unittest.main()
