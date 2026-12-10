# Battery holder to center-positive barrel plug

[README](../README.md) · [Hardware](hardware.md) · [Photo wiring steps](wiring.md)

The builder soldered a **male DC barrel pigtail** onto the four-AA battery holder to plug into the Bonnet's **5V IN** jack. On this particular pigtail, the wire colors had to be crossed to obtain a center-positive output: **battery red to pigtail black**, and **battery black to pigtail red**.

This records the actual adapter build. It is **not** a general instruction to reverse every red/black cable. The required electrical result is always **battery positive to the plug's inner contact, battery negative to its outer sleeve**. Identify the contacts on your own cable with a meter before soldering.

## Confirmed battery details and reading

| Item | Builder-confirmed detail |
| --- | --- |
| Brand and size | Amazon Basics AA rechargeable cells |
| Chemistry | NiMH |
| Number of cells | Four in the pictured series holder |
| Rating on each cell | 1.2 V, 2000 mAh |
| Nominal series-pack voltage | 4 × 1.2 V = 4.8 V |
| Current meter reading reported by the builder | **4.29 V** |
| Measurement conditions | Whether the panel was connected/operating was not specified |

The 4.29 V value is a later reading supplied directly by the builder, not a transcription of the small meter photograph. It is a snapshot of the pack at that time, not its regulated output specification. A 2000 mAh label describes each cell's rated charge capacity; it is not a 2000 mA maximum-current specification or a measured panel runtime.

## The soldered adapter

<img src="photos/battery-barrel-splices.png" width="350" alt="Four-AA holder connected to a male barrel pigtail through separately insulated crossed-color solder joints">

The heat-shrink-covered joins are between the holder leads and the pigtail leads. The wires change color across each join, while their electrical positive/negative roles are preserved. Re-label the pigtail after assembly so a later repair is not made by matching colors alone.

## Why matching red to red was wrong for this pigtail

A barrel plug has two contacts: the **inside/center contact** and the **outer metal sleeve**. Wire insulation colors are conventions, not a guarantee of which contact they reach. The builder's pigtail needed the opposite color pairing from the holder to make the inside contact positive.

| Battery-holder lead | Lead joined on this particular pigtail | Required plug contact |
| --- | --- | --- |
| Red, confirmed battery positive | Black pigtail lead | Inside/center: **positive** |
| Black, confirmed battery negative | Red pigtail lead | Outside sleeve: **negative** |

For a different pigtail, its red wire may already reach the center. In that case the correct joins can be red-to-red and black-to-black. **Use measured continuity and polarity, not the table's colors, to decide.** Do not connect the holder's own positive and negative wires together; the table describes two separate joins between two cables.

## Step 1 — Identify both cables while unpowered

1. Remove all cells from the holder. Disconnect the barrel plug from the Bonnet and disconnect the Pi/panel supplies.
2. Identify the holder's actual positive and negative terminals/leads. Inspect its markings and wiring rather than assuming wire colors are proof.
3. With the pigtail isolated and unpowered, use continuity/resistance mode to find which loose wire reaches the plug's inside contact. Mark that lead **CENTER +**.
4. Find the lead reaching the outer sleeve and mark it **SLEEVE −**. Check that the two contacts are not shorted together.

Do not use resistance/continuity mode on a powered battery pack. Check the actual plug size, contact fit, and cable current rating against the Bonnet and expected load. A plug that looks similar but fits loosely is not sufficient.

## Step 2 — Solder and insulate the separate joins

With the cells still removed, slide appropriately sized heat-shrink tubing onto the wires before making the joints. Solder the holder's positive lead to the pigtail lead you identified as the center contact, and solder the holder's negative lead to the sleeve lead.

In the photographed build that produced the crossed-color connections in the table. Insulate each joint individually, leave no exposed strands, and add strain relief so pulling the cable does not load a solder joint. Keep the two conductors separated; offset/stagger the splices where practical. Allow the joints to cool, then check continuity to the intended plug contacts and check for a short between them before reinstalling cells.

