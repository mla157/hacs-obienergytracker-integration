"""Data update coordinator for Obi EnergyTracker."""

from __future__ import annotations

import asyncio
import logging
import math
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Any

from homeassistant.components.recorder import get_instance
from homeassistant.components.recorder.models import (
    StatisticData,
    StatisticMeanType,
    StatisticMetaData,
)
from homeassistant.components.recorder.statistics import (
    async_add_external_statistics,
    get_last_statistics,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfEnergy
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util
from homeassistant.util import slugify
from homeassistant.util.hass_dict import HassKey

from .api import STANDBY_INTERVALS, ObiEnergyTrackerAPI
from .const import (
    CONF_LIVE_TIMEOUT_MINUTES,
    CONF_SCOPED_IDS,
    DEFAULT_LIVE_TIMEOUT_MINUTES,
    DOMAIN,
)
from .live import ObiLiveMode

_LOGGER = logging.getLogger(__name__)

SCAN_INTERVAL = timedelta(minutes=5)
DEVICE_INFO_INTERVAL = timedelta(minutes=30)
PRICE_REFRESH_INTERVAL = timedelta(hours=1)
HISTORY_WINDOW = timedelta(days=30)


@dataclass
class _PendingStatistics:
    """Keep enqueued rows until the recorder can confirm their timestamps."""

    metadata: StatisticMetaData
    points: list[StatisticData]
    sent: int = 0
    retry_at: float = 0.0


@dataclass
class _MeterWrites:
    """A config entry reload can overlap uncommitted writes for the same meter."""

    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    pending: dict[str, _PendingStatistics] = field(default_factory=dict)


_METER_WRITES: HassKey[dict[str, _MeterWrites]] = HassKey(f"{DOMAIN}_meter_writes")


def _valid_anchor(row: dict[str, Any]) -> bool:
    """A missing field in an existing row must not reinitialize the series."""
    return (
        all(
            isinstance(row.get(key), (int, float)) and math.isfinite(row[key])
            for key in ("start", "state", "sum")
        )
        and row["start"] % 3600 == 0
    )


def _hourly_readings(
    records: list[dict[str, Any]],
    measure: str,
    now: datetime,
    open_samples: dict[str, tuple[datetime, float | None]],
) -> list[tuple[datetime, float]]:
    """Keep the last actual reading in each completed UTC hour."""
    cutoff = now.replace(minute=0, second=0, microsecond=0)
    latest: dict[datetime, tuple[datetime, float | None]] = {}
    if previous := open_samples.pop(measure, None):
        latest[previous[0].replace(minute=0, second=0, microsecond=0)] = previous
    for record in records:
        if record.get("measure") != measure:
            continue
        try:
            raw = record.get("time") or record.get("recordedAt")
            when = dt_util.parse_datetime(str(raw))
            if isinstance(record.get("value"), bool):
                continue
            value = float(record["value"])
            if (
                when is None
                or when.utcoffset() is None
                or not math.isfinite(value)
                or value < 0
            ):
                continue
            when = when.astimezone(UTC)
        except (KeyError, TypeError, ValueError, OverflowError):
            continue
        if when > now:
            continue
        hour = when.replace(minute=0, second=0, microsecond=0)
        if hour not in latest or when > latest[hour][0]:
            latest[hour] = when, value
        elif when == latest[hour][0] and value != latest[hour][1]:
            # Conflicting values at the same instant have no reliable order.
            latest[hour] = when, None
    # Sparse readings may have left the API's 15-minute window by the next hour.
    if cutoff in latest:
        open_samples[measure] = latest.pop(cutoff)
    return [
        (hour, value)
        for hour, (_, value) in sorted(latest.items())
        if value is not None
    ]


class ObiEnergyTrackerCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Data update coordinator for Obi EnergyTracker."""

    def __init__(
        self,
        hass: HomeAssistant,
        api: ObiEnergyTrackerAPI,
        config_entry: ConfigEntry[ObiEnergyTrackerCoordinator],
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=SCAN_INTERVAL,
            config_entry=config_entry,
        )
        self.api = api
        timeout_minutes = config_entry.options.get(
            CONF_LIVE_TIMEOUT_MINUTES, DEFAULT_LIVE_TIMEOUT_MINUTES
        )
        self.live = ObiLiveMode(hass, api, timeout_minutes * 60)
        self._cached_device: dict[str, Any] | None = None
        self._device_polls_remaining: int = 0
        self._last_price_refresh: datetime | None = None
        self._prices: dict[str, float] = {}
        self._firmware_data: dict[str, Any] | None = None
        self._history_ready = False
        self._open_samples: dict[str, tuple[datetime, float | None]] = {}
        meter = slugify(api.device_id or "sensor")
        writes = hass.data.setdefault(_METER_WRITES, {}).setdefault(
            meter, _MeterWrites()
        )
        self._statistics_lock = writes.lock
        self._pending_stats = writes.pending

    def scoped_unique_id(self, base: str) -> str:
        """Return an entity unique ID, suffixed with the sensor ID if needed.

        Entries created with multi-sensor support carry CONF_SCOPED_IDS; their
        entities get the sensor ID appended so several sensors can coexist.
        Older entries keep the plain IDs and with them their entity history.
        """
        entry = self.config_entry
        if entry is not None and entry.data.get(CONF_SCOPED_IDS):
            return f"{base}_{slugify(self.api.device_id or 'sensor')}"
        return base

    @property
    def sensor_device_info(self) -> DeviceInfo:
        """Return the device info shared by all sensor puck entities."""
        device_info = DeviceInfo(
            identifiers={(DOMAIN, self.api.device_id or "sensor")},
            name="OBI Energy Tracker Sensor",
            manufacturer="OBI",
            model="Energy Tracker Sensor",
        )
        # The bridge device is registered in __init__.py before the platforms
        # load, so the lookup succeeds. If it is missing, e.g. removed by the
        # user, the puck simply stays unlinked instead of failing to register.
        if self.api.bridge_id:
            bridge = dr.async_get(self.hass).async_get_device_by_identifier(
                (DOMAIN, self.api.bridge_id), self.config_entry.entry_id
            )
            if bridge:
                device_info.via_device_id = bridge.id
        return device_info

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch data from API.

        Retrieves:
        - Meter reading (Zählerstand) every poll cycle (5 min)
        - Device info & firmware info every ~30 min
        - Energy tariff / prices every ~1 hour
        - Updates long-term external statistics for the Energy Dashboard
        - Consumption forecast and standby power, both best-effort
        """
        try:
            meter = await self.api.async_get_meter_data()
            _LOGGER.debug("Meter data: %s", meter)
            if self.api.auth_failed:
                # The token refresh was rejected: fail the entry with a
                # re-auth prompt instead of degrading to unknown sensors
                # until the user happens to notice.
                raise ConfigEntryAuthFailed("The OBI session needs re-authentication")

            now = dt_util.utcnow()
            if (
                self._last_price_refresh is None
                or now - self._last_price_refresh >= PRICE_REFRESH_INTERVAL
            ):
                await self._async_refresh_prices()

            # Re-fetch device info and firmware update info when cache expired
            if self._device_polls_remaining <= 0:
                new_device = await self.api.async_get_device_info()
                if new_device is not None:
                    self._cached_device = new_device
                    self._device_polls_remaining = int(
                        DEVICE_INFO_INTERVAL / SCAN_INTERVAL
                    )
                    _LOGGER.debug("Device data refreshed: %s", new_device)
                else:
                    _LOGGER.warning("Could not refresh device info; retaining cached data")

                self._firmware_data = await self.api.async_get_bridge_firmware_update()
                device = self._cached_device
            else:
                device = self._cached_device
                self._device_polls_remaining -= 1

            # The first short poll must not establish a baseline ahead of
            # the background history import, especially on a new installation.
            if self._history_ready and (
                meter or self._open_samples or self._pending_stats
            ):
                await self._async_update_statistics(meter)

            # Analytics are supplementary: the API client returns None on failure
            # so that a missing forecast never takes the meter sensors down.
            forecast = await self.api.async_get_consumption_forecast() or {}

            standby_results = await asyncio.gather(
                *[self.api.async_get_standby_power(interval) for interval in STANDBY_INTERVALS]
            )
            standby = dict(zip(STANDBY_INTERVALS, standby_results))

            return {
                "meter": meter,
                "device": device,
                "firmware": self._firmware_data,
                "prices": self._prices,
                "forecast": forecast,
                "standby": standby,
            }
        except ConfigEntryAuthFailed:
            # Handled natively by DataUpdateCoordinator: marks the entry as
            # needing re-authentication and starts the reauth flow.
            raise
        except Exception as err:
            _LOGGER.error("Failed to update data: %s", err)
            raise UpdateFailed(f"Failed to update data: {err}") from err

    async def _async_refresh_prices(self) -> None:
        """Fetch electricity prices and feed-in compensation from OBI account."""
        response = await self.api.async_get_energy_consumer()
        self._last_price_refresh = dt_util.utcnow()
        if response and isinstance(response, dict):
            # The API wraps the tariff object in an "energyConsumer" key:
            # {"energyConsumer": {"kwhPrice": "31.80", "feedInCompensation": "8.00", ...}}
            consumer = response.get("energyConsumer") or response
            kwh_price_raw = consumer.get("kwhPrice")
            if kwh_price_raw is None:
                kwh_price_raw = consumer.get("kwh_price")
            feed_in_raw = consumer.get("feedInCompensation")
            if feed_in_raw is None:
                feed_in_raw = consumer.get("feed_in_compensation")
            if kwh_price_raw is not None:
                try:
                    # API value is in cent/kWh; convert to €/kWh for statistics.
                    self._prices["consumption"] = float(kwh_price_raw) / 100
                except (ValueError, TypeError):
                    pass
            if feed_in_raw is not None:
                try:
                    # API value is in cent/kWh; convert to €/kWh for statistics.
                    self._prices["feed_in"] = float(feed_in_raw) / 100
                except (ValueError, TypeError):
                    pass
            _LOGGER.debug("Energy prices refreshed: %s", self._prices)

    async def _async_update_statistics(self, meter_data: Any) -> None:
        """Append completed hours without changing previously recorded totals."""
        records = meter_data if isinstance(meter_data, list) else [meter_data]
        records = [r for r in records if isinstance(r, dict)]
        prefix = f"{DOMAIN}:{slugify(self.api.device_id or 'sensor')}"
        async with self._statistics_lock:
            await self._async_check_pending()
            now = dt_util.utcnow()
            for measure, suffix, name in (
                ("energy", "consumption", "OBI Energy Consumption"),
                ("negative_energy", "feed_in", "OBI Energy Feed-in"),
            ):
                readings = _hourly_readings(records, measure, now, self._open_samples)
                if readings:
                    price = (
                        self._prices.get("consumption") if measure == "energy" else None
                    )
                    await self._async_append_meter(
                        f"{prefix}_{suffix}", name, readings, price
                    )
            self._submit_pending()

    async def _async_check_pending(self) -> None:
        """Retry only unconfirmed rows after a poll interval, at their original price."""
        now = asyncio.get_running_loop().time()
        for statistic_id, batch in list(self._pending_stats.items()):
            if now < batch.retry_at:
                continue
            last = await self._async_last_statistic(statistic_id)
            if last is not None:
                if not _valid_anchor(last):
                    _LOGGER.warning("Invalid recorder row for %s", statistic_id)
                    del self._pending_stats[statistic_id]
                    continue
                batch.points = [
                    p for p in batch.points if p["start"].timestamp() > last["start"]
                ]
            if not batch.points:
                del self._pending_stats[statistic_id]
            else:
                batch.sent = 0

    def _submit_pending(self) -> None:
        """Enqueue each new suffix once, even when imports race the recorder."""
        for statistic_id, batch in self._pending_stats.items():
            if batch.sent == len(batch.points):
                continue
            try:
                async_add_external_statistics(
                    self.hass, batch.metadata, batch.points[batch.sent :]
                )
            except (HomeAssistantError, RuntimeError, ValueError):
                _LOGGER.exception("Could not enqueue %s, will retry", statistic_id)
                batch.retry_at = 0.0
                continue
            batch.sent = len(batch.points)
            batch.retry_at = (
                asyncio.get_running_loop().time() + SCAN_INTERVAL.total_seconds()
            )

    async def _async_anchor(self, statistic_id: str) -> dict[str, Any] | None:
        """Continue from the most recent row even before an async write is visible."""
        if batch := self._pending_stats.get(statistic_id):
            row = batch.points[-1]
            return {**row, "start": row["start"].timestamp()}
        return await self._async_last_statistic(statistic_id)

    async def _async_last_statistic(self, statistic_id: str) -> dict[str, Any] | None:
        """Read state and total in the original units, not the display units."""
        rows = await get_instance(self.hass).async_add_executor_job(
            get_last_statistics, self.hass, 1, statistic_id, False, {"state", "sum"}
        )
        return next(iter(rows.get(statistic_id, [])), None)

    async def _async_append_meter(
        self,
        statistic_id: str,
        name: str,
        readings: list[tuple[datetime, float]],
        price: float | None,
    ) -> None:
        """Accumulate meter deltas. A reset establishes a new counter baseline."""
        last = await self._async_anchor(statistic_id)
        if last is not None and not _valid_anchor(last):
            _LOGGER.warning(
                "Missing or invalid meter statistics, skipping %s", statistic_id
            )
            return
        stamp = last["start"] if last else None
        previous = last["state"] if last else None
        total = last["sum"] if last else 0.0
        points: list[StatisticData] = []
        for start, value in readings:
            if stamp is not None and start.timestamp() <= stamp:
                continue
            delta = 0.0 if previous is None else max(0.0, value - previous)
            if not math.isfinite(total + delta):
                _LOGGER.warning("Invalid running total for %s", statistic_id)
                break
            total += delta
            points.append(StatisticData(start=start, state=value, sum=total))
            previous = value

        if points:
            self._stage_statistics(statistic_id, name, points, UnitOfEnergy.WATT_HOUR)
        if price is not None and math.isfinite(price):
            await self._async_append_costs(statistic_id, last, points, price)

    async def _async_append_costs(
        self,
        meter_id: str,
        last: dict[str, Any] | None,
        points: list[StatisticData],
        price: float,
    ) -> None:
        """Charge newly measured usage, preserving the previous tariff's totals."""
        cost_id = f"{meter_id}_cost"
        cost = await self._async_anchor(cost_id)
        if cost is not None and not _valid_anchor(cost):
            _LOGGER.warning("Invalid recorder row for %s", cost_id)
            return

        # Recorder commits consumption and cost separately. When costs lag,
        # prefer stored Wh sums over potentially revised readings from the API.
        sums = {p["start"].timestamp(): p["sum"] for p in points}
        if last:
            sums[last["start"]] = last["sum"]
        if (
            last
            and cost
            and 0 < last["start"] - cost["start"] <= HISTORY_WINDOW.total_seconds()
        ):
            count = 1 + int((last["start"] - cost["start"]) // 3600)
            rows = await get_instance(self.hass).async_add_executor_job(
                get_last_statistics, self.hass, count, meter_id, False, {"state", "sum"}
            )
            history = {}
            if batch := self._pending_stats.get(meter_id):
                history.update({p["start"].timestamp(): p["sum"] for p in batch.points})
            history.update(
                {
                    r["start"]: r["sum"]
                    for r in rows.get(meter_id, [])
                    if _valid_anchor(r)
                }
            )
            if cost["start"] in history:
                sums.update(history)

        amount = cost["state"] if cost else 0.0
        total = cost["sum"] if cost else 0.0
        previous = sums.get(cost["start"]) if cost else None
        costs: list[StatisticData] = []
        for stamp, value in sorted(sums.items()):
            if cost and stamp <= cost["start"]:
                continue
            if previous is None:
                if cost:
                    # An untraceable interval cannot be priced reliably.
                    previous = value
                    continue
                # Preserve the initial absolute cost state used by existing series.
                state = last["state"] if last else points[0]["state"]
                amount = state / 1000 * price
            else:
                charge = max(0.0, value - previous) / 1000 * price
                amount += charge
                total += charge
            if not math.isfinite(amount) or not math.isfinite(total):
                _LOGGER.warning("Invalid running cost for %s", cost_id)
                break
            costs.append(
                StatisticData(
                    start=datetime.fromtimestamp(stamp, UTC), state=amount, sum=total
                )
            )
            previous = value

        if costs:
            self._stage_statistics(cost_id, "OBI Energy Consumption Cost", costs, "EUR")

    def _stage_statistics(
        self, statistic_id: str, name: str, points: list[StatisticData], unit: str
    ) -> None:
        """Retain the original values for a retry if the recorder is delayed."""
        if batch := self._pending_stats.get(statistic_id):
            batch.points.extend(points)
            return
        self._pending_stats[statistic_id] = _PendingStatistics(
            StatisticMetaData(
                mean_type=StatisticMeanType.NONE,
                has_sum=True,
                unit_class="energy" if unit == UnitOfEnergy.WATT_HOUR else None,
                name=name,
                source=DOMAIN,
                statistic_id=statistic_id,
                unit_of_measurement=unit,
            ),
            points,
        )

    async def async_import_history(self) -> None:
        """Establish history before processing the first short polling window."""
        try:
            history = await self.api.async_get_meter_data(window=HISTORY_WINDOW)
            recent = (self.data or {}).get("meter")
            records = []
            for batch in (history, recent):
                if batch:
                    records.extend(batch if isinstance(batch, list) else [batch])
            if records:
                await self._async_update_statistics(records)
        except Exception:
            _LOGGER.exception("Could not import historical statistics")
        finally:
            self._history_ready = True
