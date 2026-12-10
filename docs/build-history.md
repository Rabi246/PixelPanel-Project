# Build history: Raspberry Pi 5 matrix project

[README](../README.md)

This record covers the Pi 5 work. Earlier microcontroller experiments are intentionally outside the repository's scope. Dates are omitted where the discussion did not establish an exact build date.

## 1. Move the animation to a 64×64 HUB75 panel

The goal was to display a small looping character animation at a larger, more useful resolution. A Raspberry Pi 5 supplied enough memory and a file-based workflow for animated media, while the RGB Matrix Bonnet provided the HUB75 interface. The builder identified the panel from the Amazon product listing as a Waveshare P2.5 64×64 model. New close-ups also reveal P3-64x64 / P3-HS rear-board markings; these do not by themselves override the retail product identification. See [the identification note](wiring.md#step-8--plug-in-the-panel-power-connector).

The supplied animation was converted into 24 display frames. Its underlying pixel-art grid was recovered rather than blurred, a light surrounding background was removed, and a 48×56 image was centered on 64×64. The resulting GIF loop was 3.36 seconds. A sprite sheet was useful for inspecting frames, but playback used the GIF's frames and timing rather than treating the sheet as a single image.

`HoloPi64` was the original standalone-player folder. Its generalized successor is `apps/gif-player/play_gif.py` in this repository. It decodes frames with Pillow, prepares contiguous NumPy RGB buffers, and sends them through Pi 5 PioMatter. A new geometric demo takes the place of the earlier character animation in the downloadable source.

## 2. Configure the physical display

The Bonnet was fitted to the Pi and connected to the panel's input ribbon connector and power harness. A solder blob joins the center Address E pad to the outer pad labeled **8**, with the **16** side left open. The builder confirmed this selection. Together with `n_addr_lines=5`, that supplies the fifth row-address signal for the 1/32-scan panel.

The pictures show a yellow GPIO4–GPIO18 wire, but the builder clarified that this modification was **not used in the final working configuration**. It is explained for reference only. The documentation therefore does not require it, credit it with fixing flicker, or change the working software to a PWM mapping.

The actual power arrangement is a four-AA rechargeable NiMH holder connected to the Bonnet's panel-power input and an Anker wall charger powering the Pi over USB-C. The Bonnet routes power to the panel through the separate harness. The builder soldered a male DC barrel pigtail to the holder and reported crossing its cable colors (holder red to pigtail black, holder black to pigtail red) to obtain center-positive output. The [adapter guide](battery-adapter.md) includes the new solder-joint/meter photos and a contact-based verification procedure. The builder later confirmed four Amazon Basics AA NiMH rechargeable cells rated 1.2 V / 2000 mAh each and reported a current 4.29 V pack reading, with load conditions unspecified. Exact charger output ratings, battery voltage under a defined panel load, current, and runtime were not recorded. A regulated stationary supply and a regulated portable supply are recommendations, not parts claimed to have been installed.

The builder later supplied a photograph of the basic red-border, circle, and blue-diagonal screen test. The repository includes a new [runnable reconstruction](display-test.md) of that pattern as a first wiring/software check, while distinguishing the earlier photograph from validation of the new script.

## 3. Transfer files to the Pi through SSH and USB

A USB drive was identified with `lsblk -o NAME,SIZE,FSTYPE,LABEL,MOUNTPOINTS`. It was an exFAT partition already mounted under the normal user's media directory. The project folder was copied to the Pi's home directory and run there, rather than from removable media. [The setup guide](setup.md) replaces the original private mount/account identifiers with reusable commands.

## 4. Add a browser upload UI

The user wanted to upload 64×64 art and display it without editing source files. `PixelPanelUI` added a local browser interface, file validation, a gallery, saved state, brightness adjustment, rotation, and a red/blue swap. FastAPI and Uvicorn serve the app; Pillow and NumPy handle media; one worker owns the PioMatter display.

The first launch encountered `PANIC: No PIO state machines are available`. The builder rebooted and reported that it then worked. The record does not prove whether an old process or a driver resource lifecycle issue was responsible. This led to the operational rule: stop the other display app before starting a new one.

## 5. Keep the display running after closing SSH

The foreground app needed to continue independently of the SSH session. A systemd installer was introduced. Its first generated unit had an invalid quoted `WorkingDirectory` setting and failed to start. After correcting the absolute working directory, reloading systemd, resetting the failed state, and restarting, the builder supplied an `active (running)` result.

This repository replaces the original installer with one that calculates generic absolute paths, backs up existing units, and generates both service configurations. Its conflict and ordering settings help keep only one service in control of the display. Those new installer changes have software checks but still require an on-Pi boot test.

## 6. Add Spotify artwork

The project adopted the existing `tnarla/spotify-matrix` application rather than claiming a new Spotify renderer. Installation used a separate Python virtual environment, the upstream requirements, and the `rgbmatrix` bindings from `hzeller/rpi-rgb-led-matrix`.

The developer application was created and authorization attempted through SSH. Automatically opening the login page launched a text browser, resulting in legal-page navigation and a JavaScript-required page. The headless flow uses `--no-browser`, a browser on the SSH client computer, and a forwarded loopback callback. The terminal eventually confirmed `Spotify token cached at .cache/spotify_token.json`.

A later run failed to import `requests` during polling even though pip and a sudo/venv import check succeeded. The driver's documented privilege drop is a likely explanation. The provided compatibility patch retains root access for that local process. The builder reported working Spotify output after troubleshooting; the exact final source diff was not captured, so the patch is documented as a reproducible remedy rather than a recovered edit.

## 7. Switch between pixel art and Spotify

Starting `pixelpanel-ui` correctly restored pixel art; that command does not run Spotify. The service guide gives separate commands and a single boot default. Manual Spotify output and PixelPanel service output are confirmed; the combined service switching and Spotify reboot behavior need a final hardware acceptance test.

## 8. Discuss future expansion

The user asked about adding four panels and whether that would require two Pis and two Bonnets. A single controller can potentially drive a chain of four compatible panels, with a larger power distribution design and software layout mapping. No four-panel build or refresh-rate measurement was completed. [Expansion and other future work](future.md).