This changes the **adapter wiring**, not the cell orientation in the holder. Do not reverse individual cells to compensate for a wrongly wired pigtail.

## Step 3 — Verify center-positive output with DC volts

<img src="photos/battery-polarity-meter.png" width="350" alt="Builder's multimeter polarity check beside the four-AA holder and barrel pigtail">

The supplied photograph documents a meter check. The builder later reported a current reading of **4.29 V** and confirmed the cell specifications above. That report does not establish the photograph's exact display value or probe placement; use the explicit procedure below on the finished adapter.

1. Keep the barrel plug **disconnected from the Bonnet** and any load. Reinstall the correctly oriented cells.
2. Put the meter's black lead in **COM** and its red lead in the **V/Ω** input. Choose **DC volts**, with a range appropriate for the pack. Do not put the meter in current/amps mode across the pack.
3. Touch the **black probe to the outside metal sleeve** and the **red probe to the inside/center contact**. Keep the tips from bridging the two contacts.
4. A **positive voltage reading** confirms center-positive polarity with those probe positions. A minus sign means the polarity is opposite, assuming the probes are on the stated contacts.
5. If it is wrong, remove the cells and correct the cable connections before measuring again. Never solder or change the joins with the cells installed.

| Red meter probe | Black meter probe | Display sign | Interpretation |
| --- | --- | --- | --- |
| Center contact | Outer sleeve | Positive | Center-positive polarity |
| Center contact | Outer sleeve | Negative | Center-negative polarity; correct the adapter before use |

This verifies the sign only. The **voltage magnitude** must also be suitable for the Bonnet/panel, and the pack must support the load. A positive reading such as +6 V would still not be a regulated 5 V source. Do not plug in a pack simply because the polarity is now correct.

## Step 4 — Check voltage and connect only a suitable supply

This build uses four Amazon Basics AA **NiMH rechargeable cells, each labeled 1.2 V and 2000 mAh**, giving **4.8 V nominal** in series. The builder's current measured reading is **4.29 V**. Whether that reading was taken under panel load was not stated; loaded voltage/current and runtime still need measurement. Verify your own cells and output rather than treating this single reading as a guarantee.

The reported **4.29 V is below the panel's specified 5 V supply level**, so it should not be presented as proof of a compliant 5 V supply even if the prototype lights up.

The matrix is a **5 V device**. Use a regulated 5 V supply with adequate current capacity as the reproducible stationary arrangement, or a properly regulated battery system for a portable revision. Crossing the pigtail wires changes polarity only: it does **not** reduce voltage, regulate it, or increase available current. Do not rely on the Bonnet's protection circuitry to make an unsuitable pack suitable.

After confirming polarity, voltage suitability, and wiring, follow the [complete wiring and power sequence](wiring.md): Pi USB-C power first, then the appropriate source at the Bonnet's 5V IN jack. The Bonnet-to-panel harness remains **red to panel +5V and black to panel GND**. The pigtail color exception is not a reason to reverse those panel terminals.

## Record in the project log

The builder confirmed soldering the male plug onto the holder and crossing the cable colors to obtain center-positive output. The builder also confirmed Amazon Basics AA NiMH cells rated 1.2 V / 2000 mAh each and reported a current 4.29 V reading. Record no-load and loaded measurements separately when available; the conditions for the reported reading and a runtime result remain unspecified. Neither should be inferred from a nominal label or the photograph.

## Resources

- [Adafruit Bonnet pinouts and power notes](https://learn.adafruit.com/adafruit-rgb-matrix-bonnet-for-raspberry-pi/pinouts)
- [Adafruit Bonnet product information](https://www.adafruit.com/product/3211)
- [Adafruit Pi 5 wiring and power order](https://learn.adafruit.com/rgb-matrix-panels-with-raspberry-pi-5/wiring)
- [Waveshare 64×64 matrix specifications](https://docs.waveshare.com/RGB-Matrix-Px-64x64)
