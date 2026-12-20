# Can the collar PCB route?

**December 19, 2026 · Placement blocked.** At the [current mechanical coordinates](../mechanical/fit.json), MAX-M10S solder lands enter both antenna windows. The 915 MHz feed passes directly over the receiver's TXD land on the other face. No translation or rotation clears both windows with the current receiver allowance, even with every other component removed. This is a placement failure before routing. The finished Ø31.9 × 8.0 mm goal remains open.

![Scaled top view and projected bottom view showing the QFN, GNSS copper, recommended paste, first-row vias and antenna conflicts](pcb-feasibility.svg)

The plans share XY coordinates. The faint 915 trace and L1 chip on the right show opposing components. Red on the left marks complete MCU pads that meet a reservation. Red on the right marks only the intersecting areas. Dashed lines show the copper setback, MCU spacing, receiver keepout, projected MCU, proposed stencil and original microphone box. The green dots are a possible subset of via sites. The 5 mm scales refer to the board geometry.

## What fails and what can change

1. **Keep the case and change the receiver arrangement first.** A smaller integrated GNSS receiver is the cleanest geometric option if JLC can source it. [MIA-M10Q-00B](https://jlcpcb.com/partdetail/C6990279) is 4.5 × 4.5 × 1.0 mm but showed zero assembly stock in the [screen](parts.md). A 6 × 6 mm *trial allocation* centered at (−7, 2) clears the bores and both antenna windows. Its actual lands, support parts, ground, RF isolation and availability still need checks. A bare receiver chip also needs its clock, power and front end.
2. **If retaining MAX, change the RF geometry.** Keeping the battery aperture, GPS window and board fixed, moving just the north edge of the 915 window south by 0.40 mm still fails for every rotation with the recommended paste. This removes 4.0 mm² from that specific 10 mm wide strip. At 0° the necessary retreat exceeds 1.578 mm and at ±90° it exceeds 0.617 mm. These are lower bounds with other components removed. They do not apply to arbitrary window shapes or a different stencil.
3. **A concrete geometry to retest** places MAX at (−7.05, 0.70) rotated −90° in this drawing and moves the 915 boundary to −5.15, giving up 17 mm². The minimum separations are 0.730 mm from copper to a profile cut, 0.177 from paste to a cut, 0.200 from body to revised 915 and 1.050 from body to GPS. The body overlaps 2.31 mm² of the probe reserve. The [shifted-feed simulation](../em/README.md) tests the new boundary in isolation. Move the probes, check the asymmetric tab, rework the launch and ground, then repeat RF and mechanical checks with all parts present. This example only clears the principal planar obstacles. It has little stencil margin and no demonstrated RF performance.
4. **Swapping faces fails independently.** Above the PCB the lid leaves 7.20 − 4.76 = 2.44 mm versus MAX's 2.80 mm allowance, a 0.36 mm deficit. Below, the 3.24 mm cavity allows 0.44 mm over the flat floor. The two antenna windows apply through both faces. A reflected pad array has the same planar obstruction.

## Receiver lands and translation test

Dimensions are in mm. +Y points toward the GPS edge. The [mechanical builder](../mechanical/build_fit.py) defines the Ø29.10 board with two flats, the Ø13.40 cell aperture centered at (6.10, 3.55) and the Ø0.90 trial microphone bore. The [antenna windows](antennas.md#what-fits-in-the-model) reserve 10 × 10 for LoRa and a rotated 5 × 6 for GPS. The substrate has 514.04 mm² after cuts, 384.04 after both windows, and about **359.71 mm² per face** after a further 0.20 copper-to-profile setback. These numbers precede the component, support and routing demands.

[u-blox UBX-20053088 R05, pp. 80–83, Figs. 30–31 and Tables 44–45](https://content.u-blox.com/sites/default/files/MAX-M10S_IntegrationManual_UBX-20053088.pdf#page=80) gives a centered 11.1 × 10.1 keepout. The two nine-pad rows have 1.10 pitch, 0.80 width (0.70 at both ends), 1.80 length and centers at ±4.75. Copper and mask openings coincide. T-shaped paste extends to ±6.25, with 0.90 stems and 1.40 heads. Obtain stencil review for the suggested 150 µm thickness and mixed small parts. Paste extension is a process recommendation. The nominal placement fails on copper alone.

| Projected bottom pattern at (−6.95, 1.85) | Intrusion into 915 | Intrusion into GPS | Min. to outside / cell cut |
| --- | --- | --- | --- |
| Copper | Pads 1–3, 0.7525 mm² | Pads 16–17, 0.00786 mm² | 0.652 / 1.874 |
| Paste | Pads 1–3, 2.0425 mm² | Pads 16–18, 0.6798 mm² | 0.320 / 1.996 |

The lower land edges reach Y = −3.80, 0.35 into the 915 region. Paste reaches −4.40, 0.95 into it. The [trial meander](lora-em.md) begins at (−3.50, −3.45), inside pad 2 in projection. Different layers avoid a DC short but break the all-layer antenna clearance. GPS land intrusion is small and sensitive to the datum. The [MAX datasheet R08, pp. 9 and 17](https://content.u-blox.com/sites/default/files/MAX-M10S_DataSheet_UBX-20035208.pdf#page=17) shows a variable breakoff tab. The main calculation centers lands on the 11.30 × 9.80 allowance. The search also tests a 0.30 offset along its long axis in both directions and the manufacturer's centered keepout separately. Using only the typical 10.1 × 9.7 body discards both larger allowances and can give a misleading positive result.

**How the exclusion was tested.** The [script](../tools/pcb_feasibility.py) solves for a region of possible centers at each angle. It intersects the board outline translated by the negative of every extreme vertex, with the copper setback applied to lands. It subtracts the area where each individual rectangle would meet either hole or antenna rectangle, using their Minkowski sums with the reflected rectangle. This covers continuous XY translation without treating the spaces between pads as metal. Paste stems lie inside the copper rectangles, so only the heads add constraints. The test omits other parts, ledges and bosses, making a failure stronger.

The angle sweep uses 1° intervals, refining the strip test to 0.25° where needed. It relaxes each obstacle and outline by 0.001 + 8 × half the angular step in radians. Every tested corner lies within 8 mm of its pivot, so this covers the largest possible motion to the interval midpoint plus arc approximation error. The 1024-sided outside circle has under 0.00007 mm radial error. No surviving interval was found with the current body and copper, with the offset body, or with the centered manufacturer keepout and copper. The result is conditional on these rectangular exclusions. A dimensioned asymmetric tab and agreed narrower clearance policy would warrant a new test.

## MCU escape and local parts

[ST DS13105 Rev 12, pp. 51–55 and 137, Fig. 32](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=137) specifies the STM32WLE5CCU6 UFQFPN48. Its maximum body measures 7.10 square. Twelve 0.30 × 0.55 lands per side on 0.50 pitch span 7.30 across opposite rows. The grounded 5.60 square exposed pad sits 0.30 from the inner land edges. Pin 1 is upper left in this trial. The MCU and receiver share (−6.95, 1.85) on opposite faces.

The [JLCPCB spacing table and measurement diagram](https://jlcpcb.com/help/article/minimum-spacing-for-smd-components) recommend 1.00 mm QFN-to-small-chip and 0.15 mm between 0402 parts. The screen offsets the union of maximum body and copper by 1.00. The blocks below are **volume reservations**. Their overlaps identify space that cannot be used as drawn. Actual fitted parts may occupy less. The 0402 column counts one simple array per block, trying four corner anchors and both uniform orientations with assumed 1.45 × 0.65 land envelopes and 0.15 gaps. It ignores other local component demands. A zero only rejects these arrays.

| Reservation | Intersected QFN lands | Closest land gap | Area beyond spacing contour, mm² | 0402 examples |
| --- | --- | ---: | ---: | ---: |
| Match | 23–24 | 0 | 2.56 | 0 |
| RFbias | 39–45 | 0 | 1.30 | 0 |
| Protect | 37 | 0 | 3.31 | 1 |
| Clock | none | 0.25 | 3.75 | 1 |
| Charge | none | 0.75 | 13.05 | 9 |
| Gmatch | none | 2.07 | 10.25 | 6 |

Match reaches 0.055 into the bottom lands, RFbias 0.020 into the top lands. Protect meets the upper right land and overlaps the maximum package outline by 0.005 in Y. Relocate these blocks before assigning bypass capacitors, PA decoupling, RF switch, filter, balun, matching components, crystal and load capacitors. Gmatch alone could accommodate three representative parts before routing. Check each actual pad, via and return.

**Rotation tradeoff.** Straight-line distances from pins 20–23 (RFI_P/N and RFO_LP/HP) to Match and 26–27 (OSC_IN/OUT) to Clock are lower bounds on route lengths.

| Counterclockwise rotation | RF land to Match, min–max | HSE land to Clock, min–max |
| ---: | ---: | ---: |
| 0° | 0–1.08 | 7.00–7.01 |
| 90° | 4.20–5.70 | 5.87–6.34 |
| 180° | 7.17–7.84 | 0.60–1.08 |
| 270° | 5.21–5.75 | 1.89–2.31 |

At 0° move the clock toward pins 26/27 and rebuild the PA and match area around pins 20–25. Rotating the package alone does not bring both groups close. Receiver RF_IN pad 11 is at (−10.25, 6.60), flanked by grounds 10 and 12. Its feed needs a controlled transition to the opposite-side GPS network. The u-blox manual above calls for 5 mm RF separation in its layout guidance, short 50 Ω lines, grounded module-side and adjacent layers, and no signals crossing below the module on those layers. The MCU projects fully inside the receiver. Review shielding, every through-via antipad, shared return and actual RF separation. Measure receiver desensitization. Extra layers alone do not show compliance.

**Via trial.** Use 0.10 trace and 0.10 clearance only for this geometry test. A 0.20 QFN inter-pad gap cannot pass a 0.30 corridor. The 0.30–0.35 MAX gaps leave at most 0.05 extra. A Ø0.45 through via with Ø0.20 drill centered 4.05 from the MCU center along each pad normal leaves 0.175 from the pad edge. Two neighboring sites leave 0.05 between rings, below the test clearance for distinct nets. No open via-in-pad is assumed.

- Of 48 direct sites, the two opposing MAX rows block all 24 on the upper and lower edges with a 0.15 ring-to-pad/paste guard. Clock blocks eight more on the left if its whole reserve is kept clear.
- Sixteen sites remain, of which **nine** can coexist at the tested spacing in one row around the chip. All lie under the MAX projection. These are optimistic geometric sites. Signal vias still disrupt the ground below the receiver. There is no requirement for 48 vias, and outer rows, staggered escapes, local top routing and grounded connections can change the count.

## Port, web and assembly

- [TDK T5848 DS-000479 Rev 1.0, pp. 37 and 39, Figs. 33–35](https://datasheet.lcsc.com/datasheet/pdf/d238399e4bf2efa674db85db7a27f06b.pdf?productCode=C20344623#page=37) places the sound port 0.125 + 0.522/2 + 0.820 + 1.252 − 3.50/2 = **0.708 mm off center**. A centered Ø0.90 board bore misses the nominal Ø0.375 port entirely. Keeping the trial axis (8, −6.70), move the mic center to (7.292, −6.70) with the port toward +X. Allow 3.65 × 2.80 including body tolerance. The dashed box on the drawing is the original location. Leave the bore unpasted.
- The Ø1.025 inner opening of the microphone's ground land leaves 0.0625 radial gap at Ø0.90. At Ø0.60, within TDK's 0.5–1 recommendation, this rises to 0.2125, with only 0.1125 radial allowance to cover the nominal acoustic port. The accelerometer body-to-hole gap grows from 0.10 to 0.25. Confirm registration, acoustic seal, exposed copper, hole-to-land rules and both sensor footprints with the assembler.
- The narrow battery web is 14.55 − √(6.10² + 3.55²) − 6.70 = **0.792 mm**. Two 0.20 setbacks leave 0.392 nominal. A Ø0.45 via cannot sit at the throat. Avoid relying on this neck for current or a return path. At ±0.20 regular routing tolerance, adverse independent edge shifts could consume another 0.40 of substrate. Check structural handling, positional tolerance and depaneling with JLC.
- [JLCPCB fabrication capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) give 0.20 routed-edge and NPTH-to-track clearance, 0.10 pad-to-track, 0.15 different-net SMD pad spacing and 0.20 inner via-hole-to-copper clearance. The trial uses the preferred Ø0.20 drill and Ø0.45 annulus outside diameter. Confirm any filled and capped thermal vias, stencil segmentation and stackup before layout.
- [JLCPCB Standard assembly](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) lists 70 × 70 mm minimum single or panel dimensions and X-ray for hidden joints. This two-sided board needs a reviewed panel and rails. Keep routing tabs away from the narrow web, contacts, antenna edges and lid supports. Verify fiducials, stencil, both reflows, component retention, inspection, programming and cut remnants against the enclosure.

## Reproduce

Use Python with Shapely 2.x. From the project root on the development Mac, the FreeCAD bundle supplies Shapely 2.1.2.

```sh
env PYTHONPATH=/Applications/FreeCAD.app/Contents/Resources/lib/python3.11/site-packages /opt/homebrew/bin/python3.11 -B tools/pcb_feasibility.py
```

This regenerates the [scaled SVG](pcb-feasibility.svg), prints dimensions and checks the exclusion sweeps. Geometry inputs are [fit.json](../mechanical/fit.json), the flat and bore definitions in the [builder](../mechanical/build_fit.py), the [antenna reservations](antennas.md) and the [M7 strip](../tools/lora_trace.py). Update the explicit profile and window constants if the mechanical design changes. The study creates no KiCad files, nets, routing, filled planes or fabrication output. Copper balance, DRC, completed net escape, RF impedance and assembled fit require the eventual electrical layout.
