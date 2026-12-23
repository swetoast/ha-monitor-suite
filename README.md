# Monitor Suite for Home Assistant

[![Validate](https://github.com/swetoast/ha-monitor-suite/actions/workflows/main.yml/badge.svg)](https://github.com/swetoast/ha-monitor-suite/actions/workflows/main.yml)
[![HACS](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Monitor Suite brings Raspberry Pi health and performance data into Home Assistant. It connects to a Monitor Suite Agent on your network and creates a focused set of entities instead of dumping every raw API value into your instance.

## Highlights

- Monitors CPU, memory, storage, network, power, cooling, RAID, and SMART health.
- Shares a single status request across all entities.
- Creates sensors with device classes, units, state classes, and dynamic icons.
- Discovers Linux MD arrays and supported SMART measurements automatically.
- Supports setup, reauthentication, reconfiguration, and configurable polling from the UI.
- Keeps API tokens, host names, RAID names, and SMART device paths out of diagnostics.
- Preserves entity and device identities when the agent address changes.

## How it works

```text
Raspberry Pi                  Home Assistant
+-------------------+         +---------------------------+
| Monitor Suite     |  HTTP   | Monitor Suite integration |
| Agent             | ------> | Sensors and device data   |
| /health /status   |         | Diagnostics and options   |
+-------------------+         +---------------------------+
```

The integration polls the agent's `/status` endpoint and shares each response across all entities. The `/health` endpoint validates a new or changed connection.

## Monitor Suite Agent

This integration requires the separate [Monitor Suite Agent](https://github.com/swetoast/Monitor-Suite) running on each monitored Linux machine (Raspberry Pi or amd64). The agent collects the system data and provides the authenticated API this integration consumes.

Installation and configuration for the server live in the [Monitor Suite Agent repository](https://github.com/swetoast/Monitor-Suite).

## Requirements

- Home Assistant 2026.12.3 (the latest release; older versions are not supported)
- A Monitor Suite Agent reachable from Home Assistant
- The agent host, port, and API token
- HACS 2.0.0 or newer when installing through HACS

## Installation

### HACS

1. Open HACS in Home Assistant.
2. Open the menu and choose **Custom repositories**.
3. Add `https://github.com/swetoast/ha-monitor-suite` as an **Integration** repository.
4. Search for **Monitor Suite** and install it.
5. Restart Home Assistant.

### Manual installation

1. Copy `custom_components/monitor_suite` from this repository into your Home Assistant configuration directory.
2. Confirm the final path is:

   ```text
   /config/custom_components/monitor_suite
   ```

3. Restart Home Assistant.

## Setup

1. Open **Settings > Devices & services**.
2. Select **Add integration**.
3. Search for **Monitor Suite**.
4. Enter the agent host, port, and API token.

The integration verifies authentication and validates complete health and status responses before creating the entry.

## Usage

After setup, Home Assistant creates a Monitor Suite device with the available entities. Use them in dashboards, automations, history, and alerts like any other sensor.

The integration creates these core sensors when their values are available:

- Overall status
- CPU usage with temperature, frequency, and pressure attributes
- Memory usage with pressure and swap usage attributes
- Root filesystem usage
- Power and input voltage
- Fan speed with cooling-state attribute
- Network status with interface, link speed, download, upload, errors, dropped, and link changes attributes
- Disk read and write rates
- Disk busy with an I/O pressure attribute (Monitor Suite Agent 2.10.0 or later)
- Last boot

Input voltage, fan speed, and disk busy are created only on machines that report them.

Pressure is the share of the last minute in which work had to wait for the CPU, memory, or disk. Usage alone can't tell a busy machine from an overloaded one; pressure can.

The compound CPU sensor:

```yaml
sensor.machine_cpu_usage:
  state: 14.8
  attributes:
    temperature: 35.3
    frequency: 1500
    pressure: 1.25
```

The compound memory sensor:

```yaml
sensor.machine_memory_usage:
  state: 29.7
  attributes:
    pressure: 0.0
    swap_usage: 13.9
```

The compound fan sensor:

```yaml
sensor.machine_fan_speed:
  state: 0
  attributes:
    cooling_state: idle
```

The compound network sensor:

```yaml
sensor.machine_network_status:
  state: up
  attributes:
    interface: eth0
    link_speed: 1000
    download: 5531
    upload: 8072
    errors: 0
    dropped: 0
    link_changes: 1
```

`errors`, `dropped`, and `link_changes` are totals since the machine booted. A rising `link_changes` means the link went down and came back; rising `errors` usually points to a cable, port, or driver. Some network drivers count ignored packets as dropped, so a steady `dropped` total can be normal.

For each detected Linux MD array, the integration creates one RAID status sensor. Its attributes describe the array (level, members, redundancy), the progress of a running rebuild or check, and `mismatch_sectors` from the last check when the kernel reports it.

For each detected SMART device, the integration creates one SMART status sensor. Temperature and remaining life are included as attributes when the agent supplies them:

```yaml
sensor.machine_nvme0n1_smart_status:
  state: healthy
  attributes:
    temperature: 19.85
    remaining_life: 98
```

For each NVIDIA graphics card the agent reports (Monitor Suite Agent 2.9.0 or later), the integration creates status, usage, temperature, memory usage, and power sensors. The status sensor lists the applications using the card by name only.

## Repairs

Real storage failures also show up under **Settings > System > Repairs**: a RAID array that is degraded or failed, and a disk whose SMART status is failed. Each repair clears by itself once the problem is gone. Warnings, rebuilds, and checks stay in their sensors.

Entities are added only when the agent reports the corresponding capability. Raw duplicates, serial numbers, power-on hours, memory and filesystem byte totals, and similar low-value fields are intentionally left out.

## Attribute units

Attribute names describe the measurement without embedding the unit.

- `temperature`: degrees Celsius
- `frequency`: megahertz
- `remaining_life`: percent
- `link_speed`: megabits per second
- `download`: bytes per second
- `upload`: bytes per second
- `pressure`: percent of the last minute
- `swap_usage`: percent
- `errors`, `dropped`, `link_changes`: counts since boot
- `mismatch_sectors`: 512-byte sectors

## Options

Open the integration and select **Configure** to change the polling interval.

- Default: 10 seconds
- Minimum: 5 seconds
- Maximum: 300 seconds

Changing the interval reloads the integration automatically. Individual entities can be enabled or disabled through Home Assistant's entity registry.

## Reconfiguration and authentication

Use **Reconfigure** from the integration page to change the agent host, port, or API token. Leaving the token field empty keeps the existing token.

If the agent rejects the stored token, Home Assistant starts a reauthentication flow. Updating the agent address does not replace existing entities or devices.

## Availability and error handling

Entities become unavailable when the coordinator cannot obtain a valid status response. The integration handles authentication failures, connection errors, request timeouts, unexpected redirects, malformed JSON, incomplete payloads, and agents that are not yet ready to provide a status sample.

A later successful poll restores availability automatically.

## Diagnostics and privacy

Home Assistant diagnostics include:

- Whether connection fields are configured
- The validated polling interval
- Coordinator status
- Non-sensitive platform information
- RAID and SMART capability counts
- The compact agent health block

Diagnostics do not include host names, API tokens, RAID names, SMART device paths, serial numbers, or other raw storage identifiers.

## Troubleshooting

### The integration cannot connect

- Confirm that Home Assistant can reach the agent host and port.
- Confirm that the Monitor Suite Agent service is running.
- Check that the configured API token matches the agent token.
- Confirm that no firewall rule blocks Home Assistant from reaching the agent.

### Entities are unavailable

- Open the integration entry and check whether it reports a setup or authentication error.
- Verify that the agent returns a complete `/status` response.
- Allow the agent time to collect its first sample after startup.

### A RAID or SMART entity is missing

Dynamic entities are created only when the agent reports a supported array or storage device. Confirm that the agent can read the relevant RAID or SMART data on the monitored system.

### The validation badge does not appear

Confirm that the workflow exists at this exact path:

```text
.github/workflows/main.yml
```

The filename must match the path used by the badge.

## Support and feedback

Use the repository's [issue tracker](https://github.com/swetoast/ha-monitor-suite/issues) to report bugs or request improvements.

Include the following when reporting a problem:

- Home Assistant version
- Monitor Suite integration version
- Monitor Suite Agent version
- Relevant logs

Remove private network details and API tokens before posting.

## Development

The repository includes automated checks for Python syntax, formatting, linting, config-entry flows, migration behavior, diagnostics privacy, attribute naming, HACS metadata, and integration structure.

Run the local checks with:

```bash
python -m pytest -q
python -m ruff check custom_components tests
python -m ruff format --check custom_components tests
```

See [CHANGELOG.md](CHANGELOG.md) for release history.

## Author

Monitor Suite is maintained by [@swetoast](https://github.com/swetoast).

## License

Monitor Suite is released under the [MIT License](LICENSE).
