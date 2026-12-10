# Run after SSH disconnects and select the display mode

[README](../README.md) · [Troubleshooting](troubleshooting.md)

A foreground Python process is tied to its terminal session. A systemd system service runs independently of SSH, can restart after failure, and can start at boot. Use a foreground run first so wiring and authorization errors are visible.

## Install the units

From the repository root, **as the normal Pi user**:

```bash
cd ~/PixelPanel-Project
python3 scripts/install_service.py pixelpanel
```

After Spotify has been installed, authorized, patched if necessary, and tested:

```bash
python3 scripts/install_service.py spotify --spotify-dir "$HOME/spotify-matrix"
```

The installer calculates the current checkout location and username. It does not use a personal hardcoded home directory. It backs up an existing unit before replacing it, reloads systemd, and leaves enable/start to the explicit commands below. The installation path must not contain spaces or unit specifier characters. You can inspect the generated text with `--print-only` before installation.

PixelPanel runs as the normal user with `gpio` group access. Spotify uses root for the recorded `rgbmatrix` path, including the documented privilege-drop workaround. Credentials remain in its separate checkout, not in the unit text.

Each unit has `Conflicts=` for the other app and an `After=` relationship. The conflict requests that the other service stop; the ordering ensures its shutdown finishes before the new service starts. Manual processes are outside these relationships.

## Pick exactly one boot default

For PixelPanel:

```bash
sudo systemctl disable --now spotify-matrix.service
sudo systemctl enable --now pixelpanel-ui.service
```

For Spotify:

```bash
sudo systemctl disable --now pixelpanel-ui.service
sudo systemctl enable --now spotify-matrix.service
```

Skip the disable command if that optional service has never been installed. Do not enable both at boot: their conflicts do not express a preferred winner.

## Switch now without changing the boot default

| Task | Command |
| --- | --- |
| Show the PixelPanel gallery's selected artwork | `sudo systemctl start pixelpanel-ui.service` |
| Show Spotify artwork | `sudo systemctl start spotify-matrix.service` |
| Stop the UI | `sudo systemctl stop pixelpanel-ui.service` |
| Stop Spotify | `sudo systemctl stop spotify-matrix.service` |
| Restart after a code/config change | `sudo systemctl restart pixelpanel-ui.service` or the Spotify equivalent |
| Check both states | `systemctl status pixelpanel-ui.service spotify-matrix.service --no-pager -l` |
| Follow UI logs | `sudo journalctl -u pixelpanel-ui.service -f` |
| Follow Spotify logs | `sudo journalctl -u spotify-matrix.service -f` |
| Check boot enablement | `systemctl is-enabled pixelpanel-ui.service spotify-matrix.service` |

Starting `pixelpanel-ui` correctly brings back pixel art; it does not select Spotify. Closing SSH after a service starts leaves the service running. Ctrl+C while following `journalctl -f` stops the log viewer, not the service.

After a start, allow initialization to complete, inspect the logs, and look at the panel. A status captured a few milliseconds after launch does not prove the driver will remain healthy. Reboot once to verify the selected boot default and confirm that a restored upload or active Spotify track displays.

## Recover an old bad unit

The original installer produced a quoted `WorkingDirectory` that systemd rejected. The corrected installer emits a plain absolute path and restricts path characters. Reinstall the corresponding unit with the new installer. Then:

```bash
sudo systemctl daemon-reload
sudo systemctl reset-failed pixelpanel-ui.service
sudo systemctl restart pixelpanel-ui.service
sudo systemctl status pixelpanel-ui.service --no-pager -l
```

Inspect the installed settings if needed:

```bash
sudo systemctl cat pixelpanel-ui.service
sudo systemd-analyze verify /etc/systemd/system/pixelpanel-ui.service
sudo journalctl -u pixelpanel-ui.service -n 50 --no-pager
```

Do not paste a service containing secrets into an issue. These generated units do not contain credentials.

## Moving or removing the checkout

Moving the folder invalidates the absolute paths in an installed unit. Stop its service, move it, and rerun the installer from the new location. Virtual environments may also need to be recreated after a move. To uninstall only the project units:

```bash
sudo systemctl disable --now pixelpanel-ui.service spotify-matrix.service
sudo rm /etc/systemd/system/pixelpanel-ui.service /etc/systemd/system/spotify-matrix.service
sudo systemctl daemon-reload
```

If only one unit exists, remove only that unit's file. This does not delete gallery uploads, Spotify credentials, or your source folders. Remove private runtime data separately if retiring the Pi.
