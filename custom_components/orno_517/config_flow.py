from __future__ import annotations

from typing import Any
import logging

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import callback
from homeassistant.helpers import config_validation as cv, selector

from .const import (
    CONF_NAME,
    CONF_SCAN_INTERVAL,
    CONF_SELECTED_SENSORS,
    CONF_TIMEOUT,
    CONF_UNIT_ID,
    DEFAULT_NAME,
    DEFAULT_PORT,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_TIMEOUT,
    DEFAULT_UNIT_ID,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MAX_TIMEOUT,
    MIN_SCAN_INTERVAL,
    MIN_TIMEOUT,
    get_selected_sensor_keys,
    get_sensor_options,
    normalize_selected_sensor_keys,
)
from .modbus_client import ModbusClientError, ModbusTcpClient, ModbusTransportError

_LOGGER = logging.getLogger(__name__)


def _number_box(*, minimum: float, maximum: float, step: float) -> selector.NumberSelector:
    return selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=minimum,
            max=maximum,
            step=step,
            mode=selector.NumberSelectorMode.BOX,
        )
    )


def _required_number(field: str, value: Any | None, minimum: float, maximum: float, step: float):
    if value is None:
        return vol.Required(field)
    return vol.Required(field, default=value)


def _optional_text(field: str, value: Any | None = None):
    if value is None:
        return vol.Optional(field)
    return vol.Optional(field, default=value)


def _build_connection_schema(defaults: dict[str, Any] | None = None, *, initial: bool = False) -> vol.Schema:
    defaults = defaults or {}
    schema: dict[Any, Any] = {}

    host_default = defaults.get(CONF_HOST)
    if host_default is None:
        schema[vol.Required(CONF_HOST)] = str
    else:
        schema[vol.Required(CONF_HOST, default=host_default)] = str

    port_default = defaults.get(CONF_PORT)
    if port_default is None and initial:
        port_default = DEFAULT_PORT
    schema[_required_number(CONF_PORT, port_default, 1, 65535, 1)] = _number_box(minimum=1, maximum=65535, step=1)

    unit_default = defaults.get(CONF_UNIT_ID)
    if unit_default is None and initial:
        unit_default = DEFAULT_UNIT_ID
    schema[_required_number(CONF_UNIT_ID, unit_default, 1, 247, 1)] = _number_box(minimum=1, maximum=247, step=1)

    schema[_optional_text(CONF_NAME, defaults.get(CONF_NAME))] = str
    return vol.Schema(schema)


def _build_read_schema(defaults: dict[str, Any] | None = None, *, initial: bool = False) -> vol.Schema:
    defaults = defaults or {}
    schema: dict[Any, Any] = {}

    selected = defaults.get(CONF_SELECTED_SENSORS)
    if selected is None:
        schema[vol.Required(CONF_SELECTED_SENSORS)] = cv.multi_select(get_sensor_options())
    else:
        schema[vol.Required(CONF_SELECTED_SENSORS, default=list(normalize_selected_sensor_keys(selected)))] = cv.multi_select(get_sensor_options())

    scan_default = defaults.get(CONF_SCAN_INTERVAL)
    if scan_default is None and not initial:
        scan_default = DEFAULT_SCAN_INTERVAL
    schema[_required_number(CONF_SCAN_INTERVAL, scan_default, MIN_SCAN_INTERVAL, MAX_SCAN_INTERVAL, 1)] = _number_box(minimum=MIN_SCAN_INTERVAL, maximum=MAX_SCAN_INTERVAL, step=1)

    timeout_default = defaults.get(CONF_TIMEOUT)
    if timeout_default is None and not initial:
        timeout_default = DEFAULT_TIMEOUT
    schema[_required_number(CONF_TIMEOUT, timeout_default, MIN_TIMEOUT, MAX_TIMEOUT, 0.5)] = _number_box(minimum=MIN_TIMEOUT, maximum=MAX_TIMEOUT, step=0.5)

    return vol.Schema(schema)


async def _check_modbus_connection(data: dict[str, Any]) -> None:
    client = ModbusTcpClient(
        host=data[CONF_HOST],
        port=int(data[CONF_PORT]),
        unit_id=int(data[CONF_UNIT_ID]),
        timeout=DEFAULT_TIMEOUT,
    )
    try:
        await client.async_check_socket()
        registers = await client.async_read_holding_registers(14, 2)
        if len(registers) != 2:
            raise ModbusClientError("Niepełna odpowiedź Modbus")
    finally:
        await client.async_close()


