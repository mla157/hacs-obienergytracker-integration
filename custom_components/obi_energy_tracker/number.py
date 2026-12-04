"""Number platform for the Obi EnergyTracker live mode timeout."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import ObiEnergyTrackerConfigEntry
from .const import CONF_LIVE_TIMEOUT_MINUTES, DOMAIN

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ObiEnergyTrackerConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the live timeout number."""
    async_add_entities([ObiLiveTimeoutNumber(config_entry)])


class ObiLiveTimeoutNumber(NumberEntity):
    """Configure the timeout in whole minutes; zero disables it."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_entity_category = EntityCategory.CONFIG
    _attr_translation_key = "live_timeout"
    _attr_icon = "mdi:timer-outline"
    _attr_mode = NumberMode.BOX
    _attr_native_unit_of_measurement = UnitOfTime.MINUTES
    _attr_native_min_value = 0
    # Keep whole-minute values within the frontend's safe integer range.
    _attr_native_max_value = 2**53 - 1
    _attr_native_step = 1

    def __init__(self, config_entry: ObiEnergyTrackerConfigEntry) -> None:
        """Initialize the live timeout number."""
        self._entry = config_entry
        coordinator = config_entry.runtime_data
        self._live = coordinator.live
        self._attr_unique_id = f"{config_entry.entry_id}_live_timeout"
        self._attr_device_info = coordinator.sensor_device_info

    @property
    def native_value(self) -> int:
        """Return the current timeout in minutes."""
        return self._live.timeout // 60

    async def async_set_native_value(self, value: float) -> None:
        """Save the timeout and stop any active live session."""
        if not self.native_min_value <= value <= self.native_max_value or value % 1:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="invalid_live_timeout"
            )
        minutes = int(value)
        if minutes == self.native_value:
            return

        self.hass.config_entries.async_update_entry(
            self._entry,
            options={**self._entry.options, CONF_LIVE_TIMEOUT_MINUTES: minutes},
        )
        self._live.timeout = minutes * 60
        await self._live.async_turn_off()
        self.async_write_ha_state()
