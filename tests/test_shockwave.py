"""Offline tests for every ShockWave module (no internet needed).

Run:  python tests/test_shockwave.py      (or: python -m pytest tests)

We build a fake market where we *know* the answer: the stock follows the
market with beta = 1.5, and on the event day we add a hidden -10% shock.
The event study must find that shock; the risk tools must measure it.
"""
import os
import sys
import tempfile

import matplotlib
matplotlib.use("Agg")
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import shockwave as sw  # noqa: E402

EVENT = "2025-06-02"  # a Monday


def fake_prices():
    rng = np.random.default_rng(7)
    days = pd.bdate_range("2024-09-02", "2025-09-30")
    mkt = rng.normal(0.0004, 0.01, len(days))
    stock = 0.0002 + 1.5 * mkt + rng.normal(0, 0.005, len(days))
    stock[days.get_loc(pd.Timestamp(EVENT))] -= 0.10  # the hidden shock
    return pd.DataFrame({"SPY": 100 * np.cumprod(1 + mkt), "ABC": 50 * np.cumprod(1 + stock)}, index=days)


def expect_error(fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except sw.ShockwaveError as exc:
        return str(exc)
    raise AssertionError(f"{fn.__name__} should have raised ShockwaveError")


# ---------- data module ----------
def test_data():
    assert sw.parse_date("2025-04-03") == pd.Timestamp("2025-04-03")
    assert "YYYY-MM-DD" in expect_error(sw.parse_date, "04/03/2025")
    assert "not int" in expect_error(sw.parse_date, 20250403)
    assert sw.data.clean_tickers(["nvda", " SPY ", "NVDA"]) == ["NVDA", "SPY"]
    expect_error(sw.data.clean_tickers, [])
    expect_error(sw.data.clean_tickers, ["NVDA", 42])
    expect_error(sw.load_prices, "NVDA", "2025-05-01", "2025-01-01")   # start after end
    expect_error(sw.load_prices, "NVDA", "2099-01-01", "2099-02-01")   # future
    expect_error(sw.load_csv, "no_such_file.csv")
    expect_error(sw.clean_prices, [1, 2, 3])                             # not a DataFrame
    expect_error(sw.clean_prices, pd.DataFrame({"X": [1.0, -2.0]}, index=pd.bdate_range("2025-01-01", periods=2)))

    p = fake_prices()
    messy = p.copy()
    messy.iloc[5, 0] = np.nan                                            # a 1-day gap
    messy = pd.concat([messy.iloc[::-1], messy.iloc[[0]]])               # reversed + duplicate row
    clean = sw.clean_prices(messy)
    assert clean.index.is_monotonic_increasing and not clean.index.duplicated().any()
    assert clean.isna().sum().sum() == 0

    r = sw.to_returns(p)
    assert len(r) == len(p) - 1
    assert abs(r["SPY"].iloc[0] - (p["SPY"].iloc[1] / p["SPY"].iloc[0] - 1)) < 1e-12

    with tempfile.TemporaryDirectory() as d:                             # CSV round trip
        f = os.path.join(d, "p.csv")
        p.to_csv(f)
        assert np.allclose(sw.load_csv(f).values, p.values)


# ---------- events module ----------
def test_events():
    p = fake_prices()
    r = sw.to_returns(p)
    path, s = sw.event_study(r, "ABC", EVENT, market="SPY")
    assert abs(s["beta"] - 1.5) < 0.1, s["beta"]                         # learns the true beta
    assert -0.115 < s["day0_abnormal"] < -0.085, s["day0_abnormal"]      # finds the -10% shock
    assert s["significant"] and s["p_value"] < 0.001
    assert list(path["day"]) == [0, 1, 2, 3, 4, 5]
    assert abs(path["car"].iloc[-1] - s["car"]) < 1e-12

    # a weekend date moves to Monday
    _, s2 = sw.event_study(r, "ABC", "2025-05-31", market="SPY")
    assert str(s2["event_date"]) == EVENT

    # no hidden shock on a quiet day -> usually not significant
    _, quiet = sw.event_study(r, "ABC", "2025-08-01", market="SPY")
    assert abs(quiet["car"]) < 0.05

    # errors are friendly, not crashes
    assert "not in the data" in expect_error(sw.event_study, r, "XYZ", EVENT)
    assert "outside the data" in expect_error(sw.event_study, r, "ABC", "2030-01-01")
    assert "Not enough history" in expect_error(sw.event_study, r, "ABC", "2024-10-01")
    assert "Not enough data after" in expect_error(sw.event_study, r, "ABC", "2025-09-29")
    expect_error(sw.event_study, r, "ABC", EVENT, window=(5, 0))
    expect_error(sw.event_study, r, "ABC", EVENT, estimation=(-100, 2))
    expect_error(sw.event_study, "not a table", "ABC", EVENT)

    # scan keeps going when one pair fails
    ev = pd.DataFrame({"name": ["good", "too early"], "date": [EVENT, "2024-10-01"]})
    table = sw.scan_events(r, ["ABC"], ev, market="SPY")
    assert table.loc[0, "error"] == "" and "Not enough history" in table.loc[1, "error"]

    shocks = sw.find_shock_days(r, "ABC", z=4)
    assert shocks.index[0] == pd.Timestamp(EVENT)                        # biggest shock found blind
    expect_error(sw.find_shock_days, r, "ABC", z=-1)
    expect_error(sw.find_shock_days, r, "ABC", lookback=2)


# ---------- risk module ----------
def test_risk():
    p = fake_prices()
    r = sw.to_returns(p)
    assert 0.10 < sw.annualized_volatility(r["SPY"]) < 0.25              # ~1%/day -> ~16%/yr
    assert sw.annualized_volatility(r, window=20).shape == r.shape
    expect_error(sw.annualized_volatility, r, window=1)

    toy = pd.DataFrame({"X": [100.0, 120, 90, 95, 130]}, index=pd.bdate_range("2025-01-01", periods=5))
    assert abs(sw.max_drawdown(toy)["X"] - (-0.25)) < 1e-12             # 120 -> 90
    assert sw.recovery_days(toy, "X", "2025-01-03") == 2                 # back above 120 on day 2

    var = sw.value_at_risk(r["SPY"], 0.95)
    assert 0.01 < var < 0.03
    expect_error(sw.value_at_risk, r["SPY"], 95)
    expect_error(sw.value_at_risk, r["SPY"].iloc[:5])

    card = sw.shock_scorecard(p, "ABC", EVENT)
    assert card["day_move"] < -0.05 and card["worst_drop"] <= card["day_move"]
    expect_error(sw.shock_scorecard, p, "ABC", "2024-09-10")             # too early


# ---------- plots module ----------
def test_plots():
    p = fake_prices()
    r = sw.to_returns(p)
    path, _ = sw.event_study(r, "ABC", EVENT)
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "car.png")
        sw.plots.plot_car({"ABC": path}, save=out)
        assert os.path.getsize(out) > 1000
    sw.plots.plot_event_prices(p, ["ABC", "SPY"], EVENT)
    sw.plots.plot_heatmap(pd.DataFrame({"ABC": [-10.0, 2.0]}, index=["a", "b"]))
    sw.plots.plot_shock_timeline(r, "ABC", sw.find_shock_days(r, "ABC"))
    sw.plots.plot_drawdown(p, ["ABC"])
    sw.plots.plot_volatility(r, ["ABC"], events=[EVENT])
    expect_error(sw.plots.plot_car, {})
    expect_error(sw.plots.plot_car, {"x": pd.DataFrame({"a": [1]})})
    expect_error(sw.plots.plot_event_prices, p, ["NOPE"], EVENT)
    expect_error(sw.plots.plot_heatmap, pd.DataFrame())
    matplotlib.pyplot.close("all")


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"PASS  {name}")
    print("All tests passed.")
