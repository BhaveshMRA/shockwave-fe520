"""Event-study module: did the news really move the stock, or was it just the market?

Owner: Sanjana Malavalli Suresh

The idea in plain words:
1. Look at a "normal" period before the news (the estimation window) and learn
   how the stock usually moves with the market: stock = alpha + beta * market.
2. On and after the news day, compare what the stock actually did with what
   that normal relationship predicted. The gap is the *abnormal return*.
3. Add the gaps up (cumulative abnormal return, CAR) and run a t-test to see if
   the gap is bigger than everyday noise.

Uses numpy (line fit, square roots), pandas (tables) and the standard math
module (normal-distribution p-value).
"""
from math import erfc, sqrt

import numpy as np
import pandas as pd

from .data import parse_date
from .errors import ShockwaveError

# Real market-moving headlines of 2025-2026. "date" is the first trading day
# the market could react (e.g. tariffs were announced after the close on
# 2 April 2025, so the reaction day is 3 April).
EVENTS = pd.DataFrame([
    ("DeepSeek AI shock", "2025-01-27", "AI",
     "Chinese start-up DeepSeek shows a cheap AI model; investors fear less need for Nvidia chips."),
    ("'Liberation Day' tariffs", "2025-04-03", "Tariffs",
     "US announces sweeping tariffs on almost every trading partner after the close on 2 April."),
    ("90-day tariff pause", "2025-04-09", "Tariffs",
     "US pauses most new tariffs for 90 days; one of the biggest one-day rallies in history."),
    ("AI data-center selloff", "2026-11-05", "AI",
     "Fears of slower data-center spending push the Nasdaq into a correction."),
    ("Nvidia accounting-probe crash", "2026-11-20", "AI",
     "Reports of an SEC look into Nvidia's accounting and leadership worries hit AI stocks."),
    ("Nvidia leadership rebound", "2026-11-23", "AI",
     "Leadership worries ease and AI stocks stage a record snap-back rally."),
], columns=["name", "date", "category", "story"])


def align_event_date(index, event_date):
    """Return the row position of the first trading day on/after event_date.

    News on a weekend or holiday is measured on the next trading day.
    """
    ts = parse_date(event_date, "event_date")
    if len(index) == 0:
        raise ShockwaveError("The returns table is empty.")
    if ts < index[0] or ts > index[-1]:
        raise ShockwaveError(
            f"Event date {ts.date()} is outside the data "
            f"({index[0].date()} to {index[-1].date()}). Download a wider date range."
        )
    pos = int(index.searchsorted(ts))
    if index[pos] != ts:
        print(f"[shockwave] {ts.date()} was not a trading day; using {index[pos].date()} instead.")
    return pos


def _check_window(window, name):
    try:
        a, b = (int(x) for x in window)
    except (TypeError, ValueError):
        raise ShockwaveError(f"{name} must be two whole numbers like (-130, -11), got {window!r}.") from None
    if a > b:
        raise ShockwaveError(f"{name} start ({a}) must not be after its end ({b}).")
    return a, b


