"""Regression tests for the Monitor Suite Agent 2.10.0 load metrics."""

from __future__ import annotations

from types import SimpleNamespace

from custom_components.monitor_suite.sensor import (
    CORE_SENSORS,
    MonitorSuiteRaidSensor,
)

STATUS = {
    "cpu": {"usage_percent": 52.2, "frequency_mhz": 2000.0, "temperature_c": 42.0},
    "memory": {"used_percent": 29.7, "available_bytes": 1, "total_bytes": 2},
    "swap": {"used_percent": 13.9, "available_bytes": 3, "total_bytes": 4},
    "pressure": {"cpu_percent": 3.46, "memory_percent": 0.0, "io_percent": 1.02},
    "network": {
        "interface": "eth0",
        "status": "up",
        "link_speed_mbps": 1000,
        "download_bytes_per_second": 10,
        "upload_bytes_per_second": 20,
        "errors": 0,
        "dropped": 4010,
        "link_changes": 6,
    },
    "disk_activity": {
        "read_bytes_per_second": 0,
        "write_bytes_per_second": 0,
        "busy_percent": 3.3,
    },
    "raid": {
        "arrays": [
            {
                "name": "md126",
                "status": "healthy",
                "raid_level": "RAID1",
                "active_members": 2,
                "expected_members": 2,
                "redundancy": "available",
                "mismatch_sectors": 37888,
            }
        ]
    },
}

# What a 2.9 agent sends: none of the new fields.
OLD_STATUS = {
    "cpu": {"usage_percent": 52.2, "frequency_mhz": 2000.0, "temperature_c": 42.0},
    "memory": {"used_percent": 29.7, "available_bytes": 1, "total_bytes": 2},
    "network": {"interface": "eth0", "status": "up", "link_speed_mbps": 1000},
    "disk_activity": {"read_bytes_per_second": 0, "write_bytes_per_second": 0},
}


def _description(key: str):
    return next(item for item in CORE_SENSORS if item.key == key)


def test_cpu_usage_carries_pressure() -> None:
    attributes = _description("cpu_usage").attributes_fn(STATUS)
    assert attributes == {"temperature": 42.0, "frequency": 2000.0, "pressure": 3.46}


def test_memory_usage_carries_pressure_and_swap() -> None:
    attributes = _description("memory_usage").attributes_fn(STATUS)
    assert attributes == {"pressure": 0.0, "swap_usage": 13.9}


def test_disk_busy_is_reported_only_with_io_pressure() -> None:
    busy = _description("disk_busy")
    assert busy.reported_only is True
    assert busy.value_fn(STATUS) == 3.3
    assert busy.attributes_fn(STATUS) == {"pressure": 1.02}
    # An older agent never reports it, so the sensor is not created there.
    assert busy.value_fn(OLD_STATUS) is None


def test_network_status_carries_totals_since_boot() -> None:
    attributes = _description("network_status").attributes_fn(STATUS)
    assert attributes["errors"] == 0
    assert attributes["dropped"] == 4010
    assert attributes["link_changes"] == 6


def test_older_agents_keep_their_attributes() -> None:
    assert _description("cpu_usage").attributes_fn(OLD_STATUS) == {
        "temperature": 42.0,
        "frequency": 2000.0,
    }
    assert _description("memory_usage").attributes_fn(OLD_STATUS) is None
    network = _description("network_status").attributes_fn(OLD_STATUS)
    assert set(network) == {"interface", "link_speed"}


def test_raid_status_carries_mismatch_sectors() -> None:
    sensor = MonitorSuiteRaidSensor.__new__(MonitorSuiteRaidSensor)
    sensor.coordinator = SimpleNamespace(data=STATUS)
    sensor._array_name = "md126"
    assert sensor.extra_state_attributes["mismatch_sectors"] == 37888