class Orno517ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1
    _connection_input: dict[str, Any] | None = None

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                await _check_modbus_connection(user_input)
            except ModbusTransportError as err:
                _LOGGER.debug("ORNO: błąd TCP w config flow: %s", err)
                errors["base"] = "cannot_connect"
            except ModbusClientError as err:
                _LOGGER.debug("ORNO: brak poprawnej odpowiedzi Modbus w config flow: %s", err)
                errors["base"] = "modbus_no_response"
            if not errors:
                self._connection_input = {
                    CONF_HOST: user_input[CONF_HOST],
                    CONF_PORT: int(user_input[CONF_PORT]),
                    CONF_UNIT_ID: int(user_input[CONF_UNIT_ID]),
                    CONF_NAME: (user_input.get(CONF_NAME) or DEFAULT_NAME).strip() or DEFAULT_NAME,
                }
                await self.async_set_unique_id(
                    f"{self._connection_input[CONF_HOST]}:{self._connection_input[CONF_PORT]}:{self._connection_input[CONF_UNIT_ID]}"
                )
                self._abort_if_unique_id_configured()
                return await self.async_step_read_options()
        return self.async_show_form(
            step_id="user",
            data_schema=_build_connection_schema(user_input, initial=True),
            errors=errors,
        )

    async def async_step_read_options(self, user_input: dict[str, Any] | None = None):
        errors: dict[str, str] = {}
        if user_input is not None:
            selected = get_selected_sensor_keys(user_input.get(CONF_SELECTED_SENSORS))
            if not selected:
                errors["base"] = "no_sensors_selected"
            else:
                assert self._connection_input is not None
                return self.async_create_entry(
                    title=self._connection_input[CONF_NAME],
                    data={
                        **self._connection_input,
                        CONF_SELECTED_SENSORS: list(selected),
                        CONF_SCAN_INTERVAL: int(user_input[CONF_SCAN_INTERVAL]),
                        CONF_TIMEOUT: float(user_input[CONF_TIMEOUT]),
                    },
                )
        return self.async_show_form(
            step_id="read_options",
            data_schema=_build_read_schema(user_input, initial=True),
            errors=errors,
        )

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None):
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                await _check_modbus_connection(user_input)
            except ModbusTransportError as err:
                _LOGGER.debug("ORNO: błąd TCP w reconfigure: %s", err)
                errors["base"] = "cannot_connect"
            except ModbusClientError as err:
                _LOGGER.debug("ORNO: brak poprawnej odpowiedzi Modbus w reconfigure: %s", err)
                errors["base"] = "modbus_no_response"
            if not errors:
                self.hass.config_entries.async_update_entry(
                    entry,
                    data={
                        **entry.data,
                        CONF_HOST: user_input[CONF_HOST],
                        CONF_PORT: int(user_input[CONF_PORT]),
                        CONF_UNIT_ID: int(user_input[CONF_UNIT_ID]),
                        CONF_NAME: (user_input.get(CONF_NAME) or entry.title).strip() or entry.title,
                    },
                    title=(user_input.get(CONF_NAME) or entry.title).strip() or entry.title,
                )
                return self.async_abort(reason="reconfigure_successful")

        defaults = {
            CONF_HOST: entry.data[CONF_HOST],
            CONF_PORT: entry.data[CONF_PORT],
            CONF_UNIT_ID: entry.data[CONF_UNIT_ID],
            CONF_NAME: entry.data.get(CONF_NAME, entry.title),
        }
        return self.async_show_form(step_id="reconfigure", data_schema=_build_connection_schema(defaults), errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return OrnoOptionsFlow(config_entry)


class OrnoOptionsFlow(config_entries.OptionsFlow):
    def __init__(self, config_entry) -> None:
        self._config_entry = config_entry

    async def async_step_init(self, user_input: dict[str, Any] | None = None):
        errors: dict[str, str] = {}
        if user_input is not None:
            selected = get_selected_sensor_keys(user_input.get(CONF_SELECTED_SENSORS))
            if not selected:
                errors["base"] = "no_sensors_selected"
            else:
                return self.async_create_entry(
                    title="",
                    data={
                        CONF_SELECTED_SENSORS: list(selected),
                        CONF_SCAN_INTERVAL: int(user_input[CONF_SCAN_INTERVAL]),
                        CONF_TIMEOUT: float(user_input[CONF_TIMEOUT]),
                    },
                )

        defaults = {
            CONF_SELECTED_SENSORS: list(
                self._config_entry.options.get(CONF_SELECTED_SENSORS, self._config_entry.data.get(CONF_SELECTED_SENSORS))
            ),
            CONF_SCAN_INTERVAL: self._config_entry.options.get(
                CONF_SCAN_INTERVAL,
                self._config_entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
            ),
            CONF_TIMEOUT: self._config_entry.options.get(
                CONF_TIMEOUT,
                self._config_entry.data.get(CONF_TIMEOUT, DEFAULT_TIMEOUT),
            ),
        }
        return self.async_show_form(step_id="init", data_schema=_build_read_schema(defaults), errors=errors)
