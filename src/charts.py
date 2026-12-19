"""Static charts for the README and memo. Run after analysis.py."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

ROOT = Path(__file__).resolve().parents[1]
OUT, CH = ROOT / "outputs", ROOT / "charts"
INK, INK2, GRID, MUTED, HI = "#191919", "#666666", "#e6e6e6", "#b8b8b8", "#257de0"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2})


def quadrant():
    m = pd.read_csv(OUT / "cuisine_demand_vs_quality.csv")
    gap = ["Street Food", "Momos", "Rolls", "Kerala"]
    fig, ax = plt.subplots(figsize=(9, 6), dpi=200)
    ax.axvspan(40, 200, ymin=0, ymax=30 / 65, color="#eef5fd", zorder=0)
    ax.axvline(40, color=MUTED, lw=1, ls=(0, (3, 3)), zorder=1)
    ax.axhline(30, color=MUTED, lw=1, ls=(0, (3, 3)), zorder=1)
    ax.text(197, 1.5, "People want it, few do it well", ha="right", color=HI, fontsize=10, weight="bold")
    is_gap = m["cuisine"].isin(gap)
    ax.scatter(m.loc[~is_gap, "demand_uplift_pct"], m.loc[~is_gap, "good_share_pct"], s=48,
               color=MUTED, edgecolor="white", linewidth=1.5, zorder=2)
    ax.scatter(m.loc[is_gap, "demand_uplift_pct"], m.loc[is_gap, "good_share_pct"], s=70,
               color=HI, edgecolor="white", linewidth=1.5, zorder=3)
    offsets = {"Street Food": (-8, 8, "right"), "Momos": (8, 2, "left"), "Rolls": (8, -2, "left"),
               "Kerala": (8, -8, "left"), "American": (-8, 4, "right"), "Pizza": (8, 2, "left"),
               "Italian": (8, 2, "left"), "Biryani": (0, -16, "center"), "Cafe": (8, 2, "left")}
    for _, r in m.iterrows():
        if r["cuisine"] in offsets:
            dx, dy, ha = offsets[r["cuisine"]]
            ax.annotate(r["cuisine"], (r["demand_uplift_pct"], r["good_share_pct"]), xytext=(dx, dy),
                        textcoords="offset points", ha=ha, fontsize=9.5,
                        color=INK if r["cuisine"] in gap else INK2,
                        weight="bold" if r["cuisine"] in gap else "normal")
    ax.set_xlim(-30, 200); ax.set_ylim(0, 65)
    ax.set_xlabel("Extra ratings vs similar outlets (same area, price band, format), %")
    ax.set_ylabel("Outlets rated 4.0 or higher, %")
    ax.grid(color=GRID, lw=0.8); ax.set_axisbelow(True)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    fig.suptitle("Four cuisines draw extra attention, but few of the places selling them rate well",
                 x=0.06, ha="left", fontsize=12, color=INK, weight="bold")
    ax.set_title("30 most common cuisines among 9,355 Bangalore outlets on Zomato delivery. Dashed lines: 40% and 30%.",
                 loc="left", fontsize=9, color=INK2)
    fig.tight_layout()
    fig.savefig(CH / "1-demand-vs-quality.png")


def heatmap():
    z = pd.read_csv(OUT / "catchment_cuisine_gaps.csv")
    gap = ["Kerala", "Rolls", "Momos", "Street Food"]
    z = z[z["cuisine"].isin(gap)]
    piv = z.pivot(index="catchment", columns="cuisine", values="votes_per_good_option")[gap]
    n = z.pivot(index="catchment", columns="cuisine", values="outlets")[gap]
    good = z.pivot(index="catchment", columns="cuisine", values="good")[gap]
    show = piv.where(n >= 10)
    order = show.max(axis=1).sort_values(ascending=False).index
    show, n, good = show.loc[order], n.loc[order], good.loc[order]
    cmap = LinearSegmentedColormap.from_list("b", ["#eaf3fe", "#84b9f3", "#257de0", "#0e3d7e"])
    cmap.set_bad("#f4f4f4")
    fig, ax = plt.subplots(figsize=(8.5, 8.5), dpi=200)
    im = ax.imshow(show.values.astype(float), cmap=cmap, aspect="auto", vmin=0, vmax=3200)
    for i in range(show.shape[0]):
        for j in range(show.shape[1]):
            nn = n.iloc[i, j]
            if np.isnan(nn) or nn < 10:
                txt, col = "too few", "#999999"
            else:
                txt = f"{int(good.iloc[i, j])} of {int(nn)}"
                col = "white" if show.iloc[i, j] > 1500 else INK
            ax.text(j, i, txt, ha="center", va="center", fontsize=8.5, color=col)
    ax.set_xticks(range(len(gap)), gap); ax.xaxis.tick_top()
    ax.set_yticks(range(len(order)), order)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks(np.arange(-.5, len(gap)), minor=True); ax.set_yticks(np.arange(-.5, len(order)), minor=True)
    ax.grid(which="minor", color="white", lw=2); ax.tick_params(which="minor", length=0)
    cb = fig.colorbar(im, ax=ax, shrink=0.5, pad=0.02)
    cb.set_label("Ratings collected per good option", color=INK2); cb.outline.set_visible(False)
    fig.suptitle("Where the gap is widest: Kerala and rolls in the north-east and east",
                 x=0.03, ha="left", fontsize=12, color=INK, weight="bold")
    fig.text(0.03, 0.935, "Cell text: outlets rated 4.0+ out of all outlets delivering that cuisine to the area. "
             "Darker = more ratings chasing fewer good options.", fontsize=8.5, color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(CH / "2-where-the-gap-is.png")


if __name__ == "__main__":
    CH.mkdir(exist_ok=True)
    quadrant(); heatmap()
