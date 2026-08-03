"""开关实体：读取/控制插座通断。"""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.switch import SwitchEntity, SwitchDeviceClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import TianyiCoordinator
from .entity import TianyiEntity

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: TianyiCoordinator = hass.data[DOMAIN][entry.entry_id]
    entities: list[SwitchEntity] = []
    for dev in coordinator.devices:
        entities.append(TianyiPlugSwitch(coordinator, dev))
        entities.append(TianyiChildLockSwitch(coordinator, dev))
    async_add_entities(entities)


class TianyiPlugSwitch(TianyiEntity, SwitchEntity):
    _attr_device_class = SwitchDeviceClass.OUTLET
    _attr_name = None  # 使用设备名作为开关名

    @property
    def unique_id(self) -> str:
        return f"{self._device_id}_power"

    @property
    def is_on(self) -> bool | None:
        st = self._state
        return st.power_on if st else None

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.client.async_set_power(self._device_id, True)
        st = self._state
        if st:
            st.power_on = True
        self.async_write_ha_state()
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.client.async_set_power(self._device_id, False)
        st = self._state
        if st:
            st.power_on = False
        self.async_write_ha_state()
        await self.coordinator.async_request_refresh()


class TianyiChildLockSwitch(TianyiEntity, SwitchEntity):
    """童锁开关。"""

    _attr_translation_key = "child_lock"
    _attr_name = "童锁"
    _attr_icon = "mdi:lock"
    _attr_entity_category = EntityCategory.CONFIG

    @property
    def unique_id(self) -> str:
        return f"{self._device_id}_safe_lock"

    @property
    def is_on(self) -> bool | None:
        st = self._state
        return st.safe_lock if st else None

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.client.async_set_safe_lock(self._device_id, True)
        st = self._state
        if st:
            st.safe_lock = True
        self.async_write_ha_state()
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.client.async_set_safe_lock(self._device_id, False)
        st = self._state
        if st:
            st.safe_lock = False
        self.async_write_ha_state()
        await self.coordinator.async_request_refresh()
