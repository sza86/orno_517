from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import OrnoConfigEntry
from .const import CONF_NAME, DOMAIN, OrnoSensorDescription
from .coordinator import OrnoCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: OrnoConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data.coordinator
    async_add_entities(OrnoSensorEntity(entry, coordinator, description) for description in coordinator.sensor_descriptions)


class OrnoSensorEntity(CoordinatorEntity[OrnoCoordinator], SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, entry: OrnoConfigEntry, coordinator: OrnoCoordinator, description: OrnoSensorDescription) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_name = description.name
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.data.get(CONF_NAME, entry.title),
            manufacturer="ORNO",
            model="OR-WE-517",
        )

    @property
    def native_value(self) -> Any:
        data = self.coordinator.data or {}
        return data.get(self.entity_description.key)
