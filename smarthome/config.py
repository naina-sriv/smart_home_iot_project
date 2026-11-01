"""Central configuration. Thresholds are defaults; no credentials live here."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    # --- alert thresholds (comfort / safety limits for a home) ---
    temp_high: float = 28.0
    temp_low: float = 16.0
    hum_high: float = 68.0
    hum_low: float = 40.0
    # --- edge processing ---
    window: int = 3                 # moving-average window (readings)
    temp_spike_delta: float = 5.0   # deg C jump vs moving average => spike fault
    hum_spike_delta: float = 15.0   # % jump vs moving average => spike fault
    stuck_n: int = 6                # identical consecutive readings => stuck fault
    # --- physical validity ranges (DHT22-class sensor) ---
    temp_range: tuple = (-10.0, 60.0)
    hum_range: tuple = (0.0, 100.0)
    value_range: tuple = (0.0, 1.0)
    # --- notification ---
    alert_cooldown_min: int = 60    # min gap between repeats of same alert type


DEFAULT = Config()
TOPIC_ROOT = "smarthome"
