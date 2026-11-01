"""Streamlit dashboard. Run:  streamlit run dashboard/app.py"""
import os
import sys

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from smarthome.config import Config
from smarthome.pipeline import process_dataframe
from smarthome.telegram_alert import TelegramNotifier

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
st.set_page_config(page_title="Smart Home Monitor", layout="wide")


@st.cache_data
def load():
    return pd.read_csv(os.path.join(ROOT, "data", "dataset.csv"), parse_dates=["timestamp"])


@st.cache_data
def analyse(th):
    cfg = Config(temp_high=th[0], temp_low=th[1], hum_high=th[2], hum_low=th[3])
    out = process_dataframe(load().assign(timestamp=lambda d: d.timestamp.astype(str)), cfg)
    out["timestamp"] = pd.to_datetime(out.timestamp)
    return out


st.title("IoT Smart Home Automation - Monitoring Dashboard")
st.caption("Simulation mode: replaying dataset.csv through the edge-logic pipeline.")

# ---- sidebar: filters and configurable thresholds ----
sb = st.sidebar
sb.header("Alert thresholds")
t_hi = sb.slider("Temp high (°C)", 20.0, 35.0, 28.0, 0.5)
t_lo = sb.slider("Temp low (°C)", 5.0, 22.0, 16.0, 0.5)
h_hi = sb.slider("Humidity high (%)", 50.0, 90.0, 68.0, 1.0)
h_lo = sb.slider("Humidity low (%)", 10.0, 50.0, 40.0, 1.0)
df = analyse((t_hi, t_lo, h_hi, h_lo))

sb.header("Filters")
rooms = sb.multiselect("Room", sorted(df.room.unique()), default=sorted(df.room.unique()))
types = sb.multiselect("Sensor type", sorted(df.sensor_type.unique()), default=sorted(df.sensor_type.unique()))
d0, d1 = df.timestamp.min().date(), df.timestamp.max().date()
dr = sb.date_input("Date range", (d0, d1), min_value=d0, max_value=d1)
if len(dr) == 2:
    df = df[(df.timestamp.dt.date >= dr[0]) & (df.timestamp.dt.date <= dr[1])]
view = df[df.room.isin(rooms) & df.sensor_type.isin(types)]

# ---- KPIs ----
k = st.columns(5)
k[0].metric("Readings", len(view))
k[1].metric("Avg temperature", f"{view.temperature_C.mean():.1f} °C")
k[2].metric("Avg humidity", f"{view.humidity_pct.mean():.1f} %")
k[3].metric("Alert rows", int(view.alert_flag.sum()))
k[4].metric("Alert rate", f"{100 * view.alert_flag.mean():.1f} %")

tab1, tab2, tab3, tab4 = st.tabs(["Live replay", "Trends", "Alert log", "Telegram"])

with tab1:
    n = st.slider("Replay position (reading #)", 10, len(df), min(100, len(df)))
    cur = df.iloc[:n]
    last = cur.iloc[-1]
    c = st.columns(4)
    c[0].metric("Time", str(last.timestamp))
    c[1].metric("Room / device", f"{last.room} / {last.device_id}")
    c[2].metric("Temperature", f"{last.temperature_C} °C")
    c[3].metric("Humidity", f"{last.humidity_pct} %")
    if last.alert_flag:
        st.error(f"ALERT: {last.alert_codes}")
    else:
        st.success("All readings within limits")
    st.line_chart(cur.set_index("timestamp")[["temperature_C", "temp_avg", "humidity_pct"]])

with tab2:
    fig, ax = plt.subplots(2, 1, figsize=(10, 5), sharex=True)
    ax[0].plot(view.timestamp, view.temperature_C, lw=1, label="Temp")
    ax[0].axhline(t_hi, ls="--", c="r", lw=.8); ax[0].axhline(t_lo, ls="--", c="r", lw=.8)
    m = view[view.alerts.apply(lambda a: any(x.startswith("TEMP") for x in a))]
    ax[0].scatter(m.timestamp, m.temperature_C, c="r", s=12)
    ax[0].set_ylabel("°C")
    ax[1].plot(view.timestamp, view.humidity_pct, lw=1, c="g")
    ax[1].axhline(h_hi, ls="--", c="r", lw=.8); ax[1].axhline(h_lo, ls="--", c="r", lw=.8)
    m = view[view.alerts.apply(lambda a: any(x.startswith("HUM") for x in a))]
    ax[1].scatter(m.timestamp, m.humidity_pct, c="r", s=12)
    ax[1].set_ylabel("%")
    fig.autofmt_xdate(); st.pyplot(fig)
    a, b = st.columns(2)
    hourly = view.groupby(view.timestamp.dt.hour)[["temperature_C", "humidity_pct"]].mean()
    a.subheader("Average by hour of day"); a.line_chart(hourly)
    b.subheader("Mean by room"); b.dataframe(view.groupby("room")[["temperature_C", "humidity_pct"]].mean().round(2))

with tab3:
    log = view[view.alert_flag == 1][["timestamp", "room", "device_id", "temperature_C", "humidity_pct", "alert_codes"]]
    st.write(f"{len(log)} alert rows")
    st.dataframe(log, use_container_width=True)
    st.download_button("Download alert log (CSV)", log.to_csv(index=False), "alert_log.csv", "text/csv")

with tab4:
    st.write("Alerts are sent through a Telegram bot. Set `TELEGRAM_BOT_TOKEN` and "
             "`TELEGRAM_CHAT_ID` as environment variables (never in code). "
             "Without them, messages are shown here as a dry run.")
    if st.button("Send test alert"):
        row = view[view.alert_flag == 1].iloc[0] if (view.alert_flag == 1).any() else view.iloc[0]
        notifier = TelegramNotifier()
        msgs = notifier.notify({**row.to_dict(), "timestamp": str(row.timestamp)})
        st.info("Dry run (no credentials set)" if notifier.dry_run else "Sent to Telegram")
        st.code("\n".join(msgs))
