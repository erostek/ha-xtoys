"""Sensor platform for XToys."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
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
    """Set up XToys sensors."""
    server: XToysWebSocketServer = entry.runtime_data
    async_add_entities([
        XToysSensor(server, entry, "connected", "Connection Status"),
        XToysSensor(server, entry, "vibrator_frequency", "Vibrator Frequency", "%"),
        XToysSensor(server, entry, "vibrator_amplitude", "Vibrator Amplitude", "%"),
        XToysSensor(server, entry, "stroker_position", "Stroker Position", "%"),
        XToysSensor(server, entry, "suction_speed", "Suction Speed", "%"),
        XToysSuctionStateSensor(server, entry),
    ])


class XToysSensor(SensorEntity):
    """Sensor showing current XToys device state."""

    _attr_has_entity_name = True

    def __init__(
        self,
        server: XToysWebSocketServer,
        entry: XToysConfigEntry,
        key: str,
        name: str,
        unit: str | None = None,
    ) -> None:
        self._server = server
        self._key = key
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_native_unit_of_measurement = unit
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="XToys",
            manufacturer="XToys",
            model="Custom WebSocket Toy",
        )

    @property
    def native_value(self):
        """Return the sensor value."""
        val = self._server.state.get(self._key)
        if self._key == "connected":
            return "Connected" if self._server.connected else "Disconnected"
        return val

    async def async_added_to_hass(self) -> None:
        self._server.register_callback(self._handle_update)

    async def async_will_remove_from_hass(self) -> None:
        self._server.unregister_callback(self._handle_update)

    @callback
    def _handle_update(self) -> None:
        self.async_write_ha_state()


class XToysSuctionStateSensor(SensorEntity):
    """Sensor showing suction state as text."""

    _attr_has_entity_name = True
    _attr_translation_key = "suction_state"

    def __init__(self, server: XToysWebSocketServer, entry: XToysConfigEntry) -> None:
        self._server = server
        self._attr_unique_id = f"{entry.entry_id}_suction_state"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="XToys",
            manufacturer="XToys",
            model="Custom WebSocket Toy",
        )

    @property
    def native_value(self) -> str:
        speed = self._server.state.get("suction_speed", 50)
        if speed <= 45:
            return "Air Out"
        if speed <= 55:
            return "Idle"
        return "Air In"

    async def async_added_to_hass(self) -> None:
        self._server.register_callback(self._handle_update)

    async def async_will_remove_from_hass(self) -> None:
        self._server.unregister_callback(self._handle_update)

    @callback
    def _handle_update(self) -> None:
        self.async_write_ha_state()
