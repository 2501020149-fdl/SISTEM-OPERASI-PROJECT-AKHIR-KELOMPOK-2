# Hasil Benchmark Kinerja Daemon `resmon.service` (Progres 4)

- **Perangkat:** `DESKTOP-TBKLMLC` (Yusri)
- **Waktu Pengujian:** 23 Desember 2026 (Aktif sejak `20:54:45 +07`, durasi ±59 menit)
- **PID Utama:** `117` (`python3 -u /usr/local/bin/resmon.py`)

## Ringkasan Penggunaan Resource

| Metrik | Hasil | Keterangan |
| :--- | :--- | :--- |
| **CPU (`ps`)** | `0.0%` | Sangat ringan, tidak membebani sistem |
| **Total Waktu CPU (`systemd`)** | `582ms` | Akumulasi selama 59 menit berjalan |
| **RAM (`ps` RSS)** | `13776 KB` (~13.5 MB / `0.1%`) | Memori fisik proses Python |
| **Memori CGroup (`systemd`)** | `5.9M` (peak: `7.1M`) | Penggunaan memori aktual layanan |
| **Tasks** | `1` (limit: `9354`) | Single-process daemon |