def event_study(returns, ticker, event_date, market="SPY",
                estimation=(-130, -11), window=(0, 5)):
    """Measure the abnormal move of one stock around one news event.

    returns    : daily returns table from data.to_returns (must include ticker and market)
    estimation : trading days relative to the event used to learn "normal" (default: ~6 months,
                 ending two weeks before the news so the news itself does not leak in)
    window     : trading days measured (default: news day 0 to day +5, i.e. about a week)

    Returns (path, summary):
      path    - DataFrame per day: actual, expected, abnormal, car
      summary - dict with alpha, beta, day-0 move, CAR, t-stat, p-value, significant
    """
    if not isinstance(returns, pd.DataFrame):
        raise ShockwaveError("returns must be a pandas DataFrame (use shockwave.to_returns).")
    for col in (ticker, market):
        if col not in returns.columns:
            raise ShockwaveError(f"'{col}' is not in the data. Available: {list(returns.columns)}.")
    est_lo, est_hi = _check_window(estimation, "estimation")
    win_lo, win_hi = _check_window(window, "window")
    if est_hi >= win_lo:
        raise ShockwaveError("The estimation window must end before the event window starts.")

    df = returns[[ticker, market]].dropna()
    pos = align_event_date(df.index, event_date)
    if pos + est_lo < 0:
        raise ShockwaveError(
            f"Not enough history before {df.index[pos].date()} for {ticker}: need {-est_lo} "
            f"trading days, have {pos}. Download an earlier start date."
        )
    if pos + win_hi >= len(df):
        raise ShockwaveError(
            f"Not enough data after {df.index[pos].date()} for {ticker}: need {win_hi} more "
            "trading days. Use a later end date or a shorter window."
        )

    est = df.iloc[pos + est_lo: pos + est_hi + 1]
    beta, alpha = np.polyfit(est[market], est[ticker], 1)
    residuals = est[ticker] - (alpha + beta * est[market])
    sigma = residuals.std(ddof=2)  # typical size of a "normal day" surprise

    ev = df.iloc[pos + win_lo: pos + win_hi + 1]
    path = pd.DataFrame({
        "day": np.arange(win_lo, win_lo + len(ev)),
        "actual": ev[ticker],
        "expected": alpha + beta * ev[market],
    }, index=ev.index)
    path["abnormal"] = path["actual"] - path["expected"]
    path["car"] = path["abnormal"].cumsum()

    car = path["abnormal"].sum()
    t_stat = car / (sigma * sqrt(len(path))) if sigma > 0 else float("nan")
    p_value = erfc(abs(t_stat) / sqrt(2)) if np.isfinite(t_stat) else float("nan")
    day0 = path.loc[path["day"] == 0]
    summary = {
        "ticker": ticker,
        "event_date": df.index[pos].date(),
        "alpha": alpha,
        "beta": beta,
        "day0_return": float(day0["actual"].iloc[0]) if len(day0) else float("nan"),
        "day0_abnormal": float(day0["abnormal"].iloc[0]) if len(day0) else float("nan"),
        "car": car,
        "t_stat": t_stat,
        "p_value": p_value,
        "significant": bool(p_value < 0.05),
    }
    return path, summary


def scan_events(returns, tickers, events=None, market="SPY", **kwargs):
    """Run event_study for every (ticker, event) pair and return one summary table.

    A pair that fails (e.g. a stock with too little history) is recorded with its
    error message instead of stopping the whole scan.
    """
    events = EVENTS if events is None else events
    if not {"name", "date"} <= set(events.columns):
        raise ShockwaveError("events must have 'name' and 'date' columns.")
    rows = []
    for _, ev in events.iterrows():
        for t in tickers:
            try:
                _, s = event_study(returns, t, ev["date"], market=market, **kwargs)
                rows.append({"event": ev["name"], **s, "error": ""})
            except ShockwaveError as exc:
                rows.append({"event": ev["name"], "ticker": t, "error": str(exc)})
    return pd.DataFrame(rows)


def find_shock_days(returns, ticker, z=3.0, lookback=60):
    """Spot unusually large daily moves without knowing the news in advance.

    A day is a 'shock' when its return is more than z times the stock's own typical
    daily move over the previous `lookback` days. Returns the shocks, biggest first.
    """
    if ticker not in returns.columns:
        raise ShockwaveError(f"'{ticker}' is not in the data. Available: {list(returns.columns)}.")
    if not isinstance(z, (int, float)) or z <= 0:
        raise ShockwaveError(f"z must be a positive number, got {z!r}.")
    if not isinstance(lookback, int) or lookback < 5:
        raise ShockwaveError(f"lookback must be a whole number of at least 5 days, got {lookback!r}.")
    r = returns[ticker].dropna()
    typical = r.rolling(lookback).std().shift(1)  # only past days, no peeking
    score = r / typical
    hits = score[score.abs() >= z]
    out = pd.DataFrame({"return": r[hits.index], "z_score": hits})
    return out.reindex(out["z_score"].abs().sort_values(ascending=False).index)
