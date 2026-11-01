import json, os, copy
from docx import Document
from docx.shared import Inches, Pt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = json.load(open(os.path.join(ROOT, "docs", "results.json")))
fi = R["fault_injection"]
d = Document("/mnt/user-data/uploads/Project_Synopsis_Template.docx")


def _mk(p, rpr):
    run = p.add_run()
    if rpr is not None:
        new = copy.deepcopy(rpr)
        for c in new.findall("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}color"):
            new.remove(c)                      # template placeholder colour -> normal text colour
        run._element.insert(0, new)
    return run


def set_lines(p, lines, italic=False, bold_prefix=False):
    rpr = p.runs[0]._element.rPr if p.runs else None
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    for i, line in enumerate(lines):
        run = _mk(p, rpr)
        run.italic = italic
        if i:
            run.add_break()
        if bold_prefix and ":" in line:
            head, tail = line.split(":", 1)
            run.text = head + ":"
            run.bold = True
            r2 = _mk(p, rpr); r2.text = tail; r2.italic = italic
            if i < len(lines) - 1:
                r2.add_break()
            continue
        run.add_text(line)


# ---- header table ----
vals = {"Learner Name": "Naina Srivastava", "Roll Number": "2300321540120",
        "College / Campus": "ABES Engineering College, Ghaziabad",
        "Mentor Name": "Raveendra Reddy Medam", "Submission Date": "02/11/2026"}
for row in d.tables[0].rows:
    k = row.cells[0].text.strip()
    if k in vals:
        set_lines(row.cells[1].paragraphs[0], [vals[k]])

P = d.paragraphs
set_lines(P[5], [
    "Homeowners cannot continuously watch indoor temperature and humidity in every room, so uncomfortable or unsafe "
    "conditions (overheating, cold, damp air that encourages mould) and failing sensors often go unnoticed until "
    "someone is affected. This project builds a smart-home monitoring system that reads multi-room sensor data every "
    "30 minutes, raises an alert the moment a limit is crossed, and separates real alerts from faulty sensor readings. "
    "Success is measured by detecting 100% of injected sensor faults with zero false fault flags on clean data."])
set_lines(P[7], [
    "A simulated ESP32 node replays the 500-record dataset as JSON messages over MQTT topics "
    "(smarthome/<room>/<device>/telemetry). A Python edge processor validates every reading, smooths it with a "
    "3-point moving average, applies configurable temperature/humidity thresholds, and detects sensor faults "
    "(invalid, spike, stuck). Results are stored in SQLite, shown on a Streamlit dashboard with adjustable thresholds, "
    "and pushed to a Telegram bot with a cooldown to avoid alert spam. The same rules are implemented in MicroPython "
    "firmware as a reference for the hardware phase. An Isolation Forest model is used as a comparison baseline."])
set_lines(P[9], ["Figure 1: Data Flow Diagram - Level 0 (below), followed by Figure 2: System block diagram."])
set_lines(P[11], [
    "Frontend / UI:    Streamlit (KPIs, trend charts, alert log, live-replay slider)",
    "Backend / Logic:  Python 3.12 - edge processor, MQTT-style message bus (in-memory; paho-mqtt/HiveMQ ready)",
    "Database:         SQLite (readings and alerts tables)",
    "AI/ML Framework:  scikit-learn Isolation Forest (comparison baseline for anomaly detection)",
    "Visualisation:    Streamlit charts + Matplotlib; Pandas / NumPy for analysis",
    "Hardware:         Simulation-based. Reference design: ESP32 DevKit v1, DHT22, PIR/door sensor, OLED, buzzer (MicroPython, not hardware-tested)"])
set_lines(P[13], [
    "Dataset file name: dataset.csv (provided in project folder)",
    f"Number of rows:    {R['rows']}",
    f"Number of columns: {R['cols']}",
    "Key columns (list 5): timestamp, room, sensor_type, temperature_C, humidity_pct",
    "Any additional data collected: None. Faults were injected only into an in-memory copy for evaluation; the original file is unchanged."])
