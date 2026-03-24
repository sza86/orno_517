from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.sensor import SensorDeviceClass, SensorEntityDescription, SensorStateClass
from homeassistant.const import Platform

DOMAIN = "orno_517"

CONF_NAME = "name"
CONF_UNIT_ID = "unit_id"
CONF_SCAN_INTERVAL = "scan_interval"
CONF_TIMEOUT = "timeout"
CONF_SELECTED_SENSORS = "selected_sensors"

DEFAULT_NAME = "ORNO OR-WE-517"
DEFAULT_PORT = 4196
DEFAULT_UNIT_ID = 2
DEFAULT_SCAN_INTERVAL = 15
DEFAULT_TIMEOUT = 3.0

MIN_SCAN_INTERVAL = 5
MAX_SCAN_INTERVAL = 3600
MIN_TIMEOUT = 1.0
MAX_TIMEOUT = 30.0

MAX_REGISTERS_PER_REQUEST = 64

PLATFORMS: list[Platform] = [Platform.SENSOR]


@dataclass(frozen=True, kw_only=True)
class OrnoSensorDescription(SensorEntityDescription):
    address: int
    register_type: str = "holding"
    data_type: str = "float32"
    word_swap: bool = False
    scale: float = 1.0
    precision: int | None = None


SENSOR_DESCRIPTIONS: tuple[OrnoSensorDescription, ...] = (
    OrnoSensorDescription(
        key="voltage_l1",
        name="Napięcie L1",
        address=14,
        register_type="holding",
        native_unit_of_measurement="V",
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        precision=1,
    ),
    OrnoSensorDescription(
        key="voltage_l2",
        name="Napięcie L2",
        address=16,
        register_type="holding",
        native_unit_of_measurement="V",
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        precision=1,
    ),
    OrnoSensorDescription(
        key="voltage_l3",
        name="Napięcie L3",
        address=18,
        register_type="holding",
        native_unit_of_measurement="V",
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        precision=1,
    ),
    OrnoSensorDescription(
        key="frequency",
        name="Częstotliwość",
        address=20,
        register_type="holding",
        native_unit_of_measurement="Hz",
        device_class=SensorDeviceClass.FREQUENCY,
        state_class=SensorStateClass.MEASUREMENT,
        precision=2,
    ),
    OrnoSensorDescription(
        key="current_l1",
        name="Prąd L1",
        address=22,
        register_type="holding",
        native_unit_of_measurement="A",
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        precision=2,
    ),
    OrnoSensorDescription(
        key="current_l2",
        name="Prąd L2",
        address=24,
        register_type="holding",
        native_unit_of_measurement="A",
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        precision=2,
    ),
    OrnoSensorDescription(
        key="current_l3",
        name="Prąd L3",
        address=26,
        register_type="holding",
        native_unit_of_measurement="A",
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        precision=2,
    ),
    OrnoSensorDescription(
        key="active_power_total",
        name="Moc czynna całkowita",
        address=28,
        register_type="holding",
        native_unit_of_measurement="kW",
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        precision=3,
    ),
    OrnoSensorDescription(
        key="active_power_l1",
        name="Moc czynna L1",
        address=30,
        register_type="holding",
        native_unit_of_measurement="kW",
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        precision=3,
    ),
    OrnoSensorDescription(
        key="active_power_l2",
        name="Moc czynna L2",
        address=32,
        register_type="holding",
        native_unit_of_measurement="kW",
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        precision=3,
    ),
    OrnoSensorDescription(
        key="active_power_l3",
        name="Moc czynna L3",
        address=34,
        register_type="holding",
        native_unit_of_measurement="kW",
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        precision=3,
    ),
    OrnoSensorDescription(
        key="reactive_power_total",
        name="Moc bierna całkowita",
        address=36,
        register_type="holding",
        native_unit_of_measurement="kvar",
        device_class=SensorDeviceClass.REACTIVE_POWER,
        state_class=SensorStateClass.MEASUREMENT,
        precision=3,
    ),
    OrnoSensorDescription(
        key="reactive_power_l1",
        name="Moc bierna L1",
        address=38,
        register_type="holding",
        native_unit_of_measurement="kvar",
        device_class=SensorDeviceClass.REACTIVE_POWER,
        state_class=SensorStateClass.MEASUREMENT,
        precision=3,
    ),
    OrnoSensorDescription(
        key="reactive_power_l2",
        name="Moc bierna L2",
        address=40,
        register_type="holding",
        native_unit_of_measurement="kvar",
        device_class=SensorDeviceClass.REACTIVE_POWER,
        state_class=SensorStateClass.MEASUREMENT,
        precision=3,
    ),
    OrnoSensorDescription(
        key="reactive_power_l3",
        name="Moc bierna L3",
        address=42,
        register_type="holding",
        native_unit_of_measurement="kvar",
        device_class=SensorDeviceClass.REACTIVE_POWER,
        state_class=SensorStateClass.MEASUREMENT,
        precision=3,
    ),
    OrnoSensorDescription(
        key="apparent_power_total",
        name="Moc pozorna całkowita",
        address=44,
        register_type="holding",
        native_unit_of_measurement="kVA",
        device_class=SensorDeviceClass.APPARENT_POWER,
        state_class=SensorStateClass.MEASUREMENT,
        precision=3,
    ),
    OrnoSensorDescription(
        key="apparent_power_l1",
        name="Moc pozorna L1",
        address=46,
        register_type="holding",
        native_unit_of_measurement="kVA",
        device_class=SensorDeviceClass.APPARENT_POWER,
        state_class=SensorStateClass.MEASUREMENT,
        precision=3,
    ),
    OrnoSensorDescription(
        key="apparent_power_l2",
        name="Moc pozorna L2",
        address=48,
        register_type="holding",
        native_unit_of_measurement="kVA",
        device_class=SensorDeviceClass.APPARENT_POWER,
        state_class=SensorStateClass.MEASUREMENT,
        precision=3,
    ),
    OrnoSensorDescription(
        key="apparent_power_l3",
        name="Moc pozorna L3",
        address=50,
        register_type="holding",
        native_unit_of_measurement="kVA",
        device_class=SensorDeviceClass.APPARENT_POWER,
        state_class=SensorStateClass.MEASUREMENT,
        precision=3,
    ),
    OrnoSensorDescription(
        key="power_factor_total",
        name="Współczynnik mocy całkowity",
        address=52,
        register_type="holding",
        device_class=SensorDeviceClass.POWER_FACTOR,
        state_class=SensorStateClass.MEASUREMENT,
        precision=3,
    ),
    OrnoSensorDescription(
        key="power_factor_l1",
        name="Współczynnik mocy L1",
        address=54,
        register_type="holding",
        device_class=SensorDeviceClass.POWER_FACTOR,
        state_class=SensorStateClass.MEASUREMENT,
        precision=3,
    ),
    OrnoSensorDescription(
        key="power_factor_l2",
        name="Współczynnik mocy L2",
        address=56,
        register_type="holding",
        device_class=SensorDeviceClass.POWER_FACTOR,
        state_class=SensorStateClass.MEASUREMENT,
        precision=3,
    ),
    OrnoSensorDescription(
        key="power_factor_l3",
        name="Współczynnik mocy L3",
        address=58,
        register_type="holding",
        device_class=SensorDeviceClass.POWER_FACTOR,
        state_class=SensorStateClass.MEASUREMENT,
        precision=3,
    ),
    OrnoSensorDescription(
        key="active_energy_total",
        name="Energia czynna całkowita",
        address=256,
        register_type="holding",
        native_unit_of_measurement="kWh",
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        precision=2,
    ),
    OrnoSensorDescription(
        key="active_energy_forward",
        name="Energia czynna pobrana",
        address=264,
        register_type="holding",
        native_unit_of_measurement="kWh",
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        precision=2,
    ),
    OrnoSensorDescription(
        key="active_energy_reverse",
        name="Energia czynna oddana",
        address=272,
        register_type="holding",
        native_unit_of_measurement="kWh",
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        precision=2,
    ),
    OrnoSensorDescription(
        key="reactive_energy_total",
        name="Energia bierna całkowita",
        address=280,
        register_type="holding",
        native_unit_of_measurement="kvarh",
        device_class=SensorDeviceClass.REACTIVE_ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        precision=2,
    ),
    OrnoSensorDescription(
        key="reactive_energy_forward",
        name="Energia bierna pobrana",
        address=288,
        register_type="holding",
        native_unit_of_measurement="kvarh",
        device_class=SensorDeviceClass.REACTIVE_ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        precision=2,
    ),
    OrnoSensorDescription(
        key="reactive_energy_reverse",
        name="Energia bierna oddana",
        address=296,
        register_type="holding",
        native_unit_of_measurement="kvarh",
        device_class=SensorDeviceClass.REACTIVE_ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        precision=2,
    ),
)


def get_sensor_options() -> dict[str, str]:
    return {sensor.key: sensor.name for sensor in SENSOR_DESCRIPTIONS}


def normalize_selected_sensor_keys(selected: list[str] | tuple[str, ...] | None) -> tuple[str, ...]:
    available = {sensor.key for sensor in SENSOR_DESCRIPTIONS}
    if not selected:
        return tuple(sensor.key for sensor in SENSOR_DESCRIPTIONS)
    normalized = tuple(key for key in selected if key in available)
    return normalized or tuple(sensor.key for sensor in SENSOR_DESCRIPTIONS)


def get_selected_sensor_keys(selected: list[str] | tuple[str, ...] | None) -> tuple[str, ...]:
    return normalize_selected_sensor_keys(selected)


def get_selected_sensor_descriptions(selected_keys: list[str] | tuple[str, ...] | None) -> tuple[OrnoSensorDescription, ...]:
    selected = set(normalize_selected_sensor_keys(selected_keys))
    return tuple(sensor for sensor in SENSOR_DESCRIPTIONS if sensor.key in selected)
