"""Synthetic statistics regressions; run with a real Home Assistant installation."""

import asyncio
import unittest
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from homeassistant.components.recorder.models import StatisticData, StatisticMetaData
from homeassistant.core import HomeAssistant

from custom_components.obi_energy_tracker import coordinator as module


def sample(hour, value, measure="energy", *, minute=0):
    """Return an artificial cumulative Wh reading, without account data."""
    return {
        "time": f"2025-01-01T{hour:02}:{minute:02}:00+00:00",
        "value": value,
        "measure": measure,
    }


class StatisticsTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.persisted = {}
        self.writes = []
        self.fail_next_write = False
        self.now = datetime(2026, 1, 3, 12, 30, tzinfo=UTC)
        self.hass = MagicMock(spec=HomeAssistant)
        self.hass.data = {}
        self.enterContext(patch.object(module, "get_instance", return_value=self))
        self.enterContext(
            patch.object(
                module, "async_add_external_statistics", side_effect=self.enqueue
            )
        )
        self.enterContext(
            patch.object(module.dt_util, "utcnow", side_effect=lambda: self.now)
        )
        self.coordinator = self.make_coordinator()

    def make_coordinator(self, device_id="synthetic_meter"):
        api = SimpleNamespace(device_id=device_id, auth_failed=False)
        return module.ObiEnergyTrackerCoordinator(self.hass, api, MagicMock(options={}))

    async def async_add_executor_job(
        self, function, hass, count, statistic_id, convert, types
    ):
        self.assertIs(function, module.get_last_statistics)
        self.assertIs(hass, self.hass)
        self.assertGreaterEqual(count, 1)
        self.assertFalse(convert, "Read the stored meter units")
        self.assertTrue({"state", "sum"}.issubset(types))
        await asyncio.sleep(0)  # Make concurrent coordinator calls interleave.
        rows = self.persisted.get(statistic_id, [])
        return {statistic_id: list(reversed(rows[-count:]))} if rows else {}

    def enqueue(self, hass, metadata: StatisticMetaData, rows: list[StatisticData]):
        self.assertIs(hass, self.hass)
        if self.fail_next_write:
            self.fail_next_write = False
            raise RuntimeError("Synthetic recorder enqueue failure")
        self.assertTrue(metadata["has_sum"])
        self.assertTrue(
            all(row["start"].utcoffset().total_seconds() == 0 for row in rows)
        )
        self.writes.append((metadata["statistic_id"], [dict(row) for row in rows]))

    def flush(self):
        """Expose queued writes only when explicitly requested by the test."""
        for statistic_id, rows in self.writes:
            self.persisted[statistic_id] = [
                {**row, "start": row["start"].timestamp()} for row in rows
            ]

    def rows(self, suffix="consumption"):
        statistic_id = f"obi_energy_tracker:synthetic_meter_{suffix}"
        return [row for key, rows in self.writes if key == statistic_id for row in rows]

    def assert_sums(self, expected, suffix="consumption"):
        actual = self.rows(suffix)
        self.assertEqual(len(actual), len(expected))
        for row, value in zip(actual, expected):
            self.assertAlmostEqual(row["sum"], value)

    async def test_first_import_and_overlapping_history_survive_restart(self):
        batch = [sample(0, 1000), sample(1, 1100), sample(2, 1250)]
        await self.coordinator._async_update_statistics(batch)
        self.assert_sums([0, 100, 250])
        self.assertEqual([row["state"] for row in self.rows()], [1000, 1100, 1250])
        await self.coordinator._async_update_statistics(batch)
        self.assert_sums([0, 100, 250])  # Queued writes are not yet visible.
        self.flush()
        self.hass.data = {}  # A cold start has no shared in-memory state.
        self.coordinator = self.make_coordinator()
        await self.coordinator._async_update_statistics(batch + [sample(3, 1300)])
        await self.coordinator._async_update_statistics(batch + [sample(3, 1300)])
        self.assert_sums([0, 100, 250, 300])

    async def test_one_new_hour_preserves_recorder_offset(self):
        self.persisted["obi_energy_tracker:synthetic_meter_consumption"] = [
            {
                "start": datetime(2025, 1, 1, tzinfo=UTC).timestamp(),
                "state": 1000,
                "sum": 4200,
            }
        ]
        await self.coordinator._async_update_statistics([sample(1, 1150)])
        self.assert_sums([4350])

    async def test_concurrent_calls_are_idempotent_before_recorder_flush(self):
        batch = [sample(0, 1000), sample(1, 1100)]
        await asyncio.gather(
            *(self.coordinator._async_update_statistics(batch) for _ in range(3))
        )
        self.assert_sums([0, 100])

    async def test_offset_timestamps_follow_utc_order_across_dst(self):
        batch = [
            {"time": "2025-10-26T02:10:00+01:00", "value": 1300, "measure": "energy"},
            {"time": "2025-10-26T02:50:00+02:00", "value": 1200, "measure": "energy"},
            {"time": "2025-10-26T01:10:00+02:00", "value": 1000, "measure": "energy"},
            {"time": "2025-10-26T02:10:00+02:00", "value": 1100, "measure": "energy"},
        ]
        await self.coordinator._async_update_statistics(batch)
        self.assert_sums([0, 200, 300])
        self.assertEqual(
            [r["start"].isoformat() for r in self.rows()],
            [
                "2025-10-25T23:00:00+00:00",
                "2025-10-26T00:00:00+00:00",
                "2025-10-26T01:00:00+00:00",
            ],
        )

    async def test_missing_hours_and_feed_in_are_not_fabricated(self):
        await self.coordinator._async_update_statistics(
            [sample(0, 1000), sample(4, 1400)]
        )
        self.assert_sums([0, 400])
        self.assertEqual([row["start"].hour for row in self.rows()], [0, 4])
        self.assertEqual(self.rows("feed_in"), [])

    async def test_negative_energy_can_be_imported_without_consumption(self):
        await self.coordinator._async_update_statistics(
            [sample(0, 500, "negative_energy"), sample(1, 600, "negative_energy")]
        )
        self.assert_sums([0, 100], "feed_in")
        self.assertEqual(self.rows(), [])

    async def test_current_hour_waits_until_closed(self):
        self.now = datetime(2025, 1, 1, 12, 30, tzinfo=UTC)
        await self.coordinator._async_update_statistics([sample(12, 1000)])
        self.assertEqual(self.writes, [])
        self.now = datetime(2025, 1, 1, 13, 30, tzinfo=UTC)
        await self.coordinator._async_update_statistics(
            [sample(12, 1050, minute=55), sample(13, 1100)]
        )
        self.assert_sums([0])
        self.assertEqual(self.rows()[0]["state"], 1050)
        self.assertEqual(self.rows()[0]["start"].hour, 12)

    async def test_tariff_change_prices_only_new_energy(self):
        self.coordinator._prices = {"consumption": 0.30}
        await self.coordinator._async_update_statistics(
            [sample(0, 1000), sample(1, 1100)]
        )
        self.coordinator._prices["consumption"] = 0.40
        await self.coordinator._async_update_statistics(
            [sample(0, 1000), sample(1, 1100), sample(2, 1200)]
        )
        self.assert_sums([0, 100, 200])
        self.assert_sums([0, 0.03, 0.07], "consumption_cost")

    async def test_meter_reset_holds_sum_then_continues(self):
        await self.coordinator._async_update_statistics(
            [sample(0, 1000), sample(1, 1100)]
        )
        await self.coordinator._async_update_statistics([sample(2, 50)])
        await self.coordinator._async_update_statistics([sample(3, 90)])
        self.assert_sums([0, 100, 100, 140])

    async def test_enqueue_failure_can_be_retried(self):
        batch = [sample(0, 1000), sample(1, 1100)]
        self.fail_next_write = True
        with self.assertLogs(module.__name__, level="ERROR"):
            await self.coordinator._async_update_statistics(batch)
        self.assertEqual(self.writes, [])
        await self.coordinator._async_update_statistics([])
        self.assert_sums([0, 100])

    async def test_real_first_poll_leaves_room_for_history(self):
        coordinator = self.coordinator
        api = coordinator.api
        api.async_get_meter_data = AsyncMock(
            side_effect=[
                [sample(2, 1300)],
                [sample(0, 1000), sample(1, 1200)],
                [sample(3, 1400)],
            ]
        )
        api.async_get_energy_consumer = AsyncMock(return_value=None)
        api.async_get_device_info = AsyncMock(return_value={})
        api.async_get_bridge_firmware_update = AsyncMock(return_value=None)
        api.async_get_consumption_forecast = AsyncMock(return_value=None)
        api.async_get_standby_power = AsyncMock(return_value=None)
        coordinator.data = await coordinator._async_update_data()
        self.assertEqual(self.writes, [])
        await coordinator.async_import_history()
        api.async_get_meter_data.assert_awaited_with(window=timedelta(days=30))
        self.assert_sums([0, 200, 300])
        await coordinator._async_update_data()
        self.assert_sums([0, 200, 300, 400])

    async def test_missing_history_still_uses_first_poll(self):
        self.coordinator.api.async_get_meter_data = AsyncMock(return_value=None)
        self.coordinator.data = {"meter": sample(0, 1000)}
        await self.coordinator.async_import_history()
        self.assertTrue(self.coordinator._history_ready)
        self.assert_sums([0])

    async def test_sparse_reading_outlives_the_short_poll_window(self):
        self.now = datetime(2025, 1, 1, 12, 15, tzinfo=UTC)
        await self.coordinator._async_update_statistics([sample(12, 1000)])
        self.now += timedelta(hours=1)
        await self.coordinator._async_update_statistics([])
        self.assert_sums([0])
        self.assertEqual(self.rows()[0]["start"].hour, 12)

    async def test_conflicts_and_invalid_readings_do_not_poison_other_hours(self):
        batch = [
            sample(0, 1000),
            sample(1, 1100),
            sample(1, 1150),
            sample(2, "NaN"),
            sample(3, float("inf")),
            sample(4, -1),
            sample(5, True),
            {**sample(6, 5000), "time": "2025-01-01T06:00:00"},
            {**sample(7, 6000), "time": "2099-01-01T07:00:00Z"},
            {
                "recordedAt": "2025-01-01T08:13:00Z",
                "measure": "energy",
                "value": "1200",
            },
        ]
        await self.coordinator._async_update_statistics(batch)
        self.assert_sums([0, 200])
        self.assertEqual([row["start"].hour for row in self.rows()], [0, 8])

    async def test_invalid_existing_anchor_does_not_restart_the_series(self):
        self.persisted["obi_energy_tracker:synthetic_meter_consumption"] = [
            {"start": 0.0, "state": None, "sum": 4200}
        ]
        with self.assertLogs(module.__name__, level="WARNING"):
            await self.coordinator._async_update_statistics([sample(1, 1100)])
        self.assertEqual(self.writes, [])

    async def test_unconfirmed_cost_retries_without_repricing_or_rewriting_energy(self):
        self.coordinator._prices = {"consumption": 0.3}
        await self.coordinator._async_update_statistics(
            [sample(0, 1000), sample(1, 1100)]
        )
        self.flush()
        self.persisted.pop("obi_energy_tracker:synthetic_meter_consumption_cost")
        self.writes.clear()
        for batch in self.coordinator._pending_stats.values():
            batch.retry_at = 0
        self.coordinator._prices["consumption"] = 0.2
        await self.coordinator._async_update_statistics([sample(2, 1200)])
        self.assert_sums([200])
        self.assert_sums([0, 0.03, 0.05], "consumption_cost")

    async def test_reload_before_flush_shares_pending_hours_and_tariffs(self):
        self.coordinator._prices["consumption"] = 0.3
        await self.coordinator._async_update_statistics(
            [sample(0, 1000), sample(1, 1100)]
        )
        reloaded = self.make_coordinator()
        reloaded._prices["consumption"] = 0.2
        await reloaded._async_update_statistics([sample(1, 1100), sample(2, 1200)])
        self.assert_sums([0, 100, 200])
        self.assert_sums([0, 0.03, 0.05], "consumption_cost")

    async def test_cost_catches_up_from_recorded_usage_after_restart(self):
        self.coordinator._prices["consumption"] = 0.3
        await self.coordinator._async_update_statistics(
            [sample(0, 1000), sample(1, 1100)]
        )
        self.flush()
        self.persisted["obi_energy_tracker:synthetic_meter_consumption_cost"].pop()
        self.writes.clear()
        self.hass.data = {}
        reloaded = self.make_coordinator()
        reloaded._prices["consumption"] = 0.3
        # The window lacks the cost anchor and disagrees with stored hour 1.
        await reloaded._async_update_statistics([sample(1, 1150), sample(2, 1200)])
        self.assert_sums([200])
        self.assert_sums([0.03, 0.06], "consumption_cost")
        self.assertEqual(
            [r["start"].hour for r in self.rows("consumption_cost")], [1, 2]
        )

    async def test_unmatched_cost_anchor_does_not_estimate_past_usage(self):
        stamp = datetime(2025, 1, 1, tzinfo=UTC).timestamp()
        self.persisted["obi_energy_tracker:synthetic_meter_consumption_cost"] = [
            {"start": stamp, "state": 1.50, "sum": 0.21}
        ]
        self.persisted["obi_energy_tracker:synthetic_meter_consumption"] = [
            {"start": stamp + 3600, "state": 1100, "sum": 100},
            {"start": stamp + 7200, "state": 1200, "sum": 200},
        ]
        self.coordinator._prices["consumption"] = 0.3
        await self.coordinator._async_update_statistics([sample(3, 1300)])
        self.assert_sums([300])
        self.assert_sums([0.24], "consumption_cost")
        self.assertEqual(self.rows("consumption_cost")[0]["start"].hour, 3)

    async def test_meter_states_are_isolated_across_devices(self):
        other = self.make_coordinator("second_meter")
        await self.coordinator._async_update_statistics([sample(0, 1000)])
        await other._async_update_statistics([sample(0, 5000)])
        self.assertEqual(len(self.writes), 2)
        self.assertNotEqual(self.writes[0][0], self.writes[1][0])
        self.assertEqual([rows[0]["sum"] for _, rows in self.writes], [0, 0])


if __name__ == "__main__":
    unittest.main()
