# Rogi collar · Rev D review

**20 December 2026 · Bench prototype.** Use the [D1 order files and process notes](../hardware/panel/jlcpcb/README.md) and [first-article plan](panel/README.md#first-article). Assembly preview, CAM and quote are outstanding. Test cell pulses, microphone thresholds, crystal drift and installed RF on prototypes. Start with a current-limited emulator. Battery and wearable use remain unqualified.

[Rev D changes and release checks](rev-d/README.md) · [Wake and power audit](rev-d/sleep.md) · [RF comparison](../em/revd/README.md) · [Trial assembly](../mechanical/revd/README.md)

[Rev C power and protection](power-c/README.md) · [Rev B RF layout and AC analysis](../em/ac-b/README.md) · [Rev C 3D FDTD](../em/revc/README.md) · [Sheet gallery](sheets/README.md) · [Original datasheet crops](datasheet-excerpts/README.md)

[Open the KiCad project](../hardware/collar/rogi-collar.kicad_pro) · [Schematic PDF](collar-hierarchy.pdf) · [Component locations](collar-placement.png) · [Top](collar-top.png) · [Bottom](collar-bottom.png) · [Copper](collar-copper.png) · [Review BOM](collar-bom.csv)

## What is implemented

| Sheet | Function | Important design choice |
| --- | --- | --- |
| [01](collar-hierarchy.pdf#page=1) | System overview | Seven navigable sheets with wired interfaces. All eight pages were plotted and inspected. |
| [02](collar-hierarchy.pdf#page=2) | Power and protection | Removable LIR2032H candidate, negative-side protection, 3.0 V TPS63900 buck-boost, separately switched battery sensing and GNSS. External charging only. |
| [03](collar-hierarchy.pdf#page=3) | Radio controller | STM32WLE5CCU6, NDK 32 MHz 10 pF with internal trim, Stop 2 RTC on LSI, internal LDO mode, BOOT0 pull-down. VLX and high-power RF output unused. |
| [04](collar-hierarchy.pdf#page=4) | [915 MHz front end](radio-reference.md) | Low-power PA, differential RX, BGS12SN6 switch, matching networks and TP401 strap-wire attachment. |
| [05](collar-hierarchy.pdf#page=5) | [GNSS](gnss-reference.md) | ZOE-M8Q-0, RTC crystal, retained backup supply, passive Pulse antenna, tuning sites and TP501 recovery. |
| [06](collar-hierarchy.pdf#page=6) | [Motion](sensor-reference.md) | LIS2DW12 on I²C1 at 0x19 with INT1 wake. |
| [07](collar-hierarchy.pdf#page=7) | [Audio](sensor-reference.md) | T5848, 1.8 V rail, TXU0304 for I²S and threshold selection, TXU0101 for wake. |
| [08](collar-hierarchy.pdf#page=8) | [Programming](strap-wire.md#flashing-and-recovery) | Six-pin no-legs Tag-Connect with SWD, reset, trace, reference voltage and ground. |

The [routed board](../hardware/collar/rogi-collar.kicad_pcb) uses a project-local [3D library](models.md) covering all 77 intended placements. The [assembly STEP](../mechanical/rogi-revd.step) excludes the removable cell and strap wire. The programming interface uses six contact pads and three unplated guide holes.

## Verification

All eight pages were rendered and inspected after the redraw. The controller bypasses now connect directly to their local rails. The schematic embeds one original PNG per sheet. The Rev D changes preserve those original embedded images. The [image check](../tools/check_excerpts.py) extracts every crop from the PDF and compares its dimensions and RGB pixels against the source. All eight matched. Rev D preserves all 329 electrical pin assignments from a224740. [All nine normally ignored checks](rev-d/README.md#verification) were also run on isolated C and D copies. Their warning sets agree. No error or unconnected item was found.

| Evidence | Result | Scope |
| --- | --- | --- |
| [KiCad ERC](../hardware/collar/verification/erc.rpt) | 0 errors, 0 warnings, 0 exclusions | Eight pages. The report names ignored check categories. |
| [KiCad DRC](../hardware/collar/verification/drc.json) | 0 violations, 0 unconnected items, 0 schematic differences | Refilled zones and checked schematic parity. Existing ignored categories are listed in the report. |
| [Pin allocation](../hardware/collar/verification/stm32.csv) | All 48 leads and 23 selections checked | CLI comparison with ST package and GPIO data plus a fresh KiCad netlist. Grounded EP 49 checked separately. |
| [Connectivity](../hardware/collar/verification/connectivity.json) | 85 references, 329 electrical pins, 97 sets including intentional opens | Regression snapshot plus explicit connection checks for power, radio, receiver, sensors and programming. |
| [BOM and placement](collar-bom.csv) | 76 top and one bottom intended assembly sites | Checked reference, value, package, side, quantity and omitted sites. Vendor rotations and paste still require preview. |

The [pin checker](../tools/check_stm32.py) uses two hash-pinned XML files from [ST’s open pin database](https://github.com/STMicroelectronics/STM32_open_pin_data/tree/45c04599e2e0a788c5ed9b6218dc5a28a36041f7/mcu) for STM32WLE5CCUx in UFQFPN48. The check validates lead names, peripheral signals, alternate functions, GPIO modes, distinct interrupt lines and MCU net names. A temporary test changed PA9 to AF5 and the checker rejected it. The actual design uses **PA8 AF5 for I²S clock, PA9 AF3 for word select and PA10 AF5 for data**. This is a CLI check. No CubeMX firmware project, clock tree, DMA setup or startup program has been validated.

| Interface | Assignment | Bring-up requirement |
| --- | --- | --- |
| GNSS | PA2 / PA3 USART2 AF7, PA1 enable | PA2 goes to receiver RX. Release both UART pins with pulls off before removing main power. H9 stays on V_BCKP via R202. |
| Motion | PB6 / PB7 I²C1 AF4, PB5 EXTI5 | Start at 100 kHz. Each low line sinks about 0.30 mA through 10 kΩ. Verify rise time and return to idle before sleep. |
| Sound | I²S2 pins above, PA11 EXTI11, PA12 THSEL | Start with the mic supply stable and clocks defined. Test wake, framing and clock rate before classification. |
| Battery | PA0 switch, PB2 ADC_IN4 | 100 kΩ over 47 kΩ gives 1.343 V at 4.20 V and 28.6 µA when enabled. The 10 nF filter has a 0.32 ms time constant. Allow 10 ms provisionally and verify ADC acquisition time. |
| Radio | PA5 powers switch via 220 Ω, PA4 selects TX via 10 kΩ | Start low for RX, allow at least 20 µs after valid supply, select and settle the RF path before enabling the PA. Shut down the PA first. |
| Debug | PA13, PA14 and PB3 AF0, NRST | Check CTX cable orientation by pin 1. Keep VTref sense-only. Use a separately powered, current-limited fixture with the cell removed. |

## PCB and copper

The radius is 14.55 mm with a 0.30 mm flat at the GNSS edge. Finished outline is **29.10 × 28.80 mm**. Thickness is nominally 0.80 mm. The saved board has 765 track segments and 175 through vias, including 19 perimeter stitches. The minimum signal width and clearance are 0.10 mm. Vias are 0.40 mm with 0.20 mm drills. The GNSS window has an all-layer copper exclusion with its feed exception on top. J801 has a top-layer routing keepout.

![Four copper layers at the same scale](collar-copper.png)

The [measurement script](../tools/copper_report.py) rasterizes KiCad plots at approximately 10 µm per pixel and excludes the profiled edge, 175 drills, three guide holes and the sound port. [All 36 cells](../hardware/collar/verification/copper.csv) use a 4.85 mm grid, indexed from the top left. Values are estimates over substrate area. The outer difference is 12.24 percentage points globally and 40.06 points in F2 at the lower-left power section. The inner difference is 8.50 points globally and 32.37 points locally in D3. Ask the fabricator to review panel balance and bow. Preserve the L2 reference and GNSS clearance during any balancing changes.

**Via-in-pad is a manufacturing constraint.** The [drill-to-land screen](../hardware/collar/verification/power-layout.json) flags 24 possible overlaps, including the new C503.2 overlap, four on U202.11, one in each land of C202 and C203, and four on U301.49. The [script](../tools/buck_layout.py) uses bounding rectangles, so verify against the final drill and paste layers. Specify filled and copper-capped vias with [JLCPCB](https://jlcpcb.com/capabilities/Capab) and confirm the exposed pad, stencil and solder-mask plan. If that process is unavailable or too costly, change the escapes and rerun checks. Ordinary tenting leaves a solder-wicking risk.

## What blocks release

The [later price screen](panel/README.md#cost-and-availability) supersedes the original unit estimates below. Confirm process and allocations for prototyping. The [qualification holds](rev-d/README.md) cover subsequent testing and wearable release.

1. **Purchasing.** The [BOM](collar-bom.csv) has 46 proposed order codes and 77 placements, about **$30.34 per board** at the recorded first price tiers. This excludes fabrication, assembly fees, attrition, X-ray, battery, charger, wire, case, base station, tax and freight. The [protection screen](power-rev-b.md#changes-and-sourcing) found 47 XB6166IS units under C94310. U201 remains on engineering hold. The discontinued [ZOE-M8Q](coin-gnss.md) screened at nine usable units. Stock was checked at different dates. Reconfirm at checkout, along with Standard two-sided assembly, X-ray for U501 and U601, and review flags for BT201 and MK701. The [retainer](coin-holder.md) is C964833 without the cell.
2. **Cell and power safety.** In the [Rev C power sweep](power-c/README.md), regulating through a 3.0 V, 4 Ω source requires about 91 mA at a loaded 2.63 V. This can trip U201. Check startup, fast load steps, local effective capacitance, regulator noise and the actual cell limits. Keep transmit separate from acquisition. The [Rev B dropout study](gnss-wake.md) documents why U202 changed.
3. **Faults and insertion.** U201 specifies 2.70–2.90 V for undervoltage and 0.4–1.5 A for discharge overcurrent at 3.6 V. The modeled 306 mA fault can persist. Qualify the source and add a suitable independent hardware limit if necessary. Check recovery, polarity, exposed metal and the entire cell insertion path. Separate CELL_N and protected GND. Never bypass protection through an external ground. Use a qualified external charger for the exact rechargeable cell. Never charge a primary CR2032.
4. **RF and clocks.** Select [JLC04081H-3313](https://jlcpcb.com/impedance) and confirm the as-built stack for the 0.15 mm feeds. Review [Rev B cross-sections and returns](../em/stack-b/README.md), V_RF15 bypass length, crystal loading, ESR, drive and startup against the [STM32 datasheet](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf). The [Rev B AC model](../em/ac-b/README.md) shows improved nominal matching with poorer rejection at some harmonics. The [Rev C field study](../em/revc/README.md) uses routed copper, a simplified cell and straight wire. It omits potting, strap curvature and the GNSS resonator. Start the insulated wire at 92 mm and measure toward 87 mm. Verify match, harmonics, conducted power, RX sensitivity and GNSS acquisition before a 500 m trial. Review US radio requirements before field use.
5. **Mechanical safety.** The [FreeCAD case](../mechanical/revd/README.md) is 7.90 mm high with two 0.50 mm skins. The adhesive, closure and strap mount remain unresolved. Measure the loaded clip and check seals, isolation, microphone, cable access and breakaway function off the animal. The nearest guide hole has about 0.30 mm clearance to a centered cell. The 0.50 mm float can consume that. Program with the cell removed. The 915 MHz wire needs separate soldering and retention.
6. **Assembly and firmware.** Leave C407, C408, C413, C502 and C503 empty. They carry a DNP value and are excluded from placement. J801, TP401 and TP501 are bare board features. Recheck export filters, JLC rotation conventions, paste, X-ray, stencil thickness, effective bypass capacitance and the proposed C603 ceramic substitution. Firmware must validate radio sequencing, wake, clock accuracy and flash capacity for missed fixes and events. No external flash is fitted. The base station, Mac service and firmware are separate work.

The supply and translation references are [TPS63900](https://www.ti.com/lit/ds/symlink/tps63900.pdf), [TPS7A02](https://www.ti.com/lit/ds/symlink/tps7a02.pdf), [TPS22919](https://www.ti.com/lit/ds/symlink/tps22919.pdf), [TXU0304](https://www.ti.com/lit/ds/symlink/txu0304.pdf) and [TXU0101](https://www.ti.com/lit/ds/symlink/txu0101.pdf). Consult each package and pin table when reviewing the project libraries.

## Reproduce the checks

Run from the project root with KiCad 10 on PATH. The first Python check retrieves the pinned ST XML files unless already cached. The PDF comparison uses Poppler and Pillow. The copper report also uses NumPy, Pillow, Matplotlib and rsvg-convert. The grid script checks plot bounds and drill count. See the [Rev D procedure](rev-d/README.md#reproduction) for geometry and assembly checks.

```sh
python3 -B tools/check_collar.py
kicad-cli sch export pdf -o docs/collar-hierarchy.pdf hardware/collar/rogi-collar.kicad_sch
python3 -B tools/check_excerpts.py
kicad-cli sch erc --severity-all -o hardware/collar/verification/erc.rpt hardware/collar/rogi-collar.kicad_sch
kicad-cli pcb drc --severity-all --all-track-errors --refill-zones --schematic-parity --format json -o hardware/collar/verification/drc.json hardware/collar/rogi-collar.kicad_pcb
python3 -B tools/copper_report.py
```

The frozen Rev C electrical baseline still matches Rev D. Review changed nets after any edit before replacing it. A clean report does not certify component pinouts, mechanical tolerances, RF performance or production yield.
