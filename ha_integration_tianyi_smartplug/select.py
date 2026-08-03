"""选择实体：断电记忆（通电默认状态）。"""
from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import TianyiCoordinator
from .entity import TianyiEntity

# cmdParam <-> 中文选项
POWEROFF_OPTIONS = {"0": "断电后关闭", "1": "断电后开启", "2": "记忆上次状态"}
POWEROFF_REVERSE = {v: k for k, v in POWEROFF_OPTIONS.items()}


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: TianyiCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        TianyiPowerOffMemorySelect(coordinator, dev) for dev in coordinator.devices
    )


class TianyiPowerOffMemorySelect(TianyiEntity, SelectEntity):
    """断电记忆 / 通电默认状态。"""

    _attr_name = "断电记忆"
    _attr_icon = "mdi:power-settings"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_options = list(POWEROFF_OPTIONS.values())

    @property
    def unique_id(self) -> str:
        return f"{self._device_id}_poweroff_memory"

    @property
    def current_option(self) -> str | None:
        st = self._state
        if not st or st.device_poweroff is None:
            return None
        return POWEROFF_OPTIONS.get(st.device_poweroff)

    async def async_select_option(self, option: str) -> None:
        mode = POWEROFF_REVERSE.get(option)
        if mode is None:
            return
        await self.coordinator.client.async_set_device_poweroff(self._device_id, mode)
        st = self._state
        if st:
            st.device_poweroff = mode
        self.async_write_ha_state()
        await self.coordinator.async_request_refresh()
