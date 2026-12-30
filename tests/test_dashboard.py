"""Regression tests for the dashboard resource lifecycle, using an HA API double."""
from copy import deepcopy
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from types import ModuleType, SimpleNamespace
import json
import sys
import unittest

# The resource helper has no HA imports, so exercise it without loading HA.
root = Path(__file__).parents[1] / "custom_components/cycle_tracker"
pkg = ModuleType("_ct_dashboard_test")
pkg.__path__ = [str(root)]
sys.modules[pkg.__name__] = pkg
spec = spec_from_file_location(pkg.__name__ + ".dashboard", root / "dashboard.py")
dashboard = module_from_spec(spec)
sys.modules[spec.name] = dashboard
spec.loader.exec_module(dashboard)

VERSION = json.loads((root / "manifest.json").read_text())["version"]
URL = "/cycle_tracker/card.js?v=" + VERSION
OTHER = {"id": "other", "url": "/hacsfiles/other/card.js?v=9", "type": "module"}


class StorageResources:
    """Simulate HA's lazy-loaded pre-2026 resource collection."""
    def __init__(self, items):
        self.stored = deepcopy(items)
        self.items = []
        self.loaded = False
        self.edits = []
        self.loads = 0

    async def async_get_info(self):
        if not self.loaded:
            self.loads += 1
            self.items = deepcopy(self.stored)
            self.loaded = True
        return {"resources": len(self.items)}

    def async_items(self):
        assert self.loaded, "Resource list must be loaded before reading"
        return list(self.items)

    async def async_create_item(self, item):
        assert self.loaded
        self.edits.append(("create", item))
        self.items.append({"id": "new", "url": item["url"], "type": item["res_type"]})

    async def async_update_item(self, item_id, item):
        assert self.loaded
        self.edits.append(("update", item_id, item))
        next(r for r in self.items if r["id"] == item_id).update(
            url=item["url"], type=item["res_type"])

    async def async_delete_item(self, item_id):
        assert self.loaded
        self.edits.append(("delete", item_id))
        self.items = [r for r in self.items if r["id"] != item_id]


class YamlResources:
    def __init__(self, items):
        self.items = deepcopy(items)

    def async_items(self):
        return list(self.items)


class DashboardTests(unittest.IsolatedAsyncioTestCase):
    async def register(self, resources=None):
        async def executor(func):
            return func()
        hass = SimpleNamespace(
            data={} if resources is None else {"lovelace": SimpleNamespace(resources=resources)},
            async_add_executor_job=executor,
        )
        await dashboard.async_register_dashboard_resource(hass)

    async def test_first_setup_loads_existing_resources_and_is_idempotent(self):
        resources = StorageResources([OTHER])
        await self.register(resources)
        self.assertEqual(resources.items, [OTHER, {"id": "new", "type": "module", "url": URL}])
        self.assertEqual(resources.loads, 1)
        await self.register(resources)
        self.assertEqual(len(resources.edits), 1)
        self.assertEqual(resources.loads, 1)

    async def test_upgrade_migrates_in_place_and_only_removes_own_duplicates(self):
        outside = {"id": "outside", "url": "https://example.test/cycle_tracker/card.js", "type": "module"}
        similar = {"id": "similar", "url": "/cycle_tracker/card.js.other", "type": "module"}
        old = {"id": "existing", "url": "/cycle_tracker/card.js?v=1.2.0", "type": "module"}
        duplicate = {"id": "duplicate", "url": "/cycle_tracker/card.js", "type": "js"}
        resources = StorageResources([OTHER, old, outside, duplicate, similar])
        await self.register(resources)
        self.assertEqual(resources.items, [OTHER, {**old, "url": URL}, outside, similar])
        self.assertEqual([e[0] for e in resources.edits], ["update", "delete"])
        await self.register(resources)
        self.assertEqual(len(resources.edits), 2)

    async def test_prefers_existing_current_url_and_corrects_resource_type(self):
        old = {"id": "old", "url": "/cycle_tracker/card.js?v=1.1.0", "type": "module"}
        current = {"id": "current", "url": URL, "type": "module"}
        resources = StorageResources([old, current])
        await self.register(resources)
        self.assertEqual(resources.items, [current])
        self.assertEqual(resources.edits, [("delete", "old")])
        resources = StorageResources([{**current, "type": "js"}])
        await self.register(resources)
        self.assertEqual(resources.items, [current])

    async def test_yaml_and_headless_installations_are_not_modified(self):
        items = [OTHER, {"url": "/cycle_tracker/card.js?v=1.2.0", "type": "module"}]
        yaml = YamlResources(items)
        with self.assertLogs(dashboard._LOGGER, level="INFO") as logs:
            await self.register(yaml)
        self.assertIn(URL, logs.output[0])
        self.assertEqual(yaml.items, items)
        await self.register()

    async def test_storage_load_failure_never_creates_resource_or_breaks_setup(self):
        class Broken(StorageResources):
            async def async_get_info(self):
                raise RuntimeError("unavailable resource storage")
        broken = Broken([OTHER])
        with self.assertLogs(dashboard._LOGGER, level="WARNING"):
            await self.register(broken)
        self.assertEqual(broken.edits, [])
        self.assertEqual(broken.stored, [OTHER])


if __name__ == "__main__":
    unittest.main()
