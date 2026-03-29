"""Config flow for XToys integration."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .const import CONF_WS_PORT, DEFAULT_WS_PORT, DOMAIN


class XToysConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for XToys."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        if user_input is not None:
            port = user_input.get(CONF_WS_PORT, DEFAULT_WS_PORT)
            await self.async_set_unique_id(f"xtoys_{port}")
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=f"XToys (port {port})",
                data=user_input,
            )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({
                vol.Required(CONF_WS_PORT, default=DEFAULT_WS_PORT): vol.All(
                    int, vol.Range(min=1024, max=65535)
                ),
            }),
        )
