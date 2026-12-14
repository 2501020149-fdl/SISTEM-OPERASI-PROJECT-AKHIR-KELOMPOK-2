#!/usr/bin/env python3
import configparser
import os
import signal
import time
from metrics import collect_all

CONFIG_PATH = "/etc/resmon/resmon.conf"
running = True
reload_requested = False


def handle_sigterm(signum, frame):
    global running
    print("[INFO] Menerima sinyal berhenti (SIGTERM), menghentikan daemon...")
    running = False


def handle_sighup(signum, frame):
    global reload_requested
    reload_requested = True


def load_config():
    cfg = {
        "interval": 5,
        "cpu_threshold": 80.0,
        "ram_threshold": 80.0,
        "disk_threshold": 85.0,
        "disk_path": "/",
    }
    parser = configparser.ConfigParser()
    if os.path.exists(CONFIG_PATH):
        parser.read(CONFIG_PATH)
        sec = "monitoring"
        cfg["interval"] = max(1, parser.getint(sec, "interval", fallback=5))
        cfg["cpu_threshold"] = parser.getfloat(sec, "cpu_threshold", fallback=80.0)
        cfg["ram_threshold"] = parser.getfloat(sec, "ram_threshold", fallback=80.0)
        cfg["disk_threshold"] = parser.getfloat(sec, "disk_threshold", fallback=85.0)
        cfg["disk_path"] = parser.get(sec, "disk_path", fallback="/").strip()
    return cfg


def main():
    global reload_requested
    signal.signal(signal.SIGTERM, handle_sigterm)
    signal.signal(signal.SIGINT, handle_sigterm)
    signal.signal(signal.SIGHUP, handle_sighup)

    cfg = load_config()
    print(
        f"[INFO] Daemon resmon aktif | interval={cfg['interval']}s | "
        f"batas CPU={cfg['cpu_threshold']}% RAM={cfg['ram_threshold']}% Disk={cfg['disk_threshold']}%"
    )

    while running:
        if reload_requested:
            cfg = load_config()
            reload_requested = False
            print(
                f"[INFO] Konfigurasi dimuat ulang (SIGHUP) | interval={cfg['interval']}s | "
                f"batas CPU={cfg['cpu_threshold']}% RAM={cfg['ram_threshold']}% Disk={cfg['disk_threshold']}%"
            )

        data = collect_all(cfg["disk_path"])
        alerts = []
        if data["cpu"] >= cfg["cpu_threshold"]:
            alerts.append(f"CPU {data['cpu']}% >= {cfg['cpu_threshold']}%")
        if data["ram"] >= cfg["ram_threshold"]:
            alerts.append(f"RAM {data['ram']}% >= {cfg['ram_threshold']}%")
        if data["disk"] >= cfg["disk_threshold"]:
            alerts.append(f"Disk {data['disk']}% >= {cfg['disk_threshold']}%")

        summary = (
            f"CPU: {data['cpu']}% | "
            f"RAM: {data['ram']}% ({data['ram_used_mb']}/{data['ram_total_mb']} MB) | "
            f"Disk ({cfg['disk_path']}): {data['disk']}% ({data['disk_used_gb']}/{data['disk_total_gb']} GB)"
        )

        if alerts:
            print(f"[WARNING] Batas terlampaui ({', '.join(alerts)}) -> {summary}")
        else:
            print(f"[INFO] {summary}")

        for _ in range(cfg["interval"]):
            if not running or reload_requested:
                break
            time.sleep(1)


if __name__ == "__main__":
    main()
