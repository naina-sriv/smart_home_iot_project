"""MicroPython firmware for ESP32 DevKit v1 (REFERENCE for the hardware phase).
NOT tested on physical hardware in this simulation-based submission.
Copy secrets_example.py to secrets.py and fill in your own values."""
import json
import time

import dht
import machine
import network
from umqtt.simple import MQTTClient

import secrets  # WIFI_SSID, WIFI_PASS, MQTT_HOST, MQTT_USER, MQTT_PASS (not committed)

ROOM, DEVICE_ID = "living_room", "D000"
TOPIC = "smarthome/%s/%s/telemetry" % (ROOM, DEVICE_ID)
T_HIGH, T_LOW, H_HIGH, H_LOW = 28.0, 16.0, 68.0, 40.0   # same defaults as smarthome/config.py
WINDOW, SPIKE_C, PERIOD_S = 3, 5.0, 30

sensor = dht.DHT22(machine.Pin(4))
buzzer = machine.Pin(26, machine.Pin.OUT)
window = []


def wifi_connect():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        wlan.connect(secrets.WIFI_SSID, secrets.WIFI_PASS)
        for _ in range(30):
            if wlan.isconnected():
                break
            time.sleep(1)
    return wlan.isconnected()


def mqtt_connect():
    c = MQTTClient("esp32-" + DEVICE_ID, secrets.MQTT_HOST, user=secrets.MQTT_USER, password=secrets.MQTT_PASS)
    c.connect()
    return c


def evaluate(t, h):
    alerts = []
    avg = sum(window) / len(window) if window else None
    if avg is not None and abs(t - avg) > SPIKE_C:
        return ["TEMP_SPIKE"], avg                      # reject spike, keep window clean
    window.append(t)
    if len(window) > WINDOW:
        window.pop(0)
    if t > T_HIGH: alerts.append("TEMP_HIGH")
    if t < T_LOW: alerts.append("TEMP_LOW")
    if h > H_HIGH: alerts.append("HUM_HIGH")
    if h < H_LOW: alerts.append("HUM_LOW")
    return alerts, sum(window) / len(window)


def main():
    client = None
    while True:
        try:
            if not wifi_connect():
                raise OSError("wifi down")              # WiFi drop: retry next loop
            if client is None:
                client = mqtt_connect()
            sensor.measure()
            t, h = sensor.temperature(), sensor.humidity()
            alerts, avg = evaluate(t, h)
            buzzer.value(1 if alerts else 0)
            payload = {"timestamp": time.time(), "device_id": DEVICE_ID, "room": ROOM,
                       "temperature_C": t, "humidity_pct": h, "temp_avg": round(avg, 2),
                       "alerts": alerts}
            client.publish(TOPIC, json.dumps(payload))
        except OSError:
            client = None                               # force reconnect
        time.sleep(PERIOD_S)


main()
