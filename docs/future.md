# Future improvements and expansion

[README](../README.md)

These are proposed changes, not features already demonstrated on the bench.

## Four panels from one Pi

Four compatible 64×64 HUB75 panels can potentially be controlled as a serial chain by one Pi and one Bonnet; buying a second Pi and Bonnet is not inherently required. Performance depends on scan type, driver, refresh settings, cabling, and layout. Test two panels before scaling to four.

| Arrangement | Logical resolution | Additional work |
| --- | --- | --- |
| 4 panels across | 256×64 | Serial data chain, wider framebuffer, artwork layout |
| 2 panels across × 2 high | 128×128 | Serial chain plus logical-to-physical mapping and panel orientation |
| Four independent displays | Four separate 64×64 views | A combined renderer or multiple controllers; not four competing owners of one Bonnet |

Route data from the Bonnet to panel 1 IN, then OUT to the next IN. Supply each panel through an appropriately sized power branch. Four panels rated up to 4 A each imply up to **16 A at 5 V** for the panels, before design headroom. Select a regulated supply, protected distribution, connectors, and wire sizes for the actual total load. Do not send the entire expanded system current through the Pi or assume the Bonnet's terminal/jack is rated for that total.

The current PixelPanel code fixes its buffers at 64×64. It needs coordinated changes in `display.py`, image validation/storage, browser preview, and tests. A 2×2 layout also needs mapping of the chain to physical positions. Spotify's `--chain-length 4` changes its physical chain geometry but does not by itself implement a finished 128×128 composition. [Adafruit multiple-panel guidance](https://learn.adafruit.com/rgb-matrix-panels-with-raspberry-pi-5/multiple-matrix-panels).

## Portable power

The current build uses a rechargeable AA pack for the Bonnet/panel and an Anker wall charger for the Pi. Replacing the Pi's wall charger with a battery bank is a planned change. Verify the bank's sustained 5 V output, USB-C negotiation, cable capability, and the Pi's actual requirements; a large advertised capacity does not prove adequate current.

For panel power, replace the unregulated prototype assumption with a measured, regulated solution. A portable redesign should include voltage/current measurement under bright frames, protection, runtime tests, and a controlled shutdown plan for the Pi. Do not connect two power sources together or backfeed outputs without a suitable power design.

## A unified display service

Port Spotify rendering to the same PioMatter backend as PixelPanel, and let one process own the matrix. The UI could then offer a mode selector: artwork, GIF playlist, Spotify, or blank. This avoids service-level hardware handoffs and could remove the current Spotify root-retention workaround.

## Better content tools

Add crop/position controls, playlists, scheduled brightness, an animation speed slider, GIF frame preview, and an explicit sprite-sheet importer with frame dimensions and timing. Add adjustable logical canvas sizes only after a tested multi-panel mapping exists. Keep nearest-neighbor scaling available for pixel art.

## Reliability and access

Add end-to-end browser tests, real Pi driver lifecycle tests, a measured restart/boot acceptance suite, disk-usage limits, and an upload deletion interface. For broader network use, add authentication and a properly configured HTTPS reverse proxy or private remote-access solution. Keep credentials out of browser code and maintain dependency updates with regression checks.

## Physical finishing

Mount the Pi and Bonnet on standoffs, add cooling and strain relief, enclose exposed terminals, and consider a diffuser/frame with ventilation. Measure panel and connector temperatures over a long run. Record the exact panel model, scan type, supply ratings, and observed current so the next builder has a verified bill of materials.
