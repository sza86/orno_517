from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL, MAX_REGISTERS_PER_REQUEST, OrnoSensorDescription
from .modbus_client import ModbusTcpClient

_LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class RegisterBlock:
    register_type: str
    start: int
    count: int
    sensors: tuple[OrnoSensorDescription, ...]


class OrnoCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        client: ModbusTcpClient,
        sensor_descriptions: tuple[OrnoSensorDescription, ...],
    ) -> None:
        self.entry = entry
        self.client = client
        self.sensor_descriptions = sensor_descriptions
        self._blocks = self._build_register_blocks(sensor_descriptions)
        scan_interval = int(entry.options.get(CONF_SCAN_INTERVAL, entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)))
        super().__init__(hass, _LOGGER, name=f"{entry.title} coordinator", update_interval=timedelta(seconds=scan_interval))

    async def _async_update_data(self) -> dict[str, Any]:
        results: dict[str, Any] = {}
        errors: list[str] = []

        for block in self._blocks:
            try:
                registers = await self._read_block(block)
                for sensor in block.sensors:
                    offset = sensor.address - block.start
                    width = 1 if sensor.data_type in {"uint16", "int16"} else 2
                    raw = registers[offset: offset + width]
                    results[sensor.key] = self._decode_value(sensor, raw)
                continue
            except Exception as err:
                errors.append(f"blok {block.register_type}@{block.start}-{block.start + block.count - 1}: {err}")
                _LOGGER.debug(
                    "ORNO: nie udało się odczytać bloku %s %s-%s: %s",
                    block.register_type,
                    block.start,
                    block.start + block.count - 1,
                    err,
                )

            for sensor in block.sensors:
                try:
                    raw = await self._read_sensor_registers(sensor)
                    results[sensor.key] = self._decode_value(sensor, raw)
                    continue
                except Exception as err:
                    try:
                        raw = await self._read_sensor_registers(sensor, alternate=True)
                        results[sensor.key] = self._decode_value(sensor, raw)
                        _LOGGER.debug(
                            "ORNO: sensor %s odczytany po fallbacku %s->%s",
                            sensor.key,
                            sensor.register_type,
                            "input" if sensor.register_type == "holding" else "holding",
                        )
                    except Exception as alt_err:
                        errors.append(f"sensor {sensor.key} ({sensor.register_type}@{sensor.address}): {alt_err}")
                        _LOGGER.debug(
                            "ORNO: nie udało się odczytać sensora %s (%s@%s): %s",
                            sensor.key,
                            sensor.register_type,
                            sensor.address,
                            alt_err,
                        )

        if not results:
            raise UpdateFailed(f"Nie udało się odczytać żadnego sensora ORNO ({'; '.join(errors[:8])})")

        return results

    async def _read_block(self, block: RegisterBlock) -> list[int]:
        if block.register_type == "holding":
            return await self.client.async_read_holding_registers(block.start, block.count)
        return await self.client.async_read_input_registers(block.start, block.count)

    async def _read_sensor_registers(self, sensor: OrnoSensorDescription, *, alternate: bool = False) -> list[int]:
        width = 1 if sensor.data_type in {"uint16", "int16"} else 2
        register_type = sensor.register_type
        if alternate:
            register_type = "holding" if register_type == "input" else "input"
        if register_type == "holding":
            return await self.client.async_read_holding_registers(sensor.address, width)
        return await self.client.async_read_input_registers(sensor.address, width)

    @staticmethod
    def _decode_value(sensor: OrnoSensorDescription, registers: list[int]) -> Any:
        if sensor.data_type == "uint16":
            value: Any = ModbusTcpClient.decode_uint16(registers)
        elif sensor.data_type == "int16":
            value = ModbusTcpClient.decode_int16(registers)
        elif sensor.data_type == "uint32":
            value = ModbusTcpClient.decode_uint32(registers, word_swap=sensor.word_swap)
        elif sensor.data_type == "float32":
            value = ModbusTcpClient.decode_float32(registers, word_swap=sensor.word_swap)
        else:
            raise ValueError(f"Nieobsługiwany data_type: {sensor.data_type}")

        if sensor.scale != 1.0 and isinstance(value, (int, float)):
            value = value * sensor.scale
        if sensor.precision is not None and isinstance(value, (int, float)):
            value = round(value, sensor.precision)
        return value

    @staticmethod
    def _build_register_blocks(sensors: tuple[OrnoSensorDescription, ...]) -> tuple[RegisterBlock, ...]:
        sorted_sensors = sorted(sensors, key=lambda item: (item.register_type, item.address))
        blocks: list[RegisterBlock] = []
        current_type: str | None = None
        current_start: int | None = None
        current_end: int | None = None
        current_sensors: list[OrnoSensorDescription] = []

        for sensor in sorted_sensors:
            width = 1 if sensor.data_type in {"uint16", "int16"} else 2
            sensor_start = sensor.address
            sensor_end = sensor.address + width - 1

            if current_type is None:
                current_type = sensor.register_type
                current_start = sensor_start
                current_end = sensor_end
                current_sensors = [sensor]
                continue

            same_type = sensor.register_type == current_type
            proposed_count = sensor_end - current_start + 1
            contiguous_enough = sensor_start - current_end <= 8

            if same_type and contiguous_enough and proposed_count <= MAX_REGISTERS_PER_REQUEST:
                current_end = max(current_end, sensor_end)
                current_sensors.append(sensor)
                continue

            blocks.append(
                RegisterBlock(
                    register_type=current_type,
                    start=current_start,
                    count=current_end - current_start + 1,
                    sensors=tuple(current_sensors),
                )
            )
            current_type = sensor.register_type
            current_start = sensor_start
            current_end = sensor_end
            current_sensors = [sensor]

        if current_type is not None and current_start is not None and current_end is not None:
            blocks.append(
                RegisterBlock(
                    register_type=current_type,
                    start=current_start,
                    count=current_end - current_start + 1,
                    sensors=tuple(current_sensors),
                )
            )

        return tuple(blocks)
