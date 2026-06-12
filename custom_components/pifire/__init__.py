import logging
from datetime import timedelta
import aiohttp
import asyncio

from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.const import CONF_HOST

DOMAIN = "pifire"
_LOGGER = logging.getLogger(__name__)

async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    return True

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up PiFire from a config entry."""
    host = entry.data.get(CONF_HOST)
    
    async def async_get_pifire_data():
        """Fetch data from multiple PiFire REST API endpoints simultaneously."""
        async with aiohttp.ClientSession() as session:
            try:
                # Poll both endpoints in parallel
                current_task = session.get(f"http://{host}/api/current", timeout=5)
                hopper_task = session.get(f"http://{host}/api/hopper", timeout=5)
                
                current_res, hopper_res = await asyncio.gather(current_task, hopper_task)

                if current_res.status not in [200, 201] or hopper_res.status not in [200, 201]:
                    raise UpdateFailed("Error communicating with PiFire API endpoints")

                current_data = await current_res.json()
                hopper_data = await hopper_res.json()

                # Combine them into one dictionary structure for the sensors
                return {
                    "current": current_data.get("current", {}),
                    "status": current_data.get("status", {}),
                    "hopper": hopper_data  # This holds hopper_level and hopper_pellets
                }

            except Exception as err:
                raise UpdateFailed(f"Smoker unreachable: {err}")

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name="pifire_smoker",
        update_method=async_get_pifire_data,
        update_interval=timedelta(seconds=10),
    )

    await coordinator.async_config_entry_first_refresh()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, ["sensor"])
    return True

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, ["sensor"])
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok