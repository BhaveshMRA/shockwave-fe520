"""Risk module: how much pain did a shock cause, and how fast did it heal?

Owner: Neha Sridhara

Plain-English measures built with numpy and pandas:
- volatility     : how wildly a stock swings (annualised, 0.30 = 30% a year)
- max drawdown   : the worst fall from a previous peak
- value at risk  : "on a bad day (1 in 20), you could lose at least this much"
- recovery days  : trading days until the price got back to its pre-news level
"""
import numpy as np
import pandas as pd

from .data import clean_prices, parse_date
from .errors import ShockwaveError
from .events import align_event_date

TRADING_DAYS = 252


def annualized_volatility(returns, window=None):
    """Yearly volatility. With window=20 you get a rolling 20-day version over time."""
    if not isinstance(returns, (pd.Series, pd.DataFrame)):
        raise ShockwaveError("returns must be a pandas Series or DataFrame.")
    if window is None:
        return returns.std() * np.sqrt(TRADING_DAYS)
    if not isinstance(window, int) or window < 2:
        raise ShockwaveError(f"window must be a whole number of at least 2, got {window!r}.")
    return returns.rolling(window).std() * np.sqrt(TRADING_DAYS)


def drawdown(prices):
    """How far below its running peak the price is each day (0 = at a new high)."""
    prices = clean_prices(prices if isinstance(prices, pd.DataFrame) else pd.DataFrame(prices))
    return prices / prices.cummax() - 1


def max_drawdown(prices):
    """Worst peak-to-trough fall for each column (e.g. -0.35 = fell 35% from its high)."""
    return drawdown(prices).min()


def value_at_risk(returns, level=0.95):
    """Historical one-day Value at Risk as a positive loss (0.04 = could lose 4% on a bad day)."""
    if not isinstance(level, float) or not 0 < level < 1:
        raise ShockwaveError(f"level must be a decimal between 0 and 1 such as 0.95, got {level!r}.")
    if not isinstance(returns, (pd.Series, pd.DataFrame)):
        raise ShockwaveError("returns must be a pandas Series or DataFrame.")
    clean = returns.dropna()
    if len(clean) < 20:
        raise ShockwaveError("Need at least 20 days of returns for a meaningful Value at Risk.")
    return -clean.quantile(1 - level)


def recovery_days(prices, ticker, event_date):
    """Trading days after the news until the price closed back at its pre-news level.

    Returns None if it has not recovered by the end of the data.
    """
    if ticker not in prices.columns:
        raise ShockwaveError(f"'{ticker}' is not in the data. Available: {list(prices.columns)}.")
    p = prices[ticker].dropna()
    pos = align_event_date(p.index, event_date)
    if pos == 0:
        raise ShockwaveError("Need at least one day of prices before the event.")
    before = p.iloc[pos - 1]
    after = p.iloc[pos:]
    healed = np.flatnonzero(after.values >= before)
    return int(healed[0]) if len(healed) else None


def shock_scorecard(prices, ticker, event_date, horizon=20):
    """One-line summary of a shock for one stock.

    day_move      : change on the news day
    week_move     : change over the news day + 4 more trading days
    worst_drop    : lowest close within `horizon` days vs. the pre-news close
    recovery_days : see recovery_days()
    vol_before / vol_after : annualised volatility 60 days before vs. `horizon` days after
    """
    if not isinstance(horizon, int) or horizon < 5:
        raise ShockwaveError(f"horizon must be a whole number of at least 5, got {horizon!r}.")
    if ticker not in prices.columns:
        raise ShockwaveError(f"'{ticker}' is not in the data. Available: {list(prices.columns)}.")
    p = prices[ticker].dropna()
    pos = align_event_date(p.index, parse_date(event_date, "event_date"))
    if pos < 61 or pos + horizon >= len(p):
        raise ShockwaveError(f"Need 61 trading days before and {horizon} after the event for {ticker}.")
    base = p.iloc[pos - 1]
    r = p.pct_change(fill_method=None)
    return {
        "ticker": ticker,
        "event_date": p.index[pos].date(),
        "day_move": p.iloc[pos] / base - 1,
        "week_move": p.iloc[pos + 4] / base - 1,
        "worst_drop": p.iloc[pos: pos + horizon + 1].min() / base - 1,
        "recovery_days": recovery_days(prices, ticker, p.index[pos]),
        "vol_before": r.iloc[pos - 60: pos].std() * np.sqrt(TRADING_DAYS),
        "vol_after": r.iloc[pos: pos + horizon].std() * np.sqrt(TRADING_DAYS),
    }
