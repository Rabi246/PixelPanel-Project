#!/usr/bin/env bash
# Run this on the Raspberry Pi, after extracting the whole package.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../apps/pixelpanel"
if [[ ! -r /proc/device-tree/model ]] || ! grep -q 'Raspberry Pi 5' /proc/device-tree/model; then
    echo 'This installer is for Raspberry Pi 5 running Raspberry Pi OS (64-bit).' >&2
    exit 1
fi
if [[ "$(getconf LONG_BIT)" != 64 ]]; then
    echo 'Use the 64-bit Raspberry Pi OS for this package.' >&2
    exit 1
fi
sudo apt update
sudo apt install -y python3-venv python3-pip
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
if ! getent group gpio >/dev/null; then
    echo 'gpio group missing; follow the Adafruit Pi 5 setup guide.' >&2
    exit 1
fi
if ! id -nG | tr ' ' '\n' | grep -qx gpio; then
    sudo usermod -aG gpio "$(id -un)"
fi
# Use a dedicated rule; keep any existing unrelated rules intact.
rule_file=/etc/udev/rules.d/99-pixelpanel-pio.rules
rule_text='SUBSYSTEM=="*-pio", GROUP="gpio", MODE="0660"'
if sudo test -e "$rule_file"; then
    if ! sudo grep -Fxq "$rule_text" "$rule_file"; then
        echo "$rule_file already exists with different content; review it manually." >&2
        exit 1
    fi
else
    printf '%s\n' "$rule_text" | sudo tee "$rule_file" >/dev/null
fi
sudo udevadm control --reload-rules
sudo udevadm trigger --subsystem-match='*-pio'
echo 'Setup finished. Reboot the Pi before playing, especially after group changes.'
echo 'Then: cd apps/pixelpanel && .venv/bin/python app.py'
if [[ ! -e /dev/pio0 ]]; then
    echo '/dev/pio0 is missing. See README.md for OS/kernel update guidance.'
fi
