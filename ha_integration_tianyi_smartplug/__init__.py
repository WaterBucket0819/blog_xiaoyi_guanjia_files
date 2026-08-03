"""集成入口：建立云客户端、协调器，转发到 switch/sensor 平台。"""
from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import TianyiCloud
from .const import (
    CONF_ACCESS_TOKEN,
    CONF_IOT_ACCOUNT,
    DOMAIN,
    KNOWN_DEVICES,
)
from .coordinator import TianyiCoordinator

_LOGGER = logging.getLogger(__name__)
PLATFORMS = [Platform.SWITCH, Platform.SENSOR, Platform.NUMBER, Platform.SELECT]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    session = async_get_clientsession(hass)
    client = TianyiCloud(
        session,
        entry.data[CONF_ACCESS_TOKEN],
        entry.data[CONF_IOT_ACCOUNT],
    )
    devices = entry.data.get("devices") or KNOWN_DEVICES
    coordinator = TianyiCoordinator(hass, entry, client, devices)
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def _async_reload(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unloaded
