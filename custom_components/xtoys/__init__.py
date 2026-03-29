"""The XToys integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall

from .const import CONF_WS_PORT, DEFAULT_WS_PORT, DOMAIN, PLATFORMS
from .websocket_server import XToysWebSocketServer

type XToysConfigEntry = ConfigEntry[XToysWebSocketServer]


async def async_setup_entry(hass: HomeAssistant, entry: XToysConfigEntry) -> bool:
    """Set up XToys from a config entry."""
    port = entry.data.get(CONF_WS_PORT, DEFAULT_WS_PORT)
    server = XToysWebSocketServer(hass, port)
    await server.start()
    entry.runtime_data = server

    async def handle_vibrate(call: ServiceCall) -> None:
        frequency = call.data.get("frequency", 50)
        amplitude = call.data.get("amplitude", 50)
        await server.send_vibrate(frequency, amplitude)

    async def handle_stroke(call: ServiceCall) -> None:
        position = call.data.get("position", 50)
        duration = call.data.get("duration", 500)
        await server.send_stroke(position, duration)

    async def handle_suction(call: ServiceCall) -> None:
        speed = call.data.get("speed", 50)
        await server.send_suction(speed)

    async def handle_stop(call: ServiceCall) -> None:
        await server.send_stop()

    async def handle_set_intensity(call: ServiceCall) -> None:
        intensity = call.data.get("intensity", 0)
        await server.send_vibrate(50, intensity)

    hass.services.async_register(DOMAIN, "vibrate", handle_vibrate)
    hass.services.async_register(DOMAIN, "stroke", handle_stroke)
    hass.services.async_register(DOMAIN, "suction", handle_suction)
    hass.services.async_register(DOMAIN, "stop", handle_stop)
    hass.services.async_register(DOMAIN, "set_intensity", handle_set_intensity)

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: XToysConfigEntry) -> bool:
    """Unload XToys config entry."""
    server: XToysWebSocketServer = entry.runtime_data
    await server.stop()
    for service in ("vibrate", "stroke", "suction", "stop", "set_intensity"):
        hass.services.async_remove(DOMAIN, service)
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
