"""Explicitly opt-in, globally visible HA countdown sensors."""
from homeassistant.components.sensor import SensorEntity
from homeassistant.const import UnitOfTime
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .model import summarize


async def async_setup_entry(hass, entry, async_add_entities):
    """Register sensors only for accounts that explicitly opted in."""
    runtime = hass.data[DOMAIN]
    runtime.sensor_manager = CountdownSensors(runtime, async_add_entities)
    await runtime.refresh_sensors()


class CountdownSensors:
    """Refresh while the profile lock is held; never expose journal data."""

    def __init__(self, runtime, add_entities):
        self.runtime = runtime
        self.add_entities = add_entities
        self.entities = {}

    def entity_id(self, profile_id):
        entity = self.entities.get(profile_id)
        return entity.entity_id if entity and entity.added else None

    async def refresh(self):
        desired = {}
        today = dt_util.now().date()
        for user_id, record in self.runtime.records.items():
            profile = record["profile"]
            if not profile["settings"].get("countdown_sensor", False):
                continue
            if await self.runtime._personal_user(user_id) is None:
                continue
            summary = summarize(profile, today)
            value = summary["days_until_period"]
            if summary["status"] == "period" and value is not None and value <= 0:
                value = None
            desired[record["automation_id"]] = value

        for profile_id, entity in self.entities.items():
            entity.set_countdown(profile_id in desired, desired.get(profile_id))

        additions = []
        for profile_id, value in desired.items():
            if profile_id not in self.entities:
                entity = CountdownSensor(profile_id, value)
                self.entities[profile_id] = entity
                additions.append(entity)
        if additions:
            self.add_entities(additions)


class CountdownSensor(SensorEntity):
    """A single integer forecast; do not restore historical values."""

    _attr_should_poll = False
    _attr_native_unit_of_measurement = UnitOfTime.DAYS
    _attr_icon = "mdi:calendar-clock"

    def __init__(self, profile_id, value):
        self._attr_unique_id = f"{profile_id}_days_until_period"
        self._attr_name = f"Cycle Tracker days until period {profile_id[:8]}"
        self._attr_native_value = value
        self._attr_available = True
        self.added = False

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.added = True

    async def async_will_remove_from_hass(self):
        self.added = False
        await super().async_will_remove_from_hass()

    def set_countdown(self, enabled, value):
        """Clear the value before notifying HA, including on consent revocation."""
        if not enabled:
            value = None
        if self._attr_available == enabled and self._attr_native_value == value:
            return
        self._attr_available = enabled
        self._attr_native_value = value
        if self.added:
            self.async_write_ha_state()
