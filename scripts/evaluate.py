"""Analysis + evaluation. Writes docs/results.json and docs/figures/*.png.
Because dataset alert_flag is all 0 (no labels), the alert engine is validated
by fault injection into a copy of the data (ground truth known by construction)."""
import json, os, sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import IsolationForest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from smarthome.pipeline import process_dataframe, run
from smarthome.config import DEFAULT as C

FIG = os.path.join(ROOT, "docs", "figures")
df = pd.read_csv(os.path.join(ROOT, "data", "dataset.csv"), parse_dates=["timestamp"])
res = {}

# ---------- 1. dataset profile ----------
res["rows"], res["cols"] = df.shape
res["date_range"] = [str(df.timestamp.min()), str(df.timestamp.max())]
res["temp_hum_corr"] = round(df.temperature_C.corr(df.humidity_pct), 3)
res["temp_stats"] = df.temperature_C.describe().round(2).to_dict()
res["hum_stats"] = df.humidity_pct.describe().round(2).to_dict()
hourly = df.set_index("timestamp")[["temperature_C", "humidity_pct"]].groupby(lambda t: t.hour).mean()
res["temp_peak_hour"], res["temp_low_hour"] = int(hourly.temperature_C.idxmax()), int(hourly.temperature_C.idxmin())

# ---------- 2. clean-data run through the full pipeline ----------
s = run(os.path.join(ROOT, "data", "dataset.csv"))
out = s["results"]
codes = pd.Series([c for l in out.alert_codes for c in l.split(";") if c]).value_counts()
res["alert_rows"], res["alert_rate_pct"] = s["alert_rows"], round(100 * s["alert_rows"] / len(out), 1)
res["threshold_alerts"], res["faults_on_clean"] = s["threshold_alerts"], s["faults"]
res["alerts_by_type"] = codes.to_dict()
res["alerts_by_room"] = out[out.alert_flag == 1].room.value_counts().to_dict()
res["mean_latency_ms"], res["max_latency_ms"] = s["mean_latency_ms"], s["max_latency_ms"]
res["throughput_rec_per_s"] = int(len(out) / s["elapsed_s"])

# ---------- 3. fault injection ----------
rng = np.random.default_rng(42)
inj = df.copy()
slots = rng.choice(np.arange(10, 480, 12), size=40, replace=False)
kinds = ["spike"] * 10 + ["invalid_hum"] * 10 + ["nan_temp"] * 10 + ["stuck"] * 10
rng.shuffle(kinds)
truth, touched = [], set()
for pos, k in zip(sorted(slots), kinds):
    if k == "spike":
        inj.loc[pos, "temperature_C"] += 12; truth.append((k, pos, pos, "TEMP_SPIKE"))
    elif k == "invalid_hum":
        inj.loc[pos, "humidity_pct"] = 130.0; truth.append((k, pos, pos, "HUM_INVALID"))
    elif k == "nan_temp":
        inj.loc[pos, "temperature_C"] = np.nan; truth.append((k, pos, pos, "TEMP_INVALID"))
    else:
        inj.loc[pos:pos + 5, "temperature_C"] = inj.loc[pos, "temperature_C"]
        truth.append((k, pos, pos + 5, "TEMP_STUCK"))
    touched.update(range(pos, (pos + 6 if k == "stuck" else pos + 1)))
ri = process_dataframe(inj)
iso_X = inj[["temperature_C", "humidity_pct", "value"]].fillna(inj.temperature_C.median())
iso = IsolationForest(contamination=0.05, random_state=42).fit(iso_X)
iso_flag = iso.predict(iso_X) == -1
rec = {}
for k in ["spike", "invalid_hum", "nan_temp", "stuck"]:
    items = [t for t in truth if t[0] == k]
    rule_hit = sum(any(code in ri.loc[a:b, "alert_codes"].iloc[i] for i in range(b - a + 1)) for _, a, b, code in items)
    iso_hit = sum(bool(iso_flag[a:b + 1].any()) for _, a, b, _ in items)
    rec[k] = {"injected": len(items), "rule_detected": int(rule_hit), "iforest_detected": int(iso_hit)}
