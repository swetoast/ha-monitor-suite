# Changelog

## 0.6.0

- New Disk busy sensor: how much of the last 30 seconds the root disk was busy, with I/O pressure as its `pressure` attribute. Created once the agent reports it (Monitor Suite Agent 2.10.0 or later).
- CPU usage gains a `pressure` attribute: the share of the last minute in which work had to wait for the CPU.
- Memory usage gains `pressure` and `swap_usage` (percent of swap and zram in use; left out on hosts without swap).
- Network status gains `errors`, `dropped`, and `link_changes`: totals since boot for the monitored interface.
- RAID status sensors gain `mismatch_sectors` from the last check or repair.
- Older agents keep working; the new values simply appear once the agent reports them.
- Supports only the latest Home Assistant: 2026.12.3 and Python 3.14.
- Tests moved to Home Assistant's own `pytest-homeassistant` package. The old `pytest-homeassistant-custom-component` is discontinued and no longer works on current Home Assistant.

## 0.5.1

- Storage failures become Home Assistant repairs: a RAID array that is degraded or failed, and a disk whose SMART status is failed. Each repair clears by itself once the problem is gone, and all of them are removed when the integration is unloaded. Warnings, rebuilds, and checks stay in their sensors.
- Input voltage and fan speed are created only on machines that report them, and removed on machines that never do, instead of staying unavailable forever.
- Input voltage, fan speed, and last boot are diagnostic sensors.
- A failed update shows a translated "Can't reach Monitor Suite" error.
- Unloading raises an error when the sensor platform can't be unloaded, instead of returning a silent failure.

## 0.4.0

- Graphics-card sensors for each NVIDIA card the agent reports (Monitor Suite Agent 2.9.0 or later): status (with name, performance state, limit reason, and the applications using it), usage (with video encoder and decoder use and clocks), temperature (with the slowdown temperature), memory usage (with used and total memory), and power (with the power limit and fan speed).
- A card that stops answering keeps its sensors, shown as unavailable.
- Agents without graphics-card support report no cards and need no change.

## 0.3.18

- Saving options reloads the integration by itself (`OptionsFlowWithReload`), replacing the manual update listener.

## 0.3.17

- Updated the options-flow test to accept Home Assistant 2025.12.2 returning `errors: null` for a valid form.
- Removed brittle repository tests that depended on hidden `.github` files being present in every copied source tree.
- Allowed a legacy root `brand/` directory to coexist while continuing to require the valid integration brand asset.
- Kept the corrected Node 24 GitHub Actions workflow in the release package.

## 0.3.16

- Updated GitHub Actions checkout and Python setup actions to Node 24-compatible releases.
- Pinned all validation jobs to Ubuntu 24.04 so the upcoming `ubuntu-latest` migration to Ubuntu 26.04 cannot change the test environment unexpectedly.
- Added regression tests for action versions and runner-image pinning.

## 0.3.15

- Pinned `pycares==4.11.0` in GitHub Actions to prevent `aiodns==3.5.0` from loading the incompatible pycares 5 API during pytest startup.
- Added a regression test for the CI dependency pin.

## 0.3.14

- Fixed Ruff import and formatting failures.
- Sorted manifest keys in the order required by hassfest.
- Moved the brand icon to `custom_components/monitor_suite/brand/icon.png` for HACS validation.
- Configured the HACS action to ignore repository topics and description because those are GitHub repository settings, not source files.
- Added regression tests for manifest ordering, brand placement, and HACS workflow handling.

## 0.3.13

- Renamed compound attributes to concise contextual names: `temperature`, `frequency`, `remaining_life`, and `link_speed`.
- Moved network download and upload rates into the network status attributes as `download` and `upload`.
- Removed the standalone network download and upload entities.
- Added upgrade cleanup for the removed network-rate entities.
- Added regression tests enforcing the approved attribute naming standard.

## 0.3.12

- Consolidated CPU temperature and frequency into attributes on the CPU usage sensor.
- Consolidated cooling state into an attribute on the fan speed sensor.
- Removed the standalone CPU frequency, CPU temperature, and cooling state entities.
- Added upgrade cleanup for the removed entity-registry entries.
- Retained dynamic fan icons: `mdi:fan-off` at zero RPM and `mdi:fan` above zero RPM.

## 0.3.11

- Fixed the missing icon on the cooling-state entity.
- Added a backend dynamic icon fallback so cooling state does not depend solely on frontend icon translations.
- Cooling now uses `mdi:fan-off` when idle, `mdi:fan` when active, and `mdi:fan-alert` when unavailable.
- Retained the matching dynamic mappings in `icons.json`.
- Added direct regression coverage for all cooling icon states.

## 0.3.10

