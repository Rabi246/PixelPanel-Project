# Step-by-step wiring with build photos

[README](../README.md) · [Hardware and Address E](hardware.md) · [Software setup](setup.md)

This walkthrough identifies the actual connectors used for one Pi 5, one RGB Matrix Bonnet, and one 64×64 HUB75 display. Read each step before connecting anything. The photos are reference views from the bench, not an instruction to handle or move boards while powered.

**Disconnect both power sources before assembly:** unplug the Pi USB-C supply and disconnect the battery pack or panel supply. Also unplug other cables that could power the Pi. Complete all soldering and connector work while unpowered. When ready to turn on, connect Pi USB-C power first, then the Bonnet/panel supply. [Adafruit's Pi 5 wiring reference](https://learn.adafruit.com/rgb-matrix-panels-with-raspberry-pi-5/wiring).

> The yellow GPIO4–GPIO18 wire appears throughout these photos. The builder confirmed it was not used in the final working configuration. It is not an additional wiring step for this guide. Use the documented standard Adafruit mapping; see [the optional wire explanation](hardware.md#gpio4-to-gpio18-the-yellow-wire).

## Connection checklist

| From | To | Carries |
| --- | --- | --- |
| Pi 40-pin GPIO header | Bonnet underside socket | Display signals, reference ground, board interface |
| Bonnet HUB75 connector | Matrix connector labeled **IN** | RGB data, row address, clock, latch, OE |
| Bonnet terminal **+** | Panel power **+5V** | Panel supply positive, red in this harness |
| Bonnet terminal **−** | Panel power **GND** | Panel supply return, black in this harness |
| Panel supply / actual AA pigtail | Bonnet **5V IN** DC jack | Power for Bonnet/panel power path |
| Anker wall charger USB-C cable | Pi USB-C power socket | Pi power, independent of the panel supply cable |
| Prepared microSD card | Pi underside microSD slot | Operating system and project files |

This is connector-level guidance. The Bonnet already routes the individual GPIO signals, so no separate hand-wiring of all HUB75 signal pins is necessary.

## Step 1 — Prepare the microSD card

Install Raspberry Pi OS 64-bit and configure SSH as described in [Pi setup](setup.md). With the Pi unpowered, insert the prepared card in the underside microSD slot. The photo identifies its position; the handwritten marking on this particular card is not a required card type or configuration.

<img src="photos/wiring-microsd-slot.png" width="760" alt="Underside of Raspberry Pi 5 showing the microSD card slot near the board edge">

## Step 2 — Set Address E before fitting the Bonnet

The working panel uses **center E to 8**, leaving the **16** side unbridged. This is the small solder selector on the underside of the Bonnet, not two adjacent Pi GPIO header pins. Inspect the joint and check for accidental bridges with all power removed.

<img src="photos/bonnet-address-e.png" width="420" alt="Underside of Bonnet showing the Address E solder selector">

The fifth address line is needed for this 1/32-scan 64×64 configuration. PixelPanel requests `n_addr_lines=5`. See [the full E explanation](hardware.md#address-e-why-solder-the-pads-on-the-back) before adapting a different panel.

## Step 3 — Align and fit the Bonnet to the Pi

Line up the Bonnet's underside female socket with **both rows of the Pi's 40-pin GPIO header**. Press evenly, without bending pins. Check both ends for an offset row or column and ensure the connector is properly seated. The side-view photo helps identify the connector; do not reproduce an incompletely seated connector or use a photographed gap as an insertion-depth measurement.

<img src="photos/wiring-bonnet-header.png" width="760" alt="Side view identifying the Bonnet socket above the Pi 40-pin GPIO header">

Use insulated standoffs or another suitable mounting arrangement. The photographed assembly rests on a bench or panel frame during demonstration; exposed Pi solder joints should not rest directly on another circuit board or conductive hardware.

## Step 4 — Identify the power harness

The heavy red/black cable is the **panel power harness**, separate from the flat signal ribbon. This harness has branching leads and two white connectors. The branches distribute the same supply; they are not a way to combine separate power sources.

<img src="photos/wiring-power-harness.png" width="420" alt="Red and black matrix power harness ending in two white panel power plugs">

Use the input sockets specified for your actual panel. If a branch is unused, secure it away from exposed contacts. Do not assume the number of plugs tells you the number of panels or that every similar connector has the same polarity.

## Step 5 — Connect the harness to the Bonnet terminals

With the battery/supply disconnected, attach the harness's positive lead to the Bonnet terminal marked **+**, and its return lead to **−**. In the pictured harness, red is positive and black is ground. Read the board markings and check continuity/polarity rather than relying on color alone. Tighten the terminal screws so the fork terminals are held firmly, with no loose strands or exposed conductor touching an adjacent terminal.

<img src="photos/wiring-bonnet-terminals.png" width="760" alt="Close-up showing red and black panel power leads attached to Bonnet positive and negative terminals">

The black DC jack labeled **5V IN** is the panel-supply input used later. The two screw terminals feed the panel harness; they are not data connections. The yellow wire visible beside them is the optional modification discussed above.

## Step 6 — Connect the ribbon to the Bonnet HUB75 socket

Find the flat **16-conductor ribbon cable** and its keyed 2×8 connector. Align it with the Bonnet's shrouded HUB75 socket and press straight in. Check the key/notch and actual pin-1 markings. The red stripe identifies one cable edge; a photo's left/right orientation alone is not a universal pinout.

<img src="photos/wiring-ribbon-orientation.png" width="420" alt="Ribbon cable held above the Bonnet to show its connector and red edge stripe">

<img src="photos/wiring-bonnet-hub75.png" width="760" alt="Close-up of the ribbon cable connector inserted in the Bonnet HUB75 socket">

Do not force a reversed connector. A connector must engage all pins evenly rather than hang over one end of the socket.

## Step 7 — Connect the other ribbon end to panel IN

On the panel rear, identify the connector labeled **IN**. Connect the other end of the same ribbon there. The photo shows the cable in IN while the **OUT** connector remains empty. OUT is reserved for a downstream panel when expanding the display.

<img src="photos/wiring-panel-input.png" width="760" alt="Ribbon routed from Bonnet to the matrix input connector, with the panel output connector left empty">

Follow the panel's own IN label and connector key. Do not copy ribbon folds as a routing requirement; leave a relaxed bend and avoid pulling on the socket. For this one-panel build, no second signal ribbon is required.

## Step 8 — Plug in the panel power connector

Align the keyed white power plug with the panel's power header. Verify that the harness's red conductors land on **+5V** and the black conductors land on **GND**, as marked on this actual board. Insert the plug fully without forcing it. This is a separate connection from the adjacent HUB75 OUT socket.

<img src="photos/wiring-panel-power.png" width="760" alt="White power plug inserted in the panel header beside the printed +5V and GND labels">

**Product identification:** the builder identified this display from the Amazon listing titled **Waveshare RGB Full-Color LED Matrix Panel, 2.5mm Pitch, 64×64 Pixels**. This is the product used in the bill of materials. The photo also shows rear-board text `P3-64x64_2012-20B-1.2` and a label beginning `P3-HS`; these are retained as PCB-marking observations, not proof that the retail product is P3. The exact reason for the marking difference and the shipped revision are unverified. Follow the product documentation and connector labels; the working software settings remain 64×64 and five address lines.

## Step 9 — Inspect the complete unpowered assembly

Check the header seating, E-to-8 solder bridge, ribbon at both ends, terminal polarity, and panel power connector. Confirm no loose screws or wires can short either board. Fit supports so the Pi cannot slide onto the panel electronics.

The two power paths are deliberately separate: **USB-C powers the Pi**, while the **Bonnet DC input and panel harness power the matrix**. The micro-HDMI and camera/display sockets are not used for panel power or HUB75 output.

## Step 10 — Power the Pi through USB-C

Once assembly and inspection are complete, connect the USB-C cable from the Pi's suitable wall charger to the **Pi USB-C power socket** shown here. Do not fit or reseat the Bonnet after connecting power. The photograph identifies the socket; perform the connector assembly in Steps 1–9 with power removed.

<img src="photos/wiring-pi-usbc.png" width="760" alt="Yellow USB-C power cable inserted into the Raspberry Pi USB-C socket near its micro-HDMI connectors">

The actual build uses an Anker wall charger. Its exact model and output rating have not been recorded. Use a supply suitable for Pi 5; if substituting a battery bank, verify sustained output and USB-C behavior rather than capacity alone.

## Step 11 — Energize the Bonnet/panel supply

Before connecting the pictured battery adapter, follow the [soldering and center-positive verification guide](battery-adapter.md). The builder crossed the holder/pigtail wire colors on that adapter; do not generalize that color mapping to another cable. Confirm voltage suitability as well as polarity.

After the Pi USB-C source is connected, connect the panel source to the Bonnet's **5V IN** barrel jack with the correct connector and polarity. The actual photo shows the four-AA rechargeable NiMH holder and DC pigtail. No additional panel power connection to a Pi GPIO power pin is needed.

<img src="photos/wiring-complete-power.png" width="420" alt="Complete bench power arrangement with USB-C cable powering the Pi and AA battery pigtail connected to the Bonnet DC input">

The AA arrangement is the observed build, not a regulated 5 V specification. The four Amazon Basics AA NiMH cells are rated 1.2 V / 2000 mAh each and give 4.8 V nominal in series. The builder reported a current reading of 4.29 V, with load conditions unspecified; pack voltage changes with charge and load. A regulated 5 V supply sized for the actual panel is the recommended stationary upgrade. Higher brightness increases load and shortens battery runtime; no battery-runtime measurement has been established.

## Step 12 — Check software output

Start with the [screen/wiring diagnostic](display-test.md), which recreates the photographed red border, green circle, and blue diagonal. It includes a terminal command, expected-result photo, and symptom checks. Use low brightness and stop the test before starting PixelPanel or Spotify. The standalone player's [quadrant RGB test](pixelpanel.md#standalone-gif-player-the-original-holo-workflow) is an additional check.

If the matrix stays blank, first check its separate power source, IN connector, E selection, driver status, and whether another app owns the display. Follow [troubleshooting](troubleshooting.md) rather than moving powered connectors. A blank startup before selecting an image can also be normal.

The two wide still photos containing laptop screens remain outside the public photo set. Sanitized video GIFs now appear in the [PixelPanel](pixelpanel.md) and [Spotify](spotify.md) guides, with browser/account areas masked. The connection close-ups above preserve the wiring instructions without publishing the unmasked screens.

## Disconnecting and changing wiring

Stop the display application and shut down the Pi cleanly. Disconnect panel power and Pi USB-C power before unplugging the Bonnet or changing any signal/power cable. The matrix's Clear control blanks LEDs but does not electrically isolate the hardware.
