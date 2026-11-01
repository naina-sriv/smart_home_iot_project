"""Simulation pipeline:
dataset.csv -> simulated ESP32 publisher -> MQTT topic -> edge processor
-> SQLite store -> (optional) Telegram notifier."""
import json
import time
import pandas as pd
from .bus import InMemoryBus
from .config import DEFAULT, TOPIC_ROOT
from .edge_logic import EdgeProcessor
from .storage import Store


def process_dataframe(df, cfg=DEFAULT):
    """Direct (bus-less) processing used by the dashboard and evaluation."""
    ep = EdgeProcessor(cfg)
    rows = [ep.process(r) for r in df.to_dict("records")]
    return pd.DataFrame(rows)


def run(csv_path, db_path=":memory:", bus=None, notifier=None, cfg=DEFAULT, limit=None):
    df = pd.read_csv(csv_path)
    if limit:
        df = df.head(limit)
    bus = bus or InMemoryBus()
    store, ep = Store(db_path), EdgeProcessor(cfg)
    results, lat = [], []

    def on_message(_topic, payload):
        t0 = time.perf_counter()
        res = ep.process(json.loads(payload))
        store.save(res)
        if notifier:
            notifier.notify(res)
        lat.append((time.perf_counter() - t0) * 1000)
        results.append(res)

    bus.subscribe(f"{TOPIC_ROOT}/+/+/telemetry", on_message)
    t0 = time.perf_counter()
    for rec in df.to_dict("records"):            # simulated ESP32 publisher
        topic = f"{TOPIC_ROOT}/{rec['room']}/{rec['device_id']}/telemetry"
        bus.publish(topic, json.dumps(rec))
    store.commit()
    out = pd.DataFrame(results)
    n_faults = int(sum(len(f) for f in out.faults))
    return {
        "processed": len(out),
        "alert_rows": int(out.alert_flag.sum()),
        "threshold_alerts": int(sum(len(a) for a in out.alerts)),
        "faults": n_faults,
        "elapsed_s": round(time.perf_counter() - t0, 4),
        "mean_latency_ms": round(sum(lat) / len(lat), 4),
        "max_latency_ms": round(max(lat), 4),
        "results": out,
        "store": store,
    }


if __name__ == "__main__":
    import sys
    from .telegram_alert import TelegramNotifier
    s = run(sys.argv[1] if len(sys.argv) > 1 else "data/dataset.csv",
            notifier=TelegramNotifier())
    print({k: v for k, v in s.items() if k not in ("results", "store")})
