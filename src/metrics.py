#!/usr/bin/env python3
import shutil
import time


def _read_cpu_times():
    with open("/proc/stat", "r", encoding="utf-8") as f:
        fields = [float(x) for x in f.readline().split()[1:]]
    idle = fields[3] + (fields[4] if len(fields) > 4 else 0.0)
    total = sum(fields)
    return idle, total


def get_cpu_usage(sample_sec=0.5):
    idle_1, total_1 = _read_cpu_times()
    time.sleep(sample_sec)
    idle_2, total_2 = _read_cpu_times()

    total_delta = total_2 - total_1
    idle_delta = idle_2 - idle_1
    if total_delta <= 0:
        return 0.0
    return round(100.0 * (1.0 - (idle_delta / total_delta)), 1)


def get_ram_usage():
    meminfo = {}
    with open("/proc/meminfo", "r", encoding="utf-8") as f:
        for line in f:
            parts = line.split()
            if len(parts) >= 2:
                meminfo[parts[0].rstrip(":")] = float(parts[1])

    total_kb = meminfo.get("MemTotal", 1.0)
    avail_kb = meminfo.get("MemAvailable", 0.0)
    used_kb = max(0.0, total_kb - avail_kb)

    pct = round((used_kb / total_kb) * 100.0, 1)
    return pct, round(used_kb / 1024.0, 1), round(total_kb / 1024.0, 1)


def get_disk_usage(path="/"):
    usage = shutil.disk_usage(path)
    pct = round((usage.used / usage.total) * 100.0, 1)
    gb = 1024 ** 3
    return pct, round(usage.used / gb, 1), round(usage.total / gb, 1)


def collect_all(disk_path="/"):
    cpu_pct = get_cpu_usage(0.5)
    ram_pct, ram_used_mb, ram_total_mb = get_ram_usage()
    disk_pct, disk_used_gb, disk_total_gb = get_disk_usage(disk_path)
    return {
        "cpu": cpu_pct,
        "ram": ram_pct,
        "ram_used_mb": ram_used_mb,
        "ram_total_mb": ram_total_mb,
        "disk": disk_pct,
        "disk_used_gb": disk_used_gb,
        "disk_total_gb": disk_total_gb,
    }
