# How the PixelPanel page works

[README](../README.md) · [Installation and UI limits](pixelpanel.md) · [Background services](services.md)

Use this page to choose artwork, preview it, send it to the 64×64 panel, and adjust the display. Open `http://<pi-host>:8080` on the same trusted network after starting PixelPanel. Replace `<pi-host>` with your Pi's address. For SSH-only access, follow [the tunnel instructions](pixelpanel.md#network-access).

## Find the controls

![PixelPanel page showing the upload area, fit checkbox, selected artwork, Show on panel button, settings, preview, and Clear display control](screenshots/pixelpanel-ui.png)

The supplied screenshot is reproduced with its pixels unchanged so the actual control names stay readable. It shows a saved example named **Holo.gif**, 64×64 with 24 frames, and a previously chosen **80%** brightness. New installations start at **20%** and include **Demo.gif**, an original geometric example. The character artwork is an example shown in the screenshot; its source animation is not bundled.

| Area/control in the screenshot | What to do | What happens |
| --- | --- | --- |
| **Choose your artwork** → **Drop your art here** / **browse files** | Drop an image or open the file chooser | Selects a local file and shows a browser preview; it has not been uploaded or sent yet |
| **Fit other sizes to 64 × 64** | Enable before uploading an image that is not already 64×64 | On upload, preserves proportions, uses nearest-neighbor resizing, and fills spare space with black |
| Selected-file strip, showing **Holo.gif** here | Check the name and image/frame information | Identifies the artwork currently selected in the browser; this can differ from what is on the panel |
| Small **×** at the right of the file strip | Remove the current browser selection | Clears that selection and preview; it does not delete saved artwork or blank the LEDs |
| Green **Show on panel** / **Upload & show on panel** | Send the selected artwork | Uploads a new local file if needed, applies the chosen settings, and requests display of that item |
| **Panel preview** on the right | Inspect the selected artwork | Shows the selected image/GIF with browser brightness and rotation; it is not a camera feed from the panel |
| **Brightness** slider | Choose a percentage | Changes the browser preview immediately; send or apply settings to update the physical panel |
| **Rotation** menu | Choose 0°, 90°, 180°, or 270° | Rotates the preview clockwise; send or apply settings to update the panel |
| **Color order** menu | Keep **RGB · standard**, or use **BGR · swap red / blue** if a physical test requires it | Changes the setting sent to the panel; the current browser preview does not simulate the BGR swap |
| **Apply settings** | Save brightness, rotation, and color order | Applies these settings to the artwork currently running on the panel; it does not upload or select a new image |
| **ON YOUR PANEL** | Read the displayed filename or clear/error state | Reports the Pi application's selected display state, rather than independent proof that every LED is working |
| **Clear display** | Blank the panel | Saves a blank display state while retaining the collection; power remains connected |

## First upload: step by step

1. **Choose a file.** Use a 64×64 PNG for a still image or a 64×64 GIF for animation. PNG, GIF, WebP, and JPEG are accepted, up to the upload limit shown on the page. An MP4 video is not accepted directly.
2. **Set the fit option if needed.** A non-64×64 image requires **Fit other sizes to 64 × 64**. Leave it off for artwork already at the correct size. The Pi validates and converts the file when it is uploaded; the initial local preview is not proof that validation will pass.
3. **Check the preview.** Confirm that the correct file is selected. A GIF plays in the preview. Transparency becomes black on the panel after conversion.
4. **Choose display settings.** Start at 20% brightness, use the required rotation, and keep RGB unless the physical color test shows red/blue need swapping. The 80% screenshot value is an example, not a new default or a power recommendation.
5. **Click the green button.** For a new file it reads **Upload & show on panel**. The Pi stores the artwork, adds it to the collection, applies the chosen settings, and selects it for playback. For an already saved item, it reads **Show on panel**.
6. **Check the result.** Look for the success/error message and the **ON YOUR PANEL** filename, then look at the physical panel. A browser preview can work even when power, wiring, or the display driver has a problem.

