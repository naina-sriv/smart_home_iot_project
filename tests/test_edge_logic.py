import math
import unittest
from smarthome.edge_logic import EdgeProcessor


def rec(t=22.0, h=55.0, v=0.5, ts="2024-01-01 00:00:00"):
    return dict(timestamp=ts, device_id="D000", sensor_type="door_sensor",
                room="hall", temperature_C=t, humidity_pct=h, value=v)


class TestThresholds(unittest.TestCase):
    def test_UT01_normal_reading_no_alert(self):
        """Normal reading (22C/55%) raises no alert."""
        r = EdgeProcessor().process(rec())
        self.assertEqual(r["alert_flag"], 0)

    def test_UT02_high_temperature_alert(self):
        """Temperature 29C raises TEMP_HIGH."""
        self.assertIn("TEMP_HIGH", EdgeProcessor().process(rec(t=29.0))["alerts"])

    def test_UT03_low_temperature_alert(self):
        """Temperature 15C raises TEMP_LOW."""
        self.assertIn("TEMP_LOW", EdgeProcessor().process(rec(t=15.0))["alerts"])

    def test_UT04_high_humidity_alert(self):
        """Humidity 70% raises HUM_HIGH."""
        self.assertIn("HUM_HIGH", EdgeProcessor().process(rec(h=70.0))["alerts"])

    def test_UT05_low_humidity_alert(self):
        """Humidity 38% raises HUM_LOW."""
        self.assertIn("HUM_LOW", EdgeProcessor().process(rec(h=38.0))["alerts"])

    def test_UT06_boundary_is_not_alert(self):
        """Exactly 28.0C / 68% (the limit itself) does not alert."""
        self.assertEqual(EdgeProcessor().process(rec(t=28.0, h=68.0))["alert_flag"], 0)


class TestFaults(unittest.TestCase):
    def test_UT07_nan_temperature_is_fault(self):
        """NaN temperature raises TEMP_INVALID and no threshold alert."""
        r = EdgeProcessor().process(rec(t=math.nan))
        self.assertIn("TEMP_INVALID", r["faults"])
        self.assertEqual(r["alerts"], [])

    def test_UT08_out_of_range_humidity(self):
        """Humidity 120% raises HUM_INVALID."""
        self.assertIn("HUM_INVALID", EdgeProcessor().process(rec(h=120.0))["faults"])

    def test_UT09_value_out_of_range(self):
        """Activity value 1.7 (outside 0..1) raises VALUE_INVALID."""
        self.assertIn("VALUE_INVALID", EdgeProcessor().process(rec(v=1.7))["faults"])

    def test_UT10_temperature_spike(self):
        """A +10C jump over the moving average raises TEMP_SPIKE."""
        ep = EdgeProcessor()
        for i in range(3):
            ep.process(rec(t=22.0 + i * 0.1))
        self.assertIn("TEMP_SPIKE", ep.process(rec(t=33.0))["faults"])

    def test_UT11_spike_not_added_to_average(self):
        """A rejected spike does not pollute the moving average."""
        ep = EdgeProcessor()
        for i in range(3):
            ep.process(rec(t=22.0))
        r = ep.process(rec(t=40.0))
        self.assertAlmostEqual(r["temp_avg"], 22.0, places=1)

    def test_UT12_stuck_sensor(self):
        """6 identical consecutive temperatures raise TEMP_STUCK."""
        ep = EdgeProcessor()
        last = None
        for _ in range(6):
            last = ep.process(rec(t=22.5))
        self.assertIn("TEMP_STUCK", last["faults"])

    def test_UT13_persistent_shift_accepted(self):
        """A real persistent shift is accepted as new baseline after 3 rejects."""
        ep = EdgeProcessor()
        for i in range(3):
            ep.process(rec(t=20.0 + i * 0.1, h=55.0 + i))
        out = [ep.process(rec(t=30.0 + i * 0.1, h=58.0 + i)) for i in range(4)]
        self.assertEqual(out[-1]["faults"], [])


class TestRecovery(unittest.TestCase):
    def test_UT15_recovery_after_stuck_no_false_spike(self):
        """First valid reading after a stuck episode is not flagged as a spike."""
        ep = EdgeProcessor()
        for i in range(6):
            ep.process(rec(t=23.4, h=55.0 + i))
        r = ep.process(rec(t=18.3, h=48.0))
        self.assertEqual(r["faults"], [])


class TestAverage(unittest.TestCase):
    def test_UT14_moving_average_window(self):
        """3-point moving average of 20,22,24 is 22."""
        ep = EdgeProcessor()
        for t in (20.0, 22.0, 24.0):
            r = ep.process(rec(t=t))
        self.assertAlmostEqual(r["temp_avg"], 22.0)


if __name__ == "__main__":
    unittest.main()
