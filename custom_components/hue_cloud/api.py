"""Minimal client for the Philips Hue Remote API (v1 routes)."""

from __future__ import annotations

from typing import Any

from homeassistant.helpers.config_entry_oauth2_flow import OAuth2Session

from .const import API_BASE, DEVICE_TYPE


class HueCloudError(Exception):
    """Raised on API errors."""


class HueCloudApi:
    """Talks to the Hue bridge through the Philips cloud."""

    def __init__(self, session: OAuth2Session, username: str | None = None) -> None:
        self._session = session
        self.username = username

    async def _request(self, method: str, path: str, json: Any = None) -> Any:
        resp = await self._session.async_request(
            method, f"{API_BASE}{path}", json=json
        )
        resp.raise_for_status()
        return await resp.json()

    async def async_create_user(self) -> str:
        """Press the virtual link button and register Home Assistant."""
        await self._request("PUT", "/route/api/0/config", {"linkbutton": True})
        data = await self._request("POST", "/route/api", {"devicetype": DEVICE_TYPE})
        try:
            return data[0]["success"]["username"]
        except (KeyError, IndexError, TypeError) as err:
            raise HueCloudError(f"Unexpected response: {data}") from err

    async def async_get_lights(self) -> dict[str, dict[str, Any]]:
        return await self._request("GET", f"/route/api/{self.username}/lights")

    async def async_set_state(self, light_id: str, state: dict[str, Any]) -> None:
        await self._request(
            "PUT", f"/route/api/{self.username}/lights/{light_id}/state", state
        )
