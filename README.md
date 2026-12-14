# SISTEM-OPERASI-PROJECT-AKHIR-KELOMPOK-2
Daemon Monitoring Resource Server pada Linux Menggunakan `systemd`.

## Instalasi & Pembaruan Layanan
1. Pastikan `systemd` aktif (`ps -p 1 -o comm=` menghasilkan `systemd`).
2. Jalankan skrip instalasi:
   ```bash
   chmod +x install.sh
   sudo ./install.sh
   ```

## Konfigurasi (`/etc/resmon/resmon.conf`)
```ini
[monitoring]
interval = 5
cpu_threshold = 80.0
ram_threshold = 80.0
disk_threshold = 85.0
disk_path = /
```

## Pengujian Hot-Reload (`SIGHUP`) & Log Metrik
1. Ubah parameter di `/etc/resmon/resmon.conf` (misalnya turunkan `ram_threshold = 10.0` untuk menguji peringatan `[WARNING]`).
2. Muat ulang konfigurasi tanpa mematikan PID daemon:
   ```bash
   sudo systemctl reload resmon.service
   ```
3. Pantau hasil log *real-time*:
   ```bash
   journalctl -u resmon.service -f
   ```
