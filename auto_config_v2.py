import os
import re
import csv
import time
import logging
from datetime import datetime
import yaml
import paramiko
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoAuthenticationException, NetmikoTimeoutException


paramiko.Transport._preferred_kex = (
    "diffie-hellman-group14-sha1",
    "diffie-hellman-group-exchange-sha1",
    "diffie-hellman-group1-sha1",
)
paramiko.Transport._preferred_keys = (
    "ssh-rsa",
    "ssh-dss",
)

# ==============================================================================
# ==============================================================================
os.makedirs("logs", exist_ok=True)
os.makedirs("backups", exist_ok=True)

run_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
log_filename = f"logs/deploy_{run_timestamp}.log"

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

# ==============================================================================
def verify_switch_config(conn, switch_data):
    output = conn.send_command("show vlan brief")
    vlan_table = {}
    current_vlan = None

    for line in output.splitlines():
        match = re.match(r"^(\d+)\s+(\S+)\s+\S+\s*(.*)$", line.strip())
        if match:
            vlan_id = int(match.group(1))
            vlan_name = match.group(2)
            ports_str = match.group(3)
            ports = [p.strip() for p in ports_str.split(",") if p.strip()]
            vlan_table[vlan_id] = {"name": vlan_name, "ports": ports}
            current_vlan = vlan_id
        elif current_vlan and line.startswith(" " * 20) and line.strip():
            extra_ports = [p.strip() for p in line.strip().split(",") if p.strip()]
            vlan_table[current_vlan]["ports"].extend(extra_ports)

    total_checks = 0
    passed_checks = 0
    errors = []

    for vlan in switch_data.get("vlans", []):
        v_id = int(vlan["id"])
        v_name = vlan["name"]
        total_checks += 1
        if v_id in vlan_table and vlan_table[v_id]["name"] == v_name:
            passed_checks += 1
        else:
            errors.append(f"Thiếu/sai VLAN {v_id} ({v_name})")

    for acc in switch_data.get("access_ports", []):
        intf = acc["interface"]
        v_id = int(acc["vlan"])
        total_checks += 1
        # 'show vlan brief' hiển thị dạng rút gọn Gi0/2 thay vì GigabitEthernet0/2
        short_intf = intf.replace("GigabitEthernet", "Gi").replace("FastEthernet", "Fa")
        assigned_ports = vlan_table.get(v_id, {}).get("ports", [])
        if short_intf in assigned_ports or intf in assigned_ports:
            passed_checks += 1
        else:
            errors.append(f"Cổng {intf} chưa vào VLAN {v_id}")

    is_pass = (passed_checks == total_checks) and (total_checks > 0)
    detail = "OK" if is_pass else "; ".join(errors)
    return is_pass, passed_checks, total_checks, detail

# ==============================================================================

