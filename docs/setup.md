# Prepare the Raspberry Pi

[README](../README.md) · [Hardware first](hardware.md)

## Operating system and tools

The build's installation log reports Raspberry Pi OS/Debian **Trixie**, **64-bit ARM**, and **Python 3.13**. The Pi 5 PioMatter path requires a compatible OS/kernel exposing RP1 PIO access. A Pi 4 installation guide is not interchangeable with this one.

Use Raspberry Pi Imager to write a current supported 64-bit Raspberry Pi OS image to a microSD card. Configure your own user, password or SSH key, network, and SSH access in Imager. None of those private values belong in this repository. Boot the Pi and connect from a computer:

```bash
ssh YOUR_USER@YOUR_PI_ADDRESS
```

Replace the uppercase example values. They are placeholders, not literal account names.

Check the system:

```bash
cat /proc/device-tree/model
getconf LONG_BIT
cat /etc/os-release
python3 --version
```

Expected: Raspberry Pi 5, `64`, and a supported Raspberry Pi OS release. Update the OS if `/dev/pio0` is missing; consult [Adafruit's current Pi 5 setup guide](https://learn.adafruit.com/rgb-matrix-panels-with-raspberry-pi-5/raspberry-pi-5-setup). The installer below installs dependencies and a device permission rule; it does not replace an unsupported kernel.

## Transfer the repository over SSH

Choose either method. Keep the full folder structure so templates, static files, and examples stay beside the Python programs.

### USB drive plugged into the Pi

Inspect the actual mount path:

```bash
lsblk -o NAME,SIZE,FSTYPE,LABEL,MOUNTPOINTS
ls /media/"$(id -un)"
```

A desktop session may auto-mount an exFAT USB drive under `/media/<user>/<drive-id>`. SSH by itself does not guarantee auto-mounting. Use the mount path shown on your machine. Example, after setting `USB_PATH` to the real location:

```bash
USB_PATH='/replace/with/actual/usb/mount'
ls "$USB_PATH"
cp -r "$USB_PATH/PixelPanel-Project" "$HOME/PixelPanel-Project"
```

If the drive contains a ZIP instead, copy it locally and extract it:

```bash
sudo apt install -y unzip
unzip "$USB_PATH/PixelPanel-Project.zip" -d "$HOME"
```

If there is no mount point, identify the USB partition carefully from `lsblk` before mounting. `/dev/sda1` is only an example, not a guaranteed name:

```bash
sudo mkdir -p /mnt/pixelpanel-usb
sudo mount -o ro /dev/sda1 /mnt/pixelpanel-usb
ls /mnt/pixelpanel-usb
```

Copy from `/mnt/pixelpanel-usb` and unmount after copying with `sudo umount /mnt/pixelpanel-usb`. No formatting or partitioning is required.

### SCP from your computer

Run this on the computer containing the extracted folder, not inside the Pi SSH session:

```bash
scp -r PixelPanel-Project YOUR_USER@YOUR_PI_ADDRESS:~/
```

## Install PixelPanel

On the Pi, as the normal user:

```bash
cd ~/PixelPanel-Project
bash scripts/setup_pixelpanel.sh
sudo reboot
```

The script installs `python3-venv` and `python3-pip`, creates `apps/pixelpanel/.venv`, installs its Python requirements, adds the user to the existing `gpio` group if necessary, and installs a narrow PIO device rule:

```udev
SUBSYSTEM=="*-pio", GROUP="gpio", MODE="0660"
```

It does not make all devices writable or install a system-wide Python package. Reboot applies group membership and refreshed device permissions.

After reconnecting:

```bash
cd ~/PixelPanel-Project/apps/pixelpanel
ls -l /dev/pio0
id -nG
.venv/bin/python app.py
```

For a first wiring check before the web server, stop the foreground UI with Ctrl+C and follow the [red-border/circle/diagonal diagnostic](display-test.md). Stop that test and restart the UI afterward.

Open `http://<pi-host>:8080` from the same trusted LAN. Use your Pi's actual hostname or IP. The default startup state is blank: select **Demo.gif** and display it. [Continue with the UI guide](pixelpanel.md).

## Software and programs used

| Software/tool | Role |
| --- | --- |
| Raspberry Pi Imager; Raspberry Pi OS 64-bit | Boot media preparation and Linux host |
| SSH, SCP, USB storage, `lsblk`, `mount`, `unzip` | Remote shell and file transfer |
| Bash, APT, Git | Setup scripts, OS packages, upstream source checkout |
| Python 3, `venv`, pip | Isolated application environments |
| PioMatter / Adafruit Blinka Pi 5 package | Pi 5 HUB75 output for PixelPanel and the GIF player |
| NumPy; Pillow | RGB frame buffers, image decoding, GIF frames, scaling and transforms |
| FastAPI; Uvicorn; python-multipart | PixelPanel web server and file uploads |
| HTML, CSS, JavaScript; desktop/mobile browser | PixelPanel user interface |
| systemd, `systemctl`, `journalctl` | Background services, startup, logs |
| Spotify Developer Dashboard / Web API | OAuth application setup and currently playing metadata |
| `requests`; `python-dotenv` | Spotify HTTP requests and local environment configuration |
| `rgbmatrix` Python bindings / `rpi-rgb-led-matrix` | Spotify matrix driver; distinct from PioMatter |
| C/C++ toolchain, CMake, Cython, Python headers | Building Spotify's driver bindings |
| Python `unittest`; FastAPI TestClient / HTTPX | Hardware-independent verification |
| FFmpeg, ffprobe | Convert the supplied demonstration videos into optimized, sanitized GIFs for the README/guides; not required to run the display apps |
| GitHub Markdown and Mermaid | Repository documentation and diagrams |

This list identifies the project stack; it does not claim the same dependency versions were installed at every stage. See [verification](verification.md) for recorded versions and limitations.
