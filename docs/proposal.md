# FE 520 Project Proposal — ShockWave: How Headlines Move Markets

**Team:** Bhavesh Maurya (lead), Sanjana, Neha

## 1. The package, its purpose and audience

In 2025–2026 markets were pushed around by headlines: the DeepSeek AI model (Jan 2025), the
"Liberation Day" tariffs and the 90-day pause (Apr 2025), and the November 2026 AI selloff.
News stories always give a reason for a big move, but they rarely check whether the stock moved
*more than the market itself*.

**ShockWave** is a Python package that runs an **event study** on any stock and any date:
it learns how a stock normally moves with the market, measures the extra ("abnormal") move after
the news, tests whether that move is statistically real, and scores the damage and recovery.

**Target audience:** finance students, beginner investors checking headlines, and analysts who want
a light, readable event-study tool.

## 2. Planned modules

| # | Module | Owner | Functions |
|---|---|---|---|
| 1 | Data | Bhavesh | download prices (yfinance), cache to CSV, clean (sort, dedupe, fill gaps), returns, date parsing |
| 2 | Event study | Sanjana | market model (alpha, beta), abnormal returns, CAR, t-test + p-value, multi-event scan, blind shock detector, catalog of real events |
| 3 | Risk | Neha | volatility, drawdown, Value at Risk, days to recover, shock scorecard |
| 4 | Visualization | Neha | rebased price paths, CAR paths, heatmaps, shock timeline, drawdown, volatility |

## 3. Handling user errors

One custom exception, `ShockwaveError`, with a plain-English fix in every message.

- **Wrong types:** tickers that aren't text, tables that aren't DataFrames, windows that aren't numbers.
- **Invalid values:** badly formatted dates, start after end, future dates, VaR level given as 95 instead of 0.95, negative prices.
- **Data problems:** unknown tickers (warn and continue), network failure (fall back to cached CSV), missing files, too little history before/after an event.
- **Gentle fixes:** a weekend/holiday event date is moved to the next trading day instead of failing.
- `try/except` around the yfinance download and around each pair in a multi-event scan, so one bad pair never stops the whole run.

## 4. How each allowed package is used

| Package | Use |
|---|---|
| **yfinance** | download daily adjusted close prices |
| **pandas** | price/return tables, cleaning, rolling windows, pivot tables, CSV in/out |
| **numpy** | line fit for alpha/beta (`polyfit`), square roots, percentiles, array logic |
| **matplotlib** | all charts and the report diagrams |
| **datetime** | strict `YYYY-MM-DD` date parsing and validation |

## 5. Plan

Week 1 topic & proposal · weeks 2–3 modules · week 4 tests & error handling ·
week 5 real-data case study · week 6 report · week 7 slides & rehearsal.
