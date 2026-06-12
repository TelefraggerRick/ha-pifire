import logging
from homeassistant.components.sensor import SensorEntity, SensorDeviceClass, SensorStateClass
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry

DOMAIN = "pifire"
_LOGGER = logging.getLogger(__name__)

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities):
    """Set up PiFire sensors based on the combined coordinator data dictionary."""
    coordinator = hass.data[DOMAIN][entry.entry_id]

    sensors = [
        # Targets & Status
        PiFireSensor(coordinator, "Smoker Grill Setpoint", ["current", "PSP"], "°F", SensorDeviceClass.TEMPERATURE),
        PiFireSensor(coordinator, "Smoker Mode", ["status", "mode"], None, None),
        
        # Temperature Probes
        PiFireSensor(coordinator, "Smoker Grill Temperature", ["current", "P", "Grill"], "°F", SensorDeviceClass.TEMPERATURE),
        PiFireSensor(coordinator, "Smoker Probe 1 Temperature", ["current", "F", "Probe1"], "°F", SensorDeviceClass.TEMPERATURE),
        PiFireSensor(coordinator, "Smoker Probe 2 Temperature", ["current", "F", "Probe2"], "°F", SensorDeviceClass.TEMPERATURE),
        PiFireSensor(coordinator, "Smoker Probe 3 Temperature", ["current", "F", "Probe3"], "°F", SensorDeviceClass.TEMPERATURE),
        
        # New Hopper endpoints combined via __init__.py mapping
        PiFireSensor(coordinator, "Smoker Pellet Level", ["hopper", "hopper_level"], "%", None, icon="mdi:gauge"),
        PiFireSensor(coordinator, "Smoker Loaded Pellets", ["hopper", "hopper_pellets"], None, None, icon="mdi:wood"),
    ]

    async_add_entities(sensors, update_before_add=True)

class PiFireSensor(CoordinatorEntity, SensorEntity):
    """Representation of a PiFire Smoker sensor."""

    def __init__(self, coordinator, name, json_keys, unit_of_measurement, device_class, icon=None):
        super().__init__(coordinator)
        self._name = name
        self._json_keys = json_keys
        self._unit_of_measurement = unit_of_measurement
        self._device_class = device_class
        self._attr_icon = icon
        self._attr_unique_id = f"pifire_{name.lower().replace(' ', '_')}"

    @property
    def name(self):
        return self._name

    @property
    def device_class(self):
        return self._device_class

    @property
    def icon(self):
        return self._attr_icon

    @property
    def native_unit_of_measurement(self):
        return self._unit_of_measurement

    @property
    def state_class(self):
        if self._unit_of_measurement:
            return SensorStateClass.MEASUREMENT
        return None

    @property
    def native_value(self):
        """Directly traverse the pre-built combined dictionary layout structure."""
        data = self.coordinator.data
        if not data or not isinstance(data, dict):
            return None

        for key in self._json_keys:
            if isinstance(data, dict):
                data = data.get(key)
            else:
                return None

        return data