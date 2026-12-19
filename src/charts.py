"""Static charts for the README and memo. Run after analysis.py."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT, CH = ROOT / "outputs", ROOT / "charts"
INK, INK2, GRID, MUTED = "#191919", "#666666", "#e6e6e6", "#b8b8b8"
BLUE, ORANGE = "#257de0", "#f47230"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2})


def style(ax):
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)


def reviews():
    b = pd.read_csv(OUT / "reviews_by_arrival.csv")
    fig, ax = plt.subplots(figsize=(9, 5), dpi=200)
    cols = [BLUE if "late" not in a else ORANGE for a in b["arrival"]]
    bars = ax.bar(range(len(b)), b["bad_review_pct"], color=cols, width=0.7)
    for i, (v, n) in enumerate(zip(b["bad_review_pct"], b["orders"])):
        ax.text(i, v + 1.5, f"{v:.0f}%", ha="center", fontsize=10, color=INK, weight="bold")
        ax.text(i, -9, f"{n:,} orders", ha="center", fontsize=8, color=INK2)
    ax.set_xticks(range(len(b)), [a.replace(" days", "d") for a in b["arrival"]], fontsize=9)
    ax.set_ylim(0, 92); ax.set_ylabel("Orders rated 1 or 2 stars, %")
    style(ax)
    ax.text(1.5, 60, "Arrived early or on the day", color=BLUE, ha="center", fontsize=10, weight="bold")
    ax.text(5.5, 88, "Arrived late", color=ORANGE, ha="center", fontsize=10, weight="bold")
    fig.suptitle("About 1 in 10 orders gets a bad review. Once it is 4+ days late, it is 2 in 3 or worse",
                 x=0.06, ha="left", fontsize=12.5, color=INK, weight="bold")
    ax.set_title("Olist orders by arrival date vs the date promised at checkout, Sep 2016 - Aug 2018",
                 loc="left", fontsize=9, color=INK2)
    fig.tight_layout(); fig.subplots_adjust(bottom=0.14)
    fig.savefig(CH / "1-bad-reviews-by-arrival.png")


def months():
    m = pd.read_csv(OUT / "late_by_month.csv")
    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=200)
    x = range(len(m))
    ax.axvspan(m.index[m["month"] == "2017-11"][0] - 0.5, m.index[m["month"] == "2018-03"][0] + 0.5,
               color="#f6f6f6", zorder=0)
    ax.plot(x, m["late_pct_rio"], color=ORANGE, lw=2, marker="o", ms=4)
    ax.plot(x, m["late_pct_rest"], color=BLUE, lw=2, marker="o", ms=4)
    ax.text(len(m) - 1 + 0.3, m["late_pct_rio"].iloc[-1] - 2.2, "Rio de Janeiro", color=INK, fontsize=9.5, weight="bold")
    ax.text(len(m) - 1 + 0.3, m["late_pct_rest"].iloc[-1] + 1.2, "All other states", color=INK, fontsize=9.5)
    i = m.index[m["month"] == "2018-03"][0]
    ax.annotate("34% of Rio orders late", (i, m["late_pct_rio"].iloc[i]), xytext=(i + 1.2, 37),
                fontsize=9, color=INK2, arrowprops=dict(arrowstyle="-", color=MUTED))
    labels = [mm if mm.endswith(("-01", "-07")) or mm == m["month"].iloc[0] else "" for mm in m["month"]]
    ax.set_xticks(list(x), labels, fontsize=9)
    ax.set_xlim(-0.5, len(m) + 2.5); ax.set_ylim(0, 40); ax.set_ylabel("Orders late, %")
    style(ax)
    fig.suptitle("Lateness came in two waves, and Rio took the worst of both",
                 x=0.06, ha="left", fontsize=12.5, color=INK, weight="bold")
    ax.set_title("Share of delivered orders that arrived after the promised date, by month of purchase. Shaded: Nov 2017 - Mar 2018.",
                 loc="left", fontsize=9, color=INK2)
    fig.tight_layout()
    fig.savefig(CH / "2-late-by-month.png")


def fixes():
    f = pd.read_csv(OUT / "fixes.csv").sort_values("late_orders_avoided")
    fig, ax = plt.subplots(figsize=(9, 4), dpi=200)
    rec = ~f["fix"].str.contains("not recommended")
    ax.barh(range(len(f)), f["late_orders_avoided"], color=[BLUE if r else "#d9d9d9" for r in rec],
            hatch=[None if r else "//" for r in rec], edgecolor="white", height=0.6)
    for i, (v, s) in enumerate(zip(f["late_orders_avoided"], f["share_of_late_pct"])):
        ax.text(v + 30, i, f"{v:,.0f} late orders ({s:.0f}%)", va="center", fontsize=9.5, color=INK)
    ax.set_yticks(range(len(f)), f["fix"], fontsize=10)
    ax.set_xlim(0, 3300); ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    ax.set_xlabel("Late orders that would not have been late, on the 2016-2018 orders")
    fig.suptitle("Peak-season carrier planning is worth the most",
                 x=0.02, ha="left", fontsize=11.5, color=INK, weight="bold")
    ax.set_title("Each fix sized on its own. They overlap, so don't add them up.", loc="left", fontsize=9, color=INK2)
    fig.tight_layout()
    fig.savefig(CH / "3-fixes.png")


if __name__ == "__main__":
    CH.mkdir(exist_ok=True)
    reviews(); months(); fixes()
