"""1280x720 thumbnail from the simulated sweep results."""
import csv, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = "/usr/share/fonts/truetype/liberation/"
bold = fm.FontProperties(fname=LIB + "LiberationSans-Bold.ttf")
reg = fm.FontProperties(fname=LIB + "LiberationSans-Regular.ttf")
BG, BLUE, ORANGE, CYAN = "#1f2a44", "#4ea3ff", "#ff8a4c", "#75cefa"

rows = list(csv.DictReader(open(os.path.join(HERE, "..", "analysis", "sweep.csv"))))
load = np.array([float(r["load"]) for r in rows]) * 100
poi = np.array([float(r["poisson"]) for r in rows]) * 100
bur = np.array([float(r["burst"]) for r in rows]) * 100

fig = plt.figure(figsize=(12.8, 7.2), dpi=100, facecolor=BG)
fig.text(0.08, 0.76, "When is a mobile", color="white", fontproperties=bold, fontsize=60)
fig.text(0.08, 0.63, "network too busy?", color="white", fontproperties=bold, fontsize=60)
fig.text(0.08, 0.535, "Latency risk for smooth vs bursty traffic", color=CYAN, fontproperties=reg, fontsize=25)
fig.text(0.08, 0.13, "Probability for AI · Marjan Rahimof", color="#c9d3e6", fontproperties=reg, fontsize=20)

ax = fig.add_axes([0.53, 0.24, 0.30, 0.22], facecolor=BG)
ax.plot(load, bur, color=ORANGE, lw=4, marker="o", ms=6)
ax.plot(load, poi, color=BLUE, lw=4, marker="o", ms=6)
ax.text(97, 66, "bursty", color=ORANGE, fontproperties=bold, fontsize=20)
ax.text(97, 32, "smooth", color=BLUE, fontproperties=bold, fontsize=20)
ax.set_xlim(8, 97); ax.set_clip_on(False); ax.set_ylim(0, 80)
ax.set_xticks([20, 50, 80]); ax.set_xticklabels(["20%", "50%", "80%"])
ax.set_yticks([0, 25, 50, 75]); ax.set_yticklabels(["0%", "25%", "50%", "75%"])
for t in ax.get_xticklabels() + ax.get_yticklabels():
    t.set_fontproperties(reg); t.set_fontsize(15); t.set_color("#c9d3e6")
for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
for sp in ["left", "bottom"]: ax.spines[sp].set_color("#5b6b8c")
ax.tick_params(colors="#5b6b8c")
ax.set_xlabel("network utilization", color="#c9d3e6", fontproperties=reg, fontsize=15)
fig.text(0.53, 0.48, "P(latency > 20 ms)", color="white", fontproperties=bold, fontsize=18)
for t in ax.texts: t.set_clip_on(False)
fig.savefig(os.path.join(HERE, "thumbnail.png"), facecolor=BG)
