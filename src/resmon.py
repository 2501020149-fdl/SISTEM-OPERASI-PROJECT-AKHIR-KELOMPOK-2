#!/usr/bin/env python3
import configparser
import os
import signal
import time

CONFIG_PATH = "/etc/resmon/resmon.conf"
running = True
reload_flag = False

def handle_sigterm(signum, frame):
    global running
    print("[INFO] Menerima SIGTERM, menghentikan daemon dengan bersih...")
    running = False

def handle_sighup(signum, frame):
    global reload_flag
    print("[INFO] Menerima SIGHUP, menandai muat ulang konfigurasi...")
    reload_flag = True

def load_config():
    config = configparser.ConfigParser()
    if os.path.exists(CONFIG_PATH):
        config.read(CONFIG_PATH)
    return config.getint("monitoring", "interval", fallback=5)

def main():
    global reload_flag
    signal.signal(signal.SIGTERM, handle_sigterm)
    signal.signal(signal.SIGHUP, handle_sighup)

    interval = load_config()
    print(f"[INFO] Daemon resmon aktif (interval={interval}s)")

    while running:
        if reload_flag:
            interval = load_config()
            reload_flag = False
            print(f"[INFO] Konfigurasi dimuat ulang (interval={interval}s)")

        print("[INFO] Siklus pengecekan awal sistem berjalan...")
        time.sleep(interval)

    print("[INFO] Daemon resmon berhenti.")

if __name__ == "__main__":
    main()
