"""Manage the versioned dashboard resource without editing HA storage files."""

import json
import logging
from pathlib import Path
from urllib.parse import urlsplit

from .const import CARD_URL

_LOGGER = logging.getLogger(__name__)


def _resource_url():
    """Use the installed integration's version, never a hard-coded release."""
    manifest = json.loads(Path(__file__).with_name("manifest.json").read_text(encoding="utf-8"))
    return f"{CARD_URL}?v={manifest['version']}"


def _is_cycle_tracker_resource(item):
    """Match only our relative static URL, ignoring version/query/fragment."""
    try:
        parts = urlsplit(item.get("url", ""))
    except (TypeError, ValueError):
        return False
    return not parts.scheme and not parts.netloc and parts.path == CARD_URL


async def async_register_dashboard_resource(hass):
    """Create or migrate our resource in HA's UI-managed resource collection.

    YAML resources are owned by the user. Never modify them or other cards.
    An unavailable dashboard must not prevent the private profile backend
    from starting (e.g. a headless installation).
    """
    lovelace = hass.data.get("lovelace")
    if lovelace is None:
        return
    try:
        resources = lovelace.resources
        url = await hass.async_add_executor_job(_resource_url)
        if not hasattr(resources, "async_create_item"):
            if not any(item.get("url") == url and item.get("type") == "module"
                       for item in resources.async_items()):
                _LOGGER.info("Cycle Tracker uses YAML-managed dashboard resources. "
                             "Configure %s as a module in your Lovelace resource list", url)
            return

        # On older HA versions, async_items() and async_create_item() do not
        # lazy-load the storage collection. async_get_info() safely loads it
        # and marks it loaded before we read or change any resource.
        await resources.async_get_info()
        matches = [item for item in resources.async_items()
                   if _is_cycle_tracker_resource(item)]
        data = {"url": url, "res_type": "module"}
        if not matches:
            await resources.async_create_item(data)
            return

        # Keep an already-current entry if possible, otherwise update the old
        # entry in place. Remove only duplicates of our own relative URL.
        primary = next((item for item in matches
                        if item.get("url") == url and item.get("type") == "module"),
                       matches[0])
        if primary.get("url") != url or primary.get("type") != "module":
            await resources.async_update_item(primary["id"], data)
        for item in matches:
            if item["id"] != primary["id"]:
                await resources.async_delete_item(item["id"])
    except Exception:  # Dashboard registration is optional; don't block private data.
        _LOGGER.warning("Cycle Tracker could not register its dashboard resource. "
                        "Use the manual resource setup in the README.", exc_info=True)
