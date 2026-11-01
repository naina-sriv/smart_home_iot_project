const pptxgen = require("pptxgenjs");
const sharp = require("sharp");
const fs = require("fs"), path = require("path");
const ROOT = path.resolve(__dirname, "..");
const R = JSON.parse(fs.readFileSync(path.join(ROOT, "docs/results.json")));
const FIG = (n) => path.join(ROOT, "docs/figures", n);
const C = { dark: "2E1A6B", mid: "6E56CF", light: "EEEAFB", ink: "1F2933", grey: "64748B", red: "D1242F", green: "2DA44E" };
const F = "Calibri";

async function fit(file, maxW, maxH) {
  const m = await sharp(file).metadata();
  const s = Math.min(maxW / m.width, maxH / m.height);
  return { w: m.width * s, h: m.height * s };
}

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_16x9"; // 10 x 5.625
  pres.title = "IoT Based Smart Home Automation System";
  pres.author = "Naina Srivastava";

  const header = (s, t, sub) => {
    s.background = { color: "FFFFFF" };
    s.addShape(pres.ShapeType.rect, { x: 0, y: 0, w: 0.18, h: 5.625, fill: { color: C.dark } });
    s.addText(t, { x: 0.5, y: 0.3, w: 9, h: 0.6, fontFace: F, fontSize: 28, bold: true, color: C.dark, margin: 0, isTextBox: true });
    if (sub) s.addText(sub, { x: 0.5, y: 0.9, w: 9, h: 0.35, fontFace: F, fontSize: 13, color: C.grey, margin: 0, isTextBox: true });
  };
  const footer = (s, n) => s.addText(`Naina Srivastava | 2300321540120 | Slide ${n}`, { x: 0.5, y: 5.25, w: 9, h: 0.25, fontFace: F, fontSize: 9, color: C.grey, margin: 0, isTextBox: true });

  // 1 Title
  let s = pres.addSlide(); s.background = { color: C.dark };
  s.addText("IoT Based Smart Home\nAutomation System", { x: 0.7, y: 1.2, w: 8.6, h: 1.6, fontFace: F, fontSize: 40, bold: true, color: "FFFFFF", margin: 0, isTextBox: true });
  s.addText("Multi-room temperature & humidity monitoring with edge-side fault detection and Telegram alerts", { x: 0.7, y: 2.9, w: 8, h: 0.7, fontFace: F, fontSize: 16, color: "D9D2F5", margin: 0, isTextBox: true });
  s.addText("Naina Srivastava  |  Roll No. 2300321540120\nABES Engineering College, Ghaziabad\nMentor: Raveendra Reddy Medam  |  02/11/2026\nHCLTech Career Shaper Programme - Embedded IoT (simulation-based)", { x: 0.7, y: 4.1, w: 8.6, h: 1.0, fontFace: F, fontSize: 12, color: "FFFFFF", margin: 0, isTextBox: true });
  s.addNotes("Introduce the project: a smart-home monitoring pipeline built and validated in simulation using the provided dataset.");

  // 2 Problem
  s = pres.addSlide(); header(s, "The problem", "Homes drift outside safe limits, and sensors fail silently");
  const cards = [["Who", "Families, elderly members, unattended rooms"], ["What", "Temperature / humidity out of range; stuck, spiking or invalid sensors"], ["Why it matters", "Mould, discomfort, health; false alarms train users to ignore alerts"], ["How", "ESP32 → MQTT → edge logic → SQLite → dashboard → Telegram"]];
  cards.forEach((c, i) => {
    const x = 0.5 + (i % 2) * 4.6, y = 1.55 + Math.floor(i / 2) * 1.75;
    s.addShape(pres.ShapeType.roundRect, { x, y, w: 4.3, h: 1.55, fill: { color: C.light }, line: { color: C.light }, rectRadius: 0.1 });
    s.addText(c[0], { x: x + 0.2, y: y + 0.12, w: 3.9, h: 0.35, fontFace: F, fontSize: 14, bold: true, color: C.mid, margin: 0, isTextBox: true });
    s.addText(c[1], { x: x + 0.2, y: y + 0.5, w: 3.9, h: 0.95, fontFace: F, fontSize: 14, color: C.ink, margin: 0, valign: "top", isTextBox: true });
  });
  footer(s, 2);
  s.addNotes("5W1H summary of the problem statement document.");

  // 3 Dataset
  s = pres.addSlide(); header(s, "Dataset findings", `${R.rows} rows × ${R.cols} columns, every 30 min, about 10 days`);
  s.addText([
    { text: "Clean: no nulls, no duplicates, regular 30-minute spacing", options: { bullet: true, breakLine: true } },
    { text: `Temperature ${R.temp_stats.min}-${R.temp_stats.max} °C; humidity ${R.hum_stats.min}-${R.hum_stats.max} %`, options: { bullet: true, breakLine: true } },
    { text: `Temperature and humidity strongly correlated (r = ${R.temp_hum_corr}); daily cycle`, options: { bullet: true, breakLine: true } },
    { text: "alert_flag is 0 in every row → no labels, so alerts are rule-based and validated by fault injection", options: { bullet: true, breakLine: true } },
    { text: "device / room / sensor mapping is mixed → treated as a simulated event log", options: { bullet: true } }],
    { x: 0.5, y: 1.5, w: 4.3, h: 3.5, fontFace: F, fontSize: 14, color: C.ink, paraSpaceAfter: 8, valign: "top", isTextBox: true });
  let d = await fit(FIG("fig_profile.png"), 4.7, 3.4);
  s.addImage({ path: FIG("fig_profile.png"), x: 5.0, y: 1.6, w: d.w, h: d.h });
  footer(s, 3);
  s.addNotes("Key point: the dataset had no labelled alerts, which shaped the validation approach.");

  // 4 Architecture
  s = pres.addSlide(); header(s, "System architecture", "Swappable message bus: in-memory for simulation, HiveMQ for hardware");
  d = await fit(FIG("arch_block.png"), 9, 3.6);
  s.addImage({ path: FIG("arch_block.png"), x: (10 - d.w) / 2, y: 1.45, w: d.w, h: d.h });
  footer(s, 4);
  s.addNotes("Walk left to right: dataset, simulated ESP32 publisher, MQTT, edge processor, then SQLite, dashboard and Telegram.");

  // 5 Edge rules
  s = pres.addSlide(); header(s, "Edge logic", "Same rules in Python and in the ESP32 MicroPython firmware");
  const hdr = (t) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: C.dark }, fontFace: F, fontSize: 12 } });
  const cell = (t) => ({ text: t, options: { fontFace: F, fontSize: 12, color: C.ink } });
  s.addTable([[hdr("Rule"), hdr("Condition"), hdr("Output")],
    [cell("Invalid"), cell("NaN or outside physical range"), cell("*_INVALID")],
    [cell("Spike"), cell("> 5 °C (or 15 %) from 3-point average"), cell("*_SPIKE")],
    [cell("Stuck"), cell("6 identical readings in a row"), cell("*_STUCK")],
    [cell("Threshold"), cell("T > 28, T < 16, H > 68, H < 40"), cell("TEMP_/HUM_ HIGH/LOW")]],
    { x: 0.5, y: 1.5, w: 9, colW: [1.6, 4.6, 2.8], border: { type: "solid", color: "D0D7DE", pt: 0.75 }, rowH: 0.5 });
  s.addText("Faulty readings never trigger threshold alerts, and rejected spikes stay out of the average.", { x: 0.5, y: 4.3, w: 9, h: 0.5, fontFace: F, fontSize: 14, italic: true, color: C.mid, margin: 0, isTextBox: true });
  footer(s, 5);

  // 6 Alerts result
  s = pres.addSlide(); header(s, "Alerts on the dataset", `${R.alert_rows} of ${R.rows} rows (${R.alert_rate_pct} %) alerted; ${R.faults_on_clean} false sensor faults`);
  d = await fit(FIG("fig_timeseries.png"), 6.0, 3.6);
  s.addImage({ path: FIG("fig_timeseries.png"), x: 0.4, y: 1.45, w: d.w, h: d.h });
  const at = R.alerts_by_type;
  s.addText([
    { text: `HUM_HIGH  ${at.HUM_HIGH}`, options: { breakLine: true } }, { text: `TEMP_HIGH  ${at.TEMP_HIGH}`, options: { breakLine: true } },
    { text: `TEMP_LOW  ${at.TEMP_LOW}`, options: { breakLine: true } }, { text: `HUM_LOW  ${at.HUM_LOW}`, options: { breakLine: true } },
    { text: "Telegram cooldown: 48 alerts → 40 messages", options: { color: C.mid, bold: true } }],
    { x: 6.7, y: 1.7, w: 2.9, h: 2.6, fontFace: F, fontSize: 14, color: C.ink, paraSpaceAfter: 6, valign: "top", isTextBox: true });
  footer(s, 6);
  s.addNotes("Humidity alerts dominate because humidity is tightly coupled to temperature and the 68% limit is near the top of the observed range. Thresholds are adjustable in the dashboard.");

  // 7 Fault injection (native chart)
  s = pres.addSlide(); header(s, "Validation by fault injection", "40 known faults injected into a copy of the data (10 per type)");
  const fi = R.fault_injection, keys = ["spike", "invalid_hum", "nan_temp", "stuck"];
  s.addChart(pres.charts.BAR, [
    { name: "Edge rules", labels: ["Spike", "Invalid humidity", "NaN temperature", "Stuck sensor"], values: keys.map(k => 100 * fi[k].rule_detected / fi[k].injected) },
    { name: "Isolation Forest", labels: ["Spike", "Invalid humidity", "NaN temperature", "Stuck sensor"], values: keys.map(k => 100 * fi[k].iforest_detected / fi[k].injected) }],
    { x: 0.5, y: 1.4, w: 5.8, h: 3.7, barDir: "col", chartColors: [C.dark, "F0883E"], showLegend: true, legendPos: "b", legendFontFace: F, legendFontSize: 11,
      showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 10, dataLabelFormatCode: "0", valAxisMaxVal: 110, valAxisMinVal: 0,
      catAxisLabelFontFace: F, catAxisLabelFontSize: 11, valAxisLabelFontSize: 10, valGridLine: { color: "E5E7EB", size: 0.5 }, catGridLine: { style: "none" },
      showTitle: true, title: "Faults detected (%)", titleFontFace: F, titleFontSize: 13, titleColor: C.ink });
  s.addText([
    { text: `Edge rules: ${R.rule_recall_pct.toFixed(0)} % recall, 0 false flags`, options: { bold: true, color: C.dark, breakLine: true } },
    { text: `Isolation Forest: ${R.iforest_recall_pct.toFixed(0)} % recall, ${R.iforest_flags_outside_injection} untouched rows flagged`, options: { breakLine: true } },
    { text: "Missing and flat-lined data are invisible to a model that only sees values; deterministic rules catch them and fit on an ESP32.", options: {} }],
    { x: 6.6, y: 1.7, w: 3.0, h: 3.2, fontFace: F, fontSize: 13, color: C.ink, paraSpaceAfter: 10, valign: "top", isTextBox: true });
  footer(s, 7);
  s.addNotes("Be clear this is a controlled evaluation on injected faults, not on real-world sensor failures.");

  // 8 Key metrics
  s = pres.addSlide(); header(s, "Key metrics", "Measured on a PC in simulation");
  const stats = [["27 / 27", "automated tests passed"], [`${R.rule_recall_pct.toFixed(0)} %`, "injected faults detected"], [`${R.mean_latency_ms.toFixed(3)} ms`, "mean latency per record"], [`${R.throughput_rec_per_s.toLocaleString("en-US")}`, "records per second"]];
  stats.forEach((st, i) => {
    const x = 0.5 + i * 2.28;
    s.addShape(pres.ShapeType.roundRect, { x, y: 1.7, w: 2.1, h: 1.9, fill: { color: C.light }, line: { color: C.light }, rectRadius: 0.1 });
    s.addText(st[0], { x, y: 1.95, w: 2.1, h: 0.8, fontFace: F, fontSize: 28, bold: true, color: C.dark, align: "center", margin: 0, isTextBox: true });
    s.addText(st[1], { x: x + 0.1, y: 2.8, w: 1.9, h: 0.6, fontFace: F, fontSize: 12, color: C.ink, align: "center", margin: 0, valign: "top", isTextBox: true });
  });
  s.addText("Latency was not measured on ESP32 hardware.", { x: 0.5, y: 4.0, w: 9, h: 0.4, fontFace: F, fontSize: 13, italic: true, color: C.grey, margin: 0, isTextBox: true });
  footer(s, 8);

  // 9 Challenges
  s = pres.addSlide(); header(s, "Challenges and lessons", "What went wrong, and what changed");
  s.addText([
    { text: "No labels in the data → built a fault-injection study with known ground truth", options: { bullet: true, breakLine: true } },
    { text: "Evaluation exposed a false spike right after a stuck-sensor episode → reset the averaging window on stuck; added regression test UT15", options: { bullet: true, breakLine: true } },
    { text: "Mixed device / room mapping → documented as simulated event log; no per-device claims", options: { bullet: true, breakLine: true } },
    { text: "No hardware → swappable bus, reference firmware, wiring and BOM for a hardware phase", options: { bullet: true, breakLine: true } },
    { text: "Not yet verified: real ESP32, live HiveMQ broker, real Telegram delivery", options: { bullet: true, color: C.red } }],
    { x: 0.5, y: 1.5, w: 9, h: 3.4, fontFace: F, fontSize: 15, color: C.ink, paraSpaceAfter: 10, valign: "top", isTextBox: true });
  footer(s, 9);

  // 10 Demo & next
  s = pres.addSlide(); header(s, "Live demo and next steps", "streamlit run dashboard/app.py");
  s.addText([
    { text: "Demo flow", options: { bold: true, color: C.mid, breakLine: true } },
    { text: "Replay slider → live alert banner", options: { bullet: true, breakLine: true } },
    { text: "Change thresholds → alerts update", options: { bullet: true, breakLine: true } },
    { text: "Filter by room / date; download alert log", options: { bullet: true, breakLine: true } },
    { text: "Telegram test alert (dry run)", options: { bullet: true } }],
    { x: 0.5, y: 1.5, w: 4.3, h: 3.2, fontFace: F, fontSize: 15, color: C.ink, paraSpaceAfter: 8, valign: "top", isTextBox: true });
  s.addText([
    { text: "Next steps", options: { bold: true, color: C.mid, breakLine: true } },
    { text: "Deploy on ESP32 + HiveMQ", options: { bullet: true, breakLine: true } },
    { text: "Add relay control for fan / AC", options: { bullet: true, breakLine: true } },
    { text: "Add air-quality (MQ-135) data", options: { bullet: true, breakLine: true } },
    { text: "Isolation Forest as second-stage detector", options: { bullet: true } }],
    { x: 5.2, y: 1.5, w: 4.3, h: 3.2, fontFace: F, fontSize: 15, color: C.ink, paraSpaceAfter: 8, valign: "top", isTextBox: true });
  footer(s, 10);

  await pres.writeFile({ fileName: path.join(ROOT, "docs/Final_Presentation.pptx") });
  console.log("deck ok");
})();
