from __future__ import annotations

import asyncio
import struct
from typing import Final

MBAP_HEADER_SIZE: Final = 7


class ModbusClientError(Exception):
    pass


class ModbusTransportError(ModbusClientError):
    pass


class ModbusProtocolError(ModbusClientError):
    pass


class ModbusTcpClient:
    def __init__(self, host: str, port: int, unit_id: int, timeout: float = 3.0) -> None:
        self._host = host
        self._port = port
        self._unit_id = unit_id
        self._timeout = timeout
        self._transaction_id = 0

    async def async_check_socket(self) -> None:
        reader = writer = None
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(self._host, self._port),
                timeout=self._timeout,
            )
        except Exception as err:
            raise ModbusTransportError(str(err)) from err
        finally:
            if writer is not None:
                writer.close()
                try:
                    await writer.wait_closed()
                except Exception:
                    pass

    async def async_close(self) -> None:
        return None

    async def async_read_holding_registers(self, address: int, count: int) -> list[int]:
        return await self._async_read(function_code=0x03, address=address, count=count)

    async def async_read_input_registers(self, address: int, count: int) -> list[int]:
        return await self._async_read(function_code=0x04, address=address, count=count)

    async def _async_read(self, function_code: int, address: int, count: int) -> list[int]:
        last_error: Exception | None = None
        for _ in range(2):
            try:
                return await self._async_send_request(function_code=function_code, address=address, count=count)
            except Exception as err:
                last_error = err
                await asyncio.sleep(0.15)
        if isinstance(last_error, ModbusClientError):
            raise last_error
        raise ModbusTransportError(str(last_error) if last_error else "Nieznany błąd Modbus TCP")

    async def _async_send_request(self, function_code: int, address: int, count: int) -> list[int]:
        reader = writer = None
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(self._host, self._port),
                timeout=self._timeout,
            )
            self._transaction_id = (self._transaction_id + 1) & 0xFFFF
            pdu = struct.pack(">BHH", function_code, address, count)
            mbap = struct.pack(">HHHB", self._transaction_id, 0, len(pdu) + 1, self._unit_id)
            writer.write(mbap + pdu)
            await asyncio.wait_for(writer.drain(), timeout=self._timeout)

            header = await asyncio.wait_for(reader.readexactly(MBAP_HEADER_SIZE), timeout=self._timeout)
            tid, protocol_id, length, unit = struct.unpack(">HHHB", header)
            if protocol_id != 0:
                raise ModbusProtocolError(f"Nieprawidłowy protocol id: {protocol_id}")
            if length < 2:
                raise ModbusProtocolError(f"Nieprawidłowe pole length: {length}")
            if unit != self._unit_id:
                pass
            if tid != self._transaction_id:
                raise ModbusProtocolError(f"Nieprawidłowy transaction id: {tid}, oczekiwano {self._transaction_id}")
            pdu_len = length - 1
            response = await asyncio.wait_for(reader.readexactly(pdu_len), timeout=self._timeout)
        except asyncio.TimeoutError as err:
            raise ModbusTransportError("timeout") from err
        except asyncio.IncompleteReadError as err:
            raise ModbusTransportError(f"{len(err.partial)} bytes read on a total of {err.expected} expected bytes") from err
        except Exception as err:
            if isinstance(err, ModbusClientError):
                raise
            raise ModbusTransportError(str(err)) from err
        finally:
            if writer is not None:
                writer.close()
                try:
                    await writer.wait_closed()
                except Exception:
                    pass

        if response[0] & 0x80:
            code = response[1] if len(response) > 1 else 0
            raise ModbusProtocolError(f"Exception code: {code}")
        if response[0] != function_code:
            raise ModbusProtocolError(f"Nieprawidłowy function code: {response[0]}, oczekiwano {function_code}")
        if len(response) < 2:
            raise ModbusProtocolError("Zbyt krótka odpowiedź PDU")

        byte_count = response[1]
        expected_bytes = count * 2
        if byte_count != expected_bytes:
            raise ModbusProtocolError(f"Nieprawidłowa długość danych: {byte_count}, oczekiwano {expected_bytes}")
        data = response[2:2 + byte_count]
        if len(data) != byte_count:
            raise ModbusProtocolError("Niepełna odpowiedź z rejestrami")
        return list(struct.unpack(f">{count}H", data))

    @staticmethod
    def decode_uint16(registers: list[int]) -> int:
        return registers[0] & 0xFFFF

    @staticmethod
    def decode_int16(registers: list[int]) -> int:
        value = registers[0] & 0xFFFF
        return value - 0x10000 if value & 0x8000 else value

    @staticmethod
    def decode_uint32(registers: list[int], *, word_swap: bool = False) -> int:
        hi, lo = registers[0], registers[1]
        if word_swap:
            hi, lo = lo, hi
        return ((hi & 0xFFFF) << 16) | (lo & 0xFFFF)

    @staticmethod
    def decode_float32(registers: list[int], *, word_swap: bool = False) -> float:
        raw = ModbusTcpClient.decode_uint32(registers, word_swap=word_swap)
        return struct.unpack(">f", raw.to_bytes(4, "big"))[0]
