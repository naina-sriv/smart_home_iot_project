# IoT Based Smart Home Automation System

Multi-room temperature and humidity monitoring with edge-side fault detection, a Streamlit dashboard and Telegram alerts.
Simulation-based project (dataset replay) for the HCLTech Career Shaper Programme, Embedded IoT domain.

**Learner:** Naina Srivastava (2300321540120), ABES Engineering College, Ghaziabad | **Mentor:** Raveendra Reddy Medam | **Version:** v1.0 | **Date:** 02/11/2026


## What it does
`dataset.csv` -> simulated ESP32 publisher -> MQTT topic `smarthome/<room>/<device>/telemetry` -> edge processor
(validation, 3-point moving average, threshold alerts, spike / stuck / invalid fault detection) -> SQLite -> Streamlit dashboard -> Telegram.

| Result (500 records) | Value |
|---|---|
| Alert rows | 44 (8.8 %), 48 threshold alerts |
| False sensor-fault flags on clean data | 0 |
| Injected faults detected (40) | 100 % (Isolation Forest baseline: 50 %) |
| Mean latency per record (PC) | ~0.02 ms |
| Automated tests | 27 / 27 passed |

## Setup
```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage
```bash
python -m smarthome.pipeline            # run the full simulation (Telegram in dry-run mode)
python scripts/run_tests_report.py      # run all tests, writes docs/test_results.csv
python scripts/evaluate.py              # analysis + fault-injection study, writes docs/results.json and figures
streamlit run dashboard/app.py          # dashboard
```

### Telegram alerts (optional)
1. In Telegram, talk to **@BotFather**, send `/newbot`, copy the token.
2. Send any message to your new bot, then open `https://api.telegram.org/bot<TOKEN>/getUpdates` to find your `chat.id`.
3. Set environment variables (never commit them):
   `export TELEGRAM_BOT_TOKEN=...` and `export TELEGRAM_CHAT_ID=...`
Without them the notifier runs in dry-run mode and only logs messages.

### Real MQTT broker (optional)
`pip install paho-mqtt`, set `MQTT_HOST` (default `broker.hivemq.com`), then use `smarthome.bus.MqttBus` in place of `InMemoryBus`.

## Project structure
```
smarthome/    config, edge_logic, bus, storage, telegram_alert, pipeline
dashboard/    Streamlit app
firmware/     MicroPython reference firmware for ESP32 (not hardware-tested)
tests/        unit, integration and system tests (unittest)
scripts/      evaluation, diagrams, document builders
data/         dataset.csv, data_dictionary.csv
docs/         Problem_Statement, SRS, Project_Report, Final_Presentation, Synopsis, test_results.csv, figures/
```

## Limitations
Not verified here: firmware on real ESP32 hardware, `MqttBus` against a live broker, real Telegram delivery, and on-screen rendering of the Streamlit UI (its logic was checked, see report section 5.2).
The dataset has no labelled alerts, so the alert engine is validated by fault injection.

## Contributors
Naina Srivastava (individual project)
