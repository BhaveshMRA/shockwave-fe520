// Builds slides/ShockWave_Presentation.pptx (15 slides, ~15 minutes, speaker notes included).
// Run: NODE_PATH=<folder with pptxgenjs> node slides/build_deck.js
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.APPLY_THEME);

const FIG = path.join(__dirname, "..", "results", "figures");
const THEME = {
  name: "ShockWave",
  headFontFace: "Calibri",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "111111", lt1: "FFFFFF", dk2: "555555", lt2: "F2F2F2",
    accent1: "111111", accent2: "D93B3B", accent3: "1F6FD0", accent4: "999999", accent5: "8C8C8C", accent6: "D0D0D0",
    hlink: "1F6FD0", folHlink: "5A6472",
  },
};
const HEX = { ink: "111111", mid: "555555", grey: "999999", light: "D0D0D0", red: "D93B3B", blue: "1F6FD0" };

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "ShockWave: How Headlines Move Markets";
pres.author = "Bhavesh Maurya, Sanjana Malavalli Suresh, Neha Sridhara";
const C = pres.SchemeColor;

pres.defineSlideMaster({
  title: "TITLE",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.7, w: 5.2, h: 2.2, fontSize: 36, bold: true, color: C.text1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 3.1, w: 5.0, h: 1.5, fontSize: 16, color: C.text2, valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 8.8, h: 0.8, fontSize: 30, bold: true, color: C.text1, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { text: { text: "ShockWave  ·  FE 520", options: { x: 0.6, y: 5.2, w: 3, h: 0.3, fontSize: 10, color: C.accent5, margin: 0 } } },
  ],
  slideNumber: { x: 9.1, y: 5.2, w: 0.5, h: 0.3, fontSize: 10, color: C.accent5 },
});

// ---------- helpers ----------
function box(s, name, x, y, w, h, fill) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: name, x, y, w, h, rectRadius: 0.06, fill: { color: fill }, line: { color: fill } });
}
function bubble(s, name, x, y, w, h, fill, runs, opts = {}) {
  box(s, name + " bubble", x, y, w, h, fill);
  s.addText(runs, { objectName: name + " text", isTextBox: true, x: x + 0.18, y: y + 0.08, w: w - 0.36, h: h - 0.16, fontSize: 14, color: C.text1, valign: "middle", margin: 0, ...opts });
}
const label = (s, name, text, x, y, w) =>
  s.addText(text, { objectName: name, isTextBox: true, x, y, w, h: 0.3, fontSize: 12, bold: true, color: C.text2, margin: 0 });
const caption = (s, text, y = 4.85) =>
  s.addText(text, { objectName: "caption", isTextBox: true, x: 0.6, y, w: 8.4, h: 0.3, fontSize: 11, italic: true, color: C.text2, margin: 0 });
const head = (t, b) => [{ text: t, options: { bold: true, breakLine: true } }, { text: b, options: { fontSize: 12 } }];
const cell = (t, i) => ({ text: t, options: { bold: i === 0, color: C.text1, fill: { color: i === 0 ? C.background2 : C.background1 } } });
const hi = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.accent1 } } });
function table(s, name, rows, opts) {
  s.addTable(rows.map((r, i) => r.map((t) => (typeof t === "string" ? cell(t, i) : t))),
    { objectName: name, fontSize: 12, valign: "middle", margin: [2, 6, 2, 6], border: { type: "solid", pt: 0.75, color: "C9D1DA" }, ...opts });
}
function img(s, name, file, x, y, w, ratio, alt) {
  s.addImage({ objectName: name, path: path.join(FIG, file), x, y, w, h: w / ratio, altText: alt });
}
const chartOpts = (title, extra = {}) => ({
  showTitle: true, title, titleFontSize: 13, titleColor: HEX.ink, titleFontFace: "+mn-lt",
  showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 11, dataLabelColor: HEX.ink, dataLabelFontFace: "+mn-lt",
  catAxisLabelFontSize: 11, catAxisLabelColor: HEX.mid, catAxisLabelFontFace: "+mn-lt",
  valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" },
  catAxisLineShow: false, valAxisLineShow: false, showLegend: false, barGapWidthPct: 60, ...extra,
});
const arrowDown = (s, name, x, y) => s.addText("↓", { objectName: name, isTextBox: true, x, y, w: 0.5, h: 0.35, fontSize: 18, bold: true, color: C.accent5, align: "center", valign: "middle", margin: 0 });

