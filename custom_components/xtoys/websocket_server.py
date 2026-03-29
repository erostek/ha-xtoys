"""WebSocket server for XToys Custom Toy communication."""

from __future__ import annotations

import json
import logging
from typing import Any

from aiohttp import web, WSMsgType

from homeassistant.core import HomeAssistant, callback

_LOGGER = logging.getLogger(__name__)


class XToysWebSocketServer:
    """WebSocket server that XToys connects to as a Custom Toy."""

    def __init__(self, hass: HomeAssistant, port: int) -> None:
        self.hass = hass
        self.port = port
        self._runner: web.AppRunner | None = None
        self._site: web.TCPSite | None = None
        self._clients: list[web.WebSocketResponse] = []
        self._state: dict[str, Any] = {
            "vibrator_frequency": 0,
            "vibrator_amplitude": 0,
            "stroker_position": 0,
            "stroker_duration": 0,
            "suction_speed": 50,
            "connected": False,
        }
        self._callbacks: list = []

    @property
    def state(self) -> dict[str, Any]:
        """Return current device state."""
        return self._state

    @property
    def connected(self) -> bool:
        """Return True if any XToys client is connected."""
        return len(self._clients) > 0

    def register_callback(self, callback_fn) -> None:
        """Register a callback for state changes."""
        self._callbacks.append(callback_fn)

    def unregister_callback(self, callback_fn) -> None:
        """Unregister a callback."""
        if callback_fn in self._callbacks:
            self._callbacks.remove(callback_fn)

    def _notify_callbacks(self) -> None:
        for cb in self._callbacks:
            try:
                cb()
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Error in XToys callback")

    async def start(self) -> None:
        """Start the WebSocket server."""
        app = web.Application()
        app.router.add_get("/ws", self._handle_websocket)
        app.router.add_get("/", self._handle_health)
        self._runner = web.AppRunner(app)
        await self._runner.setup()
        self._site = web.TCPSite(self._runner, "0.0.0.0", self.port)
        await self._site.start()
        _LOGGER.info("XToys WebSocket server started on port %s", self.port)

    async def stop(self) -> None:
        """Stop the WebSocket server."""
        for ws in list(self._clients):
            await ws.close()
        self._clients.clear()
        if self._site:
            await self._site.stop()
        if self._runner:
            await self._runner.cleanup()
        self._state["connected"] = False
        self._notify_callbacks()
        _LOGGER.info("XToys WebSocket server stopped")

    # ------------------------------------------------------------------
    # Outgoing commands (HA → XToys)
    # ------------------------------------------------------------------

    async def send_command(self, command: list[dict[str, Any]]) -> None:
        """Send a command to all connected XToys clients."""
        msg = json.dumps(command)
        for ws in list(self._clients):
            try:
                await ws.send_str(msg)
            except Exception:  # noqa: BLE001
                _LOGGER.warning("Failed to send command to XToys client")

    async def send_vibrate(self, frequency: int, amplitude: int) -> None:
        """Send vibration command (0-100 scale)."""
        self._state["vibrator_frequency"] = frequency
        self._state["vibrator_amplitude"] = amplitude
        await self.send_command([
            {"id": "freq_amp", "channel": 1, "value": int(frequency * 99.99)},
            {"id": "freq_amp", "channel": 2, "value": int(amplitude * 99.99)},
        ])
        self._notify_callbacks()

    async def send_stroke(self, position: int, duration: int = 500) -> None:
        """Send stroke/position command."""
        self._state["stroker_position"] = position
        self._state["stroker_duration"] = duration
        await self.send_command([{
            "id": "spd_pos",
            "mode": "position",
            "position": position,
            "duration": duration,
            "min": 0,
            "max": 100,
        }])
        self._notify_callbacks()

    async def send_suction(self, speed: int) -> None:
        """Send suction command (0-100)."""
        self._state["suction_speed"] = speed
        await self.send_command([{"id": "suc", "speed": speed}])
        self._notify_callbacks()

    async def send_stop(self) -> None:
        """Stop all devices."""
        self._state["vibrator_frequency"] = 0
        self._state["vibrator_amplitude"] = 0
        self._state["stroker_position"] = 0
        self._state["suction_speed"] = 50
        await self.send_command([
            {"id": "freq_amp", "channel": 1, "value": 0},
            {"id": "freq_amp", "channel": 2, "value": 0},
        ])
        await self.send_command([{
            "id": "spd_pos", "mode": "position",
            "position": 0, "duration": 500, "min": 0, "max": 100,
        }])
        await self.send_command([{"id": "suc", "speed": 50}])
        self._notify_callbacks()

    # ------------------------------------------------------------------
    # HTTP handlers
    # ------------------------------------------------------------------

    async def _handle_health(self, request: web.Request) -> web.Response:
        return web.json_response({
            "status": "ok",
            "clients": len(self._clients),
        })

    async def _handle_websocket(self, request: web.Request) -> web.WebSocketResponse:
        ws = web.WebSocketResponse()
        await ws.prepare(request)
        self._clients.append(ws)
        self._state["connected"] = True
        self._notify_callbacks()
        _LOGGER.info("XToys client connected (%d total)", len(self._clients))
        self.hass.bus.async_fire("xtoys_event", {
            "type": "connected",
            "client_count": len(self._clients),
        })

        try:
            async for msg in ws:
                if msg.type == WSMsgType.TEXT:
                    self._process_message(msg.data)
                elif msg.type == WSMsgType.ERROR:
                    _LOGGER.error("WebSocket error: %s", ws.exception())
        finally:
            self._clients.remove(ws)
            self._state["connected"] = len(self._clients) > 0
            self._notify_callbacks()
            _LOGGER.info("XToys client disconnected (%d remaining)", len(self._clients))
            self.hass.bus.async_fire("xtoys_event", {
                "type": "disconnected",
                "client_count": len(self._clients),
            })

        return ws

    # ------------------------------------------------------------------
    # Incoming message processing (XToys → HA)
    # ------------------------------------------------------------------

    @callback
    def _process_message(self, data: str) -> None:
        """Process an incoming XToys WebSocket message."""
        try:
            commands = json.loads(data)
            if not isinstance(commands, list):
                commands = [commands]
        except json.JSONDecodeError:
            _LOGGER.warning("Invalid JSON from XToys: %s", data[:200])
            return

        for cmd in commands:
            if not isinstance(cmd, dict):
                continue
            toy_id = cmd.get("id")

            if toy_id == "freq_amp":
                channel = cmd.get("channel", 1)
                raw = cmd.get("value", 0)
                pct = min(100, max(0, round(raw / 99.99))) if raw > 0 else 0
                if channel == 1:
                    self._state["vibrator_frequency"] = pct
                elif channel == 2:
                    self._state["vibrator_amplitude"] = pct
                self.hass.bus.async_fire("xtoys_command", {
                    "type": "vibrator",
                    "channel": channel,
                    "value": pct,
                    "raw_value": raw,
                })

            elif toy_id == "spd_pos":
                self._state["stroker_position"] = cmd.get("position", 0)
                self._state["stroker_duration"] = cmd.get("duration", 0)
                self.hass.bus.async_fire("xtoys_command", {
                    "type": "stroker",
                    "mode": cmd.get("mode", "position"),
                    "position": cmd.get("position", 0),
                    "duration": cmd.get("duration", 0),
                    "min": cmd.get("min", 0),
                    "max": cmd.get("max", 100),
                })

            elif toy_id == "suc":
                speed = cmd.get("speed", 50)
                self._state["suction_speed"] = speed
                suc_state = "out" if speed <= 45 else ("idle" if speed <= 55 else "in")
                self.hass.bus.async_fire("xtoys_command", {
                    "type": "suction",
                    "speed": speed,
                    "state": suc_state,
                })

        self._notify_callbacks()
