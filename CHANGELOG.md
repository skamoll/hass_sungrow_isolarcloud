# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed
- **Release workflow:** "Bump Version" now dispatches "Release" on the tag it creates. A tag pushed with `GITHUB_TOKEN` never triggers other workflows, so v0.1.8 was tagged but not published until the tag was pushed again by hand.

## [0.1.8] - 2026-12-13

### Fixed
- **Energy statistics after a restart:** `total_increasing` sensors now restore their last published total on startup, so the decrease guard keeps working across Home Assistant restarts. Before, the first poll after a restart was accepted as-is; iSolarCloud reports its cumulative totals below the previous day's value until it commits that day, so a restart after midnight booked a drop (e.g. 5743.5 → 5698.8 kWh) in the statistics.
- **Tests:** The setup test looks devices up with `async_get_device_by_identifier` when available, because Home Assistant 2026.11 rejects `async_get_device`.

## [0.1.7] - 2026-11-30

### Fixed
- **Energy statistics:** `total_increasing` sensors now hold back small spurious decreases reported by iSolarCloud (e.g. 0.1 kWh rounding jitter), which Home Assistant's recorder flagged as "not strictly increasing" and booked as meter resets. Drops larger than 50% (daily/monthly rollover) and unit changes are still accepted.
- **Error logging:** Connection errors with an empty or truncated message now include the underlying cause (e.g. `TimeoutError`).
- **Tests:** Use `DeviceRegistry.async_get_device(identifiers=...)`, which works across supported Home Assistant versions.

## [0.1.6] - 2026-11-24

### Fixed
- **Diagnostics redaction:** Redact `title` (`iSolarCloud (<username>)`), `ps_name`, `pile_sn`, `charging_pile_sn`, `serial_number`, `battery_sn`, `bms_sn`, and dynamic serial-number telemetry points in `diagnostics.py`.
- **Config & Reauth UI:** Mask password inputs with `TextSelectorType.PASSWORD` in `async_step_user` and `async_step_reauth_confirm`, and drop `user_id` from config flow debug logs.
- **Coordinator & Compatibility:** Pass `config_entry` to `DataUpdateCoordinator.__init__`, fix fault `binary_sensor` docstrings, and align minimum Home Assistant version to `2024.11.0`.

## [0.1.5] - 2026-11-23

### Added
- **Smart grace cache (`MAX_CONSECUTIVE_GRACE_ERRORS = 2`):** Tolerates up to 2 brief transient API/network hiccups with a 15-minute staleness guard before marking entities `unavailable`, while still advancing the retry backoff ladder.
- **Native Home Assistant `Repairs` (`issue_registry`):** Automatically creates and auto-clears actionable Repairs for sustained connection outages, iSolarCloud rate-limiting, and prolonged plant-offline alerts.
- **UI `Reconfigure` flow (`async_step_reconfigure`):** Allows changing the regional gateway, username, or password in place (keeping password optional) without losing entity history.

## [0.1.4] - 2026-11-23

### Changed
- Changed default polling interval (`DEFAULT_SCAN_INTERVAL`) from `120s` to `300s` (5 minutes) to match iSolarCloud logger cadence and reduce unnecessary API traffic.
- Added progressive retry backoff ladder (`30s → 90s → 180s → 300s`, floored at base interval) on transient coordinator failures with automatic schedule restoration upon recovery.

## [0.1.3] - 2026-11-23

### Fixed
- Bumped `py-sungrow-isolarcloud` requirement to `0.1.1` to fix inverted `battery_charge_power` / `battery_discharge_power` signs (`-` = charging, `+` = discharging).

## [0.1.2] - 2026-11-23

### Added
- Structured debug logging across setup, coordinator polling cycles, device registration, options updates, and config/reauth flows (without exposing secrets).
- Hardened coordinator error handling (`ConfigEntryAuthFailed`, `UpdateFailed`, unexpected exception capture, consecutive error counter, and recovery logging) plus UI `reauth_confirm` flow.
- Configurable plant offline notifications (`offline_notify_enabled`, `offline_threshold_minutes` default `15`, optional `notify_service`) creating persistent notifications (and optional `notify.*` push alerts) and auto-dismissing upon recovery.

## [0.1.1] - 2026-11-23

### Changed
- Plant device names and entity prefixes now use the unique numeric `ps_id` (`PV <ps_id>` / `sensor.pv_<ps_id>_*`) instead of the owner's plant name.
- Added `"categories": ["energy"]` to `manifest.json` and `workflow_dispatch` to CI.

## [0.1.0] - 2026-11-23

### Added
- Native Home Assistant custom integration (`custom_components/hass_sungrow_isolarcloud`) consuming `py-sungrow-isolarcloud==0.1.0`.
- `ConfigFlow`, `OptionsFlow`, and `Reauth` UI setup with regional gateway selection (`auto` + 6 regions) and configurable polling interval (`30s`–`600s`, default `120s`).
- Plant device (`PV <plant>`) with canonical `kW`/`kWh` flow/energy sensors, directional import/export & charge/discharge power sensors, self-consumption, monthly PV, monetary income, CO2 reduced, local weather temperature, and diagnostic `Refresh data` button.
- Dynamic child device entities linked via `via_device_id` (`via_device` fallback on HA `<2026.8`), automatic `EntityCategory.DIAGNOSTIC` classification, and on-demand active fault attributes on `binary_sensor.*_fault`.
- Bilingual UI (`en` / `es`) with deterministic English `entity_id`s and automatic iSolarCloud API `lang` mapping for device telemetry points.
- Standard `diagnostics.py` redacting credentials, tokens, user IDs, and serial numbers.
- Preconfigured Lovelace `Power Flow Card Plus` example (`examples/power-flow-card-plus.yaml`) and Energy Dashboard setup guide.
