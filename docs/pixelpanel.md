# PixelPanel: browser-controlled pixel art

[README](../README.md) · [Setup](setup.md) · [Services](services.md)

![PixelPanel browser controls beside the working LED panel](demos/pixelpanel-demo.gif)

*Actual build demonstration; private browser/account areas are masked.*

## How to use the page

[Open the illustrated control-by-control walkthrough](pixelpanel-ui.md).

![Actual PixelPanel upload, preview, settings, and clear-display interface](screenshots/pixelpanel-ui.png)

1. Drop a file or click **browse files**. Enable **Fit other sizes to 64 × 64** for a differently sized image.
2. Check the preview and choose brightness, rotation, and color order.
3. Click **Upload & show on panel** for a new file, or **Show on panel** for a saved item.
4. Use **Apply settings** to change the current display, and **Clear display** to blank it without deleting the collection.

Choosing an image changes only the preview until you send it. The small × clears the browser selection, not the LEDs. The screenshot's 80% brightness is an example; the application default remains 20%. The walkthrough also explains **Your collection**, status/error messages, and saved state.

## Run it

For the first hardware check, use the [screen/wiring diagnostic and reference photo](display-test.md) before starting this server.

```bash
cd ~/PixelPanel-Project/apps/pixelpanel
.venv/bin/python app.py
```

Open `http://<pi-host>:8080`. The included geometric animation appears in the gallery on first run. Choose it and display it to verify the path from browser to panel. Upload your own 64×64 art after that check.

| Control | Behavior |
| --- | --- |
| Upload | Accepts PNG, GIF, WebP, or JPEG; validates the decoded image |
| Fit to panel | Allows non-64×64 sources, scaled with nearest-neighbor sampling and centered on black |
| Gallery | Choose a stored item to display again |
| Brightness | Software scale from 0–100%; default 20% |
| Rotation | Clockwise 0°, 90°, 180°, or 270° |
| Color order | Swap red and blue when a test shows the panel needs it |
| Clear | Blank the pixels and save that state; does not disconnect electrical power |

For crisp results, export your artwork as exactly 64×64 pixels. Transparency is composited onto black. GIF playback uses each decoded frame's timing, with limits to reject unreasonable files. A video file or sprite-sheet PNG is not automatically an animation: convert it to a GIF first, or upload a single still frame.

Uploads are limited to 10 MiB, 300 decoded frames, 2048 pixels per source side, and a total source-pixel budget. GIF delays are clamped to 20–10,000 ms. The gallery holds up to 100 items. A very large source may be rejected even when its final resized image would be small; resize before uploading.

The gallery and selected item/settings are stored under `apps/pixelpanel/data/`. Restarting restores the selected artwork or the cleared state. Back up this directory if you want to retain the gallery. It is excluded from Git because uploads and state are private runtime data.

## Architecture

`app.py` serves the web interface and validates commands. `media_store.py` decodes uploads and stores the gallery. `display.py` owns one display worker, which handles frame timing and hardware calls. The browser never writes GPIO directly. The driver configuration is:

```python
Geometry(width=64, height=64, n_addr_lines=5, rotation=Orientation.Normal)
Pinout.AdafruitMatrixBonnet
Colorspace.RGB888Packed
```

A lock prevents two UI instances from sharing the same data directory. It does not protect against a different app or a UI instance using a different data directory. Stop Spotify and standalone players before starting the real display.

## Try the interface without a panel

On a computer with Python installed, install only the web/image dependencies into a local virtual environment; the Pi-specific driver is imported only when the hardware backend starts:

```bash
cd apps/pixelpanel
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-preview.txt
.venv/bin/python app.py --mock --host 127.0.0.1
```

Open `http://127.0.0.1:8080`. This checks the browser/API workflow without claiming GPIO output. Do not use multiple Uvicorn workers or a development reload process for the real panel.

## Standalone GIF player: the original Holo workflow

The project initially played a prepared character animation directly, before the browser UI existed. The generalized player is included at `apps/gif-player/play_gif.py` and shares PixelPanel's installed dependencies:

```bash
cd ~/PixelPanel-Project
apps/pixelpanel/.venv/bin/python apps/gif-player/play_gif.py --check
apps/pixelpanel/.venv/bin/python apps/gif-player/play_gif.py --test-pattern --brightness 10
apps/pixelpanel/.venv/bin/python apps/gif-player/play_gif.py --gif /path/to/your/animation.gif --brightness 20
```

Stop the preceding foreground player with Ctrl+C before running another command if it is still playing. The RGB test shows red at top left, green top right, blue bottom left, and white bottom right. `--rotate 90`, `--bgr`, `--speed 0.5`, and `--loops 1` help diagnose orientation, channel order, timing, and clean exits.

The original 24-frame Holo conversion recovered a small pixel-art grid, removed its surrounding light background, used nearest-neighbor scaling, and centered it on 64×64. Its loop was 3.36 seconds. These source-specific processing choices are recorded in [history](build-history.md); they are not a universal recipe for every GIF. The packaged demo is original geometric artwork with 24 frames and the same loop duration, so the playback path can be tested without redistributing the character animation.

## Network access

The default server listens on port 8080 on all Pi interfaces. It is a trusted-LAN prototype with no account login. The request token and same-origin checks are request safeguards, not user authentication. Do not expose the port directly to the internet. For access through SSH without opening a LAN listener, start with `--host 127.0.0.1` and forward port 8080 from your computer:

```bash
ssh -L 8080:127.0.0.1:8080 YOUR_USER@YOUR_PI_ADDRESS
```

Visit `http://127.0.0.1:8080` on that computer. Keep the tunnel open while using it.
