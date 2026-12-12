"""Full ShockWave case study: tariffs and the AI trade, January 2025 - December 2026.

Run from the project folder:
    python examples/run_analysis.py

Downloads real prices from Yahoo Finance, runs every module, and writes tables
to results/ and charts to results/figures/.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import shockwave as sw  # noqa: E402

OUT = os.path.join(ROOT, "results")
FIG = os.path.join(OUT, "figures")
os.makedirs(FIG, exist_ok=True)

MARKET = "SPY"  # S&P 500 fund = "the market"
TICKERS = {
    "NVDA": "Nvidia (AI chips)",
    "SMH": "Semiconductor fund",
    "QQQ": "Nasdaq-100 (big tech)",
    "AAPL": "Apple (China supply chain)",
    "EEM": "Emerging markets",
    "GLD": "Gold",
    "TLT": "Long US Treasury bonds",
    "XLU": "Utilities (defensive)",
}
START, END = "2024-06-01", "2026-12-02"
pd.set_option("display.width", 160, "display.max_columns", 20)


def banner(text):
    print("\n" + "=" * 78 + f"\n{text}\n" + "=" * 78)


def pct(x):
    return f"{x * 100:+.1f}%"


# ---------------------------------------------------------------- 1. data (Bhavesh)
banner("1. DATA - download and clean prices (module: shockwave.data)")
prices = sw.load_prices(list(TICKERS) + [MARKET], START, END, cache=os.path.join(OUT, "prices.csv"))
returns = sw.to_returns(prices)
print(f"Downloaded {prices.shape[1]} tickers x {prices.shape[0]} trading days "
      f"({prices.index[0].date()} to {prices.index[-1].date()}). Missing values after cleaning: "
      f"{int(prices.isna().sum().sum())}")
print(prices.tail(3).round(2))

events = sw.EVENTS.copy()
events.to_csv(os.path.join(OUT, "event_catalog.csv"), index=False)
print("\nEvents studied:")
print(events[["name", "date", "category"]].to_string(index=False))

# ---------------------------------------------------------------- 2. events (Sanjana Malavalli Suresh)
banner("2. EVENT STUDY - abnormal returns and significance (module: shockwave.events)")
table = sw.scan_events(returns, list(TICKERS), events, market=MARKET, window=(0, 5))
table.to_csv(os.path.join(OUT, "event_study_summary.csv"), index=False)
errors = table[table["error"] != ""]
print(f"{len(table)} stock-event pairs studied, {len(errors)} skipped with an error.")
show = table[["event", "ticker", "beta", "day0_return", "day0_abnormal", "car", "t_stat", "p_value", "significant"]]
print(show.round(3).to_string(index=False))

day0 = table.pivot(index="event", columns="ticker", values="day0_abnormal").loc[events["name"], list(TICKERS)] * 100
car = table.pivot(index="event", columns="ticker", values="car").loc[events["name"], list(TICKERS)] * 100
sig = table.pivot(index="event", columns="ticker", values="significant").loc[events["name"], list(TICKERS)]
day0.round(2).to_csv(os.path.join(OUT, "day0_abnormal_pct.csv"))
car.round(2).to_csv(os.path.join(OUT, "car_0_5_pct.csv"))
sw.plots.plot_heatmap(day0, title="News-day abnormal return (%): the move the market alone can't explain",
                      save=os.path.join(FIG, "heatmap_day0_abnormal.png"))
sw.plots.plot_heatmap(car, title="Abnormal return over the news week, days 0 to +5 (%)",
                      save=os.path.join(FIG, "heatmap_car_week.png"))
print(f"\nSignificant at 5%: {int(sig.values.sum())} of {sig.size} stock-event pairs.")

groups = {"AI": ["NVDA", "SMH", "QQQ", "XLU", "GLD"], "Tariffs": ["AAPL", "EEM", "SMH", "GLD", "TLT"]}
for _, ev in events.iterrows():
    paths = {}
    for t in groups[ev["category"]]:
        try:
            paths[t], _ = sw.event_study(returns, t, ev["date"], market=MARKET, window=(-5, 5))
        except sw.ShockwaveError as exc:
            print(f"  skip {t}: {exc}")
    slug = ev["date"]
    sw.plots.plot_car(paths, title=f"{ev['name']} ({ev['date']}): cumulative abnormal return",
                      save=os.path.join(FIG, f"car_{slug}.png"))
    sw.plots.plot_event_prices(prices, groups[ev["category"]] + [MARKET], ev["date"], before=15, after=25,
                               title=f"{ev['name']}: prices rebased to 100",
                               save=os.path.join(FIG, f"prices_{slug}.png"))
    plt.close("all")

# A worked example, step by step, for the report.
path, s = sw.event_study(returns, "NVDA", "2025-01-27", market=MARKET, window=(-5, 5))
path.round(4).to_csv(os.path.join(OUT, "worked_example_nvda_deepseek.csv"))
print("\nWorked example - Nvidia on the DeepSeek day:")
print(f"  normal relationship learned: NVDA = {s['alpha'] * 100:.3f}% + {s['beta']:.2f} x SPY")
print(path.round(4).to_string())

banner("2b. SHOCK DETECTOR - find big days without being told the news")
detected = {}
for t in [MARKET, "NVDA"]:
    shocks = sw.find_shock_days(returns, t, z=4.0, lookback=60)
    detected[t] = shocks
    shocks.round(4).to_csv(os.path.join(OUT, f"shock_days_{t}.csv"))
    print(f"\n{t}: {len(shocks)} days moved more than 4x their usual size. Top 8:")
    print((shocks.head(8) * [100, 1]).round(2).rename(columns={"return": "return_%"}))
labels = {"2025-01-27": "DeepSeek", "2025-04-04": "Tariffs", "2025-04-09": "Tariff pause",
          "2026-11-05": "AI data-center selloff", "2026-11-20": "Nvidia probe", "2026-11-23": "Rebound"}
sw.plots.plot_shock_timeline(returns, MARKET, detected[MARKET], labels=labels,
                             title="S&P 500 (SPY): every daily move, shock days circled",
                             save=os.path.join(FIG, "shock_timeline_spy.png"))
sw.plots.plot_shock_timeline(returns, "NVDA", detected["NVDA"], labels=labels,
                             title="Nvidia: every daily move, shock days circled",
                             save=os.path.join(FIG, "shock_timeline_nvda.png"))
plt.close("all")

# ---------------------------------------------------------------- 3. risk (Neha Sridhara)
banner("3. RISK - how deep was the pain, how fast did it heal? (module: shockwave.risk)")
cards = []
for _, ev in events.iterrows():
    for t in list(TICKERS) + [MARKET]:
        try:
            cards.append({"event": ev["name"], **sw.shock_scorecard(prices, t, ev["date"], horizon=5)})
        except sw.ShockwaveError as exc:
            print(f"  skip {t} / {ev['name']}: {exc}")
cards = pd.DataFrame(cards)
cards.to_csv(os.path.join(OUT, "shock_scorecards.csv"), index=False)
print(cards[["event", "ticker", "day_move", "week_move", "worst_drop", "recovery_days",
             "vol_before", "vol_after"]].round(3).to_string(index=False))

period = returns.loc["2025-01-01":]
risk = pd.DataFrame({
    "volatility": sw.annualized_volatility(period),
    "max_drawdown": sw.max_drawdown(prices.loc["2025-01-01":]),
    "VaR_95": sw.value_at_risk(period, 0.95),
    "VaR_99": sw.value_at_risk(period, 0.99),
}).loc[list(TICKERS) + [MARKET]]
risk.round(4).to_csv(os.path.join(OUT, "risk_summary.csv"))
print("\nRisk summary, Jan 2025 - Dec 2026 (decimals: 0.30 = 30%):")
print(risk.round(3))

sw.plots.plot_drawdown(prices.loc["2025-01-01":], ["NVDA", "SMH", "EEM", "GLD", MARKET],
                       save=os.path.join(FIG, "drawdown.png"))
sw.plots.plot_volatility(returns.loc["2025-01-01":], ["NVDA", "EEM", "GLD", MARKET], window=20,
                         events=list(events["date"]), save=os.path.join(FIG, "volatility.png"))
plt.close("all")

# ---------------------------------------------------------------- 4. error handling
banner("4. ERROR HANDLING DEMO - every mistake gives a friendly message")
mistakes = [
    ("Date in the wrong format", lambda: sw.load_prices("NVDA", "01/27/2025", "2025-03-01")),
    ("Start after end", lambda: sw.load_prices("NVDA", "2025-06-01", "2025-01-01")),
    ("Ticker is a number", lambda: sw.load_prices(["NVDA", 123], "2025-01-01", "2025-03-01")),
    ("Ticker not in the data", lambda: sw.event_study(returns, "TSLA", "2025-04-03")),
    ("Event before our data starts", lambda: sw.event_study(returns, "NVDA", "2020-03-16")),
    ("Too little history before event", lambda: sw.event_study(returns, "NVDA", "2024-08-05")),
    ("Too little data after event", lambda: sw.event_study(returns, "NVDA", "2026-12-01")),
    ("Window given backwards", lambda: sw.event_study(returns, "NVDA", "2025-04-03", window=(5, 0))),
    ("VaR level as a percent", lambda: sw.value_at_risk(returns["NVDA"], 95)),
    ("Missing CSV file", lambda: sw.load_csv("prices_2019.csv")),
]
lines = []
for label, call in mistakes:
    try:
        call()
        msg = "no error (unexpected)"
    except sw.ShockwaveError as exc:
        msg = str(exc)
    lines.append(f"- {label}\n    -> ShockwaveError: {msg}")
print("\n".join(lines))
with open(os.path.join(OUT, "error_handling_demo.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\nWeekend date is moved, not rejected:")
_, wk = sw.event_study(returns, "NVDA", "2025-04-05")
print(f"  event_date used: {wk['event_date']}")

banner("DONE")
print(f"Tables: {sorted(f for f in os.listdir(OUT) if f.endswith(('.csv', '.txt')))}")
print(f"Charts: {len(os.listdir(FIG))} PNG files in results/figures/")
