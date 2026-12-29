# Tự động cấu hình VLAN trên switch Cisco IOS (Python, Netmiko & YAML)

Dự án tự động hóa cấu hình VLAN và gán access port trên nhiều switch Cisco IOS (môi trường lab Cisco Modeling Labs — CML), kèm sao lưu cấu hình, kiểm tra sau triển khai (post-check), khôi phục (rollback), đo thời gian thực nghiệm (benchmark) và sinh biểu đồ/bảng thống kê cho báo cáo.

## Cấu trúc thư mục

| File / Thư mục | Mô tả |
|---|---|
| `auto_config_v2.py` | Script triển khai tự động: kết nối SSH (Netmiko), sao lưu `running-config`, đẩy lệnh VLAN & access port theo YAML, lưu NVRAM, kiểm chứng bằng `show vlan brief` và ghi kết quả vào `benchmark.csv`. |
| `switches.yaml` | Khai báo danh sách switch (`SW-ACCESS-01` .. `SW-ACCESS-04`), VLAN (`KE_TOAN`, `KY_THUAT`) và các cổng access. |
| `reset_lab.py` | Đưa các switch về trạng thái sạch để lặp lại thí nghiệm. |
| `restore_backup.py` | Khôi phục cấu hình từ bản sao lưu trong `backups/`. |
| `cauhinh` | Ghi chú các lệnh cấu hình mẫu trên switch Cisco IOS và PC lab. |
| `benchmark.csv`, `manual_log.csv` | Dữ liệu đo thời gian chạy tự động và thủ công. |
| `make_all.py`, `common.py`, `fig_*.py`, `table_stats.py`, `make_screenshot_panels.py` | Bộ script phân tích số liệu và xuất hình/bảng vào `figures/` và `tables/`. Xem thêm [README_ve_hinh.md](README_ve_hinh.md). |
| `dong_goi_nop_bai.py` | Script đóng gói mã nguồn và dữ liệu thành file nộp bài (tùy chọn `--che-mat-khau`). |
| `screenshots/`, `figures/`, `tables/` | Ảnh chụp màn hình lab, biểu đồ (PNG/PDF) và bảng thống kê (CSV/LaTeX). |
| `backups/`, `logs/` | Các bản sao lưu cấu hình và log triển khai từ các lần chạy thực nghiệm. |

## Cài đặt & sử dụng

### 1. Sinh lại hình ảnh và bảng thống kê (không cần CML)
```bash
pip install -r requirements.txt
python make_all.py
```
Dùng `--all` để tính trên toàn bộ lượt đo đầy đủ trong `benchmark.csv`:
```bash
python make_all.py --all
```

### 2. Chạy tự động hóa trên lab CML
Cài đặt thêm thư viện kết nối thiết bị:
```bash
pip install netmiko paramiko pyyaml
```
Sau đó chạy:
```bash
python auto_config_v2.py   # Triển khai cấu hình & ghi benchmark.csv
python reset_lab.py        # Đưa switch về trạng thái sạch
python restore_backup.py   # Khôi phục từ file backup trong backups/
```

## Lưu ý
- Repository được đặt ở chế độ **Private** vì chứa cấu hình và thông tin đăng nhập môi trường lab (`switches.yaml`, `cauhinh`, `backups/`). Hãy che hoặc thay đổi mật khẩu trước khi chuyển sang Public.
