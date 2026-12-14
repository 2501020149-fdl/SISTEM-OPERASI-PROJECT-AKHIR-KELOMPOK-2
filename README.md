# SISTEM-OPERASI-PROJECT-AKHIR-KELOMPOK-2
Daemon Monitoring Resource Server pada Linux Menggunakan `systemd`.

## Instalasi Awal (WSL Ubuntu / Linux systemd)
1. Pastikan `systemd` aktif (`ps -p 1 -o comm=` menghasilkan `systemd`).
2. Jalankan instalasi:
   ```bash
   chmod +x install.sh
   sudo ./install.sh
   ```
3. Cek status dan log layanan:
   ```bash
   systemctl status resmon.service
   journalctl -u resmon.service -n 10 --no-pager
   ```