set_lines(P[15], [
    f"Metric 1: Sensor-fault detection recall (edge rules) - {R['rule_recall_pct']:.0f}% (40 of 40 injected faults; Isolation Forest baseline: {R['iforest_recall_pct']:.0f}%)",
    f"Metric 2: Edge processing latency - {R['mean_latency_ms']:.3f} ms mean per record on a PC ({R['throughput_rec_per_s']:,} records/s); not measured on ESP32 hardware",
    f"Metric 3: Alerts on the dataset - {R['alert_rows']} of {R['rows']} rows ({R['alert_rate_pct']}%), {R['threshold_alerts']} threshold alerts; {R['faults_on_clean']} false fault flags on clean data",
    "Software tests: 27 of 27 unit/integration/system tests passed",
    "Business value achieved: Early, configurable warning of uncomfortable or damp conditions, and protection against acting on faulty sensor data, "
    "with a path to real hardware using the same rules."])
set_lines(P[17], [
    "Challenge 1: The dataset has no labelled alerts (alert_flag is 0 in all 500 rows) → Resolution: defined rule-based thresholds and validated the engine by injecting 40 known faults.",
    "Challenge 2: device_id, room and sensor_type are randomly mixed in the data → Resolution: treated the file as a simulated event log, kept edge state per stream, and documented this in the data dictionary.",
    "Challenge 3: Evaluation exposed a false spike flag right after a stuck-sensor episode → Resolution: reset the moving-average window when a stuck fault is declared and added a regression test.",
    "Challenge 4: No physical hardware available → Resolution: built a simulation with a swappable message bus and supplied reference firmware and wiring for the hardware phase."])
set_lines(P[19], [
    "1. OASIS (2014). MQTT Version 3.1.1 Standard. https://docs.oasis-open.org/mqtt/mqtt/v3.1.1/",
    "2. Liu, F. T., Ting, K. M., Zhou, Z.-H. (2008). Isolation Forest. Proc. IEEE International Conference on Data Mining (ICDM), pp. 413-422.",
    "3. Espressif Systems. ESP32 Series Datasheet and ESP32 Technical Reference Manual. https://docs.espressif.com/",
    "4. MicroPython Documentation (network, dht, umqtt). https://docs.micropython.org/",
    "5. Streamlit Documentation. https://docs.streamlit.io/    6. Telegram Bot API. https://core.telegram.org/bots/api",
    "7. Government of India (2023). Digital Personal Data Protection Act, 2023."], italic=False)
# checkboxes intentionally left unticked for the learner; add appendix after the signature line
set_lines(P[23], ["Submit this file as 'Project_Synopsis_[YourName]_[RollNo].docx'  |  HCLTech Career Shaper Programme 2025-26"], italic=True)

# ---- insert figures before heading 3's following heading (P[10]) ----
for img, w in (("dfd_level0.png", 5.6), ("arch_block.png", 6.2)):
    para = P[10].insert_paragraph_before()
    para.add_run().add_picture(os.path.join(ROOT, "docs", "figures", img), width=Inches(w))

# ---- appendix: AI disclosure (required by declaration) ----
FONT = P[19].runs[0].font.name
last = d.add_paragraph()
r_ = last.add_run("Appendix - AI Tool Disclosure"); r_.bold = True; r_.font.name = FONT
ap = d.add_paragraph()
ap.add_run("Claude (Anthropic) was used as an assistant for drafting code, tests, diagrams and document text. "
                "The learner reviewed, ran and takes responsibility for the submitted work. "
                "(Learner: confirm or edit this statement before signing.)").font.name = FONT
out = os.path.join(ROOT, "docs", "Project_Synopsis_NainaSrivastava_2300321540120.docx")
d.save(out); print(out)
