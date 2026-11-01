"""Build Problem_Statement.docx, SRS.docx and Project_Report.docx from real results."""
import csv, json, os
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS, FIG = os.path.join(ROOT, "docs"), os.path.join(ROOT, "docs", "figures")
R = json.load(open(os.path.join(DOCS, "results.json")))
fi = R["fault_injection"]
NAME, ROLL, MENTOR, DATE = "Naina Srivastava", "2300321540120", "Raveendra Reddy Medam", "02/11/2026"
TITLE = "IoT Based Smart Home Automation System"
ACCENT = RGBColor(0x2E, 0x1A, 0x6B)


def new_doc(doc_title):
    d = Document()
    s = d.sections[0]
    s.left_margin = s.right_margin = Inches(1); s.top_margin = s.bottom_margin = Inches(0.9)
    st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10.5)
    st.paragraph_format.space_after = Pt(6)
    for n, sz in (("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 11)):
        h = d.styles[n]; h.font.name = "Calibri"; h.font.size = Pt(sz); h.font.color.rgb = ACCENT; h.font.bold = True
    fp = s.footer.paragraphs[0]
    fp.text = f"{TITLE}  |  {doc_title}  |  {NAME} ({ROLL})"
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in fp.runs: r.font.size = Pt(8); r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    return d


def title_block(d, doc_title, sub):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(doc_title); r.bold = True; r.font.size = Pt(22); r.font.color.rgb = ACCENT
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(TITLE); r.font.size = Pt(13)
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(sub); r.italic = True; r.font.size = Pt(9.5); r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)


def shade(cell, hexcolor):
    tcPr = cell._element.get_or_add_tcPr()
    sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexcolor)
    tcPr.append(sh)


