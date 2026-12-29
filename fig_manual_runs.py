"""Hình 6: tổng thời gian thủ công (3 switch) qua 5 lượt đo; đánh dấu lượt có lỗi."""
import matplotlib.pyplot as plt
from common import load, style, FIG, L, SWITCHES

style()
_, m = load()
tot = m.groupby("run").time_sec.sum()
err = m.groupby("run").errors.sum()

fig, ax = plt.subplots(figsize=(3.5, 2.6))
ax.plot(tot.index, tot.values, marker="o", color="#1e4e8c")
for r in tot.index:
    if err[r] > 0:
        ax.plot(r, tot[r], marker="o", color="#d97706", markersize=9, markerfacecolor="none", markeredgewidth=1.8)
    ax.annotate(f"{tot[r]:.0f}", (r, tot[r]), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8)
ax.plot([], [], marker="o", color="#d97706", markerfacecolor="none", linestyle="", label=L["err"])
ax.set_xticks(tot.index)
ax.set_xlabel(L["run"])
ax.set_ylabel(L["total_run"])
ax.set_ylim(0, tot.max() * 1.18)
ax.legend(frameon=False)
fig.savefig(FIG / "fig_manual_runs.png")
fig.savefig(FIG / "fig_manual_runs.pdf")
print("saved fig_manual_runs")
