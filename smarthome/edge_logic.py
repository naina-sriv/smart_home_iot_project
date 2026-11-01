"""Edge-side logic: validation, moving average, threshold alerts, fault detection.

The same rules are implemented in firmware/main.py for the ESP32 so behaviour
is identical on-device and in simulation.
"""
import math
from collections import deque
from .config import DEFAULT


def _bad(x):
    return x is None or (isinstance(x, float) and math.isnan(x))


class Channel:
    """Tracks one measurement stream (temperature or humidity)."""

    def __init__(self, name, rng, spike, window, stuck_n):
        self.name, self.rng, self.spike, self.stuck_n = name, rng, spike, stuck_n
        self.win = deque(maxlen=window)
        self.last_raw = None
        self.same = 0
        self.reject = 0

    @property
    def avg(self):
        return round(sum(self.win) / len(self.win), 2) if self.win else None

    def check(self, x):
        """Return (is_valid, fault_code_or_None)."""
        if _bad(x) or not (self.rng[0] <= x <= self.rng[1]):
            return False, f"{self.name}_INVALID"
        if self.last_raw is not None and x == self.last_raw:
            self.same += 1
        else:
            self.same = 0
        self.last_raw = x
        if self.same >= self.stuck_n - 1:
            self.win.clear()              # flat-line data is untrustworthy: re-baseline on recovery
            return False, f"{self.name}_STUCK"
        if self.win and abs(x - sum(self.win) / len(self.win)) > self.spike:
            self.reject += 1
            if self.reject >= 3:          # persistent shift: accept as new baseline
                self.win.clear()
                self.win.append(x)
                self.reject = 0
                return True, None
            return False, f"{self.name}_SPIKE"
        self.reject = 0
        self.win.append(x)
        return True, None


class EdgeProcessor:
    def __init__(self, cfg=DEFAULT):
        self.cfg = cfg
        self.t = Channel("TEMP", cfg.temp_range, cfg.temp_spike_delta, cfg.window, cfg.stuck_n)
        self.h = Channel("HUM", cfg.hum_range, cfg.hum_spike_delta, cfg.window, cfg.stuck_n)

    def process(self, rec):
        c = self.cfg
        alerts, faults = [], []
        t, h, v = rec.get("temperature_C"), rec.get("humidity_pct"), rec.get("value")

        t_ok, t_fault = self.t.check(t)
        h_ok, h_fault = self.h.check(h)
        faults += [f for f in (t_fault, h_fault) if f]
        if _bad(v) or not (c.value_range[0] <= v <= c.value_range[1]):
            faults.append("VALUE_INVALID")

        if t_ok:
            if t > c.temp_high:
                alerts.append("TEMP_HIGH")
            elif t < c.temp_low:
                alerts.append("TEMP_LOW")
        if h_ok:
            if h > c.hum_high:
                alerts.append("HUM_HIGH")
            elif h < c.hum_low:
                alerts.append("HUM_LOW")

        out = dict(rec)
        out.update(
            temp_avg=self.t.avg,
            hum_avg=self.h.avg,
            alerts=alerts,
            faults=faults,
            alert_codes=";".join(alerts + faults),
            alert_flag=int(bool(alerts or faults)),
        )
        return out
