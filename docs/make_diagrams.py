"""Draw the report's diagrams (architecture, workflow, event-study timeline, team plan)
and 'terminal screenshots' of the real test and analysis output. matplotlib only.

    python docs/make_diagrams.py
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "figures")
INK, MUTED, PANEL, LINE = "#191919", "#666666", "#f2f2f2", "#d0d0d0"
BLUE, ORANGE, AQUA, RED, VIOLET = "#257de0", "#f47230", "#00b894", "#ec4647", "#6a4ce2"


def box(ax, x, y, w, h, title, body="", fill=PANEL, color=INK, size=11):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=fill, ec=fill, lw=1))
    ax.text(x + w / 2, y + h - 0.22, title, ha="center", va="top", fontsize=size, weight="bold", color=color)
    if body:
        ax.text(x + w / 2, y + h - 0.62, body, ha="center", va="top", fontsize=size - 2.5, color=color,
                linespacing=1.45)


def arrow(ax, a, b, color=MUTED, text=None):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=14, lw=1.4, color=color))
    if text:
        ax.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, text, ha="center", va="center", fontsize=8, color=MUTED,
                bbox=dict(fc="white", ec="none", pad=1.5))


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def architecture():
    fig, ax = canvas(12, 6)
    box(ax, 0.2, 2.4, 2.2, 1.4, "Yahoo Finance", "via yfinance\ndaily prices", fill="#e8e8e8")
    box(ax, 3.0, 2.1, 2.5, 2.0, "data.py", "load_prices · clean_prices\nto_returns · load_csv\nparse_date\n(Bhavesh)", fill=BLUE, color="white")
    box(ax, 6.2, 3.8, 2.6, 1.9, "events.py", "EVENTS catalog\nevent_study · scan_events\nfind_shock_days\n(Sanjana)", fill=ORANGE, color="white")
    box(ax, 6.2, 0.5, 2.6, 1.9, "risk.py", "volatility · drawdown\nvalue_at_risk\nrecovery_days · scorecard\n(Neha)", fill=AQUA, color="white")
    box(ax, 9.5, 2.1, 2.3, 2.0, "plots.py", "prices · CAR paths\nheatmaps · timelines\ndrawdown · volatility\n(Neha)", fill=VIOLET, color="white")
    box(ax, 3.0, 4.7, 2.5, 1.0, "errors.py", "ShockwaveError", fill=PANEL)
    arrow(ax, (2.45, 3.1), (2.95, 3.1), text="prices")
    arrow(ax, (5.55, 3.4), (6.15, 4.4), text="returns")
    arrow(ax, (5.55, 2.8), (6.15, 1.8), text="prices")
    arrow(ax, (8.85, 4.6), (9.45, 3.6), text="paths, tables")
    arrow(ax, (8.85, 1.5), (9.45, 2.6), text="scorecards")
    ax.text(6.0, 0.05, "Every module validates its inputs and raises ShockwaveError with a plain-English fix.",
            ha="center", fontsize=9, style="italic", color=MUTED)
    save(fig, "diagram_architecture.png")


def workflow():
    steps = [("1. Pick events", "real 2025-26 news:\ntariffs, AI shocks", BLUE),
             ("2. Download", "yfinance prices\nfor 9 tickers", BLUE),
             ("3. Clean", "sort, dedupe, fill\ngaps, check > 0", BLUE),
             ("4. Learn 'normal'", "stock = alpha +\nbeta x market", ORANGE),
             ("5. Measure gap", "abnormal return\nCAR, t-test", ORANGE),
             ("6. Score the pain", "drawdown, VaR,\nrecovery days", AQUA),
             ("7. Show it", "charts + tables\nin results/", VIOLET)]
    fig, ax = canvas(14, 2.6)
    for i, (t, b, c) in enumerate(steps):
        x = 0.15 + i * 1.98
        box(ax, x, 0.35, 1.7, 1.9, t, b, fill=c, color="white", size=10)
        if i < len(steps) - 1:
            arrow(ax, (x + 1.72, 1.3), (x + 1.96, 1.3), color=INK)
    save(fig, "diagram_workflow.png")


def event_window():
    fig, ax = canvas(12, 3.4)
    y = 1.5
    ax.plot([0.4, 11.6], [y, y], color=INK, lw=1.5, zorder=0)
    ax.add_patch(FancyBboxPatch((0.8, y - 0.35), 6.2, 0.7, boxstyle="round,pad=0,rounding_size=0.1", fc=BLUE, ec=BLUE))
    ax.text(3.9, y, "Estimation window: day -130 to -11\n(learn the normal stock-vs-market relationship)",
            ha="center", va="center", color="white", fontsize=9.5, weight="bold")
    ax.add_patch(FancyBboxPatch((7.15, y - 0.35), 1.2, 0.7, boxstyle="round,pad=0,rounding_size=0.1", fc=LINE, ec=LINE))
    ax.text(7.75, y, "gap\n-10 to -1", ha="center", va="center", fontsize=8.5, color=INK)
    ax.add_patch(FancyBboxPatch((8.5, y - 0.35), 3.2, 0.7, boxstyle="round,pad=0,rounding_size=0.1", fc=RED, ec=RED))
    ax.text(10.1, y, "Event window: day 0 to +5\n(measure abnormal returns)", ha="center", va="center",
            color="white", fontsize=9.5, weight="bold")
    ax.annotate("news day (0)", (8.5, y + 0.4), (8.5, y + 1.25), ha="center", fontsize=10, weight="bold",
                arrowprops=dict(arrowstyle="-|>", color=INK))
    ax.text(6, 0.45, "abnormal return = actual return - (alpha + beta x market return)      "
            "CAR = sum of abnormal returns      t = CAR / (sigma x sqrt(days))",
            ha="center", fontsize=9.5, color=INK, family="monospace")
    save(fig, "diagram_event_window.png")


def team():
    fig, ax = canvas(12, 3.3)
    people = [("Bhavesh Maurya", "Project lead · Data & integration",
               "data.py, errors.py, packaging\ncase-study script, GitHub, README\nReport: intro, design, docs", BLUE),
              ("Sanjana", "Event-study analyst",
               "events.py: event study, CAR,\nt-test, shock detector\nevent research\nReport: method + results", ORANGE),
              ("Neha", "Risk & visualization",
               "risk.py, plots.py, diagrams\ntest suite, slide deck\nReport: risk + testing", AQUA)]
    for i, (n, role, body, c) in enumerate(people):
        x = 0.2 + i * 3.95
        box(ax, x, 0.2, 3.6, 2.9, n, "", fill=c, color="white", size=14)
        ax.text(x + 1.8, 2.3, role, ha="center", fontsize=10.5, color="white", style="italic")
        ax.text(x + 1.8, 1.9, body, ha="center", va="top", fontsize=10, color="white", linespacing=1.6)
    save(fig, "diagram_team.png")


def gantt():
    tasks = [("Topic & proposal", 0, 1, "All"), ("Data module", 1, 2, "Bhavesh"), ("Event study", 1.5, 2.5, "Sanjana"),
             ("Risk + plots", 2, 2.5, "Neha"), ("Tests & error handling", 3, 1.5, "Neha"),
             ("Real-data case study", 3.5, 1.5, "Bhavesh"), ("Report", 4.5, 1.5, "All"), ("Slides & rehearsal", 5, 1, "Neha")]
    color = {"All": INK, "Bhavesh": BLUE, "Sanjana": ORANGE, "Neha": AQUA}
    fig, ax = plt.subplots(figsize=(10, 3.6))
    for i, (t, s, d, who) in enumerate(tasks):
        ax.barh(i, d, left=s, color=color[who], height=0.55)
        ax.text(s + d + 0.08, i, who, va="center", fontsize=9, color=MUTED)
    ax.set_yticks(range(len(tasks)), [t[0] for t in tasks])
    ax.invert_yaxis()
    ax.set_xticks(range(7), [f"week {w}" for w in range(1, 8)])
    ax.set_xlim(0, 7)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color="#e6e6e6")
    ax.set_title("Project plan", loc="left", weight="bold")
    save(fig, "diagram_gantt.png")


def terminal(src, name, title, max_lines=48, start=0):
    with open(src) as f:
        lines = [ln.rstrip("\n") for ln in f][start:start + max_lines]
    h = 0.7 + 0.158 * len(lines)
    fig = plt.figure(figsize=(11, h))
    fig.patch.set_facecolor("#1e1e1e")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")
    ax.set_facecolor("#1e1e1e")
    for i, c in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
        ax.plot(0.018 + i * 0.018, 1 - 0.22 / h, "o", ms=7, color=c, transform=ax.transAxes)
    ax.text(0.5, 1 - 0.22 / h, title, ha="center", va="center", color="#9c9c9c", fontsize=9, transform=ax.transAxes)
    ax.text(0.015, 1 - 0.5 / h, "\n".join(lines), ha="left", va="top", color="#e6e6e6", fontsize=7.6,
            family="monospace", transform=ax.transAxes, linespacing=1.35)
    fig.savefig(os.path.join(OUT, name), dpi=200, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    architecture()
    workflow()
    event_window()
    team()
    gantt()
    res = os.path.join(ROOT, "results")
    terminal(os.path.join(res, "test_log.txt"), "screenshot_tests.png", "Terminal - python tests/test_shockwave.py")
    terminal(os.path.join(res, "run_log.txt"), "screenshot_run_data.png", "Terminal - python examples/run_analysis.py (part 1)", 46, 0)
    terminal(os.path.join(res, "run_log.txt"), "screenshot_run_errors.png", "Terminal - python examples/run_analysis.py (error-handling demo)", 34, 187)
    print("diagrams written to", OUT)
