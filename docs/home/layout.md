# Rogi station G · Placement and routing

[Interactive board viewer](layout.html) · [Zoomable layout PDF](layout.pdf) · [Open the station project](../../hardware/home/rogi-home.kicad_pro)

**[Electrical layout review](physics/review.pdf)** · [Measurements, open issues and sources](physics/README.md). Compare the Rev F and G simulations. Review U5 via capping, copper balance and the USB connector crossover before assembly.

![All station references at their KiCad positions beside the front and back routing](layout.png)

Open the downloaded HTML file locally. Switch between Rev F and Rev G at the same zoom and selected net. Use **Longest**, **Most vias** and **Change** to rank routes. Select a component to see its pads, then select a pin to follow its net across the board. Try `U5` for the charger, `LX1` for the converter or `USB_DP` for the USB data path. The placement drawing uses simplified bodies centered on the saved placements. The routing overlay omits pours. The four individual copper views and both silkscreens use KiCad plots, all viewed from the component side.

[KiCad board](../../hardware/home/rogi-home.kicad_pcb) · [Five-sheet schematic](schematic.pdf) · [Component positions](placement.csv) · [Routed PCBA STEP](../../mechanical/home/rogi-home-pcba.step) · [KiCad checks](drc.json) · [Measured geometry](layout.json)

![Populated component side with the module, weather sensors, flash, USB and six programming contacts](views/board.jpg)

## Placement and route comparison

![Rev F and Rev G at the same scale](views/placement.png)

[Rev F positions](rev-f/placement.csv) · [Rev G positions](placement.csv) · [Per-net measurements](routes.csv) · [Comparison record](layout-check.json) · [Connector guide](connectors.md)

The **38 × 54 × 1.6 mm** station keeps all 84 fitted components on top. Eight existing footprints moved from checkpoint `f001976`. C25 bypasses the USB clamp and C26 bridges the UART return references. The coordinates start at the upper left and increase rightward and downward. The twelve probes, J2 and four mounting holes are excluded from the assembly BOM and machine positions.

| Measure | Rev F | Rev G |
|---|---:|---:|
| Area | 2,052 mm² | 2,052 mm² |
| Straight-line tree between common pads | 806.09 mm | 804.55 mm |
| Routed tracks, all branches | 1,226.73 mm | 1,226.60 mm |
| Bottom tracks | 376.32 mm | 380.06 mm |
| Vias excluding ground | 82 | 82 |
| Vias excluding ground and 3.3 V | 64 | 63 |
| All vias | 200 | 201 |

The [comparison](../../tools/home/compare_routes.py) matches 322 common pad instances by reference, number and net. It sums a minimum spanning tree between pad centers on each non-plane net, excluding the new capacitors, test points and mounting holes. Routed lengths count branches and exclude barrel length and pours.

- **Radio and flash**. The clock now passes 3.36 mm from the modeled IPEX axis. Moving the bus around the module adds 1.69 mm to SCK and 4.34 mm to MOSI. All four SPI routes stay above L2 ground. Verify the IPEX selector and [roof jack](antenna.md).
- **UART and converter**. Both main UART paths are on L1. The TP2 and TP3 branches use one via each. C13 and C14 now face the converter ground pad. The switch nodes stay short at 2.157 mm each.
- **USB and debug**. J2 and its deck slot moved together to clear the SWDIO contact. Check the physical plug, rear guide pins and cable. J1 still overhangs the board by 0.9 mm. The plug and J4 have nominal access in the [93 mm enclosure](mechanical.md).
- **Long runs**. PACK is the longest non-ground net at 64.78 mm including TP11 and the gauge. VBUS has five vias, down from six. SCL retains six. CC1_ADC and CC2_ADC are still 51.18 and 49.82 mm. Check noise, threshold margins and actual I²C rise time during bring-up.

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