res["fault_injection"] = rec
tot = lambda key: sum(v[key] for v in rec.values())
res["rule_recall_pct"] = round(100 * tot("rule_detected") / tot("injected"), 1)
res["iforest_recall_pct"] = round(100 * tot("iforest_detected") / tot("injected"), 1)
untouched = ri.drop(index=list(touched))
res["false_fault_flags_untouched"] = int(sum(len(f) for f in untouched.faults))
res["iforest_flagged_rows"] = int(iso_flag.sum())
res["iforest_flags_outside_injection"] = int(sum(1 for i in np.where(iso_flag)[0] if i not in touched))

json.dump(res, open(os.path.join(ROOT, "docs", "results.json"), "w"), indent=2, default=str)

# ---------- figures ----------
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 130})
a = out.copy(); a["timestamp"] = pd.to_datetime(a.timestamp)
fig, ax = plt.subplots(2, 1, figsize=(9, 5.2), sharex=True)
ax[0].plot(a.timestamp, a.temperature_C, lw=1, color="#1f6feb", label="Temperature")
ax[0].plot(a.timestamp, a.temp_avg, lw=1.2, color="#f0883e", label="3-pt moving avg")
ax[0].axhline(C.temp_high, ls="--", c="#d1242f", lw=.8); ax[0].axhline(C.temp_low, ls="--", c="#d1242f", lw=.8)
m = a[a.alerts.apply(lambda x: any(c.startswith("TEMP") for c in x))]
ax[0].scatter(m.timestamp, m.temperature_C, c="#d1242f", s=14, zorder=3, label="Alert")
ax[0].set_ylabel("Temp (°C)"); ax[0].legend(ncol=3, frameon=False, loc="upper center", bbox_to_anchor=(.5, 1.18))
ax[1].plot(a.timestamp, a.humidity_pct, lw=1, color="#2da44e")
ax[1].axhline(C.hum_high, ls="--", c="#d1242f", lw=.8); ax[1].axhline(C.hum_low, ls="--", c="#d1242f", lw=.8)
m = a[a.alerts.apply(lambda x: any(c.startswith("HUM") for c in x))]
ax[1].scatter(m.timestamp, m.humidity_pct, c="#d1242f", s=14, zorder=3)
ax[1].set_ylabel("Humidity (%)"); fig.autofmt_xdate(); fig.tight_layout()
fig.savefig(os.path.join(FIG, "fig_timeseries.png")); plt.close(fig)

fig, ax = plt.subplots(1, 2, figsize=(9, 3.2))
ax[0].plot(hourly.index, hourly.temperature_C, marker="o", ms=3, c="#1f6feb", label="Temp °C")
ax[0].plot(hourly.index, hourly.humidity_pct / 3, marker="o", ms=3, c="#2da44e", label="Humidity %/3")
ax[0].set_xlabel("Hour of day"); ax[0].set_title("Average daily profile"); ax[0].legend(frameon=False)
ax[1].scatter(df.temperature_C, df.humidity_pct, s=8, alpha=.6, c="#8250df")
ax[1].set_xlabel("Temperature (°C)"); ax[1].set_ylabel("Humidity (%)"); ax[1].set_title(f"Temp vs humidity (r = {res['temp_hum_corr']})")
fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig_profile.png")); plt.close(fig)

fig, ax = plt.subplots(1, 2, figsize=(9, 3.2))
codes.plot.bar(ax=ax[0], color="#d1242f"); ax[0].set_title("Alerts by type"); ax[0].tick_params(axis="x", rotation=0)
pd.Series(res["alerts_by_room"]).plot.bar(ax=ax[1], color="#1f6feb"); ax[1].set_title("Alert rows by room"); ax[1].tick_params(axis="x", rotation=20)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig_alerts.png")); plt.close(fig)

fig, ax = plt.subplots(figsize=(6.5, 3.2))
names = list(rec); x = np.arange(len(names)); w = .38
ax.bar(x - w/2, [100*rec[k]["rule_detected"]/rec[k]["injected"] for k in names], w, label="Edge rules", color="#1f6feb")
ax.bar(x + w/2, [100*rec[k]["iforest_detected"]/rec[k]["injected"] for k in names], w, label="Isolation Forest", color="#f0883e")
ax.set_xticks(x); ax.set_xticklabels(["Spike", "Invalid hum.", "NaN temp", "Stuck sensor"]); ax.set_ylabel("Detected (%)"); ax.set_ylim(0, 125)
ax.set_title("Fault-injection detection (10 faults per type)"); ax.legend(frameon=False, ncol=2, loc="upper center")
fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig_fault_injection.png")); plt.close(fig)
print(json.dumps(res, indent=1, default=str))
