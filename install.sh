#!/bin/bash
set -e

sudo mkdir -p /etc/resmon
sudo cp src/resmon.py /usr/local/bin/resmon.py
sudo cp systemd/resmon.service /etc/systemd/system/resmon.service

if [ ! -f /etc/resmon/resmon.conf ]; then
    sudo cp config/resmon.conf.example /etc/resmon/resmon.conf
fi

sudo sed -i 's/\r$//' /usr/local/bin/resmon.py /etc/resmon/resmon.conf /etc/systemd/system/resmon.service
sudo chmod 755 /usr/local/bin/resmon.py
sudo chmod 644 /etc/resmon/resmon.conf /etc/systemd/system/resmon.service

sudo systemctl daemon-reload
sudo systemctl enable resmon.service
sudo systemctl restart resmon.service
systemctl status resmon.service --no-pager
