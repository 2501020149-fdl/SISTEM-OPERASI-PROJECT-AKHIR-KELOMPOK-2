#!/usr/bin/env bash
set -e

if [ "$EUID" -ne 0 ]; then
  echo "Harap jalankan dengan sudo: sudo ./install.sh"
  exit 1
fi

mkdir -p /etc/resmon
cp src/resmon.py /usr/local/bin/resmon.py
cp src/metrics.py /usr/local/bin/metrics.py
cp systemd/resmon.service /etc/systemd/system/resmon.service
cp config/resmon.conf.example /etc/resmon/resmon.conf

sed -i 's/\r$//' /usr/local/bin/resmon.py /usr/local/bin/metrics.py /etc/systemd/system/resmon.service /etc/resmon/resmon.conf
chmod 755 /usr/local/bin/resmon.py
chmod 644 /usr/local/bin/metrics.py /etc/systemd/system/resmon.service /etc/resmon/resmon.conf

systemctl daemon-reload
systemctl enable resmon.service
systemctl restart resmon.service

echo "Instalasi dan pembaruan resmon.service selesai."
