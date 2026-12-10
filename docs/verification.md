# Verification and reproducibility record

[README](../README.md)

## Reported by the builder

| Result | Evidence and limit |
| --- | --- |
| Basic shape/color test photographed | Builder supplied the border/circle/diagonal result photo; the packaged terminal diagnostic is a new reconstruction of that visible pattern |
| Standalone character animation displayed | Working-panel photo and project discussion; the original GIF is not bundled |
| PixelPanel worked after reboot | Explicit report after the PIO panic; root cause not conclusively isolated |
| PixelPanel service started | `active (running)` systemd output after correcting WorkingDirectory; continuous uptime not measured |
| Spotify OAuth token saved | Terminal reported `.cache/spotify_token.json`; token itself is excluded |
| Manual Spotify display worked | Builder's success report after import troubleshooting; exact final source diff not captured |
| Panel product | Builder identified the Waveshare 2.5 mm pitch 64×64 panel from the Amazon listing; shipped revision not recorded |
| E-to-8 solder selection | Builder explicitly confirmed center-to-8, leaving the 16 side open |
| GPIO4–GPIO18 bridge | Builder explicitly said it was not used in the final working configuration |
| Battery adapter polarity work | Builder reported soldering a male barrel pigtail and crossing its wire colors for center-positive output; new photos supplied; later reported a 4.29 V reading, without specified load conditions |
| Actual power | Four Amazon Basics AA NiMH cells, 1.2 V / 2000 mAh each, to Bonnet/panel; Anker wall charger to Pi USB-C. Reported pack reading 4.29 V; load conditions unspecified |

The log records Raspberry Pi OS/Debian Trixie, aarch64, Python 3.13, and driver source revision `faa35bb36e7bccee78dd8b433216f172d4a1a2d2`. The wheel was named `rgbmatrix-0.0.1+20260125`. A Requests diagnostic printed `2.34.2`. These are historical observations, not a claim that all dependencies are fully locked.

## Package checks

Packaging result: **16 tests passed**, shell and JavaScript syntax checks passed, local documentation/image links resolved, and photo metadata/privacy checks passed. Generated service directives also passed `systemd-analyze verify` using validation copies with a placeholder executable. This verifies unit syntax, not the real Pi executable or hardware.

The packaged source is checked without a physical Pi:

- PixelPanel's six tests cover upload validation, transparency, frame timing, switching, settings/state persistence, rejected requests, and hardware-error reporting.
- The GIF player's three tests cover frame decoding/transforms, duration accounting, geometry/pinout parameters, and blanking on exit using a fake driver.
- Four helper tests check systemd paths/conflict ordering, unsafe input rejection, and guarded/idempotent privilege patching.
- Three diagnostic tests check Ctrl+C blanking, failure reporting with a blanking attempt, and PNG preview generation without opening a hardware driver.
- Python compilation, shell syntax, JavaScript syntax, local documentation links, image metadata, and privacy exclusions are checked during packaging.

A CI workflow repeats the software tests on pushes and pull requests. It does not claim GPIO output or hardware compatibility. CI itself will first execute after the repository is uploaded to GitHub.

To repeat the tests on a computer:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m unittest discover -s apps/pixelpanel -p 'test_*.py' -v
.venv/bin/python -m unittest discover -s apps/gif-player -p 'test_*.py' -v
.venv/bin/python -m unittest discover -s tests -v
bash -n scripts/setup_pixelpanel.sh
node --check apps/pixelpanel/static/app.js
```

The tests and mock mode do not emulate electrical behavior. Real driver ownership, brightness/current, timing quality, supply stability, and thermal behavior require the checks below. A complete automated browser interaction suite is not included.

## On-Pi acceptance checks

1. Confirm the panel model/revision and 1/32 scan; inspect E-to-8 continuity with all power disconnected.
2. Confirm the actual power voltages, polarity, current capability, and protected wiring. Record battery voltage under load and charger output ratings.
3. Run the [border/circle/diagonal wiring test](display-test.md) at low brightness and compare it with the reference photo; follow with the quadrant RGB test. Check rows and channel positions, then stop the test cleanly.
4. Start PixelPanel, upload a 64×64 PNG and a small animated GIF, change rotation/brightness, and clear. Restart and confirm saved state.
5. Stop PixelPanel. Authorize Spotify through the tunnel, start playback on the authorized account, and confirm artwork. Pause/resume and observe behavior.
6. Stop foreground apps. Install both units and switch between them, checking logs and that only one owns the hardware.
7. Enable only the preferred boot service, reboot, reconnect, and verify the display. Close SSH and confirm it keeps running.
8. Run a sustained test while checking panel/connector/Pi temperatures and supply stability. No battery-runtime or 24/7 endurance measurement is claimed yet.

## Remaining facts to capture

Exact shipped PCB/product revision and the reason for P3 markings on the builder-identified Waveshare P2.5 panel, Pi memory size, Anker charger model/output, battery voltage under defined load/current/runtime, final installed dependency versions, and Spotify's final source diff remain unrecorded. Optional PWM wiring and four-panel operation have not been validated in this build.


## Demonstration media checks

The three GIFs were decoded frame by frame to confirm changing image content and continuous looping. The README close-up contains 40 frames totaling exactly 4.00 seconds. The PixelPanel and Spotify recordings retain their full action, with duration rounded by frame-rate/GIF timing. Each file is below 5 MiB. Output previews were visually checked for correct placement of screen masks, and source MP4 files were excluded from the repository. These recording checks do not change the original hardware/software acceptance limits above.


## Illustrated UI documentation

The control walkthrough was checked against the packaged HTML/JavaScript and Python handlers. It distinguishes local preview selection from the Pi's current item, settings application from sending a new item, clearing the selection from clearing the display, BGR behavior, and saved state. The screenshot's decoded pixels were verified unchanged after removing ancillary metadata. No application behavior was changed in this documentation update.


## Border/circle/diagonal diagnostic

The builder supplied a photograph of the original basic display test. The added script recreates its visible geometry with the shared 64×64/five-address-line PioMatter backend. Its preview, handled interruption cleanup, and output-error path passed software checks. The reconstructed script has not been run on a physical Pi in this packaging environment; the reference photo establishes the earlier test result rather than a new hardware validation.


## Battery adapter documentation

The builder supplied solder-joint and meter-check photos and confirmed the crossed-color pigtail connection used to obtain center-positive output. The guide distinguishes contact polarity from cable colors, and polarity from voltage suitability. The builder subsequently reported 4.29 V and confirmed Amazon Basics AA NiMH cells rated 1.2 V / 2000 mAh each. That reading is not inferred from the photo, and whether it was under load was not specified. Loaded voltage/current and battery runtime remain unmeasured in the available record. The public photo copies retain their decoded pixels with ancillary metadata removed.
