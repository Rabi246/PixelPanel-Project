# PixelPanel Project

### A Raspberry Pi 5 display for pixel art, animated GIFs, and Spotify album artwork

![Four-second close-up of the working 64×64 LED panel](docs/demos/panel-closeup.gif)

Upload artwork from a browser, loop an animation, or display the artwork for the song currently playing on Spotify. This repository brings together the build notes, application source, setup scripts, and troubleshooting from this Raspberry Pi 5 matrix project.

**Main build:** Raspberry Pi 5 + Adafruit RGB Matrix Bonnet + one 64×64 HUB75 RGB panel. **Start with PixelPanel.** Spotify is an optional second application; only one application should control the display at a time.

[Hardware](docs/hardware.md) · [Photo wiring walkthrough](docs/wiring.md) · [Screen/wiring test](docs/display-test.md) · [Battery adapter/polarity](docs/battery-adapter.md) · [Pi setup](docs/setup.md) · [PixelPanel](docs/pixelpanel.md) · [Spotify](docs/spotify.md) · [Services](docs/services.md) · [Troubleshooting](docs/troubleshooting.md) · [Build history](docs/build-history.md) · [Future improvements](docs/future.md) · [Resources](docs/resources.md)

## What is included?

| Part | Purpose | Location |
| --- | --- | --- |
| PixelPanel UI | Browser upload, gallery, GIF playback, brightness, rotation, color order | [Application](apps/pixelpanel/) / [guide](docs/pixelpanel.md) |
| Screen/wiring diagnostic | Red border, green circle, blue diagonal; terminal or upload test | [Test guide](docs/display-test.md) / [script](apps/pixelpanel/wiring_test.py) |
| GIF player | Simple command-line playback and RGB test pattern | [Application](apps/gif-player/) |
| Spotify integration | Upstream installation, headless authorization, local compatibility patch | [Guide](docs/spotify.md) / [configuration](apps/spotify/) |
| Background services | Keep either app running after SSH closes; select a boot default | [Installer](scripts/install_service.py) / [guide](docs/services.md) |
| Project record | Errors, fixes, confidence levels, and unfinished experiments | [History](docs/build-history.md) / [verification](docs/verification.md) |

## Hardware at a glance

| 64×64 HUB75 LED panel | Raspberry Pi 5 | Adafruit RGB Matrix Bonnet |
| :---: | :---: | :---: |
| <img src="docs/photos/64x64-hub75-panel.png" width="300" alt="64×64 HUB75 LED panel with ribbon cable and power harness"> | <img src="docs/photos/raspberry-pi-5.png" width="220" alt="Raspberry Pi 5"> | <img src="docs/photos/bonnet-front.png" width="220" alt="Matrix Bonnet with optional yellow GPIO jumper, unused in the final setup"> |

You also need a microSD card, a HUB75 ribbon cable, the panel power harness, a suitable Pi USB-C supply, and a **regulated 5 V panel supply sized for the panel's current rating**. The builder identified the panel from its Amazon listing as a **Waveshare RGB Full-Color LED Matrix Panel, P2.5 (2.5 mm pitch), 64×64 pixels**. Waveshare lists 5 V, up to 4 A for this model; size the supply accordingly. See the [product identification and PCB-marking note](docs/wiring.md#step-8--plug-in-the-panel-power-connector). The actual build uses four Amazon Basics AA NiMH rechargeable cells (1.2 V, 2000 mAh each) for the Bonnet/panel and an Anker wall charger for the Pi. The series pack is nominally 4.8 V; the builder reported a current 4.29 V reading, with load conditions unspecified. The builder soldered a male barrel pigtail onto the holder and crossed this pigtail's red/black leads to obtain center-positive output; see the [adapter photos and meter-check procedure](docs/battery-adapter.md). A regulated stationary panel supply is a recommended improvement; no regulated panel supply is claimed as installed.

