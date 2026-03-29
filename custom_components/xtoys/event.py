"""Event platform for XToys."""

from __future__ import annotations

from homeassistant.components.event import EventEntity
from homeassistant.core import HomeAssistant, callback, Event
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import XToysConfigEntry
from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: XToysConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up XToys event entity."""
    async_add_entities([XToysCommandEvent(entry)])


class XToysCommandEvent(EventEntity):
    """Event entity that fires on every XToys command."""

    _attr_has_entity_name = True
    _attr_translation_key = "command_received"
    _attr_event_types = ["vibrator", "stroker", "suction", "connected", "disconnected"]

    def __init__(self, entry: XToysConfigEntry) -> None:
        self._attr_unique_id = f"{entry.entry_id}_command_received"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="XToys",
            manufacturer="XToys",
            model="Custom WebSocket Toy",
        )

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(
            self.hass.bus.async_listen("xtoys_command", self._handle_command)
        )
        self.async_on_remove(
            self.hass.bus.async_listen("xtoys_event", self._handle_event)
        )

    @callback
    def _handle_command(self, event: Event) -> None:
        event_type = event.data.get("type", "unknown")
        self._trigger_event(event_type, event.data)
        self.async_write_ha_state()

    @callback
    def _handle_event(self, event: Event) -> None:
        event_type = event.data.get("type", "unknown")
        self._trigger_event(event_type, event.data)
        self.async_write_ha_state()
