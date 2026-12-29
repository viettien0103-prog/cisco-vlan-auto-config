"""Hình 2: lưu đồ thuật toán auto_config_v2.py (có nhánh lỗi). Vẽ bằng matplotlib."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon
from common import style, FIG

style()
fig, ax = plt.subplots(figsize=(3.5, 4.9))
ax.set_xlim(0, 100); ax.set_ylim(0, 140); ax.axis("off")
BLUE, LIGHT, GRAY, ORANGE = "#1e4e8c", "#e8f0fb", "#6b7280", "#d97706"
FS = 5.6


def box(x, y, w, h, text, fc=LIGHT, ec=BLUE, tc="black"):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.4,rounding_size=1.5",
                                fc=fc, ec=ec, lw=0.8))
    ax.text(x, y, text, ha="center", va="center", fontsize=FS, color=tc)


def diamond(x, y, w, h, text):
    ax.add_patch(Polygon([(x, y + h / 2), (x + w / 2, y), (x, y - h / 2), (x - w / 2, y)], closed=True,
                         fc="white", ec=BLUE, lw=0.8))
    ax.text(x, y, text, ha="center", va="center", fontsize=FS - 0.4)


def arrow(x1, y1, x2, y2, color=BLUE, txt=None, tx=0, ty=0):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=0.8, shrinkA=0, shrinkB=0))
    if txt:
        ax.text((x1 + x2) / 2 + tx, (y1 + y2) / 2 + ty, txt, fontsize=FS - 0.6, color=color)


X = 38
box(X, 135, 30, 6, "Bắt đầu", fc=BLUE, tc="white")
arrow(X, 132, X, 127.5)
box(X, 123, 46, 7, "Đọc và kiểm tra tệp YAML")
arrow(X, 119.5, X, 115.5)
diamond(X, 110, 34, 11, "YAML\nhợp lệ?")
box(85, 110, 28, 10, "Dừng an toàn,\nbáo lỗi YAML", fc="#fff4e5", ec=ORANGE)
arrow(X + 17, 110, 71, 110, ORANGE, "Không", ty=1.2, tx=-3)
arrow(X, 104.5, X, 100, txt="Có", tx=2)
box(X, 96, 46, 7, "Với mỗi switch: kết nối SSH")
arrow(X, 92.5, X, 88.5)
diamond(X, 83, 34, 11, "Kết nối\nthành công?")
box(85, 83, 28, 11, "Ghi ERROR,\nđánh dấu FAIL,\nsang switch kế", fc="#fff4e5", ec=ORANGE)
arrow(X + 17, 83, 71, 83, ORANGE, "Không", ty=1.2, tx=-3)
arrow(X, 77.5, X, 73, txt="Có", tx=2)
box(X, 69, 46, 7, "Sao lưu running-config\nra tệp .cfg có nhãn thời gian")
arrow(X, 65.5, X, 61.5)
box(X, 57, 54, 8, "Đẩy lệnh cấu hình, write memory,\nđếm lỗi cú pháp (% Invalid)")
arrow(X, 53.5, X, 49.5)
box(X, 45.5, 46, 6, "Chạy show vlan brief")
arrow(X, 42.5, X, 38.5)
diamond(X, 33, 34, 11, "Khớp 4/4\nmục YAML?")
box(85, 33, 28, 9, "Đánh dấu FAIL\n(cảnh báo\nERROR)", fc="#fff4e5", ec=ORANGE)
arrow(X + 17, 33, 71, 33, ORANGE, "Không", ty=1.2, tx=-3)
arrow(X, 27.5, X, 23.5, txt="Có: PASS", tx=2)
box(X, 19.5, 52, 7, "Ghi nhật ký và benchmark.csv\n(thời gian các pha)")
# nhánh FAIL nhập lại dòng ghi nhật ký
ax.plot([85, 85], [28.5, 19.5], color=ORANGE, lw=0.8)
arrow(85, 19.5, X + 26, 19.5, ORANGE)
arrow(X, 16, X, 12)
diamond(X, 7, 34, 9, "Còn switch?")
ax.plot([X - 17, 8, 8], [7, 7, 96], color=BLUE, lw=0.8)
arrow(8, 96, X - 23, 96)
ax.text(10, 9.5, "Có", fontsize=FS - 0.6, color=BLUE)
arrow(X + 17, 7, 78, 7, txt="Không", ty=1.2, tx=-3)
box(88, 7, 20, 6, "Kết thúc", fc=BLUE, tc="white")
fig.savefig(FIG / "flowchart.png", dpi=300)
fig.savefig(FIG / "flowchart.pdf")
print("saved flowchart")
