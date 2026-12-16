<p align="center">
  <img src="docs/images/mark.svg" width="96" height="96" alt="The OBI Energy Tracker bolt mark">
</p>

<h1 align="center">OBI Energy Tracker</h1>

<p align="center">
  <strong>Your OBI Energy Tracker, directly in Home Assistant.</strong><br>
  Monitor your meter readings in Home Assistant. The OBI Energy Tracker is a cost-effective
  solution for reading smart energy meters, typically accessed via the heyOBI smartphone
  application.
</p>

<p align="center">
  <a href="https://github.com/mla157/hacs-obienergytracker-integration/releases"><img src="https://img.shields.io/github/v/release/mla157/hacs-obienergytracker-integration?sort=semver&label=release&logo=github" alt="Latest release"></a>
  <a href="https://github.com/mla157/hacs-obienergytracker-integration/actions/workflows/lint.yml"><img src="https://img.shields.io/github/actions/workflow/status/mla157/hacs-obienergytracker-integration/lint.yml?branch=main&label=lint&logo=githubactions&logoColor=white" alt="Lint status"></a>
  <a href="https://hacs.xyz"><img src="https://img.shields.io/badge/HACS-Custom%20repository-41BDF5.svg" alt="HACS custom repository"></a>
  <a href="https://www.home-assistant.io"><img src="https://img.shields.io/badge/Home%20Assistant-supported-41BDF5.svg" alt="Home Assistant"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License: MIT"></a>
</p>

<p align="center">
  <a href="https://my.home-assistant.io/redirect/config_flow_start/?domain=obi_energy_tracker"><img src="https://my.home-assistant.io/badges/config_flow_start.svg" alt="Open your Home Assistant instance and start setting up OBI Energy Tracker."></a>
</p>

---

## What it does

1. **Sign in securely.** Setting up the integration uses standard **OAuth2 with PKCE** via
   `auth.obi.com`. Home Assistant is granted access without storing your password.
2. **Monitor your meter.** Meter reading and feed-in, battery level, online status,
   connection strength, firmware and hardware versions, OTA status, and the analytics
   figures the heyOBI app shows under its statistics tab — all as Home Assistant entities.
3. **Go live when you need it.** A switch lowers the sensor's upload interval from 300 to
   2 seconds for a real-time power value. It switches itself off again, because the sensor
   runs on a battery.

## Features

- **Meter readings.** Consumption and feed-in in watt-hours, fetched every 5 minutes with a
  15-minute window (`PT15M`), matching the device upload frequency.
