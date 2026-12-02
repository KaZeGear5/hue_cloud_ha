"""Light platform for Philips Hue (Cloud)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.light import (
    ATTR_BRIGHTNESS,
    ATTR_COLOR_TEMP_KELVIN,
    ATTR_HS_COLOR,
    ATTR_TRANSITION,
    ColorMode,
    LightEntity,
    LightEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import HueCoordinator
from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: HueCoordinator = entry.runtime_data
    known: set[str] = set()

    @callback
    def _add_new() -> None:
        new = [lid for lid in coordinator.data if lid not in known]
        known.update(new)
        async_add_entities(HueLight(coordinator, entry, lid) for lid in new)

    _add_new()
    entry.async_on_unload(coordinator.async_add_listener(_add_new))


class HueLight(CoordinatorEntity[HueCoordinator], LightEntity):
    """A Hue light controlled through the cloud."""

    _attr_has_entity_name = True
    _attr_name = None
    _attr_min_color_temp_kelvin = 2000   # 500 mireds
    _attr_max_color_temp_kelvin = 6535   # 153 mireds
    _attr_supported_features = LightEntityFeature.TRANSITION

    def __init__(self, coordinator: HueCoordinator, entry: ConfigEntry, light_id: str) -> None:
        super().__init__(coordinator)
        self._light_id = light_id
        info = coordinator.data[light_id]
        self._attr_unique_id = f"{entry.unique_id}_{info.get('uniqueid', light_id)}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, self._attr_unique_id)},
            name=info.get("name", f"Hue {light_id}"),
            manufacturer=info.get("manufacturername", "Philips"),
            model=info.get("modelid"),
            sw_version=info.get("swversion"),
        )
        state = info.get("state", {})
        modes: set[ColorMode] = set()
        if "hue" in state:
            modes.add(ColorMode.HS)
        if "ct" in state:
            modes.add(ColorMode.COLOR_TEMP)
        if not modes:
            modes.add(ColorMode.BRIGHTNESS if "bri" in state else ColorMode.ONOFF)
        self._attr_supported_color_modes = modes

    @property
    def _state(self) -> dict[str, Any]:
        return self.coordinator.data.get(self._light_id, {}).get("state", {})

    @property
    def available(self) -> bool:
        return super().available and self._light_id in self.coordinator.data and bool(
            self._state.get("reachable", True)
        )

    @property
    def is_on(self) -> bool:
        return bool(self._state.get("on"))

    @property
    def brightness(self) -> int | None:
        bri = self._state.get("bri")
        return None if bri is None else min(255, round(bri * 255 / 254))

    @property
    def color_mode(self) -> ColorMode:
        cm = self._state.get("colormode")
        if cm == "ct" and ColorMode.COLOR_TEMP in self._attr_supported_color_modes:
            return ColorMode.COLOR_TEMP
        if cm in ("hs", "xy") and ColorMode.HS in self._attr_supported_color_modes:
            return ColorMode.HS
        return next(iter(self._attr_supported_color_modes))

    @property
    def hs_color(self) -> tuple[float, float] | None:
        s = self._state
        if "hue" not in s:
            return None
        return (s["hue"] / 65535 * 360, s.get("sat", 0) / 254 * 100)

    @property
    def color_temp_kelvin(self) -> int | None:
        ct = self._state.get("ct")
        return None if not ct else round(1_000_000 / ct)

    async def async_turn_on(self, **kwargs: Any) -> None:
        body: dict[str, Any] = {"on": True}
        if ATTR_BRIGHTNESS in kwargs:
            body["bri"] = max(1, min(254, round(kwargs[ATTR_BRIGHTNESS] * 254 / 255)))
        if ATTR_HS_COLOR in kwargs:
            h, s = kwargs[ATTR_HS_COLOR]
            body["hue"] = round(h / 360 * 65535)
            body["sat"] = round(s / 100 * 254)
        if ATTR_COLOR_TEMP_KELVIN in kwargs:
            body["ct"] = max(153, min(500, round(1_000_000 / kwargs[ATTR_COLOR_TEMP_KELVIN])))
        if ATTR_TRANSITION in kwargs:
            body["transitiontime"] = round(kwargs[ATTR_TRANSITION] * 10)
        await self.coordinator.api.async_set_state(self._light_id, body)
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs: Any) -> None:
        body: dict[str, Any] = {"on": False}
        if ATTR_TRANSITION in kwargs:
            body["transitiontime"] = round(kwargs[ATTR_TRANSITION] * 10)
        await self.coordinator.api.async_set_state(self._light_id, body)
        await self.coordinator.async_request_refresh()
