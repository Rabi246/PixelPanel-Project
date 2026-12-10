# First display test: check the panel and wiring

[README](../README.md) · [Photo wiring guide](wiring.md) · [Troubleshooting](troubleshooting.md)

Run this simple pattern before configuring uploads or Spotify. It checks whether the Pi can send recognizable geometry and the three primary colors across the 64×64 display.

## Reference from the actual build

<img src="photos/wiring-test-result.png" width="520" alt="Actual panel showing a red rectangular border, green/cyan-looking circle, and blue diagonal across the display">

This is the builder's photograph of the earlier test. The new `wiring_test.py` recreates its border/circle/diagonal pattern using the packaged Pi 5 driver configuration. The original test command/source was not preserved, so this is a runnable reconstruction rather than a claim to reproduce the old script byte for byte.

## 1. Complete wiring and software setup

Follow [wiring](wiring.md), including the E-to-8 solder selection for this panel, and [install the PixelPanel dependencies](setup.md). The test uses the same virtual environment and PioMatter backend, but it runs without the browser server or Spotify credentials. It requests a 64×64 frame, five address lines, and `AdafruitMatrixBonnet` pinout through the shared `PiDisplay` class.

Make hardware changes with both supplies disconnected. After checking wiring, power the Pi over USB-C first and then connect the Bonnet/panel supply. Start at 20% brightness; the actual build's AA supply has not been characterized as a regulated 5 V source.

## 2. Stop other display owners

Stop the two project services if installed:

```bash
sudo systemctl stop pixelpanel-ui.service spotify-matrix.service
```

A message that an optional unit is not loaded can be ignored. Also stop any manually running UI, Spotify, or GIF player with Ctrl+C in its terminal. A stopped service does not stop a separate foreground copy.

## 3. Run the geometry/color test

From the project root on the Pi:

```bash
cd ~/PixelPanel-Project
apps/pixelpanel/.venv/bin/python apps/pixelpanel/wiring_test.py --brightness 20 --seconds 30
```

The pattern stays visible for **30 seconds**, then the program requests blank output and exits. To keep it visible for inspection until Ctrl+C:

```bash
apps/pixelpanel/.venv/bin/python apps/pixelpanel/wiring_test.py --brightness 20 --seconds 0
```

Normal completion, Ctrl+C, and a handled SIGTERM request blank output. An abrupt power loss, forced kill, low-level driver abort, or hardware failure may prevent normal cleanup. This test takes ownership of the matrix; it does not automatically stop competing programs.

## 4. Compare what you see

| Feature | Expected result | What it helps check |
| --- | --- | --- |
| Red rectangle | One continuous border, inset one pixel from each outside edge | Canvas extent, near-edge addressing, gross mapping/row continuity |
| Green circle | One complete circle near the center | Row addressing and geometry; no missing or repeated horizontal regions |
| Blue diagonal | One line from the canvas top-left corner to bottom-right corner | Pixel coordinate order, full-canvas addressing, orientation |
| Background | Black outside the shapes | No large repeated blocks or unintended lit regions |
| Color identities | Red border, green circle, blue diagonal | Whether RGB/BGR order matches the panel |

![Ideal 64×64 test pattern](../apps/pixelpanel/examples/wiring_test_64x64.png)

The image above is the exact logical pattern, shown at its native 64×64 size. Its full-resolution PNG stores the three primary colors; the physical script scales them to the chosen brightness. The blue diagonal is drawn last, so blue at its intersections with the border or circle is intentional. The circle can look green/cyan in the reference photograph; use the intended RGB identities and direct viewing as the guide rather than assuming the camera reproduces colors exactly.

The pattern is symmetric under a 180° rotation, so use asymmetric artwork to distinguish upright from upside down.

A matching picture demonstrates basic output, shape mapping, and sampled color paths. It does **not** test every LED at every color, prove power capacity at full brightness, or establish long-term refresh/thermal performance. Follow it with the [quadrant RGB test](pixelpanel.md#standalone-gif-player-the-original-holo-workflow) and normal artwork playback if a problem remains.

## 5. If the test does not look right

| Observation | Check next |
| --- | --- |
| Nothing lights | Separate panel supply and polarity, panel IN connector, driver error, competing processes; see [troubleshooting](troubleshooting.md) |
| Shapes are repeated or regions are missing | E-to-8 joint for this panel, five address lines, correct scan type, fully seated ribbon |
| Border is clipped or diagonal breaks into blocks | Connector seating, correct 64×64 configuration, scan/mapping compatibility |
| Border is blue and diagonal red | Try `--bgr` after confirming it is a red/blue swap |
| Pattern orientation differs from the photo | Check physical mounting; try a clockwise `--rotate 90`, `180`, or `270` |
| Flicker, random pixels, or resets | Supply voltage under load, harness contacts, ribbon seating, driver/resource conflicts |
| `No PIO state machines are available` | Stop competing owners; follow the PIO troubleshooting steps before retrying |

Example red/blue correction:

```bash
apps/pixelpanel/.venv/bin/python apps/pixelpanel/wiring_test.py --brightness 20 --bgr
```

If that corrects the colors, use PixelPanel's BGR setting or the standalone player's `--bgr`. Do not apply both a pre-swapped image and a second BGR setting accidentally. The diagnostic's rotation/BGR options affect this run only; they do not rewrite the UI's saved state or Spotify settings. Software color swapping is unrelated to the Address E solder selector.

## 6. Optional: test through the upload page

After stopping the terminal test, start PixelPanel and upload [wiring_test_64x64.png](../apps/pixelpanel/examples/wiring_test_64x64.png), choose low brightness, and click **Show on panel**. Leave Fit off because this PNG is already 64×64.

This checks the browser/upload/display path in addition to the wiring. The terminal test is the better first check because it does not depend on the UI server or uploaded media. To regenerate a full-color PNG on any computer with the image dependencies:

```bash
python3 apps/pixelpanel/wiring_test.py --brightness 100 --save-preview wiring_test_64x64.png
```

The save-preview command does not open the hardware driver. It creates a file only; it does not set the physical panel to 100%.

## 7. Return to your preferred application

After the diagnostic exits, start one installed service:

```bash
sudo systemctl start pixelpanel-ui.service
```

Or, for Spotify:

```bash
sudo systemctl start spotify-matrix.service
```

Use the service for the mode you want. If you use a foreground app instead, follow its normal launch instructions. The test does not change the startup service selection or erase saved artwork.

## Related resource

Adafruit's [Pi 5 Basic Test](https://learn.adafruit.com/rgb-matrix-panels-with-raspberry-pi-5/basic-test) explains the value of a simple shape/color check after wiring. Its published example is for 64×32 with four address lines. This project's script is independently written for the documented **64×64 / five-address-line** configuration and the builder's photographed pattern; do not paste the 64×32 geometry unchanged into this build.
