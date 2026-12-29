"""Hình 4: so sánh thời gian thủ công và tự động theo số switch N (trục y thang log)."""
import numpy as np
import matplotlib.pyplot as plt
from common import load, by_n, style, FIG, L

style()
b, m = load()
auto, manual = by_n(b, m)
ns = [1, 2, 3]
w = 0.36
x = np.arange(len(ns))

fig, ax = plt.subplots(figsize=(3.5, 2.8))
for i, (S, lab, col, off) in enumerate(((manual, L["manual"], "#6b7280", -w / 2), (auto, L["auto"], "#1e4e8c", w / 2))):
    mean = [S[n].mean() for n in ns]
    std = [S[n].std(ddof=1) for n in ns]
    bars = ax.bar(x + off, mean, w, yerr=std, capsize=3, label=lab, color=col)
    for xi, mv, sd in zip(x + off, mean, std):
        ax.text(xi, (mv + sd) * 1.12, f"{mv:.1f}", ha="center", va="bottom", fontsize=8)
ax.set_yscale("log")
ax.set_ylim(1, 4000)
ax.set_xticks(x)
ax.set_xticklabels(ns)
ax.set_xlabel(L["n"])
ax.set_ylabel(L["time"] + " (log)")
ax.legend(frameon=False, loc="upper left")
fig.savefig(FIG / "fig_time_vs_N.png")
fig.savefig(FIG / "fig_time_vs_N.pdf")
print("saved fig_time_vs_N")
