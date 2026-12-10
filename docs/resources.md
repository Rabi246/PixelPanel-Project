# Resources, upstream repositories, and attribution

[README](../README.md)

Primary sources checked while preparing this repository in December 2026. Driver support and Spotify developer requirements can change; use the official linked pages when troubleshooting a newer environment.

## Hardware and Pi 5 output

- [Adafruit RGB Matrix Bonnet product 3211](https://www.adafruit.com/product/3211): the interface board photographed in the build.
- [Adafruit Bonnet guide](https://learn.adafruit.com/adafruit-rgb-matrix-bonnet-for-raspberry-pi): board overview, pinouts, Address E selector, and traditional quality/convenience wiring.
- [Adafruit matrix setup](https://learn.adafruit.com/adafruit-rgb-matrix-bonnet-for-raspberry-pi/matrix-setup): E-to-8 versus E-to-16 and the optional GPIO4–GPIO18 modification.
- [Adafruit Pi 5 matrix guide](https://learn.adafruit.com/rgb-matrix-panels-with-raspberry-pi-5): Pi 5-specific workflow, distinct from older Pi tutorials.
- [Pi 5 setup](https://learn.adafruit.com/rgb-matrix-panels-with-raspberry-pi-5/raspberry-pi-5-setup): compatible OS and PIO permissions.
- [Pi 5 wiring](https://learn.adafruit.com/rgb-matrix-panels-with-raspberry-pi-5/wiring): physical hookup and power arrangement.
- [Pi 5 Basic Test](https://learn.adafruit.com/rgb-matrix-panels-with-raspberry-pi-5/basic-test): simple shape/color checks after wiring; published 64×32 geometry differs from this project's 64×64 diagnostic.
- [Initialization configuration](https://learn.adafruit.com/rgb-matrix-panels-with-raspberry-pi-5/initialization-config): geometry, address lines, and pinout choices.
- [Multiple panels](https://learn.adafruit.com/rgb-matrix-panels-with-raspberry-pi-5/multiple-matrix-panels): chaining and larger canvases.
- [Animated GIF example](https://learn.adafruit.com/rgb-matrix-panels-with-raspberry-pi-5/animated-gif): image playback background.
- [Adafruit PioMatter repository](https://github.com/adafruit/Adafruit_Blinka_Raspberry_Pi5_Piomatter): hardware library used by PixelPanel and the standalone player.
- [Waveshare RGB-Matrix-Px-64x64 documentation](https://docs.waveshare.com/RGB-Matrix-Px-64x64): model variants, 5 V power requirements, HUB75 interfaces, and specifications.
- [Raspberry Pi documentation](https://www.raspberrypi.com/documentation/): OS installation, remote access, power, and cooling requirements.

## Spotify and the alternative driver

- [tnarla/spotify-matrix](https://github.com/tnarla/spotify-matrix): upstream Spotify display application. This project documents its use and provides local setup helpers; upstream source is not vendored.
- [Upstream Spotify source](https://github.com/tnarla/spotify-matrix/blob/main/spotify_matrix.py): CLI options, authorization/cache, and matrix initialization.
- [hzeller/rpi-rgb-led-matrix](https://github.com/hzeller/rpi-rgb-led-matrix): Spotify's matrix library, including current Pi 5 support details.
- [Driver revision in the installation log](https://github.com/hzeller/rpi-rgb-led-matrix/commit/faa35bb36e7bccee78dd8b433216f172d4a1a2d2): recorded driver source revision.
- [Driver wiring reference](https://github.com/hzeller/rpi-rgb-led-matrix/blob/master/wiring.md): Adafruit pin mappings and output-enable modifications.
- [Python bindings documentation](https://github.com/hzeller/rpi-rgb-led-matrix/blob/master/bindings/python/README.md): installation and the root-to-daemon privilege-drop behavior.
- [Spotify Developer Dashboard](https://developer.spotify.com/dashboard): create an application and manage its settings.
- [Spotify apps](https://developer.spotify.com/documentation/web-api/concepts/apps): current access and client configuration.
- [Spotify redirect URI rules](https://developer.spotify.com/documentation/web-api/concepts/redirect_uri): exact redirect matching and explicit loopback callback addresses.

## Application software

- [FastAPI](https://fastapi.tiangolo.com/) and [Uvicorn](https://www.uvicorn.org/): web application and server.
- [Pillow](https://pillow.readthedocs.io/) and [NumPy](https://numpy.org/doc/): image decoding and RGB buffers.
- [Requests](https://requests.readthedocs.io/) and [python-dotenv](https://github.com/theskumar/python-dotenv): HTTP and local configuration for Spotify.
- [systemd unit reference](https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html) and [execution settings](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html): conflicts, startup/shutdown ordering, working directories, and users.

## Project evidence

The build conversation supplied the installation logs, error messages, successful-run reports, and hardware photos. Public files deliberately omit private usernames, host/network identifiers, drive IDs, credentials, authorization codes, and token contents. An upstream repository owner's public GitHub handle is retained only where necessary to identify the actual resource.

## Media and code permissions

Hardware photos were supplied by the builder and approved for inclusion and reuse with credit under [CC BY 4.0](../LICENSE-PHOTOS.md). Original project code and documentation are [MIT licensed](../LICENSE). The working-panel photo contains third-party character artwork; no claim is made to ownership of that underlying artwork. The source character GIFs, original MP4 recordings, and character sprite sheets are not bundled. Converted demonstration GIFs record the physical panel/computer; their private screen areas are masked and metadata/audio removed. The geometric demo was made for this repository.

Each external project retains its own license and attribution. A public GitHub repository does not automatically provide permission to redistribute its source. In particular, review Spotify application's upstream license status before copying it into a public fork; this package links to it and has users clone it separately.
