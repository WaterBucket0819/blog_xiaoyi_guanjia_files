"""数字实体：最大功率（过载保护），0 = 不限制。"""
from __future__ import annotations

from typing import Any

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory, UnitOfPower
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import TianyiCoordinator
from .entity import TianyiEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: TianyiCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        TianyiMaxPowerNumber(coordinator, dev) for dev in coordinator.devices
    )


class TianyiMaxPowerNumber(TianyiEntity, NumberEntity):
    """最大功率保护（瓦），0 表示不限制。"""

    _attr_name = "最大功率保护"
    _attr_icon = "mdi:flash-alert"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_native_unit_of_measurement = UnitOfPower.WATT
    _attr_native_min_value = 0
    _attr_native_max_value = 3000
    _attr_native_step = 50
    _attr_mode = NumberMode.BOX

    @property
    def unique_id(self) -> str:
        return f"{self._device_id}_max_power"

    @property
    def native_value(self) -> float | None:
        st = self._state
        return st.max_power if st else None

    async def async_set_native_value(self, value: float) -> None:
        watts = int(value)
        await self.coordinator.client.async_set_max_power(self._device_id, watts)
        st = self._state
        if st:
            st.max_power = float(watts)
        self.async_write_ha_state()
        await self.coordinator.async_request_refresh()
