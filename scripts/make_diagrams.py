"""Draw architecture block diagram, DFD level 0 and reference wiring diagram."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "figures")
BLUE, GREEN, ORANGE, PURPLE, GREY = "#dbeafe", "#dcfce7", "#ffedd5", "#ede9fe", "#f1f5f9"


def box(ax, x, y, w, h, text, fc, fs=8.5, ec="#334155"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.1))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def arrow(ax, p, q, label="", off=(0, .12)):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="-|>", lw=1.2, color="#334155"))
    if label:
        ax.text((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1], label, fontsize=7, ha="center", color="#475569")


def canvas(w, h, title):
    fig, ax = plt.subplots(figsize=(w, h)); ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    ax.set_title(title, fontsize=11, fontweight="bold", pad=8); return fig, ax


# ---- 1. system block diagram ----
fig, ax = canvas(10, 5, "System Block Diagram - IoT Smart Home Automation (simulation)")
box(ax, .2, 3.0, 1.9, 1.3, "dataset.csv\n500 readings\n(30-min interval)", GREY)
box(ax, 2.6, 3.0, 1.9, 1.3, "Simulated ESP32\npublisher\n(replay + JSON)", BLUE)
box(ax, 5.0, 3.0, 1.9, 1.3, "MQTT broker\n(in-memory / HiveMQ)\ntopic: smarthome/#", ORANGE)
box(ax, 7.4, 3.0, 2.3, 1.3, "Edge processor\nvalidate · moving avg\nthreshold · fault detect", GREEN)
arrow(ax, (2.1, 3.65), (2.6, 3.65)); arrow(ax, (4.5, 3.65), (5.0, 3.65), "JSON"); arrow(ax, (6.9, 3.65), (7.4, 3.65), "subscribe")
box(ax, 7.4, .7, 2.3, 1.3, "SQLite\nreadings + alerts", GREY)
box(ax, 4.7, .7, 2.3, 1.3, "Streamlit dashboard\nKPIs · charts · alert log", PURPLE)
box(ax, 2.0, .7, 2.3, 1.3, "Telegram bot\nalert notifications\n(cooldown dedupe)", ORANGE)
arrow(ax, (8.55, 3.0), (8.55, 2.0), "store"); arrow(ax, (7.4, 1.35), (7.0, 1.35), "read")
arrow(ax, (7.9, 3.0), (4.3, 1.8), "alert event", off=(-.5, .35))
fig.savefig(os.path.join(OUT, "arch_block.png"), bbox_inches="tight"); plt.close(fig)

# ---- 2. DFD level 0 ----
fig, ax = canvas(10, 4.2, "Data Flow Diagram - Level 0 (Context Diagram)")
box(ax, .3, 1.5, 2.1, 1.2, "Sensor data source\n(dataset.csv / ESP32)", GREY)
ax.add_patch(plt.Circle((5, 2.1), 1.25, fc=GREEN, ec="#334155", lw=1.2))
ax.text(5, 2.1, "0\nSmart Home\nMonitoring &\nAlert System", ha="center", va="center", fontsize=9)
box(ax, 7.9, 2.9, 1.9, 1.0, "Home occupant\n(dashboard user)", BLUE)
box(ax, 7.9, .3, 1.9, 1.0, "Telegram\n(mobile alerts)", ORANGE)
box(ax, 3.9, .0, 2.2, .6, "Data store (SQLite)", GREY, fs=8)
arrow(ax, (2.4, 2.1), (3.75, 2.1), "sensor readings", off=(0, .15))
arrow(ax, (5.9, 2.95), (7.9, 3.4), "KPIs, charts, alert log", off=(0, .2))
arrow(ax, (7.9, 3.2), (6.0, 2.85), "threshold settings", off=(0, -.2))
arrow(ax, (5.9, 1.3), (7.9, .85), "alert messages", off=(.1, -.25))
arrow(ax, (5, .85), (5, .6), "")
fig.savefig(os.path.join(OUT, "dfd_level0.png"), bbox_inches="tight"); plt.close(fig)

# ---- 3. reference wiring diagram (hardware phase) ----
fig, ax = canvas(10, 5.2, "Reference Wiring Diagram - ESP32 DevKit v1 (for hardware phase)")
box(ax, 3.9, .8, 2.2, 3.6, "ESP32\nDevKit v1\n\n3V3 · GND\nGPIO4 · GPIO34\nGPIO27 · GPIO26\nGPIO21 (SDA)\nGPIO22 (SCL)", BLUE, fs=9)
items = [
    (.3, 3.9, "DHT22\ntemp + humidity", "DATA → GPIO4 (10k pull-up to 3V3)", (3.9, 4.0)),
    (.3, 2.6, "MQ-135\nair quality", "AOUT → GPIO34 (ADC1)", (3.9, 3.3)),
    (.3, 1.3, "PIR / door\nreed switch", "OUT → GPIO27", (3.9, 2.4)),
    (6.9, 3.9, "0.96\" I2C OLED\n(SSD1306)", "SDA → GPIO21, SCL → GPIO22", (6.1, 3.6)),
    (6.9, 2.6, "Buzzer", "+ → GPIO26 via transistor", (6.1, 2.7)),
    (6.9, 1.3, "5V 2A supply", "→ VIN / GND (common ground)", (6.1, 1.5)),
]
for x, y, name, pin, tgt in items:
    box(ax, x, y, 2.0, .9, name, GREEN, fs=8)
    ax.annotate("", xy=tgt, xytext=(x + (2.0 if x < 5 else 0), y + .45), arrowprops=dict(arrowstyle="-", lw=1.2, color="#475569"))
    ax.text(x + 1.0, y - .13, pin, fontsize=6.5, ha="center", color="#475569")
fig.savefig(os.path.join(OUT, "wiring_reference.png"), bbox_inches="tight"); plt.close(fig)
print("ok")
