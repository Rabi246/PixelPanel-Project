# Spotify album artwork on the matrix

[README](../README.md) · [Hardware](hardware.md) · [Troubleshooting](troubleshooting.md)

![Spotify computer playback beside the spinning album-art matrix display](demos/spotify-demo.gif)

*Actual build demonstration; private browser/account areas are masked.*

This branch uses [tnarla/spotify-matrix](https://github.com/tnarla/spotify-matrix). The application polls currently playing metadata and renders album artwork as a record-style animation. It is a display client; playback may be on a phone or computer. It does not make the Pi an audio speaker or a Spotify Connect player.

The upstream source is not bundled here. This guide clones it into a separate folder, installs its own virtual environment, and applies one local compatibility adjustment. Review the upstream terms before redistributing a modified copy. The wrapper and documentation do not grant a license to upstream code.

## 1. Install upstream and its driver

Run as the normal Pi user:

```bash
cd ~
sudo apt update
sudo apt install -y git python3-venv python3-dev build-essential cmake cython3
git clone https://github.com/tnarla/spotify-matrix.git
cd ~/spotify-matrix
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip install 'git+https://github.com/hzeller/rpi-rgb-led-matrix@faa35bb36e7bccee78dd8b433216f172d4a1a2d2'
```

If the folder already exists, inspect it instead of deleting it or cloning over it. The explicit driver revision is the one recorded in the successful installation log. Current upstream Pi 5 support and backend choices are documented in [the driver repository](https://github.com/hzeller/rpi-rgb-led-matrix); generic older statements that the library never works on Pi 5 can be outdated. A successful wheel build alone still does not prove hardware timing.

The project installed `requests`, Pillow, and `python-dotenv` from the upstream requirements. Keep Spotify's `.venv` separate from PixelPanel's environment.

## 2. Create your own Spotify developer application

Use the [Spotify Developer Dashboard](https://developer.spotify.com/dashboard). Sign in, create an application, choose Web API where offered, and set the redirect URI to:

```text
http://127.0.0.1:8888/callback
```

Save the redirect exactly. An explicit loopback address is allowed for this local HTTP callback; `localhost` is not an interchangeable registered value. Current personal/development access requirements can change, so check [Spotify's app documentation](https://developer.spotify.com/documentation/web-api/concepts/apps). This build used a Premium account and a newly created developer app. Where user access management applies, authorize the account that will actually play music.

In the Pi checkout:

```bash
cd ~/spotify-matrix
cp -n ~/PixelPanel-Project/apps/spotify/.env.example .env
chmod 600 .env
nano .env
```

Replace only the placeholder values with your own Client ID and Client Secret. Keep the redirect URI identical to the dashboard entry. Do not post the file, token cache, or an authorization URL containing a code in screenshots/issues.

## 3. Authorize through a browser on your computer

From your computer, open an SSH session with a callback tunnel:

```bash
ssh -L 8888:127.0.0.1:8888 YOUR_USER@YOUR_PI_ADDRESS
```

In that session:

```bash
cd ~/spotify-matrix
.venv/bin/python spotify_matrix.py --auth-only --no-browser
```

Copy the printed authorization URL into a normal graphical browser on **the same computer running the tunnel**. Sign in and approve access. Keep SSH connected until the Pi terminal reports:

```text
Spotify token cached at .cache/spotify_token.json
```

That terminal message confirms the token was exchanged and saved. A browser's “authorization complete” page alone does not establish that the Pi saved a usable token. Protect the resulting cache:

```bash
chmod 700 .cache
chmod 600 .cache/spotify_token.json
```

`--no-browser` avoids opening a text browser inside SSH. If you see “Please enable JavaScript” or terminal browser navigation, press `q` to leave that browser, stop the attempt with Ctrl+C if needed, and retry using the tunnel procedure. Never paste the private token here to debug it.

## 4. Apply the compatibility adjustment

The recorded run repeatedly printed `Spotify poll failed: No module named 'requests'`, even though importing `requests` through the same sudo/venv command succeeded. The driver documents that constructing an `RGBMatrix` as root normally drops privileges to `daemon`. Losing access to a virtual environment inside a private home directory is a plausible explanation for the later import failure.

The local workaround is to retain privileges for this trusted display process:

```bash
cd ~/PixelPanel-Project
python3 scripts/patch_spotify_privileges.py ~/spotify-matrix/spotify_matrix.py
```

The script makes a backup, checks for the expected constructor, and adds:

```python
options.drop_privileges = False
```

immediately after `options = RGBMatrixOptions()`. It can be rerun without inserting duplicates. The workaround means a sudo-launched Spotify process remains root; use it only for this local display service and protect its source and credentials. A future PioMatter backend would allow a cleaner shared display stack. Do not solve this by making an entire home directory world-writable. [Upstream explanation](https://github.com/hzeller/rpi-rgb-led-matrix/blob/master/bindings/python/README.md).

The builder reported success after troubleshooting. The available transcript does not preserve the exact final edit; this patch implements the documented driver workaround, and should be verified on the target Pi rather than presented as a recovered diff of that machine.

## 5. Stop PixelPanel and run Spotify

Stop any foreground GIF/UI process with Ctrl+C, then:

```bash
sudo systemctl stop pixelpanel-ui.service
cd ~/spotify-matrix
sudo -E .venv/bin/python spotify_matrix.py \
  --no-browser \
  --rows 64 \
  --cols 64 \
  --chain-length 1 \
  --parallel 1 \
  --gpio-slowdown 4 \
  --no-hardware-pulse \
  --hardware-mapping adafruit-hat \
  --brightness 20
```

Start a song on the authorized account. The upstream renderer may be idle if nothing is playing or no track artwork is available. The builder confirmed manual Spotify output worked after the installation/import issue was resolved.

Keep each backslash as the final character on its line; a space after it breaks shell line continuation. If the PixelPanel service has never been installed, a “unit not loaded” message from the stop command simply means there is no such service to stop.

This command preserves the recorded working mapping. It does not switch to `adafruit-hat-pwm` simply because a yellow wire exists. [Why the distinction matters](hardware.md#gpio4-to-gpio18-the-yellow-wire).

## 6. Keep Spotify running after SSH closes

After a successful foreground test, press Ctrl+C and install the service:

```bash
cd ~/PixelPanel-Project
python3 scripts/install_service.py spotify --spotify-dir "$HOME/spotify-matrix"
sudo systemctl disable --now pixelpanel-ui.service
sudo systemctl enable --now spotify-matrix.service
sudo journalctl -u spotify-matrix.service -n 50 --no-pager
```

If PixelPanel has never been installed, skip its disable command. Both installers add a conflict so starting one service stops the other. Enable only one at boot. The service uses absolute paths for the interpreter, working directory, and token cache. See [service management](services.md).

## Updating

Record `git rev-parse HEAD` and `.venv/bin/python -m pip freeze` locally after a working run. Review upstream changes before pulling them, preserve `.env` and cache separately, and check whether the privilege workaround is still necessary. Re-run the patch only if it still matches the source; the patch fails on an unfamiliar layout rather than guessing. Do not commit a locally generated freeze file until it has been checked for private package URLs or paths.