# ==============================================================================
def configure_single_switch(sw, do_backup=True):
    name = sw["name"]
    host = sw["host"]
    t_connect = t_backup = t_config = t_verify = 0.0
    syntax_errors = 0
    matched = total_items = 0
    status = "FAIL"
    note = ""

    device_params = {
        "device_type": sw.get("device_type", "cisco_ios"),
        "host": host,
        "username": sw["username"],
        "password": sw["password"],
        "secret": sw.get("secret", sw["password"]),
        "port": sw.get("port", 22),
        "disabled_algorithms": {"pubkeys": ["rsa-sha2-256", "rsa-sha2-512"]},
    }

    t_sw_start = time.perf_counter()
    conn = None

    try:
    
        logging.info(f"[{name}] Đang kết nối SSH tới {host}...")
        t0 = time.perf_counter()
        conn = ConnectHandler(**device_params)
        conn.enable()
        t_connect = time.perf_counter() - t0
        logging.info(f"[{name}] Kết nối thành công ({t_connect:.3f}s)")


        if do_backup:
            t_b0 = time.perf_counter()
            running_cfg = conn.send_command("show running-config")
            backup_path = f"backups/{name}_{run_timestamp}.cfg"
            with open(backup_path, "w", encoding="utf-8") as bf:
                bf.write(running_cfg)
            t_backup = time.perf_counter() - t_b0
            logging.info(f"[{name}] Đã sao lưu running-config -> {backup_path} ({t_backup:.3f}s)")

    
        cmds = []
        for vlan in sw.get("vlans", []):
            cmds.append(f"vlan {vlan['id']}")
            cmds.append(f"name {vlan['name']}")
            cmds.append("exit")

        for acc in sw.get("access_ports", []):
            cmds.append(f"interface {acc['interface']}")
            cmds.append("switchport mode access")
            cmds.append(f"switchport access vlan {acc['vlan']}")
            cmds.append("no shutdown")
            cmds.append("exit")

        t1 = time.perf_counter()
        cfg_output = conn.send_config_set(cmds)
        conn.save_config()
        t_config = time.perf_counter() - t1

        syntax_errors = cfg_output.count("% Invalid")
        if syntax_errors > 0:
            logging.error(f"[{name}] Chi tiết lệnh bị từ chối:\n{cfg_output}")
        logging.info(f"[{name}] Đã đẩy {len(cmds)} lệnh & lưu NVRAM ({t_config:.3f}s) | Lỗi cú pháp: {syntax_errors}")

        t2 = time.perf_counter()
        is_pass, matched, total_items, detail = verify_switch_config(conn, sw)
        t_verify = time.perf_counter() - t2

        if is_pass and syntax_errors == 0:
            status = "PASS"
            note = f"Khớp {matched}/{total_items} mục YAML"
            logging.info(f"[{name}] POST-CHECK: PASS ({note}) ({t_verify:.3f}s)")
        else:
            status = "FAIL"
            note = f"Khớp {matched}/{total_items} | {detail}"
            logging.error(f"[{name}] POST-CHECK: FAIL ({note})")

    except NetmikoAuthenticationException:
        note = "Lỗi xác thực (Sai username/password)"
        logging.error(f"[{name}] FAIL: {note} trên {host}")
    except NetmikoTimeoutException:
        note = "Lỗi Timeout (Switch tắt hoặc mất kết nối mạng)"
        logging.error(f"[{name}] FAIL: {note} trên {host}")
    except Exception as e:
        note = f"Lỗi ngoại lệ: {str(e)}"
        logging.error(f"[{name}] FAIL: {note}")
    finally:
        if conn:
            conn.disconnect()

    t_sw_total = time.perf_counter() - t_sw_start
    return {
        "timestamp": run_timestamp,
        "switch": name,
        "t_connect": round(t_connect, 4),
        "t_backup": round(t_backup, 4),
        "t_config": round(t_config, 4),
        "t_verify": round(t_verify, 4),
        "t_sw_total": round(t_sw_total, 4),
        "syntax_errors": syntax_errors,
        "matched": f"{matched}/{total_items}",
        "status": status,
        "note": note,
    }

# ==============================================================================
# 
# ==============================================================================
def main():
    try:
        with open("switches.yaml", "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except yaml.YAMLError as e:
        logging.critical(f"LỖI ĐỊNH DẠNG YAML: Không thể đọc switches.yaml -> {e}")
        return
    except FileNotFoundError:
        logging.critical("KHÔNG TÌM THẤY FILE switches.yaml!")
        return

    switches = data.get("switches", [])
    n_switches = len(switches)
    logging.info(f"=== BẮT ĐẦU TRIỂN KHAI TỰ ĐỘNG CHO N = {n_switches} SWITCH ===")

    t_batch_start = time.perf_counter()
    results = []

    for sw in switches:
        res = configure_single_switch(sw, do_backup=True)
        results.append(res)

    t_batch_total = round(time.perf_counter() - t_batch_start, 4)
    pass_count = sum(1 for r in results if r["status"] == "PASS")

    logging.info(f"=== HOÀN TẤT: {pass_count}/{n_switches} SWITCH PASS | TỔNG THỜI GIAN T_total = {t_batch_total}s ===")

    csv_file = "benchmark.csv"
    file_exists = os.path.isfile(csv_file)
    fieldnames = [
        "timestamp", "n_switches", "t_batch_total", "switch",
        "t_connect", "t_backup", "t_config", "t_verify", "t_sw_total",
        "syntax_errors", "matched", "status", "note"
    ]

    with open(csv_file, "a", newline="", encoding="utf-8") as cf:
        writer = csv.DictWriter(cf, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        for r in results:
            r["n_switches"] = n_switches
            r["t_batch_total"] = t_batch_total
            writer.writerow(r)

    logging.info(f"Đã lưu dữ liệu đo thời gian vào {csv_file}")

if __name__ == "__main__":
    main()