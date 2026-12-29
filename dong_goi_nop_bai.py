# -*- coding: utf-8 -*-

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ANALYSIS_FILES = ["make_all.py", "common.py", "table_stats.py", "fig_time_vs_N.py",
                  "fig_phase_breakdown.py", "fig_manual_runs.py", "fig_flowchart.py",
                  "make_screenshot_panels.py"]
AUTOMATION_FILES = ["auto_config_v2.py", "reset_lab.py", "restore_backup.py", "switches.yaml"]

ap = argparse.ArgumentParser()
ap.add_argument("--ten", default="NguyenVietTien_20233671")
ap.add_argument("--che-mat-khau", action="store_true")
ap.add_argument("--kem-backups", action="store_true")
ap.add_argument("--khong-chay-thu", action="store_true")
args = ap.parse_args()

name = args.ten + "_Code"
out_root = HERE / "NopBai"
dest = out_root / name
if dest.exists():
    shutil.rmtree(dest)
for sub in ("automation", "data", "analysis", "screenshots"):
    (dest / sub).mkdir(parents=True)

problems = []


def copy(src, dst):
    shutil.copy2(src, dst)
    print("  +", dst.relative_to(out_root))


def find(fname):
    for d_ in (HERE, HERE / "backups", HERE / "automation"):
        if (d_ / fname).is_file():
            return d_ / fname
    # tìm ở mọi thư mục con (bỏ qua NopBai và __pycache__)
    for p in sorted(HERE.rglob(fname)):
        if "NopBai" not in p.parts and "__pycache__" not in p.parts:
            return p
    return None


print("== automation/ ==")
for f in AUTOMATION_FILES:
    src = find(f)
    if src is None and f == "restore_backup.py":
        alt = [p for p in sorted(HERE.rglob("*restore*.py")) if "NopBai" not in p.parts and "__pycache__" not in p.parts]
        if alt:
            print(f"  ! Không có {f}, nhưng thấy {alt[0].relative_to(HERE)}; sẽ chép file này. "
                  f"Báo cáo nhắc tới {f}: hãy đổi tên cho khớp.")
            copy(alt[0], dest / "automation" / alt[0].name)
            problems.append(f"Tên file khôi phục là {alt[0].name}, khác {f} trong báo cáo")
            continue
    if src is None:
        problems.append(f"Không tìm thấy {f}")
        continue
    if f == "switches.yaml" and args.che_mat_khau:
        txt = src.read_text(encoding="utf-8")
        txt = re.sub(r"(?m)^(\s*(?:password|secret):\s*).*$", r'\1"<DIEN_MAT_KHAU>"', txt)
        (dest / "automation" / f).write_text(txt, encoding="utf-8")
        print("  + automation/switches.yaml (đã che mật khẩu)")
    else:
        copy(src, dest / "automation" / f)
if args.kem_backups:
    for d in ("backups", "logs"):
        if (HERE / d).is_dir():
            shutil.copytree(HERE / d, dest / "automation" / d, ignore=shutil.ignore_patterns("__pycache__", "restore_backup.py"))
            print(f"  + automation/{d}/")

print("== data/ ==")
for f in ("benchmark.csv", "manual_log.csv"):
    src = find(f)
    if src is None:
        problems.append(f"Không tìm thấy {f}")
    else:
        copy(src, dest / "data" / f)

print("== analysis/ ==")
for f in ANALYSIS_FILES:
    if (HERE / f).is_file():
        copy(HERE / f, dest / "analysis" / f)
    else:
        problems.append(f"Không tìm thấy {f}")

print("== screenshots/ ==")
ss = HERE / "screenshots"
if ss.is_dir():
    for img in sorted(ss.glob("*.png")):
        copy(img, dest / "screenshots" / img.name)
else:
    problems.append("Không tìm thấy thư mục screenshots/")

for f in ("requirements.txt",):
    if (HERE / f).is_file():
        copy(HERE / f, dest / f)