- **Live Power on a switch.** Switch `Live mode` on and the `Live Power` sensor updates
  every two seconds. It times out after 10 minutes by default and can be configured on the
  device page — see [Live mode](#live-mode).
- **Analytics sensors.** Weekly and monthly consumption forecasts and standby power
  (daily, weekly, monthly, yearly), as served by the heyOBI backend. All six are
  best-effort: if the analytics endpoints fail, the meter sensors keep working.
- **Device diagnostics.** Battery level, online status, connection strength, last record
  received at, firmware and hardware version, OTA status and progress, and the upload
  interval.
- **Efficient polling.** Device metadata is cached and refreshed every 30 minutes, and
  requests identify as `HomeAssistant-ObiEnergyTracker-Integration`.

## Comparison with the official integration

OBI also publishes an official integration,
[OBI-Smart-Technologies/energy-tracker-integration-home-assistant](https://github.com/OBI-Smart-Technologies/energy-tracker-integration-home-assistant),
using the same domain `obi_energy_tracker` — install only one of the two. The main
differences:

|  | This integration | Official integration |
|---|---|---|
| Maintainer & license | Community project (mla157), MIT | OBI Smart Technologies GmbH, Apache-2.0 |
| Distribution | HACS custom repository | Home Assistant Marketplace (from 2026.11; HACS on 2026.8–2026.10), or manual zip |
| Home Assistant version | No minimum version pinned | 2026.8 or newer |
| Sign-in | OAuth2 with PKCE via `auth.obi.com`; the password is only entered at OBI and never stored | Email address + emailed code (no password), returning via My Home Assistant (`my` required) |
| Devices | Reading head + bridge; one entry per sensor across all bridges from 2.0 ([#81](https://github.com/mla157/hacs-obienergytracker-integration/pull/81)) | Every bridge, sensor and ENERGY TRACKER Outlet of the account, grouped under its bridge |
| Energy dashboard | External statistics including a historical import, plus EUR cost statistics from the account prices, refreshed hourly | External statistics including the full history, plus EUR cost statistics at the current app price, repricing the whole history |
| Live power | Switchable live mode with 2-second updates and automatic shutoff (10 minutes by default, configurable) | No real-time mode; fixed 5-minute polling |
| Analytics | Weekly and monthly consumption forecasts and standby power sensors (best-effort) | Not offered |
| Outlet switching | No — the switch entity is Live mode only | ENERGY TRACKER Outlet on/off switch |
| Firmware updates | Bridge firmware update entity with OTA status and progress | Bridge firmware update entity with the OBI release notes |

## Installation

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=mla157&repository=hacs-obienergytracker-integration&category=integration)

Or add it manually via a custom repository in HACS: https://www.hacs.xyz/docs/faq/custom_repositories/

Once installed, restart Home Assistant and then add the integration:

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=obi_energy_tracker)

## OBI Energy Tracker

The "OBI Energy Tracker" is a low cost device to read out smart energy meters.

## Configuration

Setting up the integration uses standard **OAuth2 with PKCE** via `auth.obi.com`:

1. Go to **Settings** -> **Devices & Services** -> **Add Integration** in Home Assistant.
2. Search for **OBI Energy Tracker**.
3. You will be redirected to the secure OBI login window (`auth.obi.com`).
4. Log in with your OBI account.
5. Home Assistant is granted access without storing your password.

### Multiple Energy Trackers in one account

If your OBI account has more than one Energy Tracker (several bridges, e.g. one per meter), add the integration once per tracker: **Settings** -> **Devices & Services** -> **OBI Energy Tracker** -> **Add hub**, then log in again with the same account. Trackers that are already set up are skipped; if more than one is left, you pick the one this entry is for.

Each entry stays bound to its own sensor, so adding another bridge to the account never switches an existing entry to a different meter. Entries created before this feature keep their entity IDs and history.

Several trackers can also share one bridge; each entry then registers its own bridge device and firmware entity for it.

## API Details

The integration retrieves:

- Meter Reading (`Wh`)
- Feed-In Meter Reading (`Wh`)
- Live Power (see below)
- Battery Level (`%`)
- Online Status
- Connection Strength
- Last Record Received At
- Firmware and Hardware Version
- OTA Status and Progress
- Upload Interval
- Weekly and Monthly Consumption Forecast
- Standby Power (daily, weekly, monthly, yearly)

### Analytics sensors

The backend also serves the forecast and standby figures the heyOBI app shows
under its statistics tab.

`Weekly Consumption Forecast` and `Monthly Consumption Forecast` are the
backend's projection for the current period, in watt-hours. A forecast is
revised in both directions, so these carry `state_class: total` rather than
`total_increasing`.

`Standby Power` is the average power drawn over the last completed day, week,
month or year, in watts - despite the app calling it standby *consumption*.

All six are best-effort: if the analytics endpoints fail, the meter sensors
keep working and only these go unavailable.

### Polling & Backend Efficiency
- **Authentication**: Official OAuth2 via `auth.obi.com` with PKCE; tokens are refreshed automatically.
- **Meter reading**: Fetched every 5 minutes with a 15-minute window (`PT15M`), matching the device upload frequency.
- **Device metadata**: Battery, online status, and connection strength are cached and refreshed every 30 minutes.
- **Identification**: Requests identify as `HomeAssistant-ObiEnergyTracker-Integration`.

### Live mode

The heyOBI app shows a real-time power value, and this integration can do the same. It is a **switch**, not an always-on sensor, because live mode works by lowering the sensor's upload interval from 300 to 2 seconds - and that sensor runs on a battery.

Switch `Live mode` on and the `Live Power` sensor updates every two seconds. Switch it off, let it time out, reload the integration or shut Home Assistant down, and the upload interval goes back to 300 seconds.

Live mode switches itself off after **10 minutes** by default. To change the
timeout, open the **OBI Energy Tracker Sensor** device (not the bridge) under
**Settings → Devices & services → OBI Energy Tracker**. In the device's
**Configuration** section, enter a whole number in **Live mode timeout** (`min`).
Set it to **0** to disable automatic shutoff, for example if the sensor is
powered via USB-C. With 0, the switch still needs to be turned on manually; it has no time limit once on. Avoid this setting on battery power.

Changing the timeout stops any active live session without reloading the
integration. Turn the switch back on to use the new timeout.

## Bruno

Unofficial API collection for the heyOBI backend as used during reverse engineering.

## Branding

The bolt mark at the top of this README is original to this repository
(`docs/images/mark.svg`): a white bolt on an orange rounded square. The same mark
carries the integration's listing in Home Assistant and HACS:
`custom_components/obi_energy_tracker/brand/` holds it as `icon.png` (with
`icon@2x.png`) and next to the *ENERGY TRACKER* wordmark as `logo.png` and
`dark_logo.png`, each with an `@2x` variant for light and dark surfaces.

---

*Disclaimer: This integration is a community project and is not officially affiliated with or endorsed by OBI. For the official integration, see [OBI-Smart-Technologies/energy-tracker-integration-home-assistant](https://github.com/OBI-Smart-Technologies/energy-tracker-integration-home-assistant).*

> [!NOTE]
> ### Official Integration Available
> OBI has released an official Home Assistant integration:
> **[OBI-Smart-Technologies/energy-tracker-integration-home-assistant](https://github.com/OBI-Smart-Technologies/energy-tracker-integration-home-assistant)**
>
> Both integrations use the domain `obi_energy_tracker`. If you want to use the official integration instead, please uninstall this custom repository first.
