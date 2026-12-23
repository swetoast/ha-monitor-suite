"""Turn real storage failures into repair issues: a RAID array that is degraded or failed, and a
disk whose SMART status is failed. Warnings, rebuilds and checks stay in their sensors."""

from __future__ import annotations

import re
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir

from .const import DOMAIN

RAID_PROBLEMS = {"degraded", "failed"}


def _slug(value: Any) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(value).lower()).strip("_") or "x"


@callback
def async_sync_storage_issues(
    hass: HomeAssistant, entry: ConfigEntry, data: Any
) -> None:
    if not isinstance(data, dict):
        return
    prefix, seen = f"{entry.entry_id}_", set()
    for row in (data.get("raid") or {}).get("arrays") or []:
        if (
            isinstance(row, dict)
            and row.get("status") in RAID_PROBLEMS
            and row.get("name")
        ):
            issue_id = f"{prefix}raid_{_slug(row['name'])}"
            seen.add(issue_id)
            ir.async_create_issue(
                hass,
                DOMAIN,
                issue_id,
                is_fixable=False,
                severity=ir.IssueSeverity.CRITICAL
                if row["status"] == "failed"
                else ir.IssueSeverity.ERROR,
                translation_key=f"raid_{row['status']}",
                config_entry_id=entry.entry_id,
                translation_placeholders={
                    "host": entry.title,
                    "array": str(row["name"]),
                    "active": str(row.get("active_members", "?")),
                    "expected": str(row.get("expected_members", "?")),
                },
            )
    for row in (data.get("smart") or {}).get("devices") or []:
        if (
            isinstance(row, dict)
            and row.get("status") == "failed"
            and row.get("device")
        ):
            issue_id = f"{prefix}smart_{_slug(row['device'])}"
            seen.add(issue_id)
            ir.async_create_issue(
                hass,
                DOMAIN,
                issue_id,
                is_fixable=False,
                severity=ir.IssueSeverity.ERROR,
                translation_key="smart_failed",
                config_entry_id=entry.entry_id,
                translation_placeholders={
                    "host": entry.title,
                    "disk": str(row["device"]),
                },
            )
    for issue_domain, issue_id in list(ir.async_get(hass).issues):
        if (
            issue_domain == DOMAIN
            and issue_id.startswith(prefix)
            and issue_id not in seen
        ):
            ir.async_delete_issue(hass, DOMAIN, issue_id)


@callback
def async_clear_storage_issues(hass: HomeAssistant, entry: ConfigEntry) -> None:
    async_sync_storage_issues(hass, entry, {})
