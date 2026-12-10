# Hardware, wiring, and the two Bonnet modifications

[Back to README](../README.md) · [Step-by-step photo wiring guide](wiring.md) · [Test the completed wiring](display-test.md)

## Bill of materials

| Qty | Item | Use and identification |
| --- | --- | --- |
| 1 | Raspberry Pi 5 | Main computer; photograph confirms Pi 5. Memory size not recorded. |
| 1 | Adafruit RGB Matrix Bonnet for Raspberry Pi | Standard HUB75 Bonnet, product 3211; photographed front and back. |
| 1 | 64×64 HUB75 RGB matrix | Waveshare RGB Full-Color LED Matrix Panel, 2.5 mm pitch, 64×64 pixels, identified by the builder from the Amazon product listing. Manufacturer reference: RGB-Matrix-P2.5-64x64 / SKU 23708; the exact shipped revision is not recorded. See [PCB-marking note](wiring.md#step-8--plug-in-the-panel-power-connector). |
| 1 | 16-conductor HUB75 ribbon cable | Bonnet output to panel **IN**, supplied with many panels. |
| 1 | Panel power harness | Red +5 V and black GND; verify connector polarity on the actual board. |
| 1 | microSD card | Raspberry Pi OS and programs; recorded system had an approximately 32 GB card. |
| 1 | Pi 5-compatible USB-C power supply and cable | Pi power. The builder uses an Anker wall charger; its exact output rating was not recorded. A supply meeting the Pi 5 power specification is the reproducible choice. |
| 1 | Regulated 5 V panel power supply (recommended upgrade) | The referenced Waveshare P2.5/P3 specifications list 4 A; higher current capacity at the same correct voltage is acceptable. Confirm the panel specification. |
| 1 | Suitable DC plug/cable for Bonnet input | Male barrel pigtail soldered onto the holder; match the Bonnet jack specification, verify center-positive output, and use an adequate wire/current rating. |
| 1 | Short insulated jumper wire | Shown in an earlier photo, but the builder did not use it in the final configuration; optional only for a matching driver configuration. |
| As needed | Solder, soldering iron, flux, cutters, multimeter | Configure Address E; check continuity and voltage with power removed when measuring resistance. |
| Optional | USB flash drive | Used to move project folders onto the Pi. |
| Recommended | Active cooling, standoffs, nonconductive mounting, enclosure | Keep the Pi ventilated and exposed boards away from loose screws or metal surfaces. |
| Actual build | Four-AA holder, four Amazon Basics AA NiMH rechargeable cells (1.2 V, 2000 mAh each), DC pigtail, heat-shrink | Powers the Bonnet/panel; 4.8 V nominal series pack, builder-reported current reading 4.29 V. Measurement load conditions, current capability, regulation, and runtime are not established. |

The builder's Amazon listing identifies the Waveshare P2.5 model. Its manufacturer specifications list 160×160 mm, 64×64 pixels, 1/32 scan, and 5 V / up to 4 A. The rear PCB has P3 markings; those are documented as visible board text and do not by themselves override the supplied product identification. Match the scan type and connector pinout as well as pixel count. Different 64×64 panels can use different drivers or address conventions. [Waveshare specifications](https://docs.waveshare.com/RGB-Matrix-Px-64x64).

## Why the Bonnet was needed

A HUB75 panel needs several color, row-address, clock, latch, and output-enable signals. The Bonnet routes those signals from the Pi header to one ribbon connector and provides logic-level buffering between Pi GPIO and the matrix. It also makes panel power connections more practical. Without an equivalent interface, these signals, buffering, and connectors would need to be wired separately.

The Bonnet does not convert a USB image into a picture by itself. Software running on the Pi still prepares pixels and drives refresh timing.  [Adafruit Bonnet overview](https://learn.adafruit.com/adafruit-rgb-matrix-bonnet-for-raspberry-pi/overview).

## Address E: why solder the pads on the back?

![Address E selector on the underside of the actual Bonnet](photos/bonnet-address-e.png)

The underside has a three-pad selector labeled **8 – E – 16**. The center pad routes Address E; the outer labels refer to alternate **HUB75 connector pin positions**. They are not GPIO8/GPIO16.

For a conventional 1/32-scan 64×64 matrix, five address bits select 32 row pairs. A–D alone can select only 16. The E connection completes that fifth address signal, so leaving it disconnected can give missing, repeated, or incorrectly addressed rows. Software must also request five address lines: PixelPanel sets `n_addr_lines=5`.

Bridge the center E pad to **exactly one** outer pad required by the panel datasheet. Adafruit panels use E-to-8; some other panels need E-to-16. The builder confirmed the center-to-8 bridge shown in the photo, leaving the 16 side open. That is the working selection for this panel; check a different panel's datasheet before copying it. Do not bridge all three pads. [Adafruit selector instructions](https://learn.adafruit.com/adafruit-rgb-matrix-bonnet-for-raspberry-pi/matrix-setup).

The Pi-side signal is BCM GPIO24. That is physical header pin 18, which is separate from BCM GPIO18 in the next section.

## GPIO4 to GPIO18: the yellow wire

![Bonnet front showing the yellow jumper wire](photos/bonnet-front.png)

**Use BCM GPIO labels, not physical header numbers.**

| Signal | BCM GPIO | Physical Pi header pin | Meaning |
| --- | --- | --- | --- |
| Original output-enable route | GPIO4 | 7 | Bonnet OE connection |
| Alternate timed OE route | GPIO18 | 12 | Used by the traditional PWM/quality configuration |
| Address E | GPIO24 | 18 | Fifth row-address bit; separate solder selector |
| Power pin, not GPIO4 | — | 4 | +5 V: never use for the GPIO4–GPIO18 bridge |

The traditional `rpi-rgb-led-matrix` quality configuration uses the GPIO18 timing output for output-enable. The short wire joins it to the Bonnet's GPIO4 OE route. With a matching `adafruit-hat-pwm` configuration, hardware-timed blanking can improve timing consistency. This modification concerns OE timing, not the E row-address signal. See [driver wiring](https://github.com/hzeller/rpi-rgb-led-matrix/blob/master/wiring.md).

**What the builder confirmed:** this wire was not used in the final working setup, despite its presence in the earlier photo. The recorded successful Spotify command used `adafruit-hat` plus `--no-hardware-pulse`, which does not establish that the PWM bridge was needed for that run. PixelPanel uses PioMatter's `AdafruitMatrixBonnet` pinout. The Pi 5 PioMatter instructions do not make the traditional quality modification a universal requirement. There is no measured flicker fix to attribute to this unused modification. It is included only to explain why older instructions show it.

Keep the documented working driver configuration for this build. Do not change mappings or drive both bridged GPIOs independently without checking that driver's current pin assignments. Older Pi audio/PWM advice also does not automatically describe the Pi 5's RP1 behavior.

## Signal routing reference

The Bonnet handles this mapping internally. Do not wire these signals individually when using the correctly seated Bonnet. Physical pin numbers refer to the Pi's 40-pin header.

| Panel signal | BCM GPIO | Physical Pi pin |
| --- | --- | --- |
| R1 / G1 / B1 | 5 / 13 / 6 | 29 / 33 / 31 |
| R2 / G2 / B2 | 12 / 16 / 23 | 32 / 36 / 16 |
| A / B / C | 22 / 26 / 27 | 15 / 37 / 13 |
| D / E | 20 / 24 | 38 / 18 |
| Clock / Latch | 17 / 21 | 11 / 40 |
| OE, working standard mapping | 4 | 7 |

This is the standard Adafruit mapping, not the driver's default “regular” adapter mapping. [Upstream mapping table](https://github.com/hzeller/rpi-rgb-led-matrix/blob/master/wiring.md#alternative-hardware-mappings).

## Assemble one panel

[Open the numbered photo walkthrough](wiring.md) for close-ups of each connector and power step.

1. Shut down the Pi, unplug USB-C power, and unplug panel power. Make solder changes only while everything is disconnected. Check for unintended solder bridges.
2. Fit the Bonnet squarely over all 40 GPIO header pins. Avoid an offset of one row or column.
3. Connect the Bonnet's HUB75 connector to the panel's **IN** connector, using the keyed ribbon orientation and board pin labels. OUT is for the next panel.
4. Connect the panel harness to its +5 V/GND socket. Attach the other end to the matching Bonnet terminal polarity. Read the silkscreen; wire color alone is not proof.
5. With sources still off/disconnected, prepare the panel supply connection to the Bonnet input. A regulated 5 V source is the recommended stationary arrangement; the actual build uses the rechargeable AA holder below. The harness carries panel power; the ribbon carries display signals and common reference.
6. Double-check the unpowered wiring. Connect the Pi's suitable USB-C supply **first**, then energize the Bonnet/panel supply. This follows [Adafruit's Pi 5 power sequence](https://learn.adafruit.com/rgb-matrix-panels-with-raspberry-pi-5/wiring) and helps avoid the Pi starting through the Bonnet's limited backpower path. Start with a low-brightness color test.

Never apply 12 V to a 5 V panel. Never try to run the panel's full current through a GPIO signal pin or the Pi's USB port. A brightness setting reduces average light output but is not a substitute for correctly rated wiring and a supply.

![Actual assembled rear view with the Pi, Bonnet, ribbon, and power harness](photos/assembled-rear.png)

The photograph records a temporary bench arrangement. Mount boards on insulated standoffs and remove loose metal hardware before regular use. The panel's multiple rear PCB sections do not prove that multiple separately purchased 64×64 panels were used.

## Actual power arrangement and recommended improvements

The holder-to-male-barrel adapter was soldered by the builder. On this specific pigtail, holder red joined pigtail black and holder black joined pigtail red to obtain **center-positive** output. [See the soldered adapter, photos, contact mapping, and DC-voltmeter check](battery-adapter.md). This color exception applies to that pigtail, not the Bonnet-to-panel harness.

| USB-C power arrangement | Four-AA prototype |
| :---: | :---: |
| <img src="photos/usb-c-power.png" width="300" alt="USB charger and USB-C cable"> | <img src="photos/battery-prototype.png" width="300" alt="Four rechargeable AA cells in a holder with DC pigtail"> |

Four Amazon Basics AA NiMH cells, each rated 1.2 V / 2000 mAh, are nominally 4.8 V in series. The builder reported a current pack reading of 4.29 V; whether the panel was connected during that measurement was not stated. Their actual output changes with charge and load; the photograph does not show a regulator. The builder confirmed this holder powers the Bonnet and panel, while the Anker wall charger powers the Pi. This demonstrates the observed build arrangement, not regulated 5 V output or a measured runtime guarantee. Do not substitute four alkaline cells or assume all four-cell packs have the same voltage. A portable version needs measured voltage/current, suitable regulation, wiring, protection, and a runtime test.

A future stationary revision should use regulated panel power; a battery bank or another suitable battery system for the Pi is also planned. A correctly powered, ventilated panel can run continuously, but no fixed safe runtime or battery duration was established in this project. Check temperature, voltage stability, connector heating, and the manufacturer's operating limits.
