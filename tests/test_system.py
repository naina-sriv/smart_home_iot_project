import json
import os
import re
import tempfile
import unittest
import pandas as pd
from smarthome.bus import InMemoryBus, topic_matches
from smarthome.pipeline import run
from smarthome.telegram_alert import TelegramNotifier

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "data", "dataset.csv")


class TestBus(unittest.TestCase):
    def test_IT01_topic_wildcards(self):
        """MQTT '+' and '#' wildcards match like a real broker."""
        self.assertTrue(topic_matches("smarthome/+/+/telemetry", "smarthome/hall/D1/telemetry"))
        self.assertTrue(topic_matches("smarthome/#", "smarthome/hall/D1/telemetry"))
        self.assertFalse(topic_matches("smarthome/+/telemetry", "smarthome/hall/D1/telemetry"))

    def test_IT02_publish_subscribe(self):
        """A subscriber receives only messages that match its filter."""
        bus, got = InMemoryBus(), []
        bus.subscribe("a/+", lambda t, p: got.append(p))
        bus.publish("a/x", "1")
        bus.publish("b/x", "2")
        self.assertEqual(got, ["1"])


class TestPipeline(unittest.TestCase):
    def test_ST01_all_rows_processed(self):
        """All 500 dataset rows flow through publisher -> bus -> edge -> DB."""
        s = run(CSV)
        self.assertEqual(s["processed"], 500)
        self.assertEqual(s["store"].count("readings"), 500)

    def test_ST02_no_false_faults_on_clean_data(self):
        """The unmodified dataset produces zero sensor-fault flags."""
        self.assertEqual(run(CSV)["faults"], 0)

    def test_ST03_alerts_persisted(self):
        """Alert events stored in SQLite equal alerts + faults counted."""
        s = run(CSV)
        self.assertEqual(s["store"].count("alerts"), s["threshold_alerts"] + s["faults"])

    def test_ST04_db_file_persistence(self):
        """Results are written to an on-disk SQLite file."""
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "t.db")
            run(CSV, db_path=p, limit=50)
            self.assertTrue(os.path.getsize(p) > 0)

    def test_ST05_per_record_latency(self):
        """Mean edge-processing latency stays below 5 ms per record."""
        self.assertLess(run(CSV)["mean_latency_ms"], 5)


class TestTelegram(unittest.TestCase):
    def _r(self, ts, codes):
        return dict(timestamp=ts, room="hall", device_id="D1", temperature_C=29.0,
                    humidity_pct=60.0, alerts=codes, faults=[])

    def test_ST06_dry_run_without_token(self):
        """Without credentials the notifier runs in dry-run mode."""
        n = TelegramNotifier(token=None, chat_id=None)
        self.assertTrue(n.dry_run or os.getenv("TELEGRAM_BOT_TOKEN"))

    def test_ST07_cooldown_suppresses_repeats(self):
        """Same alert type within the cooldown window is sent once."""
        sent = []
        n = TelegramNotifier(token="x", chat_id="y", cooldown_min=60, sender=sent.append)
        n.notify(self._r("2024-01-01 10:00:00", ["TEMP_HIGH"]))
        n.notify(self._r("2024-01-01 10:30:00", ["TEMP_HIGH"]))
        n.notify(self._r("2024-01-01 11:00:00", ["TEMP_HIGH"]))
        self.assertEqual(len(sent), 2)

    def test_ST08_different_types_not_suppressed(self):
        """Different alert types are sent independently."""
        sent = []
        n = TelegramNotifier(token="x", chat_id="y", sender=sent.append)
        n.notify(self._r("2024-01-01 10:00:00", ["TEMP_HIGH", "HUM_HIGH"]))
        self.assertEqual(len(sent), 2)


class TestSecurity(unittest.TestCase):
    def test_ST09_no_hardcoded_credentials(self):
        """No Telegram-token-like strings or password literals in source."""
        pat = re.compile(r"\d{8,10}:[A-Za-z0-9_-]{30,}|password\s*=\s*['\"][^'\"]+['\"]", re.I)
        for folder in ("smarthome", "dashboard", "firmware"):
            for fn in os.listdir(os.path.join(ROOT, folder)):
                if fn.endswith(".py"):
                    txt = open(os.path.join(ROOT, folder, fn)).read()
                    self.assertIsNone(pat.search(txt), f"{folder}/{fn}")

    def test_ST10_dataset_schema(self):
        """Dataset has the 8 documented columns and no nulls."""
        df = pd.read_csv(CSV)
        self.assertEqual(list(df.columns), ["timestamp", "device_id", "sensor_type", "room",
                                            "temperature_C", "humidity_pct", "value", "alert_flag"])
        self.assertEqual(int(df.isna().sum().sum()), 0)


if __name__ == "__main__":
    unittest.main()
