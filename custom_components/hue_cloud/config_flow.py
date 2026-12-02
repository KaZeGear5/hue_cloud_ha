"""Config flow: log in to your Hue account in the browser, nothing else."""

from __future__ import annotations

import logging
from typing import Any

import aiohttp

from homeassistant.config_entries import ConfigFlowResult
from homeassistant.helpers import config_entry_oauth2_flow
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import API_BASE, DEVICE_TYPE, DOMAIN

_LOGGER = logging.getLogger(__name__)


class OAuth2FlowHandler(
    config_entry_oauth2_flow.AbstractOAuth2FlowHandler, domain=DOMAIN
):
    """Handle the Hue cloud OAuth2 flow."""

    DOMAIN = DOMAIN

    @property
    def logger(self) -> logging.Logger:
        return _LOGGER

    async def async_oauth_create_entry(self, data: dict[str, Any]) -> ConfigFlowResult:
        """Register Home Assistant on the bridge once logged in."""
        http = async_get_clientsession(self.hass)
        headers = {"Authorization": f"Bearer {data['token']['access_token']}"}
        try:
            async with http.put(
                f"{API_BASE}/route/api/0/config",
                json={"linkbutton": True},
                headers=headers,
            ) as resp:
                resp.raise_for_status()
            async with http.post(
                f"{API_BASE}/route/api",
                json={"devicetype": DEVICE_TYPE},
                headers=headers,
            ) as resp:
                resp.raise_for_status()
                payload = await resp.json()
            username = payload[0]["success"]["username"]
        except (aiohttp.ClientError, KeyError, IndexError, TypeError):
            _LOGGER.exception("Could not register on the Hue bridge")
            return self.async_abort(reason="cannot_connect")

        await self.async_set_unique_id(username)
        self._abort_if_unique_id_configured()
        data["username"] = username
        return self.async_create_entry(title="Philips Hue (Cloud)", data=data)