- Fixed the icon regression introduced by the compound sensor update.
- Restored explicit dynamic icons for every supported system, cooling, network, RAID, and SMART state.
- Added explicit healthy and testing icons for compound SMART status entities.
- Replaced the misleading SMART testing `harddisk-plus` icon with `magnify-scan`.
- Retained numeric range icons for fan speed and storage usage.
- Added regression tests for the complete icon contract.

## 0.3.9

- Consolidated each physical drive into one SMART status entity.
- Added `temperature_c` and `remaining_life_percent` as optional SMART status attributes.
- Removed separate SMART temperature and remaining-life entities.
- Moved negotiated link speed into the network status attributes and removed the separate link-speed entity.
- Kept fan speed, input voltage, network rates, disk rates, and other graphable measurements as separate sensors.

## 0.3.8

- Kept NVMe temperature entities available when SMART health is unavailable but the agent still supplies a live hwmon temperature.
- Removed Home Assistant reserved `unknown` and `unavailable` states from core enum options.
- Mapped unsupported, unknown, and unavailable core enum readings to entity unavailability.
- Added regression coverage for the SMART hwmon fallback and reserved enum-state handling.

## 0.3.7

- Completed the Agent 2.8.3 sensor audit.
- Updated stale repository tests for the current integration version and network link-speed sensor.
- Added the selected network interface as the single explanatory attribute on network status.
- Updated the README sensor inventory.

## 0.3.6

- Added cooling-state, network-status, and network-link-speed sensors for Monitor Suite Agent 2.8.3.
- Added dynamic RAID status, SMART status, SMART temperature, and NVMe remaining-life regression coverage using the verified 2.8.3 response shape.

## 0.3.5

- Preserved the config-flow schema serialization fix from 0.3.4.
- Renamed the internal-rail power estimate to `Estimated power`.
- Set its suggested display precision to two decimal places.
- Removed the ambiguous aggregated `smart_status` attribute from RAID status sensors; per-device SMART sensors remain authoritative.
- Added regression checks for frontend schema serialization, sensor precision, power naming, and RAID attributes.

## 0.3.4

- Fixed the config flow HTTP 500 caused by the non-serializable `str.strip` validator in the host schema.
- Added a regression test that serializes the config flow schema through Home Assistant's serializer.

## 0.3.2

- Fixed config flow and options flow loading on Home Assistant 2025.12 by replacing the removed `FlowResult` import with `ConfigFlowResult`.

## 0.3.1

- Reworked the README around a concise project overview and clear highlights.
- Added a visual explanation of the agent-to-Home Assistant data flow.
- Separated installation, setup, everyday usage, options, privacy, and troubleshooting guidance.
- Added direct support, development, author, release history, and license links.
- Clarified which entities are created and why some raw agent values are intentionally not exposed.

## 0.3.0

- Separated mutable endpoint identity from stable device and entity identity.
- Added config-entry migration for existing version 1 entries.
- Updated reconfiguration to change the endpoint unique ID without replacing entities.
- Removed host names and storage device paths from diagnostics.
- Replaced diagnostic path lists with capability counts.
- Added defensive polling-interval validation for stored options.
- Added the repository code owner and HACS brand icon.
- Added HACS, Hassfest, Ruff, formatting, and pytest validation workflows.
- Added Home Assistant behavior tests for setup, reconfiguration, options, migration, and diagnostics.
- Removed the incorrect Toast hardware manufacturer value and made device names distinct per entry.

## 0.2.0

- Added a dedicated `options.py` flow for a 5 to 300 second update interval.
- Added automatic integration reload after option changes.
- Refactored initial setup, reauthentication, and reconfiguration into explicit flows with shared connection validation.
- Prevented the existing API token from being displayed during reconfiguration.
- Added normalized endpoint identities and duplicate-endpoint protection.
- Removed the redundant health request during normal integration startup.
- Polished sensor value validation, timestamp handling, approved attributes, and dynamic RAID and SMART discovery.
- Added privacy-conscious Home Assistant diagnostics without host or token disclosure.
- Expanded repository regression checks for options, diagnostics, HACS metadata, translations, focused entities, and packaging.

## 0.1.1

- Added explicit request timeouts and controlled handling for redirects, malformed JSON, authentication failures, unavailable samples, and invalid API structures.
- Added reauthentication and reconfiguration flows.
- Changed device and entity identities to use the stable config-entry unique ID.
- Added enum sensor metadata and translated states for overall, RAID, and SMART status sensors.
- Moved state-based and numeric-range icon behavior into `icons.json`.
- Corrected unavailable handling for RAID and SMART entities.
- Added HACS repository metadata and an MIT license.

## 0.1.0

- Added the first Monitor Suite Home Assistant custom integration.
- Added UI setup, shared polling, core sensors, RAID sensors, and SMART sensors.
