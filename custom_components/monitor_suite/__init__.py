"""Monitor Suite integration."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT, Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import MonitorSuiteClient, endpoint_id
from .const import CONF_API_KEY, CONF_DEVICE_ID
from .coordinator import MonitorSuiteCoordinator
from .repairs_sync import async_clear_storage_issues, async_sync_storage_issues

_LOGGER = logging.getLogger(__name__)
type MonitorSuiteConfigEntry = ConfigEntry[MonitorSuiteCoordinator]


async def async_setup_entry(
    hass: HomeAssistant, entry: MonitorSuiteConfigEntry
) -> None:
    """Set up Monitor Suite from a config entry."""
    client = MonitorSuiteClient(
        async_get_clientsession(hass),
        entry.data[CONF_HOST],
        entry.data[CONF_PORT],
        entry.data[CONF_API_KEY],
    )
    coordinator = MonitorSuiteCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    @callback
    def _sync_issues() -> None:
        async_sync_storage_issues(hass, entry, coordinator.data)

    _sync_issues()
    entry.async_on_unload(coordinator.async_add_listener(_sync_issues))
    await hass.config_entries.async_forward_entry_setups(entry, [Platform.SENSOR])


async def async_unload_entry(
    hass: HomeAssistant, entry: MonitorSuiteConfigEntry
) -> None:
    """Unload Monitor Suite."""
    await hass.config_entries.async_unload_platforms_or_raise(entry, [Platform.SENSOR])
    async_clear_storage_issues(hass, entry)


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Migrate legacy entries while preserving existing entity identities."""
    if entry.version > 2:
        _LOGGER.error(
            "Cannot migrate Monitor Suite entry from version %s", entry.version
        )
        return False

    if entry.version < 2:
        current_endpoint = endpoint_id(entry.data[CONF_HOST], entry.data[CONF_PORT])
        stable_device_id = (
            entry.data.get(CONF_DEVICE_ID) or entry.unique_id or current_endpoint
        )
        hass.config_entries.async_update_entry(
            entry,
            data={**entry.data, CONF_DEVICE_ID: stable_device_id},
            unique_id=current_endpoint,
            version=2,
        )
        _LOGGER.debug("Migrated Monitor Suite config entry to version 2")

    return True
