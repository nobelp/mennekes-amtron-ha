from __future__ import annotations

from typing import Any

from homeassistant.components.update import UpdateEntity, UpdateEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .coordinator import FirmwareUpdateCoordinator
from .const import DOMAIN
from .entity import build_device_info


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Set up the firmware update entity."""
    coordinators = hass.data[DOMAIN][entry.entry_id]
    firmware_coord: FirmwareUpdateCoordinator = coordinators["firmware"]
    public_info = coordinators["public_info"]

    async_add_entities(
        [
            FirmwareUpdateEntity(
                firmware_coord, public_info, entry
            )
        ]
    )


class FirmwareUpdateEntity(CoordinatorEntity[FirmwareUpdateCoordinator], UpdateEntity):
    """Firmware update entity for the MENNEKES wallbox."""

    _attr_has_entity_name = True
    _attr_name = "Firmware"
    _attr_icon = "mdi:chip"
    _attr_supported_features = UpdateEntityFeature(0)

    def __init__(
        self,
        coordinator: FirmwareUpdateCoordinator,
        public_info: dict,
        entry: ConfigEntry,
    ) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_firmware"
        self._attr_device_info = build_device_info(entry, public_info)
        self._attr_title = "AMTRON ComBoard Firmware"
        self._attr_release_url = "https://mennekes.org/emobility/services/downloads/software-updates"

    @property
    def installed_version(self) -> str | None:
        """Version currently installed."""
        data = self.coordinator.data
        if not data:
            return None
        return data.get("installed")

    @property
    def latest_version(self) -> str | None:
        """Latest version available for install."""
        data = self.coordinator.data
        if not data:
            return None
        return data.get("latest")

    @property
    def release_summary(self) -> str | None:
        """Summary of the release notes or changelog."""
        data = self.coordinator.data
        if not data:
            return None
        return data.get("summary")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return additional state attributes."""
        data = self.coordinator.data
        if not data:
            return {}
        return {
            "is_critical": data.get("is_critical", False),
            "release_date": data.get("release_date", ""),
            "last_check": data.get("last_check", ""),
            "automatic_update": data.get("automatic_update", ""),
            "hmi_version": data.get("hmi_version", ""),
            "baseboard_version": data.get("baseboard_version", ""),
        }
