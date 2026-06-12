import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST

DOMAIN = "pifire"

class PiFireConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for PiFire Smoker."""
    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Handle the initial setup step."""
        if user_input is not None:
            # Instantly create the UI entry mapping
            return self.async_create_entry(title="PiFire Smoker", data=user_input)

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({
                vol.Required(CONF_HOST): str,
            }),
        )