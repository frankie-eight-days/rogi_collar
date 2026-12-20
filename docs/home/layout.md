# Rogi station E · Placement and routing

[Interactive board viewer](layout.html) · [Zoomable layout PDF](layout.pdf) · [Open the station project](../../hardware/home/rogi-home.kicad_pro)

![All station references at their KiCad positions beside the front and back routing](layout.png)

Open the downloaded HTML file locally. Select a component to see its pads, then select a pin to follow its net across the board. Try `U5` for the charger, `LX1` for the converter or `USB_DP` for the USB data path. The placement drawing uses simplified bodies centered on the saved placements. The routing overlay omits pours. The four individual copper views and both silkscreens use KiCad plots, all viewed from the component side.

[KiCad board](../../hardware/home/rogi-home.kicad_pcb) · [Five-sheet schematic](schematic.pdf) · [Component positions](placement.csv) · [Routed PCBA STEP](../../mechanical/home/rogi-home-pcba.step) · [KiCad checks](drc.json) · [Measured geometry](layout.json)

![Populated component side with the module, weather sensors, flash, USB and six programming contacts](views/board.jpg)

## How the parts fit

The [93 mm case](mechanical.md#pole-mount) keeps the board 3 mm above the USB end. The 6 mm reduction was at the antenna end. The new tie channels run inside the rear wall behind the battery. All four screw locations, USB-C, SWD, the LEDs, weather sensors, the radio and all three JST headers match the saved [case dimensions](../../mechanical/home/interfaces.json).

The station front now identifies J1 at USB-C, J2 at SWD, J4 at the battery and the 3V3 end of J5. All component positions and all four copper plots matched the prior Rev E board after removing plot timestamps. The [comparison record](layout-check.json) identifies both versions.

![Rev D and Rev E at the same scale](views/placement.png)

[Rev D coordinates](rev-d/placement.csv) · [Rev E coordinates](placement.csv) · [Connector guide](connectors.md)

The **40 × 60 × 1.6 mm** board uses 24.2% less area than the 48 × 66 mm Rev D. Removing the SEN50, fan supply and isolation reduced the placement count from 93 to 82. Every fitted part stays on top. The four mounting holes are 3.65 mm from the edges. [Placement coordinates](placement.csv) run right and down from the top left and include J2 and the four holes. This is a review table. Use a separately checked JLC placement export at order time.

- **North.** The E77 sends RF directly to its [roof jack](antenna.md) through a short coax lead. Its alternate ANT land is isolated. Confirm RF selection and the actual IPEX variant. The weather pair shares a shaded inlet with a separate bypass for each IC. J5 serves the local I²C bus. The flash and its pull-ups sit below J5.
- **Center.** Input protection and metering follow J3 and J4 along the left edge. U5, U6 and L1 form the power group. Moving L1 from 6.0 to 3.1 mm center-to-center from U6 shortens both LX traces from **5.18 to 2.16 mm**. C13 is below U6 and C14/C15 are immediately above. RX/TX are paired above the aligned Q1–Q3 charge-control column. U3 and its two capacitors complete the column.
- **South.** The USB-C connector, protection and CH340C share a straight data path. The connector is offset 3 mm right of center to clear the metering and power parts. Its 0.9 mm shell overhang is intentional. Konnect flags the overhanging J1 courtyard in both revisions. The mounting pads are on the PCB, the USB plug approach clears the case in CAD and no KiCad DRC violation was suppressed. Verify with a real overmould. With unqualified USB power, keep the station in receive mode with charging disabled.

## Copper and signal paths

![Four filled copper layers shown from the component side](copper.png)

The working stack is [JLC04161H-3313](https://jlcpcb.com/blog/pcb-ground-loop-noise-reduction), four layers at 1.6 mm. The outer layers carry parts, signals, power and grounded pours. In1 is ground and In2 is 3.3 V. Neither internal plane carries signal traces. The project uses 0.127 mm minimum clearance, 0.13 mm minimum trace and 0.60/0.30 mm through vias. The actual signal minimum is 0.16 mm. The factory LPS22HH footprint has a 0.1291 mm corner gap. Confirm the [process limits](https://jlcpcb.com/capabilities/pcb-capabilities), mask web and stencil in the chosen assembly service.

The pad-to-pad path from the USB-C A contacts through ESD to the serial bridge measures **11.494 mm per line**. The short reversible-connector links are separate. The D− crossover at J1 uses two vias. The 0.16 mm traces have a 0.28 mm edge gap along the close parallel run and spread at the components. The [2D field calculation](usb.csv) uses 0.0994 mm prepreg, 40.64 µm finished outer copper, etched walls, mask and nominal dielectric constants. It gives 91.2 Ω differential at 0.16 mm side clearance and 92.9 Ω with no side rail for that close run. The wider sections reach about 99 Ω in the same model. These are cross sections. Check the actual connector transitions, ESD capacitance, enumeration, suspend and both plug orientations on hardware.

The saved PCB contains 751 trace segments and 240 vias, including 128 ground vias. No drilled via edge comes closer than 0.20 mm to a front SMD pad bounding rectangle. Of 112 non-ground vias, 88 have a ground via within 2 mm. The most distant is 4.09 mm from ground on PGOOD_N. Flash clock, MOSI and MISO remain on top. Check the SPI return path and edge rates. Bottom signals reference the 3.3 V plane first.

Changing the bottom pour clearance from 0.24 to 0.30 mm reduced the outer difference from 7.36 to **5.03 percentage points**. The top clearance stays at 0.16 mm. Placement, routing, pad nets and via locations were compared before and after. On the final board, coverage is 71.90% top, 92.82% ground, 90.29% power and 76.92% bottom, excluding bores, slots and rounded corners. The [4 × 4 mm analysis](tiles.csv) found the largest outer difference of 36.84 points in the tile starting at (16, 16) mm under the radio. The inner difference is 2.53 points globally and 8.41 points at worst. Preserve the return path and confirm local balance before panelization.

## Electrical limits to check on the bench

The charger feed from U8 to U5, including the input-capacitor connection, measures 20.31 mm. Using nominal 35 µm copper at 20 °C and 0.01724 Ω·mm²/m gives 32.5 mΩ and **28.2 mV at 869 mA**. This excludes other legs, switches, connectors, contact resistance and shunts. At the same current the 100 mΩ USB shunt alone loses another 86.9 mV. Measure the full path during startup, hot plug and a simultaneous flash write and LoRa burst. The [power analysis](solar.md) includes source thresholds, programmed currents, the NTC limits and the charger heat estimate.

Do the initial test with current-limited supplies and a battery simulator. U5 can dissipate more than 1 W. Its exposed pad connects to the ground return through the grounded pin and an adjacent via. It has no drilled thermal array under the exposed pad. Confirm temperature rise in the closed enclosure and revise the copper or via technology if needed. Confirm that the pack independently prevents charging outside its allowed temperature window.

## Verification and handoff

The saved board passed filled-zone DRC including schematic parity with zero violations and zero unconnected items. There are no excluded violations in the report. KiCad lists skipped rule categories separately. The 82 top-side position rows agree with the fitted references. [Read the schematic evidence](sheets/README.md), [mechanical checks](mechanical.md) and [assembly costs](assembly.csv) together. The hardware is a routed prototype draft. Firmware, component allocation, assembly rotations, CAM outputs, thermal and RF measurements, and environmental qualification remain open.

| Review area | Status and next owner |
|---|---|
| R01–R06, H01, H05 | Verified on E by the schematic and board checks. The 23 MCU assignments include PA9 for J5 and PC13 for power-good. |
| L01–L06 | Parts and nominal placement checked. Manufacturing must review the exact QFN stencil, board-specific STEP overrides, supply, inspection and rotations at order time. |
| P01–P10, B01–B06, H02–H04 | Calculations and test points identified in the power and cable notes. Hardware bring-up must close the pack, cable, source, inrush, fault and thermal issues above. |
| I01–I07, I09–I11 | Pin allocation and connector mapping checked. Firmware and bench work remain for SWD, I²C behavior, analog calibration, USB, storage, logging and radio operation. I08 is inapplicable because there is no scanned switch array. |
| E01–E04 | Field deployment remains open pending moisture, mounting, permitted site, power and US radio checks. |

Run the following from the repository root. The second command uses KiCad 10's bundled Python on this Mac. The USB solver requires NumPy and SciPy. Coverage uses Matplotlib, Pillow and librsvg. The USB calculation is independent of the KiCad DRC.

```sh
python3 -B docs/home/sheets/check_home.py
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 -B tools/home/check_layout.py
kicad-cli pcb drc --all-track-errors --schematic-parity --severity-all --exit-code-violations --refill-zones --format json -o docs/home/drc.json hardware/home/rogi-home.kicad_pcb
python3 -B tools/home/coverage.py
python3 -B tools/home/usb.py
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 -B tools/home/layout_view.py
```
