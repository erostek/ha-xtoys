"""Number platform for XToys — control devices from HA."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import XToysConfigEntry
from .const import DOMAIN
from .websocket_server import XToysWebSocketServer


async def async_setup_entry(
    hass: HomeAssistant,
    entry: XToysConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up XToys number entities."""
    server: XToysWebSocketServer = entry.runtime_data
    async_add_entities([
        XToysVibrationIntensity(server, entry),
        XToysVibrationFrequency(server, entry),
        XToysStrokePosition(server, entry),
        XToysSuctionControl(server, entry),
    ])


class _XToysNumber(NumberEntity):
    """Base class for XToys number entities."""

    _attr_has_entity_name = True
    _attr_mode = NumberMode.SLIDER
    _attr_native_min_value = 0
    _attr_native_max_value = 100
    _attr_native_step = 1

    def __init__(
        self,
        server: XToysWebSocketServer,
        entry: XToysConfigEntry,
        key: str,
        state_key: str,
    ) -> None:
        self._server = server
        self._state_key = state_key
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="XToys",
            manufacturer="XToys",
            model="Custom WebSocket Toy",
        )

    @property
    def native_value(self) -> float:
        return self._server.state.get(self._state_key, 0)

    async def async_added_to_hass(self) -> None:
        self._server.register_callback(self._handle_update)

    async def async_will_remove_from_hass(self) -> None:
        self._server.unregister_callback(self._handle_update)

    @callback
    def _handle_update(self) -> None:
        self.async_write_ha_state()


class XToysVibrationIntensity(_XToysNumber):
    """Control vibration amplitude."""

    _attr_native_unit_of_measurement = "%"

    def __init__(self, server, entry) -> None:
        super().__init__(server, entry, "vibration_intensity", "vibrator_amplitude")

    async def async_set_native_value(self, value: float) -> None:
        freq = self._server.state.get("vibrator_frequency", 50)
        await self._server.send_vibrate(freq, int(value))


class XToysVibrationFrequency(_XToysNumber):
    """Control vibration frequency."""

    _attr_native_unit_of_measurement = "%"

    def __init__(self, server, entry) -> None:
        super().__init__(server, entry, "vibration_frequency", "vibrator_frequency")

    async def async_set_native_value(self, value: float) -> None:
        amp = self._server.state.get("vibrator_amplitude", 50)
        await self._server.send_vibrate(int(value), amp)


class XToysStrokePosition(_XToysNumber):
    """Control stroke position."""

    _attr_native_unit_of_measurement = "%"

    def __init__(self, server, entry) -> None:
        super().__init__(server, entry, "stroke_position", "stroker_position")

    async def async_set_native_value(self, value: float) -> None:
        await self._server.send_stroke(int(value), 500)


class XToysSuctionControl(_XToysNumber):
    """Control suction speed."""

    _attr_native_unit_of_measurement = "%"

    def __init__(self, server, entry) -> None:
        super().__init__(server, entry, "suction_control", "suction_speed")

    async def async_set_native_value(self, value: float) -> None:
        await self._server.send_suction(int(value))
