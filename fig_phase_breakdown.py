"""Hình 5: phân rã thời gian trung bình các pha của cách tự động (mỗi switch)."""
import matplotlib.pyplot as plt
from common import load, style, FIG, L, PHASES

style()
b, _ = load()
mean = b[PHASES].mean()
labels = [L["connect"], L["backup"], L["config"], L["verify"]]
cols = ["#93c5fd", "#3b82f6", "#1e4e8c", "#94a3b8"]

fig, ax = plt.subplots(figsize=(3.5, 1.2))
left = 0
total = mean.sum()
for v, lab, c in zip(mean, labels, cols):
    ax.barh([0], [v], left=left, height=0.6, color=c, label=f"{lab}: {v:.2f}s ({v / total * 100:.0f}%)")
    left += v
ax.set_yticks([])
ax.set_xlabel(L["avg_time"])
ax.set_xlim(0, total * 1.02)
ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.55), ncol=1, fontsize=8)
ax.spines["left"].set_visible(False)
fig.savefig(FIG / "fig_phase_breakdown.png")
fig.savefig(FIG / "fig_phase_breakdown.pdf")
print("saved fig_phase_breakdown")
