# Actual-build demonstration GIFs

[Project README](../../README.md) · [PixelPanel guide](../pixelpanel.md) · [Spotify guide](../spotify.md)

These looping GIFs were converted from the builder's three supplied MP4 recordings. They show the physical panel; they are not 64×64 artwork files intended for upload to the panel.

| GIF | Dimensions | Frames | Loop duration | Size | Placement |
| --- | --- | --- | --- | --- | --- |
| [panel-closeup.gif](panel-closeup.gif) | 400×404 | 40 | 4.00 s | 4.38 MiB | README opening image |
| [pixelpanel-demo.gif](pixelpanel-demo.gif) | 720×406 | 30 | 3.76 s | 3.54 MiB | README PixelPanel section and PixelPanel guide |
| [spotify-demo.gif](spotify-demo.gif) | 600×338 | 53 | 6.63 s | 4.50 MiB | README Spotify section and Spotify guide |

## Conversion and privacy

The panel close-up uses the first four seconds of the 4.4-second source, cropped around the panel. The PixelPanel and Spotify demonstrations preserve the full source action; frame-rate conversion and GIF centisecond timing slightly round the resulting duration. All three repeat continuously.

FFmpeg handled decoding, resizing/cropping, privacy masks, frame-rate conversion, palette generation, and GIF encoding. ffprobe supplied source duration and dimensions; Pillow checked output frame counts, durations, looping, and changing frame content. Reduced dimensions and palette sizes keep each GIF under 5 MiB. GIF files have no audio. Original MP4 files and their location/camera metadata are not bundled.

Browser/address and account areas in the computer views are covered with opaque masks on every frame. The PixelPanel controls, artwork preview, physical display, and Spotify album artwork remain visible. The original unmasked source recordings are not part of the repository. Camera capture of a scanned LED panel may show flicker or color patterns that vary between recorded frames.

## Source mapping

| Supplied recording | Derived demonstration |
| --- | --- |
| PXL_20261210_012236254.mp4 | Panel close-up |
| PXL_20261210_012132259.mp4 | PixelPanel and computer |
| PXL_20261210_011840030.mp4 | Spotify and computer |

## Rights and credit

Project-owned recording rights follow [the photo/video license](../../LICENSE-PHOTOS.md). Underlying character artwork, album covers, application marks, and other third-party content retain their own rights. Credit: PixelPanel Project contributors, with a link to the repository and CC BY 4.0. For these derived GIFs, state that the recordings were resized, converted to GIF, and cropped or masked as applicable.
