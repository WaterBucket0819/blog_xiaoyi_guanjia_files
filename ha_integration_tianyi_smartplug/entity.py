"""共享实体基类：设备信息 + 协调器绑定。"""
from __future__ import annotations

from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.helpers.entity import DeviceInfo

from .api import PlugState
from .const import DOMAIN, MANUFACTURER, MODEL
from .coordinator import TianyiCoordinator


class TianyiEntity(CoordinatorEntity[TianyiCoordinator]):
    """带设备信息的基类实体。"""

    _attr_has_entity_name = True

    def __init__(
        self, coordinator: TianyiCoordinator, device: dict[str, str]
    ) -> None:
        super().__init__(coordinator)
        self._device_id = device["id"]
        self._device_name = device["name"]

    @property
    def _state(self) -> PlugState | None:
        return self.coordinator.data.get(self._device_id)

    @property
    def available(self) -> bool:
        st = self._state
        return super().available and st is not None and st.online

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self._device_id)},
            name=self._device_name,
            manufacturer=MANUFACTURER,
            model=MODEL,
        )