// ---------- 1. Title ----------
pres.addSection({ title: "Intro" });
let s = pres.addSlide({ masterName: "TITLE", sectionTitle: "Intro" });
s.addText("When Headlines Hit: Measuring Market Shocks", { placeholder: "title" });
s.addText("ShockWave, a Python package that separates the news from the market, tested on the tariff and AI shocks of 2025–2026.", { placeholder: "body" });
s.addText([{ text: "Bhavesh Maurya, Sanjana Malavalli Suresh, Neha Sridhara", options: { breakLine: true } }, { text: "FE 520 Final Project" }], { objectName: "byline", isTextBox: true, x: 0.6, y: 4.55, w: 5.6, h: 0.6, fontSize: 13, color: C.text2, margin: 0 });
box(s, "ticker frame", 6.3, 0.4, 3.1, 4.85, C.background2);
s.addText("HEADLINES", { objectName: "ticker label", isTextBox: true, x: 6.5, y: 0.55, w: 2.7, h: 0.3, fontSize: 11, bold: true, color: C.text2, margin: 0 });
[
  ["27 Jan 2025", "DeepSeek AI shock", "NVDA  −17.0%", C.background1, C.text1, C.accent2],
  ["3 Apr 2025", "“Liberation Day” tariffs", "S&P 500  −4.9%", C.background1, C.text1, C.accent2],
  ["20 Nov 2026", "Nvidia accounting probe", "NVDA  −14.0%", C.accent1, C.background1, C.accent2],
  ["23 Nov 2026", "Nvidia rebound", "NVDA  +31.5%", C.accent1, C.background1, C.accent3],
].forEach(([d, h, move, fill, col, mc], i) => {
  const y = 0.95 + i * 1.05;
  box(s, `headline ${i + 1}`, 6.5, y, 2.7, 0.92, fill);
  s.addText([{ text: d, options: { fontSize: 10, color: col, breakLine: true } }, { text: h, options: { fontSize: 13, bold: true, color: col, breakLine: true } },
    { text: move, options: { fontSize: 13, bold: true, color: mc } }],
  { objectName: `headline text ${i + 1}`, isTextBox: true, x: 6.65, y: y + 0.05, w: 2.45, h: 0.82, valign: "middle", margin: 0 });
});
s.addNotes("[Bhavesh] Four real headlines from the last two years. Nvidia lost 17 percent on the DeepSeek day, the whole market fell 5 percent on the tariff day, and in November 2026 Nvidia fell 14 percent and then jumped 31 percent the next trading day. Every headline gives a reason. Our project asks: how much of each move was really the news, and how much was just the market? We built a Python package, ShockWave, to answer that. I'm Bhavesh; I led the project and built the data module. Sanjana Malavalli Suresh built the event-study engine and Neha Sridhara built the risk and chart modules.");

