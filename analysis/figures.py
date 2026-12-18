"""Figures for the writeup. All data are SIMULATED."""
import csv
import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "figures")
BLUE, ORANGE, GRAY = "#257de0", "#f47230", "#666666"
TEXT, GRID = "#191919", "#e6e6e6"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#bbbbbb", "axes.labelcolor": TEXT,
                     "xtick.color": "#555555", "ytick.color": "#555555",
                     "axes.spines.top": False, "axes.spines.right": False})

rows = list(csv.DictReader(open(os.path.join(HERE, "sweep.csv"))))
f = lambda k: np.array([float(r[k]) for r in rows])
load = f("load") * 100

# Figure 1: risk vs load, log scale
fig, ax = plt.subplots(figsize=(6.4, 3.6), dpi=200)
xs = np.linspace(10, 96, 300)
ax.plot(xs, np.exp(-(1000 - xs * 10) * 0.02), color=GRAY, lw=1.6, ls=(0, (4, 3)),
        label="M/M/1 formula", zorder=2)
for key, color, name in [("poisson", BLUE, "Poisson traffic (simulated)"),
                         ("burst", ORANGE, "Bursts of 5 packets (simulated)")]:
    y, lo, hi = f(key), f(key + "_low"), f(key + "_high")
    keep = y > 0
    lo = np.maximum(lo, 1e-6)
    ax.errorbar(load[keep], y[keep], yerr=[y[keep] - lo[keep], hi[keep] - y[keep]],
                fmt="o", ms=5, color=color, mec="white", mew=1.2, elinewidth=1.2,
                capsize=2.5, label=name, zorder=3)
ax.axhline(0.05, color="#999999", lw=1, zorder=1)
ax.text(11, 0.058, "5% (my hypothesis limit)", color="#555555", fontsize=8.5)
ax.axvspan(10, 70, color="#f3f3f3", zorder=0)
ax.text(12, 0.35, "under 70% utilization", color="#555555", fontsize=8.5)
ax.set_yscale("log")
ax.set_ylim(1e-5, 1.2)
ax.set_xlim(8, 97)
ax.set_xlabel("Network utilization (%)")
ax.set_ylabel("P(latency > 20 ms)")
ax.set_yticks([1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1])
ax.set_yticklabels(["0.001%", "0.01%", "0.1%", "1%", "10%", "100%"])
ax.grid(axis="y", color=GRID, lw=0.8, zorder=0)
ax.legend(frameon=False, fontsize=8.5, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3)
ax.set_title("Simulated data · capacity 1000 packets/s · 24 runs per point",
             fontsize=8.5, color="#555555", loc="left")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig1_risk_vs_load.png"))

# Figure 2: locked test, predicted vs observed
test = json.load(open(os.path.join(HERE, "locked_test.json")))
fig, ax = plt.subplots(figsize=(6.4, 2.5), dpi=200)
x = np.arange(len(test))
pred = np.array([t["predicted"] for t in test])
obs = np.array([t["observed"] for t in test])
ax.errorbar(x - 0.12, pred, yerr=[pred - [t["pred_low"] for t in test],
            np.array([t["pred_high"] for t in test]) - pred], fmt="s", ms=6, color=GRAY,
            mec="white", capsize=3, label="Predicted from fitted capacity")
ax.errorbar(x + 0.12, obs, yerr=[obs - [t["obs_low"] for t in test],
            np.array([t["obs_high"] for t in test]) - obs], fmt="o", ms=6, color=BLUE,
            mec="white", capsize=3, label="Observed in locked test set (simulated)")
for i, (p, o) in enumerate(zip(pred, obs)):
    ax.text(i + 0.22, o, f"{o:.1%}", va="center", fontsize=8.5, color=TEXT)
ax.set_ylim(0, 0.42)
ax.set_xticks(x)
ax.set_xticklabels([f"{t['load']:.0%} utilization" for t in test])
ax.set_xlim(-0.5, 2.7)
ax.set_ylabel("P(latency > 20 ms)")
ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
ax.grid(axis="y", color=GRID, lw=0.8)
ax.legend(frameon=False, fontsize=8.5, loc="upper left")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig2_locked_test.png"))
print("saved")
