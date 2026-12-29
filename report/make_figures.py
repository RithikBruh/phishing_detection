"""Builds the report figures from the results recorded in the notebooks (values copied from their outputs)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BLUE, ORANGE, AQUA, TEXT, MUTED, GRID = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "serif", "font.size": 8, "axes.edgecolor": MUTED, "axes.labelcolor": TEXT,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False,
                     "axes.spines.right": False})


def bars(ax, groups, series, colors, ylabel, ylim, ref=None, fmt="{:.0f}"):
    x = np.arange(len(groups))
    n = len(series)
    w = 0.8 / n
    for i, ((name, vals), c) in enumerate(zip(series.items(), colors)):
        pos = x - 0.4 + w * (i + 0.5)
        ax.bar(pos, vals, w - 0.03, color=c, label=name, zorder=3)
        for p, v in zip(pos, vals):
            ax.text(p, v + ylim[1] * 0.015, fmt.format(v), ha="center", va="bottom", fontsize=6.5, color=TEXT)
    if ref is not None:
        ax.axhline(ref, color=MUTED, lw=0.8, ls="--", zorder=2)
    ax.set_xticks(x, groups)
    ax.set_ylim(*ylim)
    ax.set_ylabel(ylabel)
    ax.yaxis.grid(True, color=GRID, lw=0.6, zorder=0)
    ax.tick_params(length=0)


# Figure 1: URL-format properties by class in PhiUSIIL vs Kaggle (% of each class)
props = ["https://www.\nprefix", "has a\nscheme", "nothing\nafter host", "url_len −\nhost_len = 8"]
data = {"PhiUSIIL": {"Legitimate": [100, 100, 100, 100], "Phishing": [2.4, 100, 40.3, 7.7]},
        "Kaggle": {"Legitimate": [1.9, 8.0, 0.1, 1.3], "Phishing": [5.5, 43.8, 34.5, 10.9]}}
fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.2), sharey=True)
for ax, (name, series) in zip(axes, data.items()):
    bars(ax, props, series, [BLUE, ORANGE], "% of class" if name == "PhiUSIIL" else "", (0, 115))
    ax.set_title(name, fontsize=9, color=TEXT)
axes[1].legend(frameon=False, loc="upper right", fontsize=7)
fig.tight_layout()
fig.savefig("figures/format_profile.pdf")

# Figure 2: ROC-AUC of full-URL vs hostname-only models, same dataset vs external dataset
groups = ["Kaggle\n(same dataset)", "PhiUSIIL\n(external)"]
series = {"Full-URL LR": [0.869, 0.405], "Hostname LR": [0.728, 0.789], "Hostname GB": [0.731, 0.768]}
fig, ax = plt.subplots(figsize=(3.4, 2.3))
bars(ax, groups, series, [BLUE, ORANGE, AQUA], "ROC-AUC", (0, 1.08), ref=0.5, fmt="{:.2f}")
ax.set_xlim(-0.5, 1.85)
ax.text(1.83, 0.52, "random", fontsize=6.5, color=MUTED, ha="right")
ax.legend(frameon=False, fontsize=6.5, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.13))
fig.tight_layout()
fig.savefig("figures/generalisation.pdf")
print("figures written")
