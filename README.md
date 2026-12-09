# "OBI Energy Tracker" - HACS Integration

This integration allows you to monitor your **OBI Energy Tracker** device directly within Home Assistant. The OBI Energy Tracker is a cost-effective solution for reading smart energy meters, typically accessed via the heyOBI smartphone application.

## Installation

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=mla157&repository=hacs-obienergytracker-integration&category=integration)

Or add it manually via a custom repository in HACS: https://www.hacs.xyz/docs/faq/custom_repositories/

Once installed, restart Home Assistant and then add the integration:

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=obi_energy_tracker)

## OBI Energy Tracker

<img src="https://bilder.obi.de/d9c6b340-b37f-48fd-92f2-72114bad03ad/prZZK/image.jpeg" width="200" alt="Energy Tracker Device">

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
powered via USB-C. With 0, the switch still needs to be turned on manually;
it has no time limit once on. Avoid this setting on battery power.

Changing the timeout stops any active live session without reloading the
integration. Turn the switch back on to use the new timeout.

## Bruno

Unofficial API collection for the heyOBI backend as used during reverse engineering.

---

*Disclaimer: This integration is a community project and is not officially affiliated with or endorsed by OBI. For the official integration, see [OBI-Smart-Technologies/energy-tracker-integration-home-assistant](https://github.com/OBI-Smart-Technologies/energy-tracker-integration-home-assistant).*

> [!NOTE]
> ### Official Integration Available
> OBI has released an official Home Assistant integration:
> **[OBI-Smart-Technologies/energy-tracker-integration-home-assistant](https://github.com/OBI-Smart-Technologies/energy-tracker-integration-home-assistant)**
>
> Both integrations use the domain `obi_energy_tracker`. If you want to use the official integration instead, please uninstall this custom repository first.
