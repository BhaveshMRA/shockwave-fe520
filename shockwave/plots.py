"""Visualization module: charts that tell the story of a market shock.

Owner: Neha Sridhara

All charts use matplotlib, return the Figure, and save a PNG when `save` is
given. Colors follow one fixed order so a ticker keeps its color everywhere.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

from .data import clean_prices
from .errors import ShockwaveError
from .events import align_event_date

PALETTE = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
LOSS_GAIN = LinearSegmentedColormap.from_list("loss_gain", ["#ec4647", "#efefef", "#257de0"])

plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
    "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "axes.titlesize": 12, "legend.frameon": False,
})


def _finish(fig, save):
    fig.tight_layout()
    if save:
        try:
            fig.savefig(save, dpi=200, bbox_inches="tight")
        except OSError as exc:
            raise ShockwaveError(f"Could not save the chart to '{save}': {exc}") from None
    return fig


def _need(df, cols):
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise ShockwaveError(f"{missing} not in the data. Available: {list(df.columns)}.")


def plot_event_prices(prices, tickers, event_date, before=20, after=30, title=None, save=None):
    """Prices rebased to 100 on the day before the news, so every ticker starts level."""
    prices = clean_prices(prices)
    _need(prices, tickers)
    if len(tickers) > len(PALETTE):
        raise ShockwaveError(f"Plot at most {len(PALETTE)} tickers at once so colors stay readable.")
    pos = align_event_date(prices.index, event_date)
    lo, hi = max(pos - before, 0), min(pos + after, len(prices) - 1)
    win = prices.iloc[lo: hi + 1][tickers]
    rebased = win / prices[tickers].iloc[pos - 1] * 100
    days = np.arange(lo - pos, hi - pos + 1)

    fig, ax = plt.subplots(figsize=(8, 4.2))
    for i, t in enumerate(tickers):
        ax.plot(days, rebased[t].values, lw=2, color=PALETTE[i], label=t)
        ax.annotate(t, (days[-1], rebased[t].values[-1]), xytext=(4, 0), textcoords="offset points",
                    va="center", fontsize=9, color=INK)
    ax.axvline(0, color=INK, lw=1, ls="--")
    ax.axhline(100, color=GRID, lw=1)
    ax.text(0.3, ax.get_ylim()[1], "news day", va="top", fontsize=9, color=MUTED)
    ax.set_xlabel("trading days from the news (0 = news day)")
    ax.set_ylabel("price (day before news = 100)")
    ax.set_title(title or f"Prices around {prices.index[pos].date()}", loc="left")
    ax.grid(axis="y", color=GRID)
    ax.legend(ncol=min(len(tickers), 4), loc="upper left", bbox_to_anchor=(0, -0.18))
    return _finish(fig, save)


def plot_car(paths, title="Cumulative abnormal return", save=None):
    """Plot CAR paths. paths = {'label': path DataFrame from event_study, ...}."""
    if not isinstance(paths, dict) or not paths:
        raise ShockwaveError("paths must be a non-empty dict of {label: event_study path}.")
    if len(paths) > len(PALETTE):
        raise ShockwaveError(f"Plot at most {len(PALETTE)} paths at once.")
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for i, (lab, p) in enumerate(paths.items()):
        if not isinstance(p, pd.DataFrame) or not {"day", "car"} <= set(p.columns):
            raise ShockwaveError(f"'{lab}' is not an event_study path (needs 'day' and 'car').")
        ax.plot(p["day"], p["car"] * 100, lw=2, marker="o", ms=4, color=PALETTE[i], label=lab)
    ax.axhline(0, color=INK, lw=1)
    ax.axvline(0, color=MUTED, lw=1, ls="--")
    ax.set_xlabel("trading days from the news")
    ax.set_ylabel("cumulative abnormal return (%)")
    ax.set_title(title, loc="left")
    ax.grid(axis="y", color=GRID)
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1))
    return _finish(fig, save)


def plot_heatmap(table, title="Abnormal return by event (%)", fmt="{:+.1f}", save=None):
    """Grid of numbers: rows = events, columns = tickers. Red = hurt, blue = helped."""
    if not isinstance(table, pd.DataFrame) or table.empty:
        raise ShockwaveError("table must be a non-empty DataFrame (rows = events, columns = tickers).")
    vals = table.astype(float).values
    lim = np.nanmax(np.abs(vals)) or 1
    fig, ax = plt.subplots(figsize=(1.0 * table.shape[1] + 3.5, 0.55 * table.shape[0] + 1.6))
    im = ax.imshow(vals, cmap=LOSS_GAIN, vmin=-lim, vmax=lim, aspect="auto")
    ax.set_xticks(range(table.shape[1]), table.columns)
    ax.set_yticks(range(table.shape[0]), table.index)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    for (r, c), v in np.ndenumerate(vals):
        if np.isfinite(v):
            ax.text(c, r, fmt.format(v), ha="center", va="center", fontsize=9,
                    color="white" if abs(v) > 0.6 * lim else INK)
    ax.set_xticks(np.arange(-.5, table.shape[1]), minor=True)
    ax.set_yticks(np.arange(-.5, table.shape[0]), minor=True)
    ax.grid(which="minor", color="white", lw=2)
    ax.tick_params(which="minor", length=0)
    fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02)
    ax.set_title(title, loc="left")
    return _finish(fig, save)


def plot_shock_timeline(returns, ticker, shocks, labels=None, title=None, save=None):
    """Daily returns over time with the detected shock days circled.

    labels : optional {date: 'text'} to name a few shocks on the chart.
    """
    _need(returns, [ticker])
    r = returns[ticker].dropna() * 100
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(r.index, r.values, width=1.5, color=np.where(r.values < 0, "#ec4647", "#257de0"))
    if len(shocks):
        ax.scatter(shocks.index, shocks["return"] * 100, s=60, facecolors="none", edgecolors=INK, lw=1.5,
                   zorder=3, label=f"shock day ({len(shocks)})")
    for d, text in (labels or {}).items():
        d = pd.Timestamp(d)
        if d in r.index:
            ax.annotate(text, (d, r[d]), xytext=(8, 10 if r[d] > 0 else -14), textcoords="offset points",
                        fontsize=8, color=INK)
    ax.axhline(0, color=INK, lw=0.8)
    ax.set_ylabel("daily return (%)")
    ax.set_title(title or f"{ticker}: daily moves and detected shocks", loc="left")
    ax.legend(loc="lower left")
    return _finish(fig, save)


def plot_drawdown(prices, tickers, title="Drawdown: distance below the previous peak", save=None):
    """Underwater chart: 0% = at a record high, -30% = 30% below the peak."""
    prices = clean_prices(prices)
    _need(prices, tickers)
    dd = prices[tickers] / prices[tickers].cummax() - 1
    fig, ax = plt.subplots(figsize=(9, 4))
    for i, t in enumerate(tickers):
        ax.plot(dd.index, dd[t] * 100, lw=1.6, color=PALETTE[i], label=t)
    ax.set_ylabel("below peak (%)")
    ax.set_title(title, loc="left")
    ax.grid(axis="y", color=GRID)
    ax.legend(ncol=len(tickers), loc="lower left")
    return _finish(fig, save)


def plot_volatility(returns, tickers, window=20, events=None, title=None, save=None):
    """Rolling annualised volatility; dashed lines mark event dates."""
    _need(returns, tickers)
    vol = returns[tickers].rolling(window).std() * np.sqrt(252) * 100
    fig, ax = plt.subplots(figsize=(9, 4))
    for i, t in enumerate(tickers):
        ax.plot(vol.index, vol[t], lw=1.6, color=PALETTE[i], label=t)
    for d in (events or []):
        ax.axvline(pd.Timestamp(d), color=MUTED, ls="--", lw=0.8)
    ax.set_ylabel(f"{window}-day volatility (% per year)")
    ax.set_title(title or "How jumpy the market was", loc="left")
    ax.grid(axis="y", color=GRID)
    ax.legend(ncol=len(tickers), loc="upper left")
    return _finish(fig, save)
