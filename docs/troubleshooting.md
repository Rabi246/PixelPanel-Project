# Errors encountered and how they were handled

[README](../README.md) · [Build history](build-history.md)

This log distinguishes recorded outcomes from likely causes. Commands use generic local paths. Do not assume that every blank display has the same cause.

## 1. Pi 5: no PIO state machines available

**Observed:** launching PixelPanel printed:

```text
PANIC: No PIO state machines are available
```

**Recorded outcome:** rebooting made the UI work. That establishes recovery, not a uniquely proven cause. Another display program or a driver/resource lifecycle issue can leave the required PIO resources unavailable.

**Next time:** stop the known display services and any foreground GIF player before retrying:

```bash
sudo systemctl stop pixelpanel-ui.service spotify-matrix.service
pgrep -af 'app.py|play_gif.py|play_holo.py|spotify_matrix.py'
ls -l /dev/pio0
sudo fuser -v /dev/pio0
```

A service that is not installed can be ignored in the stop output. Inspect process names before stopping anything. Avoid broad commands that kill every Python process. If no owner is apparent, collect the logs and reboot once. Some low-level driver panics terminate the process directly; the UI's Python error handling cannot catch every C-level abort. Repeated failures need kernel/driver investigation rather than an automatic reboot loop.

## 2. systemd: bad unit file setting

**Observed:** `install_service.sh` enabled a unit but failed to start it:

```text
Failed to start pixelpanel-ui.service: Unit pixelpanel-ui.service has a bad unit file setting.
```

**Cause found:** the original generated `WorkingDirectory` contained surrounding quotes. Replacing it with the real, unquoted absolute folder path, then running daemon-reload, reset-failed, and restart produced an `active (running)` status in the builder's output.

**Repository fix:** [the new installer](../scripts/install_service.py) generates a valid absolute path, rejects troublesome path characters, and backs up existing units. [Recovery commands](services.md#recover-an-old-bad-unit). If a unit loads but immediately exits, inspect `journalctl`: a missing venv, moved folder, occupied port, or driver failure is a different error.

## 3. Spotify authorization opened a terminal browser

**Observed:** an SSH session entered a text browser showing Spotify legal links and controls such as `Q)uit`; a later attempt showed “Please enable JavaScript to continue.”

**Cause:** opening Spotify login in an SSH terminal browser does not provide the expected modern graphical sign-in flow.

**Fix:** leave the terminal browser with `q`, stop the incomplete authorization attempt, and use `--no-browser` with an SSH loopback callback tunnel. Open the printed authorization URL in the computer's normal browser. [Complete instructions](spotify.md#3-authorize-through-a-browser-on-your-computer).

## 4. Browser says authorization complete, but the Pi reports a fetch error

**Observed:** the browser displayed a success page while the user still saw a fetch/error problem and returned to login.

**What was established:** the exact failing request/status was not preserved. A success page confirms only part of the OAuth sequence. The confirmed successful terminal state was:

```text
Spotify token cached at .cache/spotify_token.json
```

**Checks:** verify the exact redirect URI, keep the callback tunnel open, run in the intended Spotify folder, and wait for the cache message. Use `--auth-only --no-browser` to isolate authentication from display initialization. For an expired/revoked token, stop the display, preserve any diagnostic information privately, and reauthorize. Never post cache contents or client secrets. Dashboard access restrictions and HTTP 401/403/429 responses require different actions; inspect the actual error before retrying repeatedly.

## 5. Spotify cannot import requests even though pip says it is installed

**Observed:** repeated `Spotify poll failed: No module named 'requests'`. Both pip and this diagnostic succeeded in the same environment:

```bash
cd ~/spotify-matrix
.venv/bin/python -m pip install requests
sudo -E .venv/bin/python -c 'import requests; print(requests.__version__)'
```

The recorded diagnostic printed `2.34.2`. Merely reinstalling did not explain why a later poll failed.

**Likely cause:** the matrix library's default root-to-`daemon` privilege change after initialization. The initial import runs before that switch; subsequent imports/files may no longer be accessible. This behavior is documented upstream, but the transcript does not contain a full traceback or a capture of the final source diff.

**Provided remedy:** [the guarded privilege patch](../scripts/patch_spotify_privileges.py) adds `options.drop_privileges = False`, preserving access for the sudo-launched local display process. [Tradeoff and instructions](spotify.md#4-apply-the-compatibility-adjustment). The builder reported “that works” after this troubleshooting sequence. Do not label every missing-module error as a privilege drop: first confirm the exact interpreter and environment.

## 6. Starting PixelPanel brings back pixel art

**Observed:** `sudo systemctl start pixelpanel-ui` brought up pixel art.

**Explanation:** this is the correct program for saved uploads. Spotify is a different application and service. Use `spotify-matrix.service` to select Spotify. The new service units stop the competing service before startup. Manually launched programs still need to be stopped separately.

## Wiring and display checks

Use the [photographed geometry/color diagnostic](display-test.md) to isolate basic display output from web uploads and Spotify authorization.

| Symptom | Check first | Why |
| --- | --- | --- |
| Blank panel, UI reachable | Choose an item; check driver status, 5 V power, IN connector, service ownership | A blank startup or saved Clear state is valid; browser availability alone does not prove output |
| Repeated/missing row regions | Address E routing, panel scan type, `n_addr_lines=5` | A 1/32-scan panel needs five address bits |
| Scrambled output | Ribbon orientation, panel model/scan/driver, correct IN socket | Physical size alone does not define its signaling |
| Red and blue swapped | Run the RGB test, then enable BGR swap if required | Channel order is a separate issue from row mapping |
| Wrong orientation | UI rotation / player's `--rotate` | Rotate the rendered pixels, not a powered connector |
| Flicker or resets under bright art | Voltage at panel under load, wiring drop, supply capacity, cooling, driver timing | Do not assume software is the only cause |
| `/dev/pio0` missing | Supported 64-bit Pi 5 OS/kernel and current Adafruit setup | Permission changes cannot create a missing kernel device |
| Permission denied on `/dev/pio0` | `gpio` membership, device group/mode, reboot after setup | Use the scoped udev rule; avoid world-writable devices |
| Port 8080 already in use | Existing UI process/service | Do not start a second server on the same port |
| A moved project will not start | Absolute service paths and recreated venv | Installed units do not follow moved directories |

Useful logs:

```bash
sudo journalctl -u pixelpanel-ui.service -n 100 --no-pager
sudo journalctl -u spotify-matrix.service -n 100 --no-pager
systemctl status pixelpanel-ui.service spotify-matrix.service --no-pager -l
```

Before sharing logs, remove credentials, authorization codes/URLs, account names, home paths, hostnames, and network addresses that identify your setup.


## Battery adapter has the wrong polarity

The builder had to cross the holder and male-barrel-pigtail colors to obtain center-positive output. Follow the [adapter contact mapping and DC-voltage check](battery-adapter.md). Verify which pigtail lead reaches the center before soldering; do not reverse the panel harness or individual cells to compensate. Crossing wires does not correct an excessive or unstable voltage.
