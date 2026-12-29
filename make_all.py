"""Chạy tất cả: bảng thống kê và các hình. Dùng: python make_all.py  (hoặc python analysis/make_all.py)"""
import runpy
import sys
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
for script in ("table_stats.py", "fig_time_vs_N.py", "fig_phase_breakdown.py", "fig_manual_runs.py",
               "fig_flowchart.py", "make_screenshot_panels.py"):
    print(">>", script)
    runpy.run_path(str(HERE / script), run_name="__main__")
print("Xong. Xem thư mục figures/ và tables/")