def table(d, header, rows, widths=None, size=9):
    t = d.add_table(rows=1, cols=len(header)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(size)
        r.font.color.rgb = RGBColor(255, 255, 255); shade(c, "2E1A6B")
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""; r = cells[i].paragraphs[0].add_run(str(v)); r.font.size = Pt(size)
    if widths:
        t.autofit = False
        for i, w in enumerate(widths): t.columns[i].width = Inches(w)
        for row in t.rows:
            for i, w in enumerate(widths): row.cells[i].width = Inches(w)
    d.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def bullets(d, items):
    for it in items:
        d.add_paragraph(it, style="List Bullet")


def img(d, name, w, cap):
    d.add_picture(os.path.join(FIG, name), width=Inches(w)); d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = d.add_paragraph(cap); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in p.runs: r.italic = True; r.font.size = Pt(9)


def info_table(d):
    table(d, ["Field", "Details"], [["Learner", NAME], ["Roll number", ROLL], ["College", "ABES Engineering College, Ghaziabad"], ["Mentor", MENTOR],
          ["Submission date", DATE], ["Domain / format", "Embedded IoT / Individual, simulation-based"]], [1.6, 4.8], 10)


# ============================ PROBLEM STATEMENT ============================
d = new_doc("Problem Statement")
title_block(d, "Problem Statement", "HCLTech Career Shaper Programme | Project 1")
info_table(d)
d.add_heading("1. Problem (5W1H)", 1)
table(d, ["Question", "Answer"], [
    ["Who?", "Homeowners and families, especially those with children, elderly members or rooms that are often unattended."],
    ["What?", "Indoor temperature and humidity drift outside comfortable or safe limits, and sensors can fail silently (stuck, spiking or invalid readings), so people act on wrong data or miss real problems."],
    ["When / where?", "Continuously, in every room of a home (kitchen, hall, bedroom, living room, garage); worst overnight and when nobody is home."],
    ["Why is it important?", "High humidity encourages mould and discomfort; extreme temperatures affect health, sleep and appliances; false alarms from faulty sensors make users ignore real alerts."],
    ["How will it be solved?", "A smart-home monitoring pipeline: sensor node (simulated ESP32) → MQTT → edge logic (validation, smoothing, thresholds, fault detection) → SQLite → Streamlit dashboard → Telegram alerts."]],
    [1.5, 4.9])
d.add_heading("2. Problem statement", 1)
d.add_paragraph("Build a system that monitors temperature and humidity across five rooms of a smart home in real time, raises "
                "automated alerts when configurable thresholds are breached, and distinguishes genuine environmental alerts "
                "from faulty sensor readings, using the 500-record simulated dataset provided with the project.")
d.add_heading("3. Success metrics", 1)
table(d, ["Metric", "Target", "Achieved"], [
    ["Injected sensor faults detected (40 faults, 4 types)", "100%", f"{R['rule_recall_pct']:.0f}%"],
    ["False fault flags on the clean dataset", "0", str(R["faults_on_clean"])],
    ["Edge processing latency per record", "< 5 ms", f"{R['mean_latency_ms']:.3f} ms (PC)"],
    ["Automated tests passing", "100%", "27 / 27"]], [3.6, 1.2, 1.6])
d.add_heading("4. Scope", 1)
bullets(d, ["In scope: simulation using dataset.csv, edge logic, MQTT-style messaging, SQLite, Streamlit dashboard, Telegram alerts, reference firmware, wiring and BOM.",
            "Out of scope: tested physical hardware, live cloud MQTT deployment, actuator control (relays), multi-user accounts."])
d.save(os.path.join(DOCS, "Problem_Statement.docx"))

# ============================ SRS ============================
d = new_doc("Software Requirements Specification")
title_block(d, "Software Requirements Specification", "Version 1.0 | " + DATE + " | Structure follows IEEE 830 / ISO 29148")
info_table(d)
d.add_heading("1. Introduction", 1)
d.add_heading("1.1 Purpose", 2)
d.add_paragraph("This document specifies the requirements of the IoT Based Smart Home Automation System: a monitoring and alerting "
                "pipeline that processes smart-home sensor readings, detects threshold breaches and sensor faults, stores results, "
                "presents them on a dashboard and notifies the user through Telegram.")
d.add_heading("1.2 Scope", 2)
d.add_paragraph("The software runs in simulation: a publisher replays dataset.csv as the ESP32 would transmit it. The same edge rules are "
                "provided as MicroPython firmware for a future hardware phase. Actuation of appliances is not included.")
d.add_heading("1.3 Definitions", 2)
table(d, ["Term", "Meaning"], [["Edge logic", "Processing done close to the sensor: validation, averaging, thresholds, fault detection"],
      ["MQTT", "Lightweight publish/subscribe protocol for IoT"], ["Fault", "A reading that is physically invalid, a sudden spike or a flat-lined (stuck) sensor"],
      ["Alert", "A valid reading outside the configured comfort limits"], ["Cooldown", "Minimum time before the same alert type is notified again"]], [1.4, 5.0])
d.add_heading("2. Overall description", 1)
bullets(d, ["Product perspective: standalone Python application with modules smarthome (core), dashboard (Streamlit), firmware (reference).",
            "User class: home occupant who views the dashboard, adjusts thresholds and receives Telegram messages.",
            "Operating environment: Python 3.10+, any OS; optional MQTT broker (HiveMQ) and Telegram bot.",
            "Assumptions: dataset schema is unchanged (8 columns); one reading per record; thresholds are comfort limits for a home.",
            "Constraints: simulation-based; Telegram needs internet and user-owned bot credentials supplied as environment variables."])
d.add_heading("3. Functional requirements", 1)
FR = [
 ["FR-01", "Load dataset.csv and verify the 8-column schema and absence of nulls", "Must", "ST10"],
 ["FR-02", "Publish each record as JSON to topic smarthome/<room>/<device>/telemetry", "Must", "ST01, IT02"],
 ["FR-03", "Subscribe to telemetry topics (MQTT + and # wildcards) and process every message", "Must", "IT01, ST01"],
 ["FR-04", "Compute a 3-point moving average of temperature and humidity", "Must", "UT14"],
 ["FR-05", "Raise TEMP_HIGH, TEMP_LOW, HUM_HIGH, HUM_LOW when a valid reading crosses a configurable limit (limit value itself is not an alert)", "Must", "UT01-UT06"],
 ["FR-06", "Detect invalid readings (NaN, outside physical range) and report *_INVALID without threshold alerts", "Must", "UT07, UT08, UT09"],
 ["FR-07", "Detect spikes against the moving average and keep rejected values out of the average; accept a persistent shift after 3 readings", "Must", "UT10, UT11, UT13"],
 ["FR-08", "Detect a stuck sensor (6 identical consecutive readings) and re-baseline on recovery", "Must", "UT12, UT15"],
 ["FR-09", "Persist every reading and every alert/fault event in SQLite", "Must", "ST01, ST03, ST04"],
 ["FR-10", "Dashboard shows KPIs, trend charts with alert markers, hourly profile, room summary and alert log", "Should", "MT01-MT03"],
 ["FR-11", "Dashboard lets the user change thresholds and filter by room, sensor type and date", "Should", "MT02, MT03"],
 ["FR-12", "Send Telegram notifications per alert type with a cooldown; run in dry-run mode without credentials", "Should", "ST06, ST07, ST08, MT05"],
 ["FR-13", "Export the alert log as CSV", "Could", "MT04"]]
table(d, ["ID", "Requirement", "Priority", "Verified by"], FR, [0.6, 4.1, 0.7, 1.0], 9)
d.add_heading("4. Non-functional requirements", 1)
table(d, ["ID", "Requirement", "Verified by"], [
 ["NFR-01", "Performance: mean processing latency below 5 ms per record", "ST05"],
 ["NFR-02", "Reliability: zero false fault flags on the unmodified dataset; 100% detection of injected faults", "ST02, fault-injection study"],
 ["NFR-03", "Security: no hard-coded credentials; tokens and passwords only via environment variables / git-ignored files", "ST09"],
 ["NFR-04", "Usability: thresholds adjustable without code changes", "MT02"],
 ["NFR-05", "Portability: pure Python, standard library SQLite, no OS-specific code", "Inspection"],
 ["NFR-06", "Maintainability: modular code (config, edge logic, bus, storage, notifier) with automated tests", "Test suite"],
 ["NFR-07", "Privacy: dataset contains no personal data; none is collected (DPDP Act 2023)", "Inspection"]], [0.7, 4.5, 1.2])
d.add_heading("5. External interface requirements", 1)
d.add_heading("5.1 Data interface (dataset.csv)", 2)
table(d, ["Column", "Type", "Description"], [
 ["timestamp", "datetime", "Reading time, 30-minute interval"], ["device_id", "string", "D000-D019"],
 ["sensor_type", "category", "door_sensor, pir_garage, light_living, ac_hall, fan_bedroom"],
 ["room", "category", "kitchen, hall, bedroom, living_room, garage"], ["temperature_C", "float", "Air temperature, deg C"],
 ["humidity_pct", "float", "Relative humidity, %"], ["value", "float 0-1", "Normalised device reading"],
 ["alert_flag", "int 0/1", "Source: all 0. Recomputed by the system"]], [1.4, 1.1, 3.9])
d.add_heading("5.2 Message interface", 2)
d.add_paragraph("Topic: smarthome/<room>/<device_id>/telemetry. Payload: JSON object with the eight dataset fields. QoS 1 recommended on a real broker.")
d.add_heading("5.3 Default thresholds (configurable)", 2)
table(d, ["Parameter", "Default"], [["Temperature high / low", "28.0 / 16.0 deg C"], ["Humidity high / low", "68 / 40 %"],
      ["Moving-average window", "3 readings"], ["Spike delta (temp / humidity)", "5.0 deg C / 15 %"], ["Stuck-sensor length", "6 identical readings"],
      ["Telegram cooldown", "60 minutes"]], [3.0, 3.4])
d.save(os.path.join(DOCS, "SRS.docx"))
print("PS + SRS ok")

# ============================ PROJECT REPORT ============================
tests = list(csv.DictReader(open(os.path.join(DOCS, "test_results.csv"))))
d = new_doc("Project Report")
title_block(d, "Project Report", "HCLTech Career Shaper Programme | III Year Industry Project | 2025-26")
info_table(d)

d.add_heading("Abstract", 1)
d.add_paragraph(
    f"This project implements a smart-home monitoring and alerting system for temperature and humidity across five rooms. A simulated ESP32 node "
    f"replays a {R['rows']}-record dataset over MQTT topics to an edge processor that validates, smooths and evaluates each reading against configurable "
    f"thresholds and detects sensor faults. Results are stored in SQLite, visualised in a Streamlit dashboard and pushed to Telegram. On the dataset, "
    f"{R['alert_rows']} rows ({R['alert_rate_pct']}%) triggered alerts and none were wrongly classed as sensor faults. In a fault-injection study the edge rules "
    f"detected {R['rule_recall_pct']:.0f}% of 40 injected faults versus {R['iforest_recall_pct']:.0f}% for an Isolation Forest baseline. All 27 automated tests pass.")

d.add_heading("1. Introduction", 1)
d.add_paragraph("Homes need continuous environmental monitoring, but raw sensor data is only useful if it is trustworthy and if the right person is told at the right time. "
                "This project follows the eight-step project process of the HCLTech Embedded Systems & IoT guide (problem statement, planning, SRS, design, implementation, "
                "testing, documentation, demo) for Use Case 1, the Smart Home Environment Monitor, adapted to a simulation because no physical hardware was used.")
d.add_heading("1.1 Objectives", 2)
bullets(d, ["Replay sensor data as MQTT-style messages and process it with edge logic.",
            "Raise alerts on threshold breaches and separate them from sensor faults.",
            "Store, visualise and notify: SQLite, Streamlit dashboard, Telegram.",
            "Validate the alert engine objectively, since the dataset has no labels.",
            "Provide reference firmware, wiring and BOM for a hardware phase."])
d.add_heading("1.2 Project plan", 2)
table(d, ["Phase", "Week", "Activities", "Output"], [
 ["Exploration", "1", "Problem statement, dataset profiling, SRS, architecture", "Problem Statement, SRS, diagrams"],
 ["Development", "2", "Edge logic, message bus, SQLite, notifier, firmware reference", "smarthome package, firmware/main.py"],
 ["Optimisation", "3", "Fault-injection study, Isolation Forest comparison, bug fixes, tests", "Results, 27 tests"],
 ["Presentation", "4", "Dashboard polish, report, slides, demo video, review", "Report, deck, demo video"]], [1.1, 0.5, 3.0, 1.8])

d.add_heading("2. Dataset analysis", 1)
d.add_paragraph(f"The file contains {R['rows']} rows and {R['cols']} columns, sampled every 30 minutes from {R['date_range'][0][:16]} to {R['date_range'][1][:16]} "
                f"(about 10 days). There are no missing values and no duplicate rows. Temperature ranges {R['temp_stats']['min']}-{R['temp_stats']['max']} deg C "
                f"(mean {R['temp_stats']['mean']}) and humidity {R['hum_stats']['min']}-{R['hum_stats']['max']} % (mean {R['hum_stats']['mean']}).")
bullets(d, [f"Temperature and humidity are strongly correlated (r = {R['temp_hum_corr']}) and follow a daily cycle: warmest around {R['temp_peak_hour']}:00 and coolest around {R['temp_low_hour']}:00.",
            "alert_flag is 0 in all rows, so the dataset has no ground-truth alerts. Alerts therefore come from rules and the engine is validated by fault injection.",
            "device_id, room and sensor_type are mixed: each device appears in 5 rooms. The file is treated as a simulated event log, and edge state is kept per stream rather than per physical device.",
            "The value column (0-1) shows no meaningful correlation with temperature or humidity (r < 0.07)."])
img(d, "fig_profile.png", 6.2, "Figure 1: Average daily profile and temperature-humidity relationship")

d.add_heading("3. System design", 1)
d.add_paragraph("The pipeline decouples the data source from the processor through an MQTT-style bus, so the in-memory bus used for simulation can be swapped for a real HiveMQ broker "
                "without changing the processing code.")
img(d, "dfd_level0.png", 5.6, "Figure 2: Data Flow Diagram - Level 0")
img(d, "arch_block.png", 6.2, "Figure 3: System block diagram")
d.add_heading("3.1 Modules", 2)
table(d, ["Module", "Responsibility"], [
 ["smarthome/config.py", "Thresholds and parameters (single source of truth)"],
 ["smarthome/edge_logic.py", "Validation, moving average, threshold alerts, spike / stuck / invalid detection"],
 ["smarthome/bus.py", "InMemoryBus and MqttBus (paho-mqtt), topic wildcard matching"],
 ["smarthome/storage.py", "SQLite tables: readings, alerts"],
 ["smarthome/telegram_alert.py", "Telegram notifications with cooldown; dry-run without credentials"],
 ["smarthome/pipeline.py", "Publisher + subscriber + storage + notifier; latency measurement"],
 ["dashboard/app.py", "Streamlit dashboard"], ["firmware/main.py", "MicroPython reference firmware for ESP32"]], [2.1, 4.3])
d.add_heading("3.2 Edge rules", 2)
table(d, ["Rule", "Condition", "Output"], [
 ["Invalid", "NaN or outside physical range (T -10..60, H 0..100, value 0..1)", "TEMP_INVALID / HUM_INVALID / VALUE_INVALID"],
 ["Spike", "Differs from moving average by > 5 deg C (temp) or > 15 % (humidity); accepted as new baseline after 3 consecutive", "TEMP_SPIKE / HUM_SPIKE"],
 ["Stuck", "6 identical consecutive readings; window reset on declaration", "TEMP_STUCK / HUM_STUCK"],
 ["Threshold", "Valid reading beyond limit (T > 28, T < 16, H > 68, H < 40)", "TEMP_HIGH / TEMP_LOW / HUM_HIGH / HUM_LOW"]], [0.9, 3.7, 1.8])
d.add_heading("3.3 Database schema", 2)
d.add_paragraph("readings(timestamp, device_id, sensor_type, room, temperature_C, humidity_pct, value, temp_avg, hum_avg, alert_flag, alert_codes); "
                "alerts(timestamp, room, device_id, code, kind, temperature_C, humidity_pct).")

d.add_heading("4. Implementation summary", 1)
bullets(d, ["Language and libraries: Python, Pandas, NumPy, Matplotlib, scikit-learn, Streamlit, requests; optional paho-mqtt.",
            "Telegram: credentials via TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID; a 60-minute cooldown per alert type reduced the "
            f"{R['threshold_alerts']} threshold alerts to 40 messages in a dry run of the dataset (log: docs/telegram_dryrun_log.txt).",
            "Dashboard: KPI cards, live-replay slider, trend charts with alert markers, hourly profile, room table, alert log with CSV download, adjustable thresholds.",
            "Version control: modular commits and a v1.0 tag are recommended (see the submission checklist)."])

d.add_heading("5. Testing", 1)
d.add_paragraph("27 automated tests were written with Python's unittest and run with scripts/run_tests_report.py. Expected results are the stated behaviour; actual results are recorded from the run.")
rows = [[t["Test ID"], t["Level"], t["Description (expected behaviour)"], t["Expected"], t["Actual"]] for t in tests]
table(d, ["ID", "Level", "Test case (expected behaviour)", "Expected", "Actual"], rows, [0.5, 0.9, 3.9, 0.55, 0.55], 8)
npass = sum(t["Actual"] == "Pass" for t in tests)
d.add_paragraph(f"Result: {npass} of {len(tests)} passed.")
d.add_heading("5.1 Fault-injection study", 2)
d.add_paragraph("Because the dataset has no labels, 40 faults (10 each of four kinds) were injected at fixed random positions into an in-memory copy of the data. "
                "Detection by the edge rules was compared with an Isolation Forest (contamination 0.05) trained on temperature, humidity and value.")
names = {"spike": "Temperature spike (+12 C)", "invalid_hum": "Humidity 130 %", "nan_temp": "Missing temperature (NaN)", "stuck": "Stuck sensor (6 readings)"}
table(d, ["Fault type", "Injected", "Edge rules", "Isolation Forest"],
      [[names[k], v["injected"], f"{v['rule_detected']} ({100*v['rule_detected']//v['injected']}%)", f"{v['iforest_detected']} ({100*v['iforest_detected']//v['injected']}%)"] for k, v in fi.items()], [2.6, 0.9, 1.4, 1.5])
d.add_paragraph(f"False fault flags on untouched rows: {R['false_fault_flags_untouched']}. Isolation Forest also flagged {R['iforest_flags_outside_injection']} untouched rows, "
                "so it is not suited as the primary fault detector; its strength is spotting unusual combinations of values, not missing or flat-lined data. The edge rules are deterministic and small enough to run on the ESP32.")
img(d, "fig_fault_injection.png", 4.8, "Figure 4: Fault-injection detection rate")
d.add_heading("5.2 Dashboard tests", 2)
d.add_paragraph("Streamlit could not be installed in the development environment, so the dashboard was checked by running dashboard/app.py end to end against a stand-in Streamlit module "
                "that returns the default widget values. This verifies the data logic, KPI values, threshold changes, filtering, alert-log generation and the Telegram test path. "
                "It does not verify on-screen rendering (layout, charts), which should be confirmed by opening the app with streamlit run dashboard/app.py.")
table(d, ["ID", "Step", "Expected", "Actual (logic check)"], [
 ["MT01", "Run dashboard code with default settings", f"500 readings, {R['alert_rows']} alert rows, {R['alert_rate_pct']} % alert rate", "Pass: 500 readings, 44 alert rows, 8.8 %"],
 ["MT02", "Lower Temp high from 28 to 26", "Alert rows increase", "Pass: 44 -> 117 alert rows"],
 ["MT03", "Filter Room = kitchen", "KPIs reflect kitchen readings only", "Pass: 114 readings, 11 alert rows (9.6 %)"],
 ["MT04", "Build alert log for CSV download", "One row per alert row with timestamp, room, codes", "Pass: 44 rows generated"],
 ["MT05", "Telegram test alert without credentials", "Dry-run message, no network call", "Pass: dry-run message produced"]], [0.5, 2.1, 2.1, 1.7], 8.5)

d.add_heading("6. Results", 1)
table(d, ["Metric", "Value"], [
 ["Records processed", f"{R['rows']}"], ["Alert rows / rate", f"{R['alert_rows']} / {R['alert_rate_pct']} %"],
 ["Threshold alerts by type", ", ".join(f"{k} {v}" for k, v in R["alerts_by_type"].items())],
 ["Alert rows by room", ", ".join(f"{k} {v}" for k, v in R["alerts_by_room"].items())],
 ["False faults on clean data", str(R["faults_on_clean"])],
 ["Fault-detection recall (edge rules / Isolation Forest)", f"{R['rule_recall_pct']:.0f} % / {R['iforest_recall_pct']:.0f} %"],
 ["Mean / max latency per record (PC)", f"{R['mean_latency_ms']:.3f} ms / {R['max_latency_ms']:.3f} ms"],
 ["Throughput (PC)", f"{R['throughput_rec_per_s']:,} records/s"], ["Automated tests", "27 / 27 passed"]], [3.2, 3.2])
img(d, "fig_timeseries.png", 6.3, "Figure 5: Temperature and humidity with thresholds (dashed) and alerts (red)")
img(d, "fig_alerts.png", 6.0, "Figure 6: Alerts by type and by room")
d.add_paragraph(f"Humidity alerts dominate ({R['alerts_by_type'].get('HUM_HIGH', 0)} HUM_HIGH), which follows from the strong temperature-humidity coupling and a 68 % limit that sits near the upper end of the data (max {R['hum_stats']['max']} %). "
                "Thresholds are configurable if a different comfort policy is wanted.")

d.add_heading("7. Hardware reference design (for the hardware phase)", 1)
img(d, "wiring_reference.png", 5.8, "Figure 7: Reference wiring (ESP32 DevKit v1)")
d.add_heading("7.1 Bill of Materials", 2)
bom = [("ESP32 DevKit v1", 1, 450, "Robu.in", ""), ("DHT22 temperature and humidity sensor", 2, 180, "Amazon", ""),
       ("MQ-135 air-quality sensor (optional)", 1, 150, "Robu.in", ""), ("0.96 inch I2C OLED display", 1, 180, "Robu.in", ""),
       ("5V 2A power supply", 1, 250, "Amazon", ""), ("Jumper wires + breadboard", 1, 150, "Local", ""),
       ("PIR sensor HC-SR501", 1, 90, "Robu.in", " (estimate)"), ("Magnetic reed door switch", 1, 60, "Robu.in", " (estimate)"),
       ("Active buzzer + NPN transistor + resistors", 1, 50, "Local", " (estimate)")]
tot = sum(q * c for _, q, c, _, _ in bom)
table(d, ["S.No", "Component", "Qty", "Unit cost (INR)", "Total (INR)", "Supplier"],
      [[i + 1, n + e, q, c, q * c, s] for i, (n, q, c, s, e) in enumerate(bom)] + [["", "", "", "TOTAL", f"{tot:,}", ""]], [0.5, 2.7, 0.4, 1.0, 0.9, 0.9], 8.5)
d.add_paragraph("Prices for the first six items follow the sample BOM in the project guide; items marked (estimate) are approximate and should be replaced with actual quotes.")
d.add_heading("7.2 Calibration and hardware test notes", 2)
bullets(d, ["DHT22: compare against a reference thermometer and hygrometer for 30 minutes; apply the average difference as a constant offset in firmware. A saturated table-salt solution in a sealed container gives about 75 % RH for a humidity check.",
            "PIR: allow 30-60 s warm-up after power-on; set sensitivity and delay potentiometers; ignore triggers during warm-up.",
            "Reed door switch: debounce for about 50 ms in firmware.",
            "MQ-135 (if fitted): pre-heat the sensor before use and calibrate in clean air; the dataset has no air-quality column, so it is not used in the simulation.",
            "Robustness tests to run on hardware: power cycle, Wi-Fi drop and reconnect (firmware retries each loop), sensor unplugged (expect *_INVALID), and noisy readings."])

d.add_heading("8. Challenges and limitations", 1)
bullets(d, ["No labels: alert_flag is all 0, so validation relies on fault injection with known ground truth rather than on real faults.",
            "Mixed device/room/sensor mapping: the dataset is simulated; per-device analysis would not be meaningful.",
            "A bug found during evaluation (false spike after a stuck episode) was fixed by resetting the averaging window, with a regression test (UT15).",
            "Not verified in this submission: firmware on real ESP32 hardware, the MqttBus against a live broker, sending real Telegram messages, and on-screen rendering of the Streamlit app (its logic was checked, see 5.2). These are implemented but have not been run in those environments.",
            "Latency was measured on a PC, not on the ESP32."])
d.add_heading("9. Conclusion and future work", 1)
d.add_paragraph("The project delivers a tested, modular pipeline from sensor data to alerts, with objective evidence that deterministic edge rules are a better first line of defence "
                "against sensor faults than a general anomaly model. Future work: deploy on a physical ESP32 with HiveMQ, add actuator control (fan or AC relay), "
                "add air-quality data, and use Isolation Forest as a second-stage detector on validated data.")
d.add_heading("10. References", 1)
for r_ in ["OASIS (2014). MQTT Version 3.1.1 Standard. https://docs.oasis-open.org/mqtt/mqtt/v3.1.1/",
           "Liu, F. T., Ting, K. M., Zhou, Z.-H. (2008). Isolation Forest. IEEE ICDM, pp. 413-422.",
           "Espressif Systems. ESP32 Datasheet and Technical Reference Manual. https://docs.espressif.com/",
           "MicroPython Documentation. https://docs.micropython.org/",
           "Streamlit Documentation. https://docs.streamlit.io/",
           "Telegram Bot API. https://core.telegram.org/bots/api",
           "Government of India (2023). Digital Personal Data Protection Act, 2023."]:
    d.add_paragraph(r_, style="List Number")
d.add_heading("Appendix A - How to run", 1)
d.add_paragraph("pip install -r requirements.txt  |  python -m smarthome.pipeline  |  python scripts/run_tests_report.py  |  python scripts/evaluate.py  |  streamlit run dashboard/app.py")
d.add_heading("Appendix B - AI tool disclosure", 1)
d.add_paragraph("Claude (Anthropic) assisted with drafting code, tests, diagrams and document text. The learner reviewed and runs the work and is responsible for the submission. (Learner: confirm or edit before submission.)")
d.save(os.path.join(DOCS, "Project_Report.docx"))
print("report ok")