// ---------- 2. The question ----------
pres.addSection({ title: "Problem" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Problem" });
s.addText("A Big Red Number Is Not Always a Big Surprise", { placeholder: "title" });
box(s, "stat panel", 0.6, 1.4, 3.0, 3.35, C.background2);
s.addText("−17.0%", { objectName: "stat", isTextBox: true, x: 0.7, y: 1.65, w: 2.8, h: 0.9, fontSize: 48, bold: true, color: C.accent2, margin: 0, align: "center" });
s.addText("Nvidia on the DeepSeek day, 27 Jan 2025", { objectName: "stat label", isTextBox: true, x: 0.85, y: 2.6, w: 2.5, h: 0.6, fontSize: 13, color: C.text2, margin: 0, align: "center" });
s.addText("But the whole market fell 1.4% that day too.", { objectName: "stat but", isTextBox: true, x: 0.85, y: 3.5, w: 2.5, h: 0.9, fontSize: 14, bold: true, italic: true, color: C.text1, margin: 0, align: "center" });
label(s, "split label", "SPLIT THE MOVE INTO TWO PARTS", 4.0, 1.4, 5.4);
bubble(s, "actual", 4.0, 1.8, 5.4, 0.75, C.background2, [{ text: "Actual move   ", options: { bold: true } }, { text: "−17.0%", options: { bold: true, color: C.accent2 } }]);
bubble(s, "expected", 4.0, 2.7, 5.4, 0.75, C.background2, [{ text: "Market explains   ", options: { bold: true } }, { text: "−3.7%   ", options: { bold: true } }, { text: "(Nvidia usually moves 2.65× the market)", options: { fontSize: 12, color: C.text2 } }]);
bubble(s, "abnormal", 4.0, 3.6, 5.4, 0.75, C.accent1, [{ text: "The news itself   ", options: { bold: true } }, { text: "−13.2%  ", options: { bold: true, color: "FF8A8A" } }, { text: "= abnormal return", options: { fontSize: 12 } }], { color: C.background1 });
caption(s, "An event study measures the third box, and tests whether it is bigger than everyday noise.", 4.55);
s.addNotes("[Bhavesh] Here is the key idea in one slide. Nvidia fell 17 percent. But the market fell 1.4 percent, and Nvidia normally moves about 2.65 times the market, so about 3.7 percent of the fall was just the market. The remaining 13.2 percent is the part only the news can explain. That gap is called the abnormal return, and measuring it is called an event study. ShockWave automates this for any stock and any date.");

// ---------- 3. Package at a glance ----------
pres.addSection({ title: "Package" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Package" });
s.addText("ShockWave: Four Modules, Five Allowed Libraries", { placeholder: "title" });
[
  ["data", "Bhavesh Maurya", "download · clean · validate · returns · offline cache", C.accent1, C.background1],
  ["events", "Sanjana Malavalli Suresh", "event study · CAR · t-test · shock detector · event catalog", C.accent2, C.background1],
  ["risk", "Neha Sridhara", "volatility · drawdown · Value at Risk · recovery days", C.background2, C.text1],
  ["plots", "Neha Sridhara", "price paths · CAR · heatmaps · timelines · drawdown", C.background2, C.text1],
].forEach(([m, who, body, fill, col], i) => {
  const x = 0.6 + i * 2.25;
  box(s, `module ${m}`, x, 1.4, 2.05, 2.35, fill);
  s.addText([{ text: m + ".py", options: { bold: true, fontSize: 20, breakLine: true } }, { text: who, options: { fontSize: 12, italic: true, breakLine: true } }, { text: " ", options: { fontSize: 6, breakLine: true } }, { text: body, options: { fontSize: 12 } }],
    { objectName: `module ${m} text`, isTextBox: true, x: x + 0.15, y: 1.55, w: 1.75, h: 2.05, valign: "top", color: col, margin: 0 });
});
label(s, "libs label", "ONLY THE ALLOWED PACKAGES", 0.6, 3.95, 8.8);
table(s, "libs table", [
  ["yfinance", "pandas", "numpy", "matplotlib", "datetime"],
  [{ text: "download prices", options: {} }, { text: "tables, cleaning, rolling windows", options: {} }, { text: "line fit (alpha, beta), stats", options: {} }, { text: "every chart and diagram", options: {} }, { text: "strict date checks", options: {} }],
], { x: 0.6, y: 4.25, w: 8.8, colW: [1.6, 2.1, 1.9, 1.7, 1.5], rowH: 0.3, fontSize: 11 });
s.addNotes("[Bhavesh] The package has four modules, one more than required. Data, which I wrote, downloads prices from Yahoo Finance, cleans them and works offline from a saved copy. Events, Sanjana Malavalli Suresh's module, does the event study and the statistics. Risk and plots, Neha Sridhara's modules, measure the damage and draw every chart. We used only the five allowed libraries. No machine learning: the only model is a straight line fitted with numpy.");

// ---------- 4. Workflow ----------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Package" });
s.addText("From Headline to Answer in Seven Steps", { placeholder: "title" });
const steps = [["Pick events", "real 2025–26 news"], ["Download", "yfinance, 9 tickers"], ["Clean", "sort, dedupe, fill gaps"], ["Learn normal", "alpha + beta × market"], ["Measure gap", "abnormal return, CAR"], ["Test", "t-stat, p-value"], ["Score + plot", "risk, charts, tables"]];
steps.forEach(([h, b], i) => {
  const x = 0.6 + i * 1.27;
  const dark = i >= 3 && i <= 5;
  box(s, `step ${i + 1}`, x, 1.55, 1.12, 1.9, dark ? C.accent1 : C.background2);
  s.addText([{ text: String(i + 1), options: { fontSize: 26, bold: true, color: dark ? C.accent2 : C.accent5, breakLine: true } }, { text: h, options: { fontSize: 13, bold: true, breakLine: true } }, { text: b, options: { fontSize: 11 } }],
    { objectName: `step ${i + 1} text`, isTextBox: true, x: x + 0.1, y: 1.65, w: 0.92, h: 1.7, valign: "top", color: dark ? C.background1 : C.text1, margin: 0 });
  if (i < steps.length - 1) s.addText("→", { objectName: `step arrow ${i + 1}`, isTextBox: true, x: x + 1.1, y: 2.3, w: 0.2, h: 0.4, fontSize: 14, bold: true, color: C.accent5, align: "center", margin: 0 });
});
s.addText([{ text: "One command runs it all: ", options: { bold: true, color: C.text1 } }, { text: "python examples/run_analysis.py", options: { fontFace: "Courier New", color: C.text1 } },
  { text: "  →  12 result tables and 18 charts from real data, 6 events × 8 assets.", options: { color: C.text2 } }],
{ objectName: "workflow takeaway", isTextBox: true, x: 0.6, y: 3.8, w: 8.8, h: 0.7, fontSize: 14, margin: 0, valign: "top" });
s.addNotes("[Bhavesh] This is the workflow. We pick real events, download prices, clean them, then the dark steps are the event study: learn the normal relationship, measure the gap, test it. Finally we score the risk and draw charts. One script runs the whole case study from scratch and produces every table and chart you'll see today. Now Sanjana Malavalli Suresh will explain the method.");

// ---------- 5. Method ----------
pres.addSection({ title: "Method" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Method" });
s.addText("Event Study: Learn Normal, Measure the Gap", { placeholder: "title" });
s.addShape(pres.shapes.LINE, { objectName: "time axis", x: 0.6, y: 2.05, w: 8.8, h: 0, line: { color: C.accent6, width: 1.5, endArrowType: "triangle" } });
box(s, "estimation window", 0.6, 1.7, 5.0, 0.7, C.accent1);
s.addText("Estimation window: day −130 to −11", { objectName: "estimation text", isTextBox: true, x: 0.75, y: 1.7, w: 4.7, h: 0.7, fontSize: 14, bold: true, color: C.background1, valign: "middle", margin: 0 });
box(s, "gap window", 5.75, 1.7, 1.0, 0.7, C.background2);
s.addText("gap", { objectName: "gap text", isTextBox: true, x: 5.75, y: 1.7, w: 1.0, h: 0.7, fontSize: 12, color: C.text2, align: "center", valign: "middle", margin: 0 });
box(s, "event window", 6.9, 1.7, 2.5, 0.7, C.accent2);
s.addText("Event: day 0 to +5", { objectName: "event text", isTextBox: true, x: 7.0, y: 1.7, w: 2.3, h: 0.7, fontSize: 14, bold: true, color: C.background1, valign: "middle", margin: 0 });
s.addText("news day ↓", { objectName: "news marker", isTextBox: true, x: 6.9, y: 1.35, w: 1.4, h: 0.3, fontSize: 11, bold: true, color: C.accent2, margin: 0 });
[
  ["1  Learn normal", "stock = α + β × market\nβ = 2.65: moves 2.65× the market"],
  ["2  Measure the gap", "abnormal = actual − expected\nCAR = sum over the news week"],
  ["3  Test it", "t = CAR ÷ (σ × √days)\np < 0.05 → bigger than noise"],
].forEach(([h, b], i) => bubble(s, `method ${i + 1}`, 0.6 + i * 2.97, 2.75, 2.85, 1.45, C.background2, head(h, b), { valign: "top", fontSize: 15 }));
caption(s, "The gap stops pre-news rumours leaking into “normal”. Windows are parameters with sensible defaults.", 4.45);
s.addNotes("[Sanjana Malavalli Suresh] The event study has three steps. First, using about six months of data that ends two weeks before the news, we fit a straight line: the stock's return equals alpha plus beta times the market's return. Beta is the stock's gear ratio. Second, on the news day and the five days after, we compare what the stock actually did with what the line predicted. The difference is the abnormal return, and adding them up gives the cumulative abnormal return, CAR. Third, we divide the CAR by the size of a normal day's surprise to get a t-statistic and a p-value. Below 0.05 means the move is bigger than everyday noise.");

// ---------- 6. Events ----------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Method" });
s.addText("Six Real Shocks, Eight Assets", { placeholder: "title" });
s.addShape(pres.shapes.LINE, { objectName: "timeline", x: 0.6, y: 1.95, w: 8.8, h: 0, line: { color: C.accent6, width: 1.5, endArrowType: "triangle" } });
[
  [0.6, "Jan 2025", "DeepSeek", "cheap Chinese AI model", C.accent2],
  [2.05, "Apr 2025", "Tariffs", "“Liberation Day”", C.accent2],
  [3.5, "Apr 2025", "Pause", "90-day tariff pause", C.accent3],
  [4.95, "Nov 2026", "AI selloff", "data-center fears", C.accent2],
  [6.4, "Nov 2026", "Nvidia probe", "SEC accounting reports", C.accent2],
  [7.85, "Nov 2026", "Rebound", "record +31.5% day", C.accent3],
].forEach(([x, d, n, b, col], i) => {
  s.addShape(pres.shapes.OVAL, { objectName: `event dot ${i + 1}`, x: x + 0.05, y: 1.83, w: 0.24, h: 0.24, fill: { color: col }, line: { color: C.background1, width: 2 } });
  s.addText(d, { objectName: `event date ${i + 1}`, isTextBox: true, x, y: 1.4, w: 1.4, h: 0.3, fontSize: 11, color: C.text2, margin: 0 });
  s.addText([{ text: n, options: { bold: true, fontSize: 14, breakLine: true } }, { text: b, options: { fontSize: 11, color: C.text2 } }],
    { objectName: `event name ${i + 1}`, isTextBox: true, x, y: 2.2, w: 1.4, h: 0.75, color: C.text1, valign: "top", margin: 0 });
});
table(s, "assets table", [
  ["AI exposure", "Trade exposure", "Safe havens", "The market"],
  ["NVDA Nvidia · SMH chips · QQQ big tech", "AAPL Apple · EEM emerging markets", "GLD gold · TLT bonds · XLU utilities", "SPY S&P 500"],
], { x: 0.6, y: 3.25, w: 8.8, colW: [2.8, 2.5, 2.4, 1.1], rowH: 0.42 });
caption(s, "628 trading days, June 2024 – December 2026. 48 stock–event pairs, none failed.", 4.45);
s.addNotes("[Sanjana Malavalli Suresh] I researched and dated the six events. Two AI shocks and two tariff events from 2025, and the November 2026 AI selloff, Nvidia crash and rebound. The date is the first day the market could react: the tariffs were announced after the close on April 2, so we use April 3. We chose eight assets with different exposures: AI stocks, trade-exposed stocks, and safe havens, all measured against the S&P 500.");

// ---------- 7. Worked example ----------
pres.addSection({ title: "Results" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
s.addText("Worked Example: DeepSeek Hit Nvidia Alone", { placeholder: "title" });
s.addChart(pres.charts.BAR, [
  { name: "Actual", labels: ["Day −1", "Day 0", "Day 1", "Day 2", "Day 3", "Day 4", "Day 5"], values: [-3.12, -16.97, 8.93, -4.10, 0.77, -3.67, -2.84] },
  { name: "Expected from market", labels: ["Day −1", "Day 0", "Day 1", "Day 2", "Day 3", "Day 4", "Day 5"], values: [-0.76, -3.74, 2.29, -1.18, 1.43, -1.40, -1.77] },
], chartOpts("Nvidia daily return, % (actual vs expected)", {
  objectName: "worked chart", x: 0.5, y: 1.25, w: 5.6, h: 3.6, barDir: "col", chartColors: [HEX.red, HEX.light],
  showLegend: true, legendPos: "b", legendFontSize: 11, legendFontFace: "+mn-lt", legendColor: HEX.mid, dataLabelFormatCode: "0.0", dataLabelFontSize: 9,
}));
[
  ["−13.5%", "abnormal return over the news week (CAR)", C.accent1, C.background1],
  ["p = 0.017", "significant: bigger than everyday noise", C.background2, C.text1],
  ["92 days", "for Nvidia to get back to its pre-DeepSeek price", C.background2, C.text1],
].forEach(([big, small, fill, col], i) => bubble(s, `worked stat ${i + 1}`, 6.4, 1.35 + i * 1.12, 3.0, 0.98, fill,
  [{ text: big, options: { bold: true, fontSize: 22, breakLine: true } }, { text: small, options: { fontSize: 12 } }], { color: col }));
s.addNotes("[Sanjana Malavalli Suresh] Here is the method on real data. Red bars are what Nvidia actually did, grey bars are what the market predicted. On day zero the market predicted minus 3.7 percent; Nvidia fell 17. The next day it bounced, but over the week the abnormal return was still minus 13.5 percent, with a p-value of 0.017, so it is statistically significant. Neha Sridhara's risk module adds that Nvidia needed 92 trading days, over four months, to get back to its old price.");

// ---------- 8. Heatmap ----------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
s.addText("All 48 Pairs: Who Was Really Hit by the News?", { placeholder: "title" });
img(s, "heatmap", "heatmap_day0_abnormal.png", 0.5, 1.25, 6.0, 2.3785, "Heatmap of news-day abnormal returns by event and ticker");
[
  ["AI shocks hit Nvidia alone", "−13.2, −6.9, +22.5 points beyond the market"],
  ["Tariffs hit everyone", "small abnormal returns, except Apple"],
  ["11 of 48 significant", "at the 5% level over the news week"],
].forEach(([h, b], i) => bubble(s, `heat takeaway ${i + 1}`, 6.75, 1.3 + i * 0.95, 2.65, 0.82, i === 0 ? C.accent1 : C.background2, head(h, b), { color: i === 0 ? C.background1 : C.text1, fontSize: 13 }));
caption(s, "News-day abnormal return, %. Red = hurt beyond the market, blue = helped. Grey = the market explains it.", 4.15);
s.addNotes("[Sanjana Malavalli Suresh] This heatmap shows all 48 stock-event pairs at once: the news-day abnormal return, after removing the market. Red means hurt by the news, blue means helped. The Nvidia column lights up on the AI events, while almost everything else is grey. Apple even gained on the DeepSeek day: cheaper AI is good news for device makers. Over the full news week, 11 of the 48 pairs are statistically significant.");

// ---------- 9. Tariffs ----------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
s.addText("Tariffs Hit Everyone, and Apple Most", { placeholder: "title" });
img(s, "tariff prices", "prices_2025-04-03.png", 0.5, 1.25, 5.6, 1.9773, "Prices around Liberation Day tariffs, rebased to 100");
[
  ["−8.4%", "Apple's abnormal return over the tariff week (p = 0.007)", C.accent1, C.background1],
  ["−23%", "Apple's lowest close vs. pre-tariff; 87 days to recover", C.background2, C.text1],
  ["+9.9%", "gold's abnormal gain in the pause week (p < 0.001)", C.background2, C.text1],
].forEach(([big, small, fill, col], i) => bubble(s, `tariff stat ${i + 1}`, 6.4, 1.3 + i * 1.12, 3.0, 0.98, fill,
  [{ text: big, options: { bold: true, fontSize: 22, breakLine: true } }, { text: small, options: { fontSize: 12 } }], { color: col }));
caption(s, "Even bonds lost value in the tariff week (CAR −5.1%): an unusual sign of stress.", 4.65);
s.addNotes("[Sanjana Malavalli Suresh] The tariff shock looks very different. On April 3 everything fell, so most abnormal returns are small: the market model already expects stocks to fall when the market falls 5 percent. The exception is Apple, the company most exposed to tariffs on Chinese manufacturing: minus 8.4 percent beyond the market over the week, 23 percent down at its lowest, and 87 trading days to recover. When the pause came, gold had the biggest abnormal gain. Even long Treasury bonds lost value in the tariff week, which is unusual for a safe haven.");

// ---------- 10. AI shocks + model limit ----------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
s.addText("Nvidia vs the Market on Four Shock Days", { placeholder: "title" });
s.addChart(pres.charts.BAR, [
  { name: "Nvidia actual", labels: ["DeepSeek", "Tariffs", "Probe crash", "Rebound"], values: [-17.0, -7.8, -14.0, 31.5] },
  { name: "Expected from market (β)", labels: ["DeepSeek", "Tariffs", "Probe crash", "Rebound"], values: [-3.7, -12.1, -7.1, 9.0] },
], chartOpts("News-day return, %", {
  objectName: "nvda chart", x: 0.5, y: 1.25, w: 5.4, h: 3.5, barDir: "col", chartColors: [HEX.ink, HEX.light],
  showLegend: true, legendPos: "b", legendFontSize: 11, legendFontFace: "+mn-lt", legendColor: HEX.mid, dataLabelFormatCode: "0.0",
}));
bubble(s, "nvda lesson 1", 6.2, 1.35, 3.2, 1.45, C.background2, head("AI news is stock news", "On DeepSeek, the probe and the rebound, Nvidia moved far beyond what the market explains."), { valign: "top" });
bubble(s, "nvda lesson 2", 6.2, 2.95, 3.2, 1.6, C.accent1, head("A straight line overshoots crashes", "On the tariff day β = 2.45 predicted −12%; Nvidia fell 7.8%. The model's limit, not a bug: we report it."), { valign: "top", color: C.background1 });
s.addNotes("[Sanjana Malavalli Suresh] This chart puts Nvidia's actual move next to what the market explains. On the AI days the black bars dwarf the grey ones: that's Nvidia-specific news. The rebound day, plus 31.5 percent, is the biggest move in our whole dataset. But look at the tariff day: the model expected minus 12 percent and Nvidia only fell 7.8. A straight-line beta overshoots on extreme days. That is a known limit of the market model, and we report it honestly rather than hide it. Now Neha Sridhara will cover risk and testing.");

// ---------- 11. Blind detector ----------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
s.addText("The Blind Detector Found Every Nvidia Event", { placeholder: "title" });
img(s, "shock timeline", "shock_timeline_nvda.png", 0.5, 1.25, 5.3, 2.267, "Nvidia daily returns with shock days circled");
table(s, "detector table", [
  ["Date", "Move", "z", "Matches"],
  ["2026-11-23", "+31.5%", "10.4", hi("Rebound")],
  ["2025-01-27", "−17.0%", "−6.7", hi("DeepSeek")],
  ["2026-11-20", "−14.0%", "−5.1", hi("Probe crash")],
  ["2025-04-09", "+18.7%", "4.4", hi("Tariff pause")],
  ["2026-11-05", "−9.3%", "−4.1", hi("AI selloff")],
], { x: 6.0, y: 1.3, w: 3.4, colW: [0.95, 0.7, 0.45, 1.3], rowH: 0.42, fontSize: 11 });
caption(s, "find_shock_days flags days more than 4× a stock's usual move, using only past data and no news. It found 5 days, all ours.", 4.35);
s.addNotes("[Neha Sridhara] To check our event list, Sanjana Malavalli Suresh's module includes a blind shock detector. It knows nothing about the news: it flags any day that moved more than four times the stock's usual daily size. For Nvidia it found exactly five days since mid-2024, and all five are our events. For the S&P 500 it found seven, including all three tariff days. So the data itself confirms we studied the real shocks.");

// ---------- 12. Risk ----------
pres.addSection({ title: "Risk and quality" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Risk and quality" });
s.addText("Risk: How Deep, and How Long to Heal", { placeholder: "title" });
s.addChart(pres.charts.BAR, [{ name: "Volatility", labels: ["NVDA", "SMH", "AAPL", "GLD", "EEM", "QQQ", "SPY", "XLU", "TLT"], values: [51.7, 43.5, 29.5, 25.5, 24.2, 23.9, 17.6, 16.0, 11.1] }],
  chartOpts("Annual volatility, Jan 2025 – Dec 2026, %", { objectName: "vol chart", x: 0.5, y: 1.25, w: 5.4, h: 3.4, barDir: "col", chartColors: [HEX.ink], dataLabelFormatCode: "0" }));
label(s, "recovery label", "TRADING DAYS TO RECOVER", 6.2, 1.3, 3.2);
[
  ["92 days", "Nvidia after DeepSeek", C.accent1, C.background1],
  ["87 days", "Apple after the tariffs", C.accent2, C.background1],
  ["1 day", "Nvidia after the probe crash", C.background2, C.text1],
].forEach(([big, small, fill, col], i) => bubble(s, `recovery ${i + 1}`, 6.2, 1.65 + i * 0.95, 3.2, 0.82, fill,
  [{ text: big, options: { bold: true, fontSize: 20, breakLine: true } }, { text: small, options: { fontSize: 12 } }], { color: col }));
caption(s, "Bad day (1 in 20): Nvidia loses ≥ 4.4%, the S&P 500 ≥ 1.6%. Max drawdown: Nvidia −47.5%, S&P 500 −18.8%.", 4.75);
s.addNotes("[Neha Sridhara] My risk module turns moves into pain people understand. Nvidia was about three times as volatile as the S&P 500. On a bad day, one in twenty, Nvidia lost at least 4.4 percent; the market 1.6. At its worst, Nvidia was 47 percent below its peak. Recovery time varies hugely: 92 trading days after DeepSeek, 87 days for Apple after the tariffs, but just one day after the November probe crash, thanks to the record rebound.");

// ---------- 13. Errors + tests ----------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Risk and quality" });
s.addText("Every Mistake Gets a Plain-English Fix", { placeholder: "title" });
img(s, "error screenshot", "screenshot_run_errors.png", 0.5, 1.25, 5.2, 1.86125, "Terminal output of the error-handling demo");
table(s, "errors table", [
  ["You type", "ShockWave does"],
  ["01/27/2025", "asks for YYYY-MM-DD"],
  ["ticker 123", "lists the bad items"],
  ["unknown ticker", "warns, keeps going"],
  ["no internet", "uses saved CSV"],
  ["Saturday event", "moves to Monday"],
  ["VaR level 95", "asks for 0.95"],
], { x: 5.95, y: 1.3, w: 3.45, colW: [1.45, 2.0], rowH: 0.36, fontSize: 11 });
bubble(s, "tests", 0.6, 4.2, 8.8, 0.6, C.accent1, [{ text: "Tests: ", options: { bold: true } }, { text: "a fake market with a hidden −10% shock. ShockWave finds it (β 1.5 recovered, p < 0.001). 30+ error checks. All pass offline.", options: { fontSize: 13 } }], { color: C.background1 });
s.addNotes("[Neha Sridhara] Error handling was a big part of the grade, so we listed every mistake a real user would make. Each raises one exception type, ShockwaveError, with a message that says how to fix it. Some cases are handled gently: unknown tickers are skipped with a warning, a Saturday event moves to Monday, and without internet the saved copy is used. For testing, I built a fake market where we know the answer: a stock with beta 1.5 and a hidden minus 10 percent shock. The tests check that ShockWave finds exactly that, plus over 30 error checks. Everything passes offline in two seconds.");

// ---------- 14. Design + challenges ----------
pres.addSection({ title: "Conclusion" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Conclusion" });
s.addText("Design Decisions and Challenges", { placeholder: "title" });
label(s, "decisions label", "WHAT WE CHOSE", 0.6, 1.3, 4.2);
[["Plain functions", "pandas in, pandas out; easy to test and combine"], ["One error type", "ShockwaveError, always with a fix"], ["Offline-first", "CSV cache and a fake-market test suite"], ["No SciPy", "p-value from math.erfc; allowed libraries only"]]
  .forEach(([h, b], i) => s.addText([{ text: h, options: { bold: true, fontSize: 15, color: C.text1, breakLine: true } }, { text: b, options: { fontSize: 13, color: C.text2 } }],
    { objectName: `decision ${i + 1}`, isTextBox: true, x: 0.6, y: 1.65 + i * 0.75, w: 4.2, h: 0.68, valign: "top", margin: 0 }));
label(s, "challenges label", "WHAT WAS HARD", 5.2, 1.3, 4.2);
[["yfinance output shapes", "multi-level columns; Series for one ticker"], ["News timing", "tariffs announced after the close → react next day"], ["Overlapping events", "crash and rebound on consecutive days"], ["Extreme days", "linear beta overshoots; reported, not hidden"]]
  .forEach(([h, b], i) => bubble(s, `challenge ${i + 1}`, 5.2, 1.65 + i * 0.75, 4.2, 0.66, C.background2, [{ text: h + "  ", options: { bold: true } }, { text: b, options: { fontSize: 12, color: C.text2 } }], { fontSize: 13 }));
s.addNotes("[Bhavesh] Quickly, our main design choices: plain functions that take and return pandas tables, one error type, offline-first design, and only allowed libraries, so the p-value comes from Python's math module rather than SciPy. The hardest parts were yfinance's changing output format, getting the timing of news right, events that overlap, and the model's limits on extreme days, which we chose to explain rather than hide.");

// ---------- 15. Conclusion ----------
s = pres.addSlide({ masterName: "TITLE", sectionTitle: "Conclusion" });
s.addText("Headlines Give Reasons. ShockWave Measures the Surprise.", { placeholder: "title" });
const take = [["AI shocks:", "Nvidia's own news, up to 22.5 points beyond the market"], ["Tariffs:", "market-wide; Apple hit hardest, 87 days to heal"], ["Recovery:", "from 1 day to over 4 months"]];
s.addText(take.flatMap(([h, b], i) => [{ text: h + " ", options: { bold: true, color: C.text1 } }, { text: b, options: i < take.length - 1 ? { breakLine: true } : {} }]),
  { placeholder: "body", fontSize: 14, paraSpaceAfter: 4 });
label(s, "team label", "WHO BUILT WHAT", 6.3, 0.75, 3.1);
[["Bhavesh Maurya", "lead · data.py · case study · GitHub", C.accent1, C.background1], ["Sanjana Malavalli Suresh", "events.py · event research · results", C.accent2, C.background1], ["Neha Sridhara", "risk.py · plots.py · tests · slides", C.background2, C.text1]]
  .forEach(([n, r, fill, col], i) => bubble(s, `team ${i + 1}`, 6.3, 1.15 + i * 1.05, 3.1, 0.88, fill, head(n, r), { color: col }));
s.addText("github.com/BhaveshMRA/shockwave-fe520  ·  Not investment advice.", { objectName: "repo", isTextBox: true, x: 6.3, y: 4.45, w: 3.1, h: 0.5, fontSize: 10, italic: true, color: C.text2, margin: 0 });
s.addNotes("[Bhavesh] To conclude: the AI shocks were Nvidia's own news, the tariff shock was mostly market-wide with Apple hit hardest, and recovery ranged from one day to over four months. The bigger lesson for anyone reading the news: a big red number is not the same as a big surprise. ShockWave measures the surprise. The code, tests, results and report are on GitHub. Thank you, and we're happy to take questions.");

(async () => {
  const out = path.join(__dirname, "ShockWave_Presentation.pptx");
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", out);
})();
