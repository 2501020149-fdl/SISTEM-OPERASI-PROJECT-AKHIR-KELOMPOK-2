#!/usr/bin/env python3
import configparser
import os
import signal
import time
import urllib.parse
import urllib.request
from metrics import collect_all

CONFIG_PATH = "/etc/resmon/resmon.conf"
running = True
reload_requested = False
last_alert_time = 0.0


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
        "alert_cooldown": 300,
        "telegram_enabled": False,
        "bot_token": "",
        "chat_id": "",
    }
    parser = configparser.ConfigParser()
    if os.path.exists(CONFIG_PATH):
        parser.read(CONFIG_PATH)
        sec_mon = "monitoring"
        sec_thr = "threshold" if parser.has_section("threshold") else sec_mon
        cfg["interval"] = max(1, parser.getint(sec_mon, "interval", fallback=5))
        cfg["disk_path"] = parser.get(sec_mon, "disk_path", fallback="/").strip()
        cfg["cpu_threshold"] = parser.getfloat(sec_thr, "cpu_threshold", fallback=80.0)
        cfg["ram_threshold"] = parser.getfloat(sec_thr, "ram_threshold", fallback=80.0)
        cfg["disk_threshold"] = parser.getfloat(sec_thr, "disk_threshold", fallback=85.0)

        if parser.has_section("alert"):
            cfg["alert_cooldown"] = max(0, parser.getint("alert", "alert_cooldown", fallback=300))

        if parser.has_section("telegram"):
            cfg["telegram_enabled"] = parser.getboolean("telegram", "telegram_enabled", fallback=False)
            cfg["bot_token"] = parser.get("telegram", "bot_token", fallback="").strip()
            cfg["chat_id"] = parser.get("telegram", "chat_id", fallback="").strip()
    return cfg


def send_telegram_alert(token, chat_id, message):
    if not token or not chat_id:
        return
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": chat_id, "text": message}).encode()
    try:
        urllib.request.urlopen(url, data=data, timeout=5)
        print("[INFO] Notifikasi Telegram berhasil dikirim.")
    except Exception as e:
        print(f"[ERROR] Gagal kirim alert Telegram: {e}")


def main():
    global reload_requested, last_alert_time
    signal.signal(signal.SIGTERM, handle_sigterm)
    signal.signal(signal.SIGINT, handle_sigterm)
    signal.signal(signal.SIGHUP, handle_sighup)

    cfg = load_config()
    print(
        f"[INFO] Daemon resmon aktif | interval={cfg['interval']}s | "
        f"batas CPU={cfg['cpu_threshold']}% RAM={cfg['ram_threshold']}% Disk={cfg['disk_threshold']}% | "
        f"cooldown={cfg['alert_cooldown']}s | telegram={'ON' if cfg['telegram_enabled'] else 'OFF'}"
    )

    while running:
        if reload_requested:
            cfg = load_config()
            reload_requested = False
            print(
                f"[INFO] Konfigurasi dimuat ulang (SIGHUP) | interval={cfg['interval']}s | "
                f"batas CPU={cfg['cpu_threshold']}% RAM={cfg['ram_threshold']}% Disk={cfg['disk_threshold']}% | "
                f"cooldown={cfg['alert_cooldown']}s | telegram={'ON' if cfg['telegram_enabled'] else 'OFF'}"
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
            now = time.time()
            alert_msg = f"[WARNING] Batas terlampaui ({', '.join(alerts)}) -> {summary}"
            if now - last_alert_time >= cfg["alert_cooldown"]:
                print(alert_msg)
                if cfg["telegram_enabled"]:
                    send_telegram_alert(cfg["bot_token"], cfg["chat_id"], alert_msg)
                last_alert_time = now
            else:
                sisa = int(cfg["alert_cooldown"] - (now - last_alert_time))
                print(f"[INFO] {summary} (alert dalam cooldown {sisa}s)")
        else:
            print(f"[INFO] {summary}")

        for _ in range(cfg["interval"]):
            if not running or reload_requested:
                break
            time.sleep(1)


if __name__ == "__main__":
    main()
