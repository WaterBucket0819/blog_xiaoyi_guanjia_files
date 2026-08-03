"""传感器实体：功率 / 电压 / 电流 / 用电量。"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfEnergy,
    UnitOfPower,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .api import PlugState
from .const import DOMAIN
from .coordinator import TianyiCoordinator
from .entity import TianyiEntity


@dataclass(frozen=True, kw_only=True)
class TianyiSensorDescription(SensorEntityDescription):
    value_fn: Callable[[PlugState], float | None] = lambda s: None


SENSORS: tuple[TianyiSensorDescription, ...] = (
    TianyiSensorDescription(
        key="power",
        translation_key="power",
        name="功率",
        native_unit_of_measurement=UnitOfPower.WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda s: s.power_rate,
    ),
    TianyiSensorDescription(
        key="voltage",
        name="电压",
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=lambda s: s.voltage,
    ),
    TianyiSensorDescription(
        key="current",
        name="电流",
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=lambda s: s.amperage,
    ),
    TianyiSensorDescription(
        key="energy_day",
        name="今日用电",
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=lambda s: s.consump_day,
    ),
    TianyiSensorDescription(
        key="energy_total",
        name="累计用电",
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=lambda s: s.consump_total,
    ),
    TianyiSensorDescription(
        key="energy_month",
        name="本月用电",
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        entity_registry_enabled_default=False,
        value_fn=lambda s: s.consump_month,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: TianyiCoordinator = hass.data[DOMAIN][entry.entry_id]
    entities = [
        TianyiSensor(coordinator, dev, desc)
        for dev in coordinator.devices
        for desc in SENSORS
    ]
    async_add_entities(entities)


class TianyiSensor(TianyiEntity, SensorEntity):
    entity_description: TianyiSensorDescription

    def __init__(self, coordinator, device, description: TianyiSensorDescription) -> None:
        super().__init__(coordinator, device)
        self.entity_description = description

    @property
    def unique_id(self) -> str:
        return f"{self._device_id}_{self.entity_description.key}"

    @property
    def native_value(self) -> float | None:
        st = self._state
        return self.entity_description.value_fn(st) if st else None
