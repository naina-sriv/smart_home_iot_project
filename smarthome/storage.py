"""SQLite persistence for processed readings and alert events."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS readings(
  timestamp TEXT, device_id TEXT, sensor_type TEXT, room TEXT,
  temperature_C REAL, humidity_pct REAL, value REAL,
  temp_avg REAL, hum_avg REAL, alert_flag INTEGER, alert_codes TEXT);
CREATE TABLE IF NOT EXISTS alerts(
  timestamp TEXT, room TEXT, device_id TEXT, code TEXT, kind TEXT,
  temperature_C REAL, humidity_pct REAL);
"""


class Store:
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path)
        self.db.executescript(SCHEMA)

    def save(self, r):
        self.db.execute(
            "INSERT INTO readings VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (r["timestamp"], r["device_id"], r["sensor_type"], r["room"],
             r["temperature_C"], r["humidity_pct"], r["value"],
             r["temp_avg"], r["hum_avg"], r["alert_flag"], r["alert_codes"]))
        for code in r["alerts"]:
            self._alert(r, code, "THRESHOLD")
        for code in r["faults"]:
            self._alert(r, code, "FAULT")

    def _alert(self, r, code, kind):
        self.db.execute("INSERT INTO alerts VALUES (?,?,?,?,?,?,?)",
                        (r["timestamp"], r["room"], r["device_id"], code, kind,
                         r["temperature_C"], r["humidity_pct"]))

    def count(self, table):
        return self.db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

    def commit(self):
        self.db.commit()