The panel continues showing its previous item while you merely browse or select another image. If it starts from a saved Clear state, it can remain blank until you click the green button.

## Preview versus the physical panel

There are two different choices to keep track of: **selected in the browser** and **currently selected on the Pi**.

| Action | Browser selection/preview | Physical display request |
| --- | --- | --- |
| Choose another file or gallery item | Changes | Keeps playing the current item |
| Move brightness or change rotation | Updates locally | Waits for **Apply settings** or the green button |
| Click **Apply settings** | Keeps your pending selection | Updates settings for the current panel item |
| Click **Show on panel** | Keeps the chosen item | Selects that item and applies settings |
| Click the small **×** | Removes the selection | Leaves current playback running |
| Click **Clear display** | May still show the selected preview | Requests blank output and saves that state |

For example, if image A is on the LEDs and you select image B, the large preview shows B while the panel continues playing A. **Apply settings** changes A's display settings; **Show on panel** switches the display to B. The **ON YOUR PANEL** area helps distinguish those states.

The preview is an approximation. Real LED colors, perceived brightness, viewing angle, power quality, and camera recordings can look different. Check BGR using the physical red/green/blue test, not the browser image.

## Reuse artwork from Your collection

Scroll below the part shown in the screenshot to find **Your collection**.

1. Click a saved artwork tile. This selects it and updates the preview.
2. Adjust brightness/rotation if desired.
3. Click **Show on panel** to display it again.

A **SELECTED ON PI** label marks the collection item selected by the application for display. Selecting another tile does not immediately replace it. The label is application state, not camera feedback. The counter beside **Your collection** shows how many stored items are available. There is no gallery-delete control in this version; the file-strip × is not a delete button.

Uploads, settings, and the selected panel item are stored on the Pi under the app's `data/` directory. Restarting restores the selected artwork or the saved Clear state. Keep that private runtime directory out of Git.

## Blank the panel and show artwork again

Click **Clear display** to blank the LEDs. The collection is kept, and the browser can still preview a selected image. To resume, select an item if necessary and click **Show on panel**. Clear does not cut electrical power, stop the server, or delete your uploads.

At **0% brightness**, an item can still be selected and animating while its pixels appear black. Raise brightness and apply it before treating a black panel as a lost upload.

## Connection and error messages

The status badge is near the top of the full page, above the cropped area visible in this screenshot. The page polls the Pi periodically, so status updates can take a few seconds.

| Message | Meaning and next step |
| --- | --- |
| **Panel ready** | The driver initialized; select and send an item, then confirm physical output |
| **Panel starting** | Driver initialization is in progress; wait briefly |
| **Preview mode** | The app was launched with `--mock`; it will not drive a physical panel |
| **Panel unavailable** | Driver initialization/output reported an error; read the error banner and Pi logs |
| **Pi disconnected** | The browser cannot reach the server; check the app/service, network, or SSH tunnel |
| Upload validation error | Check size, dimensions, format, and the fit option; see [documented media limits](pixelpanel.md) |

While the green button reads **Sending…**, allow the request to finish. A saved upload may still appear in the gallery if a later display operation fails. Fix the hardware/server issue and select the stored item again instead of repeatedly uploading copies.

## Keep playback running

Closing the browser tab does not itself stop the Python display worker. Keeping playback after closing SSH requires the app to remain running, normally through [the PixelPanel systemd service](services.md). Stopping the app or shutting down the Pi stops active refresh. Run only one display owner at a time: stop Spotify before starting PixelPanel.

## What the buttons do behind the scenes

The browser makes local requests to the Pi: new artwork is validated and stored, settings are saved, and a single display worker sends decoded RGB frames to PioMatter. The preview is rendered in the browser; the physical panel is driven by the Pi process. No Spotify credentials are involved in this upload page, and artwork is stored locally on the Pi rather than sent to a cloud image service.

This explanation was checked against the packaged HTML, JavaScript, API/controller, and display worker. It documents the current page without adding or changing UI controls.
