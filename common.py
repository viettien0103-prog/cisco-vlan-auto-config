"""Hàm dùng chung: đọc dữ liệu, tạo bảng theo N, nhãn hình (vi/en).
Tất cả số liệu đều đọc từ benchmark.csv và manual_log.csv (trong data/ hoặc cùng thư mục với code)."""
import sys
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

import numpy as np
import pandas as pd
import matplotlib as mpl

ROOT = Path(__file__).resolve().parent
# Hai kiểu bố cục đều chạy được:
#  1) phẳng: code, CSV, screenshots... cùng một thư mục
#  2) chia thư mục: analysis/ (code), data/ (CSV), screenshots/, figures/, tables/ nằm ngang hàng
PROJ = ROOT.parent if ROOT.name == "analysis" else ROOT
FIG = PROJ / "figures"
TAB = PROJ / "tables"
FIG.mkdir(exist_ok=True)
TAB.mkdir(exist_ok=True)


def find_file(name):
    """Tìm file dữ liệu ở các vị trí thường gặp."""
    for d in (PROJ / "data", ROOT / "data", PROJ, ROOT, PROJ / "automation"):
        if (d / name).is_file():
            return d / name
    raise SystemExit(f"Không tìm thấy {name}. Hãy đặt file này trong thư mục data/ hoặc cùng thư mục với code.")


# 10 lượt đo tự động xuất phát từ trạng thái sạch (dùng để so sánh với thủ công).
# benchmark.csv còn có thể chứa các lượt khác (chạy ghi đè để kiểm tra lũy đẳng, lượt sai mật khẩu...),
# những lượt đó KHÔNG đưa vào thống kê thời gian.
CLEAN_RUN_IDS = [
    "20261221_151634", "20261221_151858", "20261221_152001", "20261221_152032", "20261221_152107",
    "20261221_152138", "20261221_152218", "20261221_152324", "20261221_152458", "20261221_152703",
]

# Chế độ dữ liệu:
#  - mặc định: chỉ dùng 10 lượt đo chuẩn ở trên  -> tái tạo ĐÚNG số liệu trong báo cáo
#  - chạy với tham số --all (ví dụ: python make_all.py --all): dùng MỌI lượt đầy đủ (đủ 3 switch) có trong
#    benchmark.csv, dùng khi bạn/ thầy đo lại và muốn xem kết quả của số liệu mới
USE_ALL = "--all" in sys.argv

LANG = "vi"          # đổi thành "en" để xuất hình bằng tiếng Anh
SWITCHES = ["SW-ACCESS-01", "SW-ACCESS-02", "SW-ACCESS-03"]
PHASES = ["t_connect", "t_backup", "t_config", "t_verify"]

L = {
    "vi": {
        "n": "Số switch N", "time": "Thời gian (s)", "manual": "Thủ công", "auto": "Tự động",
        "time_vs_n": "Thời gian cấu hình theo số switch",
        "phase": "Tỷ trọng thời gian các pha (tự động)", "avg_time": "Thời gian trung bình (s)",
        "connect": "Kết nối SSH", "backup": "Sao lưu", "config": "Cấu hình + lưu", "verify": "Kiểm tra",
        "run": "Lượt đo", "per_switch": "Thời gian mỗi switch (s)", "err": "Có lỗi, làm lại",
        "total_run": "Tổng 3 switch (s)", "manual_runs": "Thời gian thủ công qua 5 lượt đo",
        "err_bar": "Thanh sai số: độ lệch chuẩn",
    },
    "en": {
        "n": "Number of switches N", "time": "Time (s)", "manual": "Manual", "auto": "Automated",
        "time_vs_n": "Configuration time vs. number of switches",
        "phase": "Time share of phases (automated)", "avg_time": "Mean time (s)",
        "connect": "SSH connect", "backup": "Backup", "config": "Config + save", "verify": "Verify",
        "run": "Run", "per_switch": "Time per switch (s)", "err": "Error, redone",
        "total_run": "Total for 3 switches (s)", "manual_runs": "Manual time over 5 runs",
        "err_bar": "Error bars: standard deviation",
    },
}[LANG]


def style():
    mpl.rcParams.update({
        "font.size": 10, "axes.labelsize": 10, "axes.titlesize": 10,
        "legend.fontsize": 9, "xtick.labelsize": 9, "ytick.labelsize": 9,
        "figure.dpi": 150, "savefig.dpi": 300, "savefig.bbox": "tight",
        "axes.spines.top": False, "axes.spines.right": False,
        "font.family": "DejaVu Sans",
    })


def load():
    b = pd.read_csv(find_file("benchmark.csv"), dtype={"timestamp": str})
    m = pd.read_csv(find_file("manual_log.csv"))
    total = b["timestamp"].nunique()
    if USE_ALL:
        # mọi lượt có đủ 3 switch (bỏ lượt dở dang, ví dụ một switch lỗi xác thực)
        cnt = b.groupby("timestamp")["switch"].nunique()
        ok = cnt[cnt == len(SWITCHES)].index
        b = b[b["timestamp"].isin(ok)].copy()
        print(f"[--all] dùng {b['timestamp'].nunique()}/{total} lượt đầy đủ trong benchmark.csv")
        return b, m
    b = b[b["timestamp"].isin(CLEAN_RUN_IDS)].copy()
    kept = b["timestamp"].nunique()
    if kept != len(CLEAN_RUN_IDS):
        raise SystemExit(f"Không thấy đủ 10 lượt đo chuẩn trong benchmark.csv (tìm thấy {kept}/{len(CLEAN_RUN_IDS)}). "
                         "Nếu đây là số liệu đo mới, chạy:  python make_all.py --all")
    if total > kept:
        print(f"[lưu ý] benchmark.csv có {total} lượt; chỉ dùng {kept} lượt đo chuẩn. "
              "Muốn dùng mọi lượt đầy đủ: python make_all.py --all")
    return b, m


def by_n(b, m):
    """Trả về hai dict {N: Series} gồm thời gian tổng cho N switch đầu tiên của mỗi lượt đo.
    N=1: SW-01; N=2: SW-01+SW-02; N=3: SW-01+SW-02+SW-03 (cộng dồn thời gian đã đo từng switch)."""
    pa = b.pivot(index="timestamp", columns="switch", values="t_sw_total")
    pm = m.pivot(index="run", columns="switch", values="time_sec")
    auto = {n: pa[SWITCHES[:n]].sum(axis=1) for n in (1, 2, 3)}
    manual = {n: pm[SWITCHES[:n]].sum(axis=1) for n in (1, 2, 3)}
    return auto, manual
