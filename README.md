# ShockWave 🌊 — how headlines move markets

**ShockWave** is a small Python package that answers one everyday question:

> *"The news said stocks crashed because of X. Was it really X, or was the whole market just falling?"*

It downloads real prices from Yahoo Finance, learns how a stock *normally* moves with the market,
and measures the extra move on a news day (the **abnormal return**). It then scores the damage
(drawdown, Value at Risk, days to recover) and draws the charts.

We used it on the biggest market shocks of 2025–2026: the **DeepSeek AI shock**, the **"Liberation Day"
tariffs** and the **90-day tariff pause**, and the **November 2026 AI selloff** (Nvidia crash and
record rebound).

FE 520 final project · Stevens Institute of Technology · Team: **Bhavesh Maurya, Sanjana Malavalli Suresh, Neha Sridhara**

![News-day abnormal returns](results/figures/heatmap_day0_abnormal.png)

---

## Who is it for?

- **Students and beginner investors** who want to check a headline against data.
- **Analysts** who need a quick, reproducible event study without heavy libraries.
- **Teachers** who want a readable example of an event study in plain pandas/numpy.

## What's inside (4 modules)

| Module | Owner | What it does | Main functions |
|---|---|---|---|
| `shockwave.data` | Bhavesh | Download, clean, validate prices | `load_prices`, `load_csv`, `clean_prices`, `to_returns`, `parse_date` |
| `shockwave.events` | Sanjana Malavalli Suresh | Event study: abnormal return, CAR, t-test; blind shock detector; real event catalog | `event_study`, `scan_events`, `find_shock_days`, `EVENTS` |
| `shockwave.risk` | Neha Sridhara | Volatility, drawdown, Value at Risk, recovery time, one-line shock scorecard | `annualized_volatility`, `max_drawdown`, `value_at_risk`, `recovery_days`, `shock_scorecard` |
| `shockwave.plots` | Neha Sridhara | Charts for everything above | `plot_event_prices`, `plot_car`, `plot_heatmap`, `plot_shock_timeline`, `plot_drawdown`, `plot_volatility` |

Only the allowed packages are used: **pandas, numpy, matplotlib, datetime, yfinance**
(plus Python's built-in `math` and `os`).

![Architecture](results/figures/diagram_architecture.png)

## Installation

```bash
git clone https://github.com/BhaveshMRA/shockwave-fe520.git
cd shockwave-fe520
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -e .                                       # installs pandas, numpy, matplotlib, yfinance
```

Check it works (no internet needed):

```bash
python tests/test_shockwave.py
```

## Quick start

```python
import shockwave as sw

# 1. Data: prices for Nvidia and the S&P 500 fund
prices = sw.load_prices(["NVDA", "SPY"], "2024-06-01", "2025-06-30")
returns = sw.to_returns(prices)

# 2. Event study: Nvidia on the DeepSeek day (27 Jan 2025)
path, summary = sw.event_study(returns, "NVDA", "2025-01-27", market="SPY")
print(f"Nvidia fell {summary['day0_return']:.1%}; the market explains only "
      f"{summary['day0_return'] - summary['day0_abnormal']:.1%} of it.")
print(f"Abnormal move {summary['day0_abnormal']:.1%}, p-value {summary['p_value']:.3f}")

# 3. Risk: how long until the price came back?
print(sw.recovery_days(prices, "NVDA", "2025-01-27"), "trading days to recover")

# 4. Charts
sw.plots.plot_car({"NVDA": path}, save="nvda_deepseek.png")
```

Output (real data):

```
Nvidia fell -17.0%; the market explains only -3.7% of it.
Abnormal move -13.2%, p-value 0.017
92 trading days to recover
```

## More use cases

**Study many stocks and events at once** — failures are recorded, not fatal:

```python
table = sw.scan_events(returns, ["NVDA", "AAPL", "GLD"], sw.EVENTS, market="SPY")
```

**Use your own events:**

```python
import pandas as pd
my_events = pd.DataFrame({"name": ["Fed rate cut"], "date": ["2025-09-17"]})
sw.scan_events(returns, ["NVDA", "TLT"], my_events)
```

**Find shocks without knowing the news** (days that moved more than 4× the usual size):

```python
sw.find_shock_days(returns, "SPY", z=4.0)
```

**Work offline:** pass `cache="prices.csv"` to `load_prices`. A good download is saved; if the
internet is down next time, the saved copy is used automatically. Or call `sw.load_csv("prices.csv")`.

## The full case study

```bash
python examples/run_analysis.py      # downloads data, writes results/ and results/figures/
python docs/make_diagrams.py         # redraws the diagrams used in the report
```

It studies 6 real events × 8 assets (Nvidia, chip fund SMH, Nasdaq QQQ, Apple, emerging markets
EEM, gold GLD, Treasury bonds TLT, utilities XLU) against the S&P 500 (SPY).

## Error handling

Every mistake raises **`ShockwaveError`** with a plain-English fix instead of a long traceback:

| You do this | ShockWave says |
|---|---|
| `load_prices("NVDA", "01/27/2025", ...)` | `start '01/27/2025' is not a valid date. Use the format YYYY-MM-DD` |
| `load_prices(["NVDA", 123], ...)` | `Every ticker must be a non-empty text symbol; these are not: [123]` |
| Ticker Yahoo doesn't know | Warning, then continues with the others |
| No internet | Uses the cached CSV if you gave one; otherwise explains what to check |
| `event_study(..., "TSLA", ...)` when TSLA wasn't downloaded | `'TSLA' is not in the data. Available: [...]` |
| Event too early for the data | `Not enough history before 2024-08-05 for NVDA: need 130 trading days, have 42` |
| Event on a Saturday | Not an error: moved to the next trading day, with a note |
| `value_at_risk(r, 95)` | `level must be a decimal between 0 and 1 such as 0.95` |

```python
try:
    sw.event_study(returns, "NVDA", "2020-03-16")
except sw.ShockwaveError as e:
    print("Oops:", e)
```

## How the event study works (in plain words)

![Event window](results/figures/diagram_event_window.png)

1. **Learn "normal"** from ~6 months before the news: `stock = alpha + beta × market`
   (beta 2.6 means "when the market moves 1%, this stock usually moves 2.6%").
2. **Predict** the stock's move on news days from what the market did.
3. **Abnormal return** = actual − predicted. Add them up → **CAR**.
4. **t-test:** is the CAR bigger than everyday noise? p-value < 0.05 → "significant".

## Project layout

```
shockwave/          the package (errors, data, events, risk, plots)
tests/              offline tests with a fake market where we know the answer
examples/           run_analysis.py: the full 2025–2026 case study
results/            tables (CSV), logs and figures produced by the case study
docs/               proposal + diagram script
report/             LaTeX report (Overleaf-ready) and PDF
slides/             15-minute presentation (PPTX)
```

## Team

| Member | Role | Contribution |
|---|---|---|
| **Bhavesh Maurya** | Project lead · data & integration | `data.py`, `errors.py`, packaging, case-study script, GitHub, README |
| **Sanjana Malavalli Suresh** | Event-study analyst | `events.py` (event study, CAR, t-test, shock detector), event research |
| **Neha Sridhara** | Risk & visualization | `risk.py`, `plots.py`, diagrams, test suite, slides |

## Limitations

Market-wide shocks (tariffs) mostly show up as *market* moves, so abnormal returns are small by
design. Events close together (Nov 20 and Nov 23, 2026) overlap. News dates come from press
reports. This is an educational tool, **not investment advice**.
