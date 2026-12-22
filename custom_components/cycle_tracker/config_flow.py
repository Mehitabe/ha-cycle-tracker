"""One integration per installation; separate profiles per HA account."""
from homeassistant import config_entries
from .const import DOMAIN


class CycleTrackerConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Set up Cycle Tracker."""
    VERSION = 1

    async def async_step_user(self, user_input=None):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        if user_input is not None:
            return self.async_create_entry(title="Cycle Tracker", data={})
        return self.async_show_form(step_id="user")