The USB-C A contacts to U2 measure **9.608 mm per line**. The [modal calculation](physics/modes.csv) estimates 92.7–94.4 Ω differential at 0.34 mm edge spacing and 96.5–98.8 Ω at 1.88 mm. The duplicate links span 4.270 mm on D+ and 3.465 mm on D− between pad centers, with two additional barrels on D−. D+ remains over 3.5 mm on this measure. Review the [USB geometry and checks](physics/README.md#usb-c-data-and-esd).

The PCB has 778 track segments and 201 vias, including 119 on ground. The four vias in U5.17 are intentional. The nearest other via drill edge to any SMD pad bounding rectangle is 0.20 mm away, at U2.1. Of 82 non-ground vias, 66 have a ground via within 2 mm, down from 72. The farthest is 3.71 mm away on SCL. L4 faces +3V3, so a nearby ground via alone cannot close the loop. See the [walk to each bypass](physics/transitions.csv).

The [geometry check](layout.json) sampled the locked top traces at intervals up to 0.025 mm. All 4,688 points on the two main USB lines, both switch nodes, two SWD signals and four flash signals sit above L2 ground. The [complete fill check](physics/reference.csv) includes branches, pad launches and the USB rollover. A 0.316 mm centerline gap in an intermediate D+ crossover was removed by moving the D− vias apart. The final D+ width is backed by L2 throughout.

The top ground pour uses 0.16 mm clearance. The bottom uses 0.40 mm with a local 0.15 mm ground pour beneath the radio. Copper coverage over drilled and milled substrate is 73.68% top, 92.66% ground, 88.81% power and 78.48% bottom. The outer difference grew from 2.42 to **4.81 percentage points** globally. The [4 × 4 mm analysis](tiles.csv) shows the worst outer tile at (20, 40) mm near USB, 55.59 points versus 40.48 at Rev F's worst tile. The inner difference is 3.84 points globally and 36.99 points at the clipped (36, 52) corner tile. Review local imbalance with the fabricator before panelizing. Keep copper clear of the data pair and radio exclusions.

## Electrical limits to check on the bench

The charger feed from U8 to U5, including the input-capacitor connection, measures 15.855 mm. Using nominal 35 µm copper at 20 °C and 0.01724 Ω·mm²/m gives 25.18 mΩ and **21.88 mV at 869 mA**. This excludes other legs, switches, connectors, contact resistance and shunts. At the same current the 100 mΩ USB shunt alone loses another 86.9 mV. Measure the full path during startup, hot plug and a simultaneous flash write and LoRa burst. The [power analysis](solar.md) includes source thresholds, programmed currents, the NTC limits and the charger heat estimate.

Do the initial test with current-limited supplies and a battery simulator. U5 can dissipate more than 1 W. The [thermal pad](physics/spreading.png) now has four 0.30 mm ground drills. Require planarized, filled and copper-capped vias before assembly. Confirm temperature rise in the closed enclosure and revise the copper or via technology if needed. Confirm that the pack independently prevents charging outside its allowed temperature window.

## Verification and handoff

The saved board passed filled-zone DRC including schematic parity with zero violations and zero unconnected items. There are no excluded violations in the report. KiCad lists skipped rule categories separately. The 84 top-side position rows agree with the fitted references. [Read the schematic evidence](sheets/README.md), [mechanical checks](mechanical.md) and [assembly costs](assembly.csv) together. The hardware is a routed prototype draft. Firmware, component allocation, assembly rotations, CAM outputs, thermal and RF measurements, and environmental qualification remain open.

| Review area | Status and next owner |
|---|---|
| R01–R06, H01, H05 | Verified on G by the schematic and board checks. The 23 MCU assignments include PA9 for J5 and PC13 for power-good. |
| L01–L06 | Parts and nominal placement checked. Manufacturing must review the exact QFN stencil, board-specific STEP overrides, supply, inspection and rotations at order time. |
| P01–P10, B01–B06, H02–H04 | Calculations and test points identified in the power and cable notes. Hardware bring-up must close the pack, cable, source, inrush, fault and thermal issues above. |
| I01–I07, I09–I11 | Pin allocation and connector mapping checked. Firmware and bench work remain for SWD, I²C behavior, analog calibration, USB, storage, logging and radio operation. I08 is inapplicable because there is no scanned switch array. |
| E01–E04 | Field deployment remains open pending moisture, mounting, permitted site, power and US radio checks. |

Run the following from the repository root. The board scripts use KiCad 10’s bundled Python on this Mac. The comparison requires local commit `f001976`. The USB solver requires NumPy and SciPy. Coverage uses Matplotlib, Pillow and librsvg. The USB calculation is independent of the KiCad DRC.

```sh
python3 -B docs/home/sheets/check_home.py
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 -B tools/home/check_layout.py
kicad-cli pcb drc --all-track-errors --schematic-parity --severity-all --exit-code-violations --refill-zones --format json -o docs/home/drc.json hardware/home/rogi-home.kicad_pcb
python3 -B tools/home/coverage.py
python3 -B tools/home/usb.py
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 -B tools/home/compare_routes.py
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 -B tools/home/layout_view.py
```
