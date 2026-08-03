"""DataUpdateCoordinator：定时轮询所有插座状态。"""
from __future__ import annotations

import asyncio
import logging
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.exceptions import ConfigEntryAuthFailed

from .api import PlugState, TianyiApiError, TianyiAuthError, TianyiCloud
from .const import DEFAULT_SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)


class TianyiCoordinator(DataUpdateCoordinator[dict[str, PlugState]]):
    """轮询协调器，data 为 {device_id: PlugState}。"""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        client: TianyiCloud,
        devices: list[dict[str, str]],
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name="tianyi_smartplug",
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
        )
        self.client = client
        self.devices = devices
        self._entry = entry

    async def _async_update_data(self) -> dict[str, PlugState]:
        result: dict[str, PlugState] = {}
        try:
            for dev in self.devices:
                result[dev["id"]] = await self.client.async_get_device_state(dev["id"])
                await asyncio.sleep(0.2)  # 轻微限速，避免风控
        except TianyiAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except TianyiApiError as err:
            raise UpdateFailed(str(err)) from err
        return result
