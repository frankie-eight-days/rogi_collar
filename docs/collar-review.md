# Rogi collar · Rev A review

**December 20, 2026 · Hold the order.** Test the rechargeable coin cell's peak capability and the proposed protection change, confirm the RF stack and matching, and check the 8.0 mm finished height. No assembly was ordered or tested.

[Power and protection](power-rev-a.md) · [RF layout and AC analysis](../em/ac/README.md) · [Board-derived 3D FDTD](../em/reva/README.md) · [Sheet gallery](sheets/README.md) · [Original datasheet crops](datasheet-excerpts/README.md)

[Open the KiCad project](../hardware/collar/rogi-collar.kicad_pro) · [Schematic PDF](collar-hierarchy.pdf) · [Component locations](collar-placement.png) · [Top](collar-top.png) · [Bottom](collar-bottom.png) · [Copper](collar-copper.png) · [Review BOM](collar-bom.csv)

## What is implemented

| Sheet | Function | Important design choice |
| --- | --- | --- |
| [01](collar-hierarchy.pdf#page=1) | System overview | Seven navigable sheets with wired interfaces. All eight pages were plotted and inspected. |
| [02](collar-hierarchy.pdf#page=2) | Power and protection | Removable LIR2032H candidate, negative-side protection, 3.0 V LDO, separately switched battery sensing and GNSS. External charging only. |
| [03](collar-hierarchy.pdf#page=3) | Radio controller | STM32WLE5CCU6, 32 MHz crystal, internal LDO mode, BOOT0 pull-down. VLX and high-power RF output unused. |
| [04](collar-hierarchy.pdf#page=4) | [915 MHz front end](radio-reference.md) | Low-power PA, differential RX, BGS12SN6 switch, matching networks and TP401 strap-wire attachment. |
| [05](collar-hierarchy.pdf#page=5) | [GNSS](gnss-reference.md) | ZOE-M8Q-0, RTC crystal, retained backup supply, passive Pulse antenna, tuning sites and TP501 recovery. |
| [06](collar-hierarchy.pdf#page=6) | [Motion](sensor-reference.md) | LIS2DW12 on I²C1 at 0x19 with INT1 wake. |
| [07](collar-hierarchy.pdf#page=7) | [Audio](sensor-reference.md) | T5848, 1.8 V rail, TXU0304 for I²S and threshold selection, TXU0101 for wake. |
| [08](collar-hierarchy.pdf#page=8) | [Programming](strap-wire.md#flashing-and-recovery) | Six-pin no-legs Tag-Connect with SWD, reset, trace, reference voltage and ground. |

The [actual board](../hardware/collar/rogi-collar.kicad_pcb) and project-local Rogi libraries supersede the earlier fit studies. The CLI renders show the copper, contacts and available 3D models. Several custom packages lack STEP models, including the GNSS receiver and battery retainer. Use the labeled placement drawing and review BOM for assembly intent. A blank pad in a render does not establish a DNP decision.

## Verification

All eight pages were rendered and inspected after the redraw. The controller bypasses now connect directly to their local rails. The schematic embeds one original PNG per sheet. A typed image import on a working copy preserved the KiCad objects, followed by a Konnect save and KiCad CLI export. The [image check](../tools/check_excerpts.py) extracts every crop from the PDF and compares its dimensions and RGB pixels against the source. All eight matched. The routed PCB and electrical connectivity stayed unchanged.

| Evidence | Result | Scope |
| --- | --- | --- |
| [KiCad ERC](../hardware/collar/verification/erc.rpt) | 0 errors, 0 warnings, 0 exclusions | Eight pages. The report names ignored check categories. |
| [KiCad DRC](../hardware/collar/verification/drc.json) | 0 violations, 0 unconnected items, 0 schematic differences | Refilled zones and checked schematic parity. Existing ignored categories are listed in the report. |
| [Pin allocation](../hardware/collar/verification/stm32.csv) | All 48 leads and 23 selections checked | CLI comparison with ST package and GPIO data plus a fresh KiCad netlist. Grounded EP 49 checked separately. |
| [Connectivity](../hardware/collar/verification/connectivity.json) | 82 references, 317 electrical pins, 94 sets including intentional opens | Regression snapshot plus explicit connection checks for power, radio, receiver, sensors and programming. |
| [BOM and placement](collar-bom.csv) | 73 top and one bottom intended assembly sites | Checked reference, value, package, side, quantity and omitted sites. Vendor rotations and paste still require preview. |

The [pin checker](../tools/check_stm32.py) uses two hash-pinned XML files from [ST’s open pin database](https://github.com/STMicroelectronics/STM32_open_pin_data/tree/45c04599e2e0a788c5ed9b6218dc5a28a36041f7/mcu) for STM32WLE5CCUx in UFQFPN48. The check validates lead names, peripheral signals, alternate functions, GPIO modes, distinct interrupt lines and MCU net names. A temporary test changed PA9 to AF5 and the checker rejected it. The actual design uses **PA8 AF5 for I²S clock, PA9 AF3 for word select and PA10 AF5 for data**. This is a CLI check. No CubeMX firmware project, clock tree, DMA setup or startup program has been validated.

| Interface | Assignment | Bring-up requirement |
| --- | --- | --- |
| GNSS | PA2 / PA3 USART2 AF7, PA1 enable | PA2 goes to receiver RX. Release both UART pins with pulls off before removing main power. H9 stays on V_BCKP via R202. |
| Motion | PB6 / PB7 I²C1 AF4, PB5 EXTI5 | Start at 100 kHz. Each low line sinks about 0.30 mA through 10 kΩ. Verify rise time and return to idle before sleep. |
| Sound | I²S2 pins above, PA11 EXTI11, PA12 THSEL | Start with the mic supply stable and clocks defined. Test wake, framing and clock rate before classification. |
| Battery | PA0 switch, PB2 ADC_IN4 | 200 kΩ over 100 kΩ gives 1.40 V at 4.20 V and 14 µA when enabled. 10 nF gives about 0.67 ms time constant. Allow a provisional 10 ms for settling and verify ADC acquisition time separately. |
| Radio | PA5 powers switch via 220 Ω, PA4 selects TX via 10 kΩ | Start low for RX, allow at least 20 µs after valid supply, select and settle the RF path before enabling the PA. Shut down the PA first. |
| Debug | PA13, PA14 and PB3 AF0, NRST | Check CTX cable orientation by pin 1. Keep VTref sense-only. Use a separately powered, current-limited fixture with the cell removed. |

## PCB and copper

The radius is 14.55 mm with a 0.30 mm flat at the GNSS edge. Finished outline is **29.10 × 28.80 mm**. Thickness is nominally 0.80 mm. The saved board has 727 track segments and 169 through vias, including 19 perimeter stitches. The minimum signal width and clearance are 0.10 mm. Vias are 0.40 mm with 0.20 mm drills. The GNSS window has an all-layer copper exclusion with its feed exception on top. J801 has a top-layer routing keepout.

![Four copper layers at the same scale](collar-copper.png)

The [measurement script](../tools/copper_report.py) rasterizes KiCad plots at approximately 10 µm per pixel and excludes the profiled edge, 169 drills, three guide holes and the sound port. [All 36 cells](../hardware/collar/verification/copper.csv) use a 4.85 mm grid, indexed from the top left. Values are estimates over substrate area. The outer difference is 12.33 percentage points globally and 41.85 points in F2 at the lower-left power section. The inner difference is 10.50 points globally and 33.55 points locally in D3. Ask the fabricator to review panel balance and bow. Preserve the L2 reference and GNSS clearance during any balancing changes.

**Via-in-pad is a manufacturing constraint.** A drill-radius screen found 16 potential solder-land overlaps. Four are on U301.49. The others are U301.18, .31, .33, .34, R202.2, R602.1, U702.12, C705.1, U203.2, U203.6, R701.2 and U202.2. Specify filled and copper-capped vias with [JLCPCB](https://jlcpcb.com/capabilities/Capab) and confirm the exposed pad, stencil and solder-mask plan. If that process is unavailable or too costly, change the escapes and rerun checks. Ordinary tenting leaves a solder-wicking risk.

## What blocks release

1. **Purchasing.** The [BOM](collar-bom.csv) records the storefront checks by time and part number. The 41 proposed order codes cover 73 placements and total **$28.90 per board** at first-tier unit prices. U201, PCB, via processing, assembly fees, minimums, losses, X-ray, battery, charging hardware, wire, enclosure, base station, tax and shipping are excluded. No all-in price or stock reservation exists. The [XB6096I2S](https://www.pilover.com/wp-content/uploads/2023/06/XB6096I2S-datasheet.pdf#page=10) has no verified exact JLC code. The [stocked alternative](power-rev-a.md) pairs XB6166IS C94310 with a 1 kΩ R201 C11702. Neither change is applied. Validate both together before updating the BOM. The [discontinued receiver](coin-gnss.md) screened at only nine units. Resolve both before ordering. Confirm Standard two-sided assembly, X-ray for U501 and U601, and review flags on BT201 and MK701. The [retainer](coin-holder.md) is C964833. It does not include a cell.
2. **Cell and power safety.** The [EEMB study](coin-retail.md) found discharge tests through 70 mA without a qualifying pulse specification. The receiver alone has a 67 mA supply-sizing figure at 1 Hz measurement bandwidth. Startup peaks remain unknown. Use a cell simulator and scope V_SYS, V_GNSS and input current through cold start, transmit, sleep and brownout. Keep TX and GNSS startup apart. Verify the 2.70 V GNSS floor and 50 mV peak-to-peak ripple limit. Recalculate runtime for the actual LDO circuit. Earlier converter estimates use different assumptions.
3. **Faults and insertion.** U201 has nominal 2.8 V undervoltage detection and 0.95 A overcurrent detection. This cannot enforce the cell's small-current envelope. Verify recovery after cutoff, insertion polarity protection, insulation under the entire battery travel path and the exposed negative contact. Preserve the distinction between CELL_N and protected GND. During programming, an external ground must never bypass cell protection. Use a qualified external charger specific to the rechargeable cell. Never charge a primary CR2032.
4. **RF and clocks.** Obtain the selected [fabricator stack](https://cart.jlcpcb.com/client/template/placeOrder/impedance.html) before signing off line widths. The 0.17 mm nominal RF sections and local transitions are provisional. Verify the long V_RF15 bypass path, return vias, crystal load trim, ESR, drive and startup against the [STM32 datasheet](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf). The matching values are initial calculations. The [AC model](../em/ac/README.md) shows a material shift in PA load once traces are included. The [field study](../em/reva/README.md) uses routed copper, a simplified cell and straight wire. It omits the actual potting, strap, neck and GNSS resonator. No assembly has been measured with a VNA. Measure match, harmonics, TX/RX sensitivity and GNSS acquisition before a 500 m range trial. Check US radio requirements before field use.
5. **Mechanical safety.** The [previous height allowance](coin-fit.md) totals 8.10 mm against an 8.0 mm requirement. Confirm populated CAD and connector approach. The closest guide hole has about 0.30 mm nominal edge clearance to a centered 20 mm cell. The assumed 0.50 mm float can consume it. Program with the cell removed. Check the 0.50 mm acoustic bore, seal, strain relief, wear, temperature and breakaway action off the animal. The insulated 915 MHz strap wire is a separate soldering and retention operation.
6. **Assembly and firmware.** Leave C407, C408, C413, C502 and C503 empty. They carry a DNP value and are excluded from placement. J801, TP401 and TP501 are bare board features. Recheck export filters, JLC rotation conventions, paste, X-ray, stencil thickness, effective bypass capacitance and the proposed C603 ceramic substitution. Firmware must validate radio sequencing, wake, clock accuracy and flash capacity for missed fixes and events. No external flash is fitted. The base station, Mac service and firmware are separate work.

The supply and translation references are [TPS7A02](https://www.ti.com/lit/ds/symlink/tps7a02.pdf), [TPS22919](https://www.ti.com/lit/ds/symlink/tps22919.pdf), [TXU0304](https://www.ti.com/lit/ds/symlink/txu0304.pdf) and [TXU0101](https://www.ti.com/lit/ds/symlink/txu0101.pdf). Consult each package and pin table when reviewing the project libraries.

## Reproduce the checks

Run from the project root with KiCad 10 on PATH. The first Python check retrieves the pinned ST XML files unless already cached. The PDF comparison uses Poppler and Pillow. The copper report also uses NumPy, Pillow, Matplotlib and rsvg-convert. The Rev A grid script stops if plot bounds or the drill count change.

```sh
python3 -B tools/check_collar.py
kicad-cli sch export pdf -o docs/collar-hierarchy.pdf hardware/collar/rogi-collar.kicad_sch
python3 -B tools/check_excerpts.py
kicad-cli sch erc --severity-all -o hardware/collar/verification/erc.rpt hardware/collar/rogi-collar.kicad_sch
kicad-cli pcb drc --severity-all --all-track-errors --refill-zones --schematic-parity --format json -o hardware/collar/verification/drc.json hardware/collar/rogi-collar.kicad_pcb
python3 -B tools/copper_report.py
```

The electrical baseline records this revision. Review changed nets after any edit before replacing it. A clean report does not certify component pinouts, mechanical tolerances, RF performance or production yield.