readme = f"""# Mã nguồn đồ án: Tự động cấu hình VLAN và gán port trên nhiều switch Cisco bằng Python, Netmiko và YAML

Sinh viên: Nguyễn Việt Tiến, MSSV 20233671.

## Cấu trúc thư mục
| Thư mục / file | Nội dung |
|---|---|
| `automation/` | Chương trình tự động hóa: `auto_config_v2.py` (cấu hình, sao lưu, kiểm tra), `reset_lab.py` (đưa switch về trạng thái sạch), `restore_backup.py` (khôi phục từ bản sao lưu), `switches.yaml` (khai báo thiết bị, VLAN, cổng). Cần môi trường CML với 3 switch IOSvL2 để chạy. |
| `data/` | Số liệu đo dùng trong báo cáo: `benchmark.csv` (tự động) và `manual_log.csv` (thủ công). |
| `analysis/` | Mã vẽ hình và tính bảng của báo cáo (chạy không cần CML). |
| `screenshots/` | Ảnh chụp màn hình gốc (topology, kết quả chạy, `show vlan brief`, ping, log lỗi, khôi phục). |
| `figures/`, `tables/` | Hình và bảng do `analysis/make_all.py` tạo ra. |

## Tái tạo hình và bảng của báo cáo
```
pip install -r requirements.txt
python analysis/make_all.py
```
Kết quả nằm trong `figures/` và `tables/`.

| Trong báo cáo | File code |
|---|---|
| Bảng II (thống kê, tăng tốc, kiểm định) | `analysis/table_stats.py` |
| Hình 2 (lưu đồ) | `analysis/fig_flowchart.py` |
| Hình 3, 4 (ghép ảnh chụp) | `analysis/make_screenshot_panels.py` |
| Hình 5 (thời gian theo N) | `analysis/fig_time_vs_N.py` |
| Hình 6 (phân rã pha) | `analysis/fig_phase_breakdown.py` |
| Hình 7 (thủ công qua 5 lượt) | `analysis/fig_manual_runs.py` |

Hình 1 (topology CML) là ảnh chụp màn hình, không sinh từ code.

## Số liệu nào được dùng
Mặc định chỉ dùng 10 lượt đo tự động từ trạng thái sạch (danh sách `CLEAN_RUN_IDS` trong `analysis/common.py`), nên ra đúng số trong báo cáo.
Nếu đo lại số liệu mới, chạy `python analysis/make_all.py --all` để dùng mọi lượt đầy đủ trong `benchmark.csv`.

## Chạy chương trình tự động hóa (cần CML)
```
cd automation
python auto_config_v2.py      # cấu hình 3 switch; ghi thời gian vào benchmark.csv
python reset_lab.py           # đưa switch về trạng thái sạch
python restore_backup.py      # chọn một bản sao lưu để khôi phục
```
Các script dùng đường dẫn tương đối, nên cần chạy khi đã `cd` vào thư mục `automation/`.
Lưu ý: `switches.yaml` chứa thông tin đăng nhập của môi trường lab.
"""
(dest / "README.md").write_text(readme, encoding="utf-8")
print("  + README.md")

if problems:
    print("\n[CẢNH BÁO] Thiếu:", *problems, sep="\n  - ")

# ---- chạy thử trong thư mục đã đóng gói ----
if not args.khong_chay_thu:
    print("\n== Chạy thử make_all.py trong thư mục đóng gói ==")
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, str(dest / "analysis" / "make_all.py")], cwd=dest, env=env,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode == 0 and "Xong." in r.stdout:
        print("  OK: chạy thành công, đã tạo figures/ và tables/")
    else:
        print("  LỖI khi chạy thử:\n", r.stdout[-1500:], r.stderr[-1500:])
        problems.append("Chạy thử make_all.py thất bại")

# ---- dọn file tạm do Python sinh ra rồi mới nén ----
for pyc in list(dest.rglob("__pycache__")):
    shutil.rmtree(pyc, ignore_errors=True)

# ---- nén zip ----
zip_path = shutil.make_archive(str(out_root / name), "zip", root_dir=out_root, base_dir=name)
print("\nĐã tạo:", Path(zip_path))
print("Thư mục:", dest)
if problems:
    print("Có vấn đề cần xem lại trước khi nộp (xem phần CẢNH BÁO ở trên).")