> **Read the soldering guide first.** Address E is necessary for this 1/32-scan 64×64 panel. The optional yellow GPIO4–GPIO18 bridge was not used in the final working setup. GPIO numbers are not physical header pin numbers: physical pin 4 is a power pin and must not be used for that bridge. See the [connection table](docs/hardware.md#gpio4-to-gpio18-the-yellow-wire).

## First working display

1. Follow the [step-by-step photo wiring guide](docs/wiring.md) with all power disconnected; consult [hardware and soldering details](docs/hardware.md).
2. Install a current Raspberry Pi OS **64-bit** image, enable SSH, and connect to the Pi. Put this repository at `~/PixelPanel-Project` using [USB or SCP](docs/setup.md).
3. Run these commands as your normal Pi user:

```bash
cd ~/PixelPanel-Project
bash scripts/setup_pixelpanel.sh
sudo reboot
```

Reconnect after reboot and check the screen/wiring before starting the UI:

```bash
cd ~/PixelPanel-Project
apps/pixelpanel/.venv/bin/python apps/pixelpanel/wiring_test.py --brightness 20 --seconds 30
```

Expect a red border, green circle, and blue diagonal. [Compare the actual test photo and troubleshooting checks →](docs/display-test.md). Stop other panel apps first if this is an existing setup.

Then start the UI:

```bash
cd ~/PixelPanel-Project/apps/pixelpanel
.venv/bin/python app.py
```

Open `http://<pi-host>:8080` in a browser on the same trusted network, replacing `<pi-host>` with your Pi's address. Choose the included **Demo.gif** in the gallery and press its display control. Then upload your own 64×64 PNG or GIF. Start at 20% brightness. Use Ctrl+C to stop the foreground app.

To keep it running after SSH closes:

```bash
cd ~/PixelPanel-Project
python3 scripts/install_service.py pixelpanel
sudo systemctl enable --now pixelpanel-ui.service
```

The installer replaces the named project service if it exists, backing up its previous unit first. It installs the unit but does not enable or start it. Stop any manually running panel program before starting a service. [Switching modes and choosing the startup app →](docs/services.md)

## How the pieces connect

```mermaid
flowchart TD
  Browser["Browser: artwork upload"] --> UI["PixelPanel / PioMatter"]
  Spotify["Spotify Web API"] --> Music["Spotify app / rgbmatrix"]
  UI --> Owner["One active display application"]
  Music --> Owner
  Owner --> Pi["Raspberry Pi GPIO"]
  Pi --> Bonnet["Bonnet: routing and level shifting"]
  Bonnet --> Panel["HUB75 panel"]
  Supply["AA pack: actual build; regulated 5 V: recommended"] --> Bonnet
  Bonnet -->|"Panel power harness"| Panel
```

The two apps use different driver libraries. Neither should run while the other owns the panel. The matrix is continuously refreshed by its active driver; the Bonnet is an interface board rather than an independent graphics computer.

## PixelPanel demo

![PixelPanel browser UI and the physical LED panel playing the uploaded animation](docs/demos/pixelpanel-demo.gif)

Upload pixel art or an animated GIF in the browser and display it on the panel. [PixelPanel setup and controls →](docs/pixelpanel.md)

Choose artwork → check the preview → click **Show on panel**. Use **Apply settings** to adjust the current display and **Clear display** to blank it. Selecting a different image alone does not interrupt playback.

[Illustrated page walkthrough: every control explained →](docs/pixelpanel-ui.md)


## Spotify demo

![Spotify on the computer with spinning album artwork on the physical LED panel](docs/demos/spotify-demo.gif)

The panel displays album artwork for the account's current track while music plays on another device. [Spotify setup and authorization →](docs/spotify.md)

These are recordings of the actual build. Browser/address and account areas are masked in the computer views. They are demonstrations, not 64×64 files to upload to the panel. See [demo media notes](docs/demos/README.md).

## Build status and reproducibility

The builder reported working GIF playback, PixelPanel uploads, a running PixelPanel systemd service, and working manual Spotify playback. The documentation distinguishes those outcomes from explanations inferred from driver documentation. The packaged code has also been checked without physical hardware; see [verification and remaining checks](docs/verification.md).

The builder confirmed E-to-8, the AA pack powering the Bonnet/panel, and the Anker charger powering the Pi. Exact power measurements and the panel's product/PCB revision still need a final check. These are called out where they matter. Four-panel operation is a future design, not a tested result of this build.

The source includes a new geometric demo. Earlier character GIFs and sprite sheets are described in the history but are not bundled as freely licensed artwork. The photos document the actual prototype, including its original screen content.

## Publishing this repository

Extract this folder, review [publication notes](docs/publishing.md), and upload its contents to an empty GitHub repository. All documentation uses relative links and included hardware photos. No real Spotify credentials, authorization cache, private network names, or personal home paths are needed or included. Keep `.env`, `.cache/`, `.venv/`, and runtime `data/` out of Git.

Upstream sources and attribution are listed in [resources](docs/resources.md) and [NOTICE](NOTICE.md). This repository does not bundle the upstream Spotify application. Original code and documentation are MIT licensed; hardware photos are CC BY 4.0 with credit. See [LICENSE](LICENSE) and [photo terms](LICENSE-PHOTOS.md).
