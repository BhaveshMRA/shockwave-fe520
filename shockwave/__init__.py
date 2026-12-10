"""ShockWave: measure how real-world news shocks move stock prices.

    import shockwave as sw
    prices = sw.load_prices(["NVDA", "SPY"], "2024-06-01", "2025-06-30")
    returns = sw.to_returns(prices)
    path, summary = sw.event_study(returns, "NVDA", "2025-01-27", market="SPY")

Modules
-------
data    (Bhavesh Maurya)            download, clean and validate prices
events  (Sanjana Malavalli Suresh) event study: abnormal returns, CAR, t-test, shock detector
risk    (Neha Shridar)             volatility, drawdown, Value at Risk, recovery time
plots   (Neha Shridar)             charts for all of the above
"""
from .errors import ShockwaveError
from .data import load_prices, load_csv, clean_prices, to_returns, parse_date
from .events import EVENTS, event_study, scan_events, find_shock_days, align_event_date
from .risk import (annualized_volatility, drawdown, max_drawdown, value_at_risk,
                   recovery_days, shock_scorecard)
from . import plots

__version__ = "1.0.0"
