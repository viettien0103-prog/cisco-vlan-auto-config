import os
import glob
import time
import yaml
import paramiko
from netmiko import ConnectHandler

paramiko.Transport._preferred_kex = (
    "diffie-hellman-group14-sha1",
    "diffie-hellman-group-exchange-sha1",
    "diffie-hellman-group1-sha1",
)
paramiko.Transport._preferred_keys = ("ssh-rsa", "ssh-dss")


def parse_clean_commands(cfg_text):
    """Lọc bỏ dòng chú thích '!', header và block banner trước khi đẩy lệnh"""
    cmds = []
    in_banner = False
    skip_prefixes = ("Building configuration", "Current configuration", "version ", "end")

    for line in cfg_text.splitlines():
        stripped = line.strip()
        if not stripped or stripped == "!":
            continue
        if stripped.startswith("banner "):
            in_banner = True
            continue
        if in_banner:
            if stripped == "^C":
                in_banner = False
            continue
        if stripped.startswith(skip_prefixes):
            continue
        cmds.append(line.rstrip())
    return cmds


def select_backup_for_switch(switch_name):
    """Hiển thị danh sách file backup của switch và cho người dùng chọn số thứ tự"""
    files = sorted(glob.glob(f"backups/{switch_name}_*.cfg"), key=os.path.getctime)
    if not files:
        print(f"[!] Không tìm thấy file backup nào cho {switch_name}.")
        return None

    print(f"\n--- Danh sách bản sao lưu của {switch_name} ---")
    for idx, fpath in enumerate(files, start=1):
        fname = os.path.basename(fpath)
        print(f"  [{idx}] {fname}")
    print("  [0] Bỏ qua (không khôi phục switch này)")

    while True:
        choice = input(f"Chọn số thứ tự file muốn khôi phục cho {switch_name} (0-{len(files)}): ").strip()
        if choice == "0":
            return None
        if choice.isdigit() and 1 <= int(choice) <= len(files):
            return files[int(choice) - 1]
        print("Lựa chọn không hợp lệ, vui lòng nhập lại.")


def restore_switch(sw, backup_file):
    name = sw["name"]
    print(f"[*] Đang khôi phục {name} từ file: {os.path.basename(backup_file)}...")

    with open(backup_file, "r", encoding="utf-8") as bf:
        cmds = parse_clean_commands(bf.read())

    device_params = {
        "device_type": "cisco_ios",
        "host": sw["host"],
        "username": sw["username"],
        "password": sw["password"],
        "secret": sw.get("secret", sw["password"]),
        "disabled_algorithms": {"pubkeys": ["rsa-sha2-256", "rsa-sha2-512"]},
    }

    t0 = time.perf_counter()
    try:
        conn = ConnectHandler(**device_params)
        conn.enable()
        conn.send_config_set(cmds)
        conn.save_config()
        conn.disconnect()
        elapsed = time.perf_counter() - t0
        print(f"[+] Khôi phục thành công {name} trong {elapsed:.2f}s!\n")
    except Exception as e:
        print(f"[!] Lỗi khôi phục {name}: {e}\n")


def main():
    with open("switches.yaml", "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    switches = data.get("switches", [])
    if not switches:
        print("[!] Không có switch nào trong switches.yaml.")
        return

    print("=== CHẾ ĐỘ KHÔI PHỤC CẤU HÌNH (ROLLBACK) ===")
    print("  [1] Chọn file riêng lẻ cho từng Switch")
    print("  [2] Chọn nhanh theo Mốc thời gian chạy (khôi phục đồng bộ cả 3 Switch)")
    mode = input("Chọn chế độ (1 hoặc 2): ").strip()

    if mode == "2":
        # Lấy danh sách các mốc thời gian duy nhất từ tên file SW-ACCESS-01_YYYYMMDD_HHMMSS.cfg
        all_files = sorted(glob.glob("backups/*_*.cfg"), key=os.path.getctime)
        timestamps = sorted(list({
            "_".join(os.path.basename(f).replace(".cfg", "").split("_")[-2:])
            for f in all_files
        }))
        if not timestamps:
            print("[!] Thư mục backups/ chưa có file nào.")
            return

        print("\n--- Các mốc thời gian sao lưu hiện có ---")
        for idx, ts in enumerate(timestamps, start=1):
            print(f"  [{idx}] Mốc {ts}")

        while True:
            ts_choice = input(f"Chọn mốc thời gian (1-{len(timestamps)}): ").strip()
            if ts_choice.isdigit() and 1 <= int(ts_choice) <= len(timestamps):
                selected_ts = timestamps[int(ts_choice) - 1]
                break
            print("Lựa chọn không hợp lệ, vui lòng nhập lại.")

        for sw in switches:
            target_file = f"backups/{sw['name']}_{selected_ts}.cfg"
            if os.path.isfile(target_file):
                restore_switch(sw, target_file)
            else:
                print(f"[!] Không tìm thấy file {target_file}, bỏ qua {sw['name']}.\n")
    else:
        for sw in switches:
            chosen_file = select_backup_for_switch(sw["name"])
            if chosen_file:
                restore_switch(sw, chosen_file)
            else:
                print(f"[-] Đã bỏ qua {sw['name']}.\n")


if __name__ == "__main__":
    main()