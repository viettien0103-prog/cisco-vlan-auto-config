"""Ghép ảnh chụp màn hình thật thành các hình nhiều ô (a)(b)(c) cho report.
Ảnh gốc nằm trong screenshots/. Ảnh chụp switches.yaml có mật khẩu thật nên không đưa vào thư mục này; trong report dùng đoạn YAML đã che mật khẩu."""
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from pathlib import Path

from common import PROJ
SS, FIG = PROJ / "screenshots", PROJ / "figures"
FIG.mkdir(exist_ok=True)


def rgb(p):
    from PIL import Image
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    return bg.convert("RGB")


CROPS = {  # vùng cắt liền mạch (x0, y0, x1, y1) để bỏ dòng bị cụt chữ ở mép ảnh gốc
    "02_terminal_3of3_pass.png": (0, 20, 630, 160),
    "05_fault_isolation_log.png": (0, 76, 736, 468),
}


def panel(files, labels, out, width_in=3.5, strip_in=0.22):
    """Mỗi ảnh có một dải trắng phía trên chứa nhãn (a), (b), (c); nhãn không che nội dung ảnh."""
    ims = [rgb(SS / f).crop(CROPS[f]) if f in CROPS else rgb(SS / f) for f in files]
    heights = [width_in * im.height / im.width for im in ims]
    total = sum(heights) + strip_in * len(ims)
    fig = plt.figure(figsize=(width_in, total))
    top = total
    for im, h, lab in zip(ims, heights, labels):
        fig.text(0.0, (top - strip_in / 2) / total, lab, fontsize=8, va="center", ha="left")
        top -= strip_in
        ax = fig.add_axes([0, (top - h) / total, 1, h / total])
        ax.imshow(im)
        ax.axis("off")
        top -= h
    fig.savefig(FIG / f"{out}.png", dpi=300)
    fig.savefig(FIG / f"{out}.pdf")
    plt.close(fig)
    print("saved", out)


# topology: chỉ đổi nền trong suốt thành trắng
rgb(SS / "01_topology_cml.png").save(FIG / "topology.png")
print("saved topology")

panel(["02_terminal_3of3_pass.png", "03_show_vlan_brief_sw01.png", "04_ping_pc01_to_pc02.png", "08_pc02_ip_addr.png", "09_ping_isolation_vlan.png"],
      ["(a)", "(b)", "(c)", "(d)", "(e)"], "fig_functional")
panel(["05_fault_isolation_log.png", "06_rollback.png"], ["(a)", "(b)"], "fig_faulttests")
