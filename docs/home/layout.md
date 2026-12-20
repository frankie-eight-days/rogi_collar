# Rogi station F · Placement and routing

[Interactive board viewer](layout.html) · [Zoomable layout PDF](layout.pdf) · [Open the station project](../../hardware/home/rogi-home.kicad_pro)

**[Electrical layout review](physics/review.pdf)** · [Measurements, open issues and sources](physics/README.md). Resolve the charger heat path, CC inputs and programming clearance before assembly.

![All station references at their KiCad positions beside the front and back routing](layout.png)

Open the downloaded HTML file locally. Use **Longest**, **Most vias** and **Change** to rank routes. Select a component to see its pads, then select a pin to follow its net across the board. Try `U5` for the charger, `LX1` for the converter or `USB_DP` for the USB data path. The placement drawing uses simplified bodies centered on the saved placements. The routing overlay omits pours. The four individual copper views and both silkscreens use KiCad plots, all viewed from the component side.

[KiCad board](../../hardware/home/rogi-home.kicad_pcb) · [Five-sheet schematic](schematic.pdf) · [Component positions](placement.csv) · [Routed PCBA STEP](../../mechanical/home/rogi-home-pcba.step) · [KiCad checks](drc.json) · [Measured geometry](layout.json)

![Populated component side with the module, weather sensors, flash, USB and six programming contacts](views/board.jpg)

## Placement and route comparison

![Rev E and Rev F at the same scale](views/placement.png)

[Rev E positions](rev-e/placement.csv) · [Rev F positions](placement.csv) · [Per-net measurements](routes.csv) · [Comparison record](layout-check.json) · [Connector guide](connectors.md)

The **38 × 54 × 1.6 mm** station keeps all 82 fitted parts on top. All 82 centers and the programming connector moved relative to checkpoint `c5cfd57`. The coordinates start at the upper left and increase rightward and downward. The review file includes the twelve probes, J2 and four mounting holes. Those 17 features are excluded from the assembly BOM and machine positions.

| Measure | Rev E | Rev F | Reduction |
|---|---:|---:|---:|
| Rectangular area | 2,400 mm² | 2,052 mm² | 14.5% |
| Straight-line connections for the same pads | 929.27 mm | 806.09 mm | 13.3% |
| Routed tracks, including all branches | 1,334.69 mm | 1,226.73 mm | 8.1% |
| Bottom tracks | 471.56 mm | 376.32 mm | 20.2% |
| Vias excluding ground | 112 | 82 | 26.8% |
| Vias excluding ground and 3.3 V | 93 | 64 | 31.2% |
| All vias | 240 | 200 | 16.7% |

The [comparison script](../../tools/home/compare_routes.py) matches 322 connected pad instances by reference, number and net. It sums the minimum spanning tree between pad centers on each net except the two planes, omitting new test points and mounting holes. This isolates placement from routing. Actual track sums include the new branches, exclude vertical barrel length and ignore copper in pours. The figures for a branched net include all branches.

- **Radio and storage** — Rotating the E77 puts U13 beside its SPI pins. The flash clock fell from 16.06 to 10.59 mm, MOSI from 30.18 to 12.76 mm and MISO from 21.38 to 12.75 mm. Select grew from 8.82 to 22.47 mm to avoid two vias. All four stay on top. The alternate ANT land remains isolated. Verify that supplied modules select IPEX for the [roof jack](antenna.md).
- **Weather and power** — Locating the sensors, J5 and gauge on the left shortened SDA and SCL together from 153.23 to 115.43 mm and reduced their via count from 12 to 9. USB_5V lost all four vias. USB_SELECTED went from six to two. Both converter switch runs remain 2.16 mm.
- **USB and access** — J1, D2 and the serial bridge form a short data path at the bottom. J2 spans the top edge. The new posts, probe clearances, light pipes, weather hood and cable paths match the [93 mm enclosure](mechanical.md). Konnect flagged the deliberate 0.9 mm USB shell overhang and the distance from vertical J4 to the edge. Both have clear insertion paths in CAD. Verify the real plug and pack lead.
- **Long routes left to inspect** — PACK is the longest non-ground net at 64.53 mm, up from 45.84 mm with its gauge, sensing, pack connector and TP11 branches. It dropped from six to four vias. SYS_RAW grew from 21.51 to 47.77 mm including the TP10 tap. CC1_ADC grew from 45.58 to 51.18 mm but lost two vias. VBUS and SCL still use six vias each, the most outside the planes. Review voltage drop and noise on a powered prototype.

## Probe access

![Component-side test points labeled by signal and pin](views/probes.png)

Use the component-side view with USB-C down. Read each vertical row from top to bottom. **2.54 mm pitch** applies within each row. The bare 1.8 mm pads have 1 mm plated holes and exposed copper on both faces. Leave the rows empty for assembly. A 1×4 header is optional for bench work. Check clearance before fitting the lid.

| Location | References | Sequence |
|---|---|---|
| Right | TP1–TP4 | GND, UART_TX, UART_RX, +3V3 |
| Upper left | TP5–TP8 | GND, SCL, SDA, +3V3 |
| Lower left | TP9–TP12 | GND, SYS_RAW, PACK, VIN_CHG |

