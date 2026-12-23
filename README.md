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

---

## ⚙️ Cara Kerja Sistem (`resmon.service`)

Daemon monitoring resource server ini berjalan di latar belakang (*background*) menggunakan **`systemd`** dan dirancang ringan agar tidak membebani kinerja server.

### 1. Alur Eksekusi Utama
1. **Inisialisasi & Konfigurasi (`load_config`)**:
   Saat layanan `resmon.service` dijalankan, `src/resmon.py` membaca file konfigurasi di `/etc/resmon/resmon.conf` untuk menentukan:
   * Interval pengambilan data (`interval`, default `5` detik)
   * Partisi disk yang dipantau (`disk_path`, default `/`)
   * Ambang batas peringatan (`cpu_threshold`, `ram_threshold`, `disk_threshold`)
   * Jeda anti-spam peringatan (`alert_cooldown`, default `300` detik)
   * Pengaturan notifikasi Telegram opsional (`telegram_enabled`, `bot_token`, `chat_id`)
2. **Pengumpulan Metrik (`src/metrics.py`)**:
   Secara berkala sesuai interval, daemon memanggil fungsi `collect_all()` untuk mengambil data penggunaan **CPU (%)**, **RAM (% & MB)**, dan **Disk (% & GB)** secara *real-time*.
3. **Evaluasi Ambang Batas & Peringatan (`alert_cooldown`)**:
   * Jika semua metrik masih di bawah batas normal, daemon mencatat log `[INFO]`.
   * Jika salah satu metrik melewati batas (`>= threshold`), daemon memicu log `[WARNING]`.
   * Mekanisme **`alert_cooldown`** menahan pengiriman peringatan berulang selama durasi tertentu agar log dan notifikasi tidak *spam*.
4. **Notifikasi Telegram Opsional**:
   Jika `telegram_enabled = true` dan `bot_token` serta `chat_id` terisi, daemon otomatis mengirim pesan peringatan ke Telegram menggunakan modul bawaan Python (`urllib`) tanpa memerlukan *library* eksternal.

### 2. Penanganan Sinyal Linux (`SIGHUP` & `SIGTERM`)
* **`SIGHUP` (*Hot-Reload*)**: Saat menjalankan `sudo systemctl reload resmon.service`, daemon memuat ulang `/etc/resmon/resmon.conf` tanpa menghentikan proses yang sedang berjalan.
* **`SIGTERM` / `SIGINT` (*Graceful Shutdown*)**: Saat layanan dihentikan, daemon menyelesaikan siklus aktifnya dengan aman sebelum keluar.
* ***Auto-Restart***: Jika proses daemon mati mendadak (misalnya terkena `kill -9`), `systemd` akan otomatis menjalankannya kembali (`Restart=always`).

### 3. Cara Menguji Cepat
* **Cek status daemon:**
  ```bash
  systemctl status resmon.service --no-pager


cat << 'EOF' >> README.md

---

## Cara Kerja Sistem (resmon.service)

Daemon monitoring resource server ini berjalan di latar belakang (*background*) menggunakan **systemd** dan dirancang ringan agar tidak membebani kinerja server.

### 1. Alur Eksekusi Utama
1. **Inisialisasi & Konfigurasi (`load_config`)**:
   Saat layanan `resmon.service` dijalankan, `src/resmon.py` membaca file konfigurasi di `/etc/resmon/resmon.conf` untuk menentukan:
   * Interval pengambilan data (`interval`, default `5` detik)
   * Partisi disk yang dipantau (`disk_path`, default `/`)
   * Ambang batas peringatan (`cpu_threshold`, `ram_threshold`, `disk_threshold`)
   * Jeda anti-spam peringatan (`alert_cooldown`, default `300` detik)
   * Pengaturan notifikasi Telegram opsional (`telegram_enabled`, `bot_token`, `chat_id`)
2. **Pengumpulan Metrik (`src/metrics.py`)**:
   Secara berkala sesuai interval, daemon memanggil fungsi `collect_all()` untuk mengambil data penggunaan **CPU (%)**, **RAM (% & MB)**, dan **Disk (% & GB)** secara *real-time*.
3. **Evaluasi Ambang Batas & Peringatan (`alert_cooldown`)**:
   * Jika semua metrik masih di bawah batas normal, daemon mencatat log `[INFO]`.
   * Jika salah satu metrik melewati batas (`>= threshold`), daemon memicu log `[WARNING]`.
   * Mekanisme **alert_cooldown** menahan pengiriman peringatan berulang selama durasi tertentu agar log dan notifikasi tidak *spam*.
4. **Notifikasi Telegram Opsional**:
   Jika `telegram_enabled = true` dan `bot_token` serta `chat_id` terisi, daemon otomatis mengirim pesan peringatan ke Telegram menggunakan modul bawaan Python (`urllib`) tanpa memerlukan *library* eksternal.

### 2. Penanganan Sinyal Linux (`SIGHUP` & `SIGTERM`)
* **`SIGHUP` (*Hot-Reload*)**: Saat menjalankan `sudo systemctl reload resmon.service`, daemon memuat ulang `/etc/resmon/resmon.conf` tanpa menghentikan proses yang sedang berjalan.
* **`SIGTERM` / `SIGINT` (*Graceful Shutdown*)**: Saat layanan dihentikan, daemon menyelesaikan siklus aktifnya dengan aman sebelum keluar.
* ***Auto-Restart***: Jika proses daemon mati mendadak (misalnya terkena `kill -9`), `systemd` akan otomatis menjalankannya kembali (`Restart=always`).

### 3. Cara Menguji Cepat
* **Cek status daemon:** `systemctl status resmon.service --no-pager`
* **Pantau log secara *real-time*:** `journalctl -u resmon.service -f`
* **Jalankan simulasi beban CPU (*stress test*):** `python3 scripts/stress_test.py`
* **Muat ulang konfigurasi tanpa *restart*:** `sudo systemctl reload resmon.service`
