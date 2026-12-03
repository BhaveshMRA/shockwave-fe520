"""Data module: download, clean and validate stock prices.

Owner: Bhavesh Maurya

Uses yfinance to download prices, pandas to clean them and datetime to read
dates. Every public function checks its inputs and raises ShockwaveError with
a clear message when something is wrong.
"""
import os
from datetime import date, datetime

import pandas as pd
import yfinance as yf

from .errors import ShockwaveError


def parse_date(value, name="date"):
    """Turn '2025-04-03', a datetime or a date into a pandas Timestamp.

    >>> parse_date("2025-04-03")
    Timestamp('2025-04-03 00:00:00')
    """
    if isinstance(value, (datetime, date, pd.Timestamp)):
        return pd.Timestamp(value).normalize()
    if isinstance(value, str):
        try:
            return pd.Timestamp(datetime.strptime(value.strip(), "%Y-%m-%d"))
        except ValueError:
            raise ShockwaveError(
                f"{name} '{value}' is not a valid date. "
                "Use the format YYYY-MM-DD, for example '2025-04-03'."
            ) from None
    raise ShockwaveError(
        f"{name} must be a text date like '2025-04-03' or a datetime, "
        f"not {type(value).__name__}."
    )


def clean_tickers(tickers):
    """Accept 'NVDA' or ['nvda', 'SPY'] and return ['NVDA', 'SPY'] (no duplicates)."""
    if isinstance(tickers, str):
        tickers = [tickers]
    try:
        tickers = list(tickers)
    except TypeError:
        raise ShockwaveError(
            "tickers must be a ticker symbol like 'NVDA' or a list like ['NVDA', 'SPY']."
        ) from None
    if not tickers:
        raise ShockwaveError("Please give at least one ticker symbol.")
    bad = [t for t in tickers if not isinstance(t, str) or not t.strip()]
    if bad:
        raise ShockwaveError(f"Every ticker must be a non-empty text symbol; these are not: {bad}.")
    return list(dict.fromkeys(t.strip().upper() for t in tickers))


def clean_prices(prices):
    """Tidy a price table: sorted dates, numbers only, no empty columns, small gaps filled."""
    if not isinstance(prices, pd.DataFrame):
        raise ShockwaveError(f"prices must be a pandas DataFrame, not {type(prices).__name__}.")
    out = prices.copy()
    try:
        out.index = pd.to_datetime(out.index)
    except (ValueError, TypeError):
        raise ShockwaveError("The price table's index must contain dates.") from None
    if getattr(out.index, "tz", None) is not None:
        out.index = out.index.tz_localize(None)
    out = out[~out.index.duplicated(keep="last")].sort_index()
    out = out.apply(pd.to_numeric, errors="coerce")
    out = out.dropna(axis=1, how="all").dropna(axis=0, how="all")
    out = out.ffill(limit=3)  # ponytail: fills holiday/halt gaps up to 3 days; longer gaps stay NaN on purpose
    if (out <= 0).any().any():
        raise ShockwaveError("Prices must be positive numbers; found zero or negative values.")
    out.columns.name = None
    return out


def load_csv(path):
    """Load a price table saved earlier (first column = dates, one column per ticker)."""
    try:
        raw = pd.read_csv(path, index_col=0, parse_dates=True)
    except FileNotFoundError:
        raise ShockwaveError(f"No file found at '{path}'.") from None
    except (pd.errors.EmptyDataError, pd.errors.ParserError) as exc:
        raise ShockwaveError(f"'{path}' is not a readable price CSV ({exc}).") from None
    return clean_prices(raw)


def load_prices(tickers, start, end, cache=None):
    """Download daily (dividend- and split-adjusted) closing prices from Yahoo Finance.

    Parameters
    ----------
    tickers : str or list of str   e.g. ['NVDA', 'SPY']
    start, end : 'YYYY-MM-DD' text or datetime (end is included)
    cache : optional CSV path. A good download is saved there; if a later
            download fails (no internet), the saved copy is used instead.

    Returns a DataFrame: one row per trading day, one column per ticker.
    Tickers Yahoo does not know are dropped with a warning, not a crash.
    """
    tickers = clean_tickers(tickers)
    start, end = parse_date(start, "start"), parse_date(end, "end")
    if start >= end:
        raise ShockwaveError(f"start ({start.date()}) must be before end ({end.date()}).")
    if start > pd.Timestamp.today():
        raise ShockwaveError(f"start ({start.date()}) is in the future; there is no data yet.")

    try:
        raw = yf.download(tickers, start=start, end=end + pd.Timedelta(days=1),
                          auto_adjust=True, progress=False)
        if raw is None or raw.empty:
            raise ShockwaveError("Yahoo Finance returned no rows")
        prices = raw["Close"]
        if isinstance(prices, pd.Series):
            prices = prices.to_frame(tickers[0])
        prices = clean_prices(prices)
    except Exception as exc:  # network down, Yahoo change, bad symbols...
        if cache and os.path.exists(cache):
            print(f"[shockwave] Download failed ({exc}). Using saved copy '{cache}'.")
            saved = load_csv(cache)
            return saved[[t for t in tickers if t in saved.columns]]
        raise ShockwaveError(
            f"Could not download prices for {tickers}: {exc}. "
            "Check your internet connection and the ticker symbols."
        ) from exc

    missing = [t for t in tickers if t not in prices.columns]
    if missing:
        print(f"[shockwave] Warning: no data for {missing}; check the symbols. Continuing without them.")
    if cache:
        prices.to_csv(cache)
    return prices


def to_returns(prices):
    """Daily percentage changes as decimals (0.05 = +5%). First row is dropped."""
    prices = clean_prices(prices)
    if len(prices) < 2:
        raise ShockwaveError("Need at least two days of prices to compute returns.")
    return prices.pct_change(fill_method=None).iloc[1:]