H1–H4 have 3 mm plated holes and 6 mm exposed grounded lands on both faces for M2.5 screws. Keep external metal isolated unless intentionally grounded. Probe with the cover off and leads clear. Use high-impedance inputs on UART. The USB translator can drive RX. Avoid injecting power through any probe. **TP11 is directly on the protected pack connector side of R29.** The charger and shunt cannot limit a tool short there. Start with a current-limited battery simulator. See the [schematic probe guide](sheets/README.md#probe-guide).

## Copper and signal paths

![Four filled copper layers shown from the component side](copper.png)

The working stack is [JLC04161H-3313](https://jlcpcb.com/blog/pcb-ground-loop-noise-reduction), four layers at 1.6 mm. The outer layers carry parts, signals, power and grounded pours. In1 is ground and In2 is 3.3 V. Neither internal plane carries signal traces. The project uses 0.127 mm minimum clearance, 0.13 mm minimum trace and 0.60/0.30 mm through vias. The actual signal minimum is 0.16 mm. The factory LPS22HH footprint has a 0.1291 mm corner gap. Confirm the [process limits](https://jlcpcb.com/capabilities/pcb-capabilities), mask web and stencil in the chosen assembly service.

The USB-C A contacts to U2 measure **9.894 mm per line**, down from 11.494 mm. The 0.16 mm traces run at a 0.28 mm edge gap for just 0.030 mm. The [two-mode field calculation](physics/modes.csv) estimates 91.2–92.9 Ω differential there and 96.5–98.7 Ω for the wider 1.74 mm gap. The close pair represents only a small fraction of the route. The reversible ties measure 5.035 mm on D+ and 4.030 mm on D− between pad centers, with two additional via barrels on D−. Review the [actual USB geometry](physics/usb.png) and [routing priorities](physics/README.md#usb-c-data-and-esd) before ordering.

The saved PCB contains 736 track segments and 200 vias, including 118 ground vias. The closest via drill edge is 0.20 mm from an SMD pad bounding rectangle. Of 82 non-ground vias, 72 have a ground via within 2 mm. The most distant is 3.71 mm away on SCL. Bottom tracks reference the 3.3 V plane first.

The [geometry check](layout.json) sampled the locked top traces at intervals of at most 0.025 mm. All 3,383 samples on the two main USB lines, both switch nodes and four flash signals fell above filled L2 ground. This check excludes the USB connector rollover and via launches. It checks centerlines only. Check edge rates, actual return current and transitions on hardware.

The top ground pour uses 0.16 mm clearance. The bottom uses 0.40 mm with a local 0.15 mm ground pour beneath the radio. Final coverage is 76.24% top, 93.10% ground, 89.84% power and 78.66% bottom, excluding drills, slots and milled edges. The outer difference is **2.42 percentage points** globally. The [4 × 4 mm analysis](tiles.csv) found a local 40.48 point difference at (20, 32) mm under the USB bridge. The inner difference is 3.26 points globally, peaking at 36.99 points on the clipped 2 × 2 mm corner tile at (36, 52) near H4. Review the local imbalance with the fabricator before panelization.

## Electrical limits to check on the bench

The charger feed from U8 to U5, including the input-capacitor connection, measures 15.855 mm. Using nominal 35 µm copper at 20 °C and 0.01724 Ω·mm²/m gives 25.18 mΩ and **21.88 mV at 869 mA**. This excludes other legs, switches, connectors, contact resistance and shunts. At the same current the 100 mΩ USB shunt alone loses another 86.9 mV. Measure the full path during startup, hot plug and a simultaneous flash write and LoRa burst. The [power analysis](solar.md) includes source thresholds, programmed currents, the NTC limits and the charger heat estimate.

Do the initial test with current-limited supplies and a battery simulator. U5 can dissipate more than 1 W. Its exposed pad connects to the ground return through the grounded pin and an adjacent via. It has no drilled thermal array under the exposed pad. Confirm temperature rise in the closed enclosure and revise the copper or via technology if needed. Confirm that the pack independently prevents charging outside its allowed temperature window.

## Verification and handoff

The saved board passed filled-zone DRC including schematic parity with zero violations and zero unconnected items. There are no excluded violations in the report. KiCad lists skipped rule categories separately. The 82 top-side position rows agree with the fitted references. [Read the schematic evidence](sheets/README.md), [mechanical checks](mechanical.md) and [assembly costs](assembly.csv) together. The hardware is a routed prototype draft. Firmware, component allocation, assembly rotations, CAM outputs, thermal and RF measurements, and environmental qualification remain open.

| Review area | Status and next owner |
|---|---|
| R01–R06, H01, H05 | Verified on F by the schematic and board checks. The 23 MCU assignments include PA9 for J5 and PC13 for power-good. |
| L01–L06 | Parts and nominal placement checked. Manufacturing must review the exact QFN stencil, board-specific STEP overrides, supply, inspection and rotations at order time. |
| P01–P10, B01–B06, H02–H04 | Calculations and test points identified in the power and cable notes. Hardware bring-up must close the pack, cable, source, inrush, fault and thermal issues above. |
| I01–I07, I09–I11 | Pin allocation and connector mapping checked. Firmware and bench work remain for SWD, I²C behavior, analog calibration, USB, storage, logging and radio operation. I08 is inapplicable because there is no scanned switch array. |
| E01–E04 | Field deployment remains open pending moisture, mounting, permitted site, power and US radio checks. |

Run the following from the repository root. The board scripts use KiCad 10’s bundled Python on this Mac. The comparison requires local commit `c5cfd57`. The USB solver requires NumPy and SciPy. Coverage uses Matplotlib, Pillow and librsvg. The USB calculation is independent of the KiCad DRC.

```sh
python3 -B docs/home/sheets/check_home.py
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 -B tools/home/check_layout.py
kicad-cli pcb drc --all-track-errors --schematic-parity --severity-all --exit-code-violations --refill-zones --format json -o docs/home/drc.json hardware/home/rogi-home.kicad_pcb
python3 -B tools/home/coverage.py
python3 -B tools/home/usb.py
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 -B tools/home/compare_routes.py
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 -B tools/home/layout_view.py
```
