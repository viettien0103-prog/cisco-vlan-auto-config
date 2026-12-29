import os
import time
import logging
from datetime import datetime
import yaml
import paramiko
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoAuthenticationException, NetmikoTimeoutException

# ==============================================================================
# 1. CẤU HÌNH TƯƠNG THÍCH SSH CŨ CHO CISCO IOSvL2
# ==============================================================================
paramiko.Transport._preferred_kex = (
    "diffie-hellman-group14-sha1",
    "diffie-hellman-group-exchange-sha1",
    "diffie-hellman-group1-sha1",
)
paramiko.Transport._preferred_keys = ("ssh-rsa", "ssh-dss")

# ==============================================================================
# 2. THIẾT LẬP GHI LOG QUÁ TRÌNH RESET (ẨN BANNER RỐI CỦA PARAMIKO)
# ==============================================================================
os.makedirs("logs", exist_ok=True)
logging.getLogger("paramiko").setLevel(logging.WARNING)

run_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
log_filename = f"logs/reset_{run_timestamp}.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(log_filename, encoding="utf-8"),
        logging.StreamHandler()
    ]
)

# ==============================================================================
# 3. HÀM ĐƯA TỪNG SWITCH VỀ TRẠNG THÁI SẠCH BAN ĐẦU
# ==============================================================================
def reset_single_switch(sw):
    name = sw["name"]
    host = sw["host"]

    device_params = {
        "device_type": sw.get("device_type", "cisco_ios"),
        "host": host,
        "username": sw["username"],
        "password": sw["password"],
        "secret": sw.get("secret", sw["password"]),
        "port": sw.get("port", 22),
        "disabled_algorithms": {"pubkeys": ["rsa-sha2-256", "rsa-sha2-512"]},
    }

    t0 = time.perf_counter()
    conn = None
    try:
        logging.info(f"[{name}] Đang kết nối SSH tới {host} để dọn dẹp...")
        conn = ConnectHandler(**device_params)
        conn.enable()

        reset_cmds = []
        # 1. Trả các cổng access_ports về mặc định (VLAN 1) và giữ cổng mở (no shutdown)
        for acc in sw.get("access_ports", []):
            intf = acc["interface"]
            reset_cmds.extend([
                f"default interface {intf}",
                f"interface {intf}",
                "no shutdown",
                "exit"
            ])

        # 2. Xóa các VLAN đã tạo (VLAN 10, 20...)
        for vlan in sw.get("vlans", []):
            reset_cmds.append(f"no vlan {vlan['id']}")

        conn.send_config_set(reset_cmds)
        conn.save_config()

        # 3. Kiểm tra nhanh xem VLAN 10, 20 đã biến mất khỏi 'show vlan brief' chưa
        vlan_out = conn.send_command("show vlan brief")
        remaining = [str(v["id"]) for v in sw.get("vlans", []) if f"\n{v['id']} " in f"\n{vlan_out}"]

        elapsed = time.perf_counter() - t0
        if not remaining:
            logging.info(f"[{name}] RESET THÀNH CÔNG: Đã xóa sạch VLAN & đưa cổng về mặc định ({elapsed:.2f}s)")
            return True
        else:
            logging.warning(f"[{name}] CẢNH BÁO: Vẫn còn sót VLAN {', '.join(remaining)} ({elapsed:.2f}s)")
            return False

    except NetmikoAuthenticationException:
        logging.error(f"[{name}] FAIL: Sai username/password trên {host}")
    except NetmikoTimeoutException:
        logging.error(f"[{name}] FAIL: Timeout khi kết nối tới {host}")
    except Exception as e:
        logging.error(f"[{name}] FAIL: Lỗi ngoại lệ: {e}")
    finally:
        if conn:
            conn.disconnect()
    return False

# ==============================================================================
# 4. CHƯƠNG TRÌNH CHÍNH
# ==============================================================================
def main():
    try:
        with open("switches.yaml", "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except Exception as e:
        logging.critical(f"Không thể đọc file switches.yaml: {e}")
        return

    switches = data.get("switches", [])
    n_switches = len(switches)
    logging.info(f"=== BẮT ĐẦU RESET LAB VỀ TRẠNG THÁI SẠCH CHO N = {n_switches} SWITCH ===")

    t_start = time.perf_counter()
    success_count = sum(1 for sw in switches if reset_single_switch(sw))
    t_total = time.perf_counter() - t_start

    logging.info(f"=== HOÀN TẤT RESET: {success_count}/{n_switches} SWITCH SẠCH | TỔNG THỜI GIAN = {t_total:.2f}s ===")

if __name__ == "__main__":
    main()