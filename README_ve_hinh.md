# Code vẽ hình và bảng cho báo cáo

Đặt toàn bộ các file này **vào chung thư mục dự án** (cùng chỗ với `benchmark.csv` và `manual_log.csv`).

## Cách chạy
    pip install -r requirements.txt
    python make_all.py

Kết quả: thư mục `figures/` (hình, định dạng PNG và PDF) và `tables/` (bảng, định dạng CSV và LaTeX).

## Hình/bảng và file code
| Trong báo cáo | File code | Dữ liệu vào |
|---|---|---|
| Bảng II (thống kê thời gian, tăng tốc, kiểm định) | table_stats.py | benchmark.csv, manual_log.csv |
| Hình 2 (lưu đồ thuật toán) | fig_flowchart.py | không cần |
| Hình 3, 4 (ghép ảnh chụp màn hình) | make_screenshot_panels.py | thư mục screenshots/ |
| Hình 5 (so sánh thời gian theo N) | fig_time_vs_N.py | benchmark.csv, manual_log.csv |
| Hình 6 (phân rã các pha, cách tự động) | fig_phase_breakdown.py | benchmark.csv |
| Hình 7 (thời gian thủ công qua 5 lượt) | fig_manual_runs.py | manual_log.csv |

Hình 1 (topology CML) là ảnh chụp màn hình, không sinh từ code.

## Code lấy số liệu nào?
Code **không chứa số liệu**: mỗi lần chạy nó đọc lại `benchmark.csv` và `manual_log.csv` trong thư mục.
- **Mặc định** (`python make_all.py`): chỉ dùng 10 lượt đo chuẩn từ trạng thái sạch, nên ra đúng số trong báo cáo, kể cả khi `benchmark.csv` có thêm lượt khác.
- **Số liệu đo mới** (đo lại hoặc thầy tự chạy lại thí nghiệm): chạy `python make_all.py --all` để dùng mọi lượt đầy đủ (đủ 3 switch) có trong `benchmark.csv`. Khi đó số trong hình và bảng sẽ khác báo cáo, cần tự cập nhật lại báo cáo.
- `manual_log.csv` luôn được dùng toàn bộ các dòng có trong file.

## Ghi chú
- `benchmark.csv` có thể chứa nhiều lượt chạy (ví dụ chạy ghi đè để kiểm tra lũy đẳng, lượt sai mật khẩu). Chỉ **10 lượt đo từ trạng thái sạch** (danh sách `CLEAN_RUN_IDS` trong `common.py`) được dùng cho thống kê thời gian.
- Thời gian cho N switch = tổng thời gian đã đo của N switch đầu tiên trong cùng lượt (cả tự động và thủ công).
- Đổi `LANG = "vi"` thành `"en"` trong `common.py` để xuất nhãn tiếng Anh.

## Đóng gói bản nộp cho thầy
Trong thư mục làm việc, chạy `python dong_goi_nop_bai.py` (thêm `--che-mat-khau` nếu muốn che mật khẩu trong `switches.yaml`).
Script tạo thư mục `NopBai/<ten>_Code/` (chia `automation/`, `data/`, `analysis/`, `screenshots/`), tự chạy thử `make_all.py` rồi nén thành `.zip`.
Thư mục làm việc của bạn không bị thay đổi.
