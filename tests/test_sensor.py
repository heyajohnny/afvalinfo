"""Tests for Afvalinfo sensor state semantics."""

import asyncio
import sys
import types
import unittest

try:
    import babel.dates  # noqa: F401
except ImportError:
    babel = types.ModuleType("babel")
    babel_dates = types.ModuleType("babel.dates")
    babel_dates.format_date = lambda *args, **kwargs: None
    babel.dates = babel_dates
    sys.modules["babel"] = babel
    sys.modules["babel.dates"] = babel_dates

from custom_components.afvalinfo.const.const import ATTR_ERROR, ATTR_LAST_UPDATE
from custom_components.afvalinfo.sensor import AfvalinfoSensor


class FakeData:
    def __init__(self, data, *, available=True, error=None):
        self.data = data
        self.available = available
        self.last_error = error

    async def async_update(self):
        return None


class AfvalinfoSensorTests(unittest.TestCase):
    def run_async(self, coroutine):
        return asyncio.run(coroutine)

    def create_sensor(self, data, sensor_type="kerstboom"):
        return AfvalinfoSensor(
            data,
            sensor_type,
            "%d-%m-%Y",
            "nl",
            "home",
            True,
        )

    def test_empty_future_schedule_is_available_without_error(self):
        sensor = self.create_sensor(FakeData([{"gft": "2026-11-02"}]))

        self.run_async(sensor.async_update())

        self.assertTrue(sensor.available)
        self.assertIsNone(sensor.state)
        self.assertFalse(sensor.extra_state_attributes[ATTR_ERROR])
        self.assertIsNotNone(sensor.extra_state_attributes[ATTR_LAST_UPDATE])
        self.assertEqual(sensor._whole_year_dates, [])

    def test_provider_failure_preserves_last_entity_state(self):
        data = FakeData(
            [{"gft": "2026-11-02"}],
            available=False,
            error="provider timed out",
        )
        sensor = self.create_sensor(data, "gft")
        sensor._state = "30-10-2026"
        sensor._year_month_day_date = "2026-10-30"

        self.run_async(sensor.async_update())

        self.assertFalse(sensor.available)
        self.assertEqual(sensor.state, "30-10-2026")
        self.assertEqual(sensor._year_month_day_date, "2026-10-30")
        self.assertEqual(
            sensor.extra_state_attributes[ATTR_ERROR], "provider timed out"
        )


if __name__ == "__main__":
    unittest.main()
