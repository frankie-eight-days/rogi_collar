# Rogi collar · Rev D engineering record

**Saved 20 December 2026 · Bench prototypes only.** This single-board design marked D1 preserves the existing circuit connectivity, antenna opening, board outline and two independent sensor interrupts. The [regenerated panel](../panel/README.md) and [JLCPCB candidates](../../hardware/panel/jlcpcb/README.md) extend this review. Obtain a price and confirm CAM, allocations and placement before ordering. Battery, acoustic, crystal and installed RF tests can use first articles. Wearable use remains on hold.

[KiCad project](../../hardware/collar/rogi-collar.kicad_pro) · [Schematic](../collar-hierarchy.pdf) · [BOM](../collar-bom.csv) · [Placement](../collar-placement.png) · [Copper](../collar-copper.png) · [Sleep audit](sleep.md) · [Radio comparison](../../em/revd/README.md) · [3D fit](../../mechanical/revd/README.md) · [Bring-up](../collar-review.md)

![Front and rear views of the Rev D collar without a cell or strap](rogi-hero.jpg)

The reviewed baseline was the saved collar at a224740. The starting checkout at 58ca0fc had no intervening collar delta. Work took place in an isolated candidate with a standalone PCB editor. Konnect MCP verified the project, loaded toolsets and checked the live board before saving. The installed 0.12.1 server handled schematic, library, placement and routing operations. For missing controls a temporary build of the same Konnect source (fa62e1ccb9eba359519bf8e3eab53a6cffeee33c) added typed MCP operations for via moves, zone-fill and via restrictions, assembly fields, segment locks and the board mark. The review build also allowed promoting ignored checks in separate copies and fixed whitespace at new property insertion. No native file or library table was hand-edited. The installed application was left unchanged. A final live schematic update preview was a no-op. The saved board matched the candidate byte for byte. Some intermediate via moves reported an immediate IPC readback failure. The [saved export comparison](../../hardware/collar/verification/revd/checks.json) verifies the four final via moves by center and net, exactly three component translations, and no orientation or side changes. The isolated editor was closed normally.

The [PCB](../../hardware/collar/rogi-collar.kicad_pcb) SHA-256 is `dc681422aecfe2d62eff0cec1709b9fb6206c550518fed93dccbbbf17cd760ac`. The [input and output manifest](../../hardware/collar/verification/revd/sha256.txt) identifies the local review set. Historical single-board outputs are recoverable at a224740. The previous RF, power and enclosure studies are separate.

## What changed

![F.Cu in Rev C and Rev D at the same scale](copper.png)

Pairs use identical scale with KiCad axes in mm. Blue-gray is ground, purple supply, white drilled vias, teal SD, bus or OSC_OUT and orange RF_IN, interrupt or OSC_IN. Dashed boxes locate the maximum sensor body and the thermal relief strip. Read the [land table](../../hardware/collar/verification/revd/lands.csv) and [measurements](../../hardware/collar/verification/revd/geometry.json) with these plots. MK701.3 has multiple copper primitives forming the ground ring.

### Y301 and clocks

Replaced SST C7420782 with **NDK NX2016SA-32M-EXS00A-CS06465, C1986260**. [ST DB4597 Rev 6 p. 8](https://www.st.com/resource/en/data_brief/stdes-wl5u4shw.pdf#page=8) identifies this exact crystal. [NDK EXS00A-CS06465 dated 2018-03-26, p. 1](https://datasheet.lcsc.com/datasheet/pdf/0f4a170f8b3efa2349190a8115e046dc.pdf?productCode=C1986260) controls the dimensions and terminal view. The [local footprint](../../hardware/collar/Rogi.pretty/Crystal_NX2016SA.kicad_mod) uses the manufacturer's typical rectangular 0.85 × 0.75 lands on 1.35 × 1.05 pitch, replacing 0.90 × 0.80 rounded lands on 1.40 × 1.10 pitch. Package terminals are 0.65 × 0.55. Board center (110.18, 101.95), top 0°, no rotation change. F.Fab bevel identifies 1. Check tape rotation against the top view. The [new local STEP](../../hardware/collar/Rogi.3dshapes/NX2016SA.step) is a nominal fit proxy.

| Pin | Center X, Y | Connection |
|---|---|---|
| 1 lower left | 109.505, 102.475 | OSC_IN to U301.26 |
| 2 lower right | 110.855, 102.475 | Grounded cover |
| 3 upper right | 110.855, 101.425 | OSC_OUT to U301.27 |
| 4 upper left | 109.505, 101.425 | Grounded cover |

The symbol stacks the two case returns. Both have copper paths to the ground via at (109.55, 103.35). Four full-size paste flashes and four openings expanded 0.050 per side were checked against the Gerbers. [Sheet 3](../collar-hierarchy.pdf#page=3) shows 32 MHz, 10 pF, exact suffix, internal trim and no external load capacitors. Use the series combination of effective pin capacitances plus parasitics when estimating load. The specified 10 pF applies across the resonator. Leave the ZOE Y501 32.768 kHz circuit unchanged. [Stop 2 on measured LSI](sleep.md) meets the asynchronous scheduling basis without an MCU LSE.

[ST AN5407 Rev 4 §13 p. 31](https://www.st.com/resource/en/application_note/dm00660594-optimized-rf-board-layout-for-stm32wl-series-stmicroelectronics.pdf#page=31) recommends TCXO at +14 dBm and calls for a thermal barrier with a passive crystal. The barrier here interrupts copper spreading. A through-slot in this corridor would cut the HSE crossings or violate edge clearance, interfere with nearby V_RF15, reset and rear contact routing, and interrupt return current. No new milling, antenna slot or structural weakness was introduced.

Five named rule areas remove fill and prohibit vias. The 0.35-wide band spans X 108.67–109.02 and Y 100.46–103.34 on F.Cu, In2 and B.Cu. In1 has two interruptions at Y 101.43–101.87 and 102.44–103.34. The retained bridges carry the oscillator reference and avoid clearing the adjacent bypass. Measured fill in the full band changed as follows.

| Layer | C mm² | D mm² |
|---|---:|---:|
| F.Cu | 0.4125 | 0 |
| In1 | 0.9829 | 0.5372 |
| In2 | 0.9829 | 0 |
| B.Cu | 0.9778 | 0 |

Both 0.14 mm oscillator tracks have **zero** routed area off In1 ground. Remaining laminate, traces, bypass paths, case ground and copper around the ends still transmit heat. This measure reduces copper area. It has no measured thermal resistance or demonstrated equivalence to the example cutout.

- Qualify startup across ramp, cell voltage, cold/hot soak, restart and repeated Stop 2 wakes. [DS13105 Rev 12 Table 58](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=98) gives 180 µs typical ready versus 1 ms typical to 80% amplitude at its stated trim. Wait for readiness with timeout and characterize the additional settling delay before TX. Check oscillation margin against NDK's 600 Ω recommendation by series-resistance startup trials, ESR ≤50 Ω, and drive using a low-loading method. NDK specifies 10 µW typical, 100 µW maximum.
- Sweep the internal six-bit HSE trim under the ST radio/clock sequencing rules. Measure a calibrated RF carrier or buffered reference without loading the crystal, record residual frequency and code per board, restore it on wake and verify readback. Do not prescribe a universal trim code. NDK initial ±10 ppm, temperature ±10 ppm over −20…70 °C or ±30 over −40…85 °C relative to 25 °C, aging ±3 ppm first year. A conservative untrimmed sum at the wider extremes reaches 43 ppm or 39.3 kHz at 915 MHz before loading error. DS13105 lists ±15 ppm minimum pulling capability. Trim cannot guarantee full temperature compensation.
- Log frequency vs time, PA current and case temperature through single and repeated +14 dBm packets at the longest intended airtime and retry pattern. Repeat in the closed pod. Compare against a cold reference, receiver offset budget and channel margins for each selected modem setting. Require reliable startup, no trim saturation, acceptable drive and measured drift inside that budget. On failure reopen placement and a 32 MHz TCXO fed from a qualified VTCXO rail with bypass, OSC_IN drive and unused OSC_OUT per ST. That option requires a new footprint, supply/enable and boot timing, current, height and RF qualification.

### U601 assembly

![Twelve actual mask and stencil openings and oscillator reference](detail.png)

On the left, green outlines are openings, gold borders are copper and dark centers are stencil. On the right, green is In1 ground beneath the brown HSE tracks. Rectangles show Y301 lands. The plots use IPC-2581 and X2 exports.

[DS11811 Rev 9 pp. 4–5 and 56](https://www.st.com/resource/en/datasheet/lis2dw12.pdf#page=56) and [TN0018 Rev 8 pp. 9–15](https://www.st.com/resource/en/technical_note/cd00134799-surface-mounting-guidelines-for-mems-sensors-in-an-lga-package-stmicroelectronics.pdf#page=9) were checked against all 12 physical lands. No copper size or numbering change. Center (96.51, 102.55), top 90° CCW puts 1 at lower left (95.76, 103.3125). The [unrotated lead table](../sensor-leads.csv) uses pin 1 upper left. Apply the mounting rotation before assigning board axes. Pins 1 and 4 are SCL and SDA, 2 and 3 CS and SA0 high, 5 NC, 6 GND, 7 reserved grounded, 8 GND, 9 and 10 supplies, 11 open INT2 and 12 active INT1.

- Removed the INT1 via at (96.30, 102.35), relocated it to (95.237, 103.075) and sent the trace outward. SDA via now (97.64, 103.89), common external ground via (97.18, 101.28). C601 and R601 moved to (96.70, 104.46) and (94.72, 104.084). The GNSS enable transition and CELL_N detour clear the escapes. Preserve the separation between protected and raw return.
- The F.Cu rule area covers X 95.45–97.69, Y 101.49–103.68. At maximum centered 2.10 mm body, top fill under it went from 1.212 to 0 mm² and via-land area from 0.150 to 0. No lateral underbody run remains. The direct outward exits cross the necessary 0.10 mm between land toes and body edge. Individual 0.12 traces from 6, 7, 8 join outside. They have different run lengths. The nearest via land is only 0.020 beyond the maximum body at nominal centering. Include placement tolerance in the stress trial. In1 remains ground with peripheral antipad loss reduced from 0.456 to 0.052 mm² out of 4.41.
- [LIS2DW12 footprint](../../hardware/collar/Rogi.pretty/LIS2DW12.kicad_mod) uses copper-only pads with explicit filled F.Mask and F.Paste rectangles in the footprint. Check these **as plotted**, since pad-only readers can miss them. Lands 0.375 × 0.350, openings 0.415 × 0.390, paste 0.3375 × 0.315, or the rotated equivalents. Twelve regions per layer, 90% linear, 81% area. Mask expansion +0.020 per edge departs from the nominal ST example to avoid 0.050 webs. Measured web 0.110, nearest foreign trace 0.155 from opening, foreign copper 0.129 and any fill 0.090. This corrects the earlier local 0.055–0.060 trace clearance.
- Require green 1 oz LDI mask, check artwork registration and reject any automatic expansion, loss of independent openings or exposed neighboring trace. [JLC capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) allow 1:1 LDI, cite 0.090 to adjacent tracks and 0.10 web for green versus 0.13 for black/white. Recheck the whole panel at CAM, including fine-pitch sites outside this change. Trial 0.10 mm stencil gives rectangular area ratio 0.815. Confirm transfer, package standoff and no mask contact. Inspect paste volume uniformity with SPI (within 20% among lands), X-ray wetting, bridges and voids, avoid flex near the sensor and support the panel at separation.
- First article requires self-test and six static ±X, ±Y, ±Z orientations. Record offsets, sensitivity, cross-axis pickup and noise loose, after depaneling, clipped, enclosed and under representative strap load. Compare to DS11811 and the chosen wake threshold with margin. Prove orientation signs, interrupt clearing and no stuck, false or missed wakes after thermal and mechanical cycling.

### Microphone, GNSS and antenna

[The RF record](../../em/revd/README.md) explains the limiting V_MIC land and why C503 moved. SD to RF_IN is now 0.440 mm. At 5 µm pitch the local calculation fell from 7.726 to 1.219 fF. The separate air model showed **0.70 dB more** P1→P2 coupling at 915 MHz and **1.47 dB less** at 1575.42 MHz. These different tests cannot establish reception. Preserve AE501 unchanged pending the [Pulse drawing](https://yageogroup.com/content/datasheet/asset/file/DATASHEET_ANT3216LL15R1575A#page=3) questions. Keep the existing tuning links, empty shunts, RF return and full inner/back window. No strap or breakaway change.

## Verification

| Gate | Observed result |
|---|---|
| R01–R06, H05 | KiCad 10.0.4. All eight pages reviewed at fit and enlarged around hierarchy, protection, clocks, matches, ZOE, motion, translators and CTX. No new collision. Final raster comparison unchanged across all eight after serializer spacing correction. All eight original RGB crops exact. Konnect per-sheet overlap, floating-wire and unconnected-pin checks reported zero. |
| [Physical connectivity](../../hardware/collar/verification/connectivity.json) | Separate C and D KiCad XML netlists compared to each other and frozen membership, including opens. All 97 groups, 329 electrical pins, 85 references unchanged. All 48 MCU leads and 23 allocations checked against ST pin data, EP49 grounded. |
| [ERC](../../hardware/collar/verification/erc.rpt) and [DRC](../../hardware/collar/verification/drc.json) | Zero errors, warnings, exclusions, parity findings and unrouted connections with saved settings, full hierarchy, refill and all-track checks. No changes to project rules. |
| All severities explicitly enabled | [C ERC](../../hardware/collar/verification/revd/C-all-erc.rpt) and [D ERC](../../hardware/collar/verification/revd/D-all-erc.rpt) each have 28 warnings. [C DRC](../../hardware/collar/verification/revd/C-all-drc.json) and [D DRC](../../hardware/collar/verification/revd/D-all-drc.json) each have 12 route and 21 filter-parity warnings, zero errors, zero ignored categories, zero opens. |
| [CPL review](../../hardware/collar/verification/revd/placements.csv) and [BOM](../collar-bom.csv) | 76 top plus BT201 rear, all 77 values, packages, sides and quantities matched. Coordinates in CPL use negative Y. Bare J801/TP401/TP501 and five DNP sites omitted. KiCad rotation still needs assembler preview. |
| [Copper grid](../../hardware/collar/verification/copper.csv) and [routes](../../hardware/collar/verification/power-layout.json) | 765 segments, 175 vias. F/In1/In2/B 63.18/84.49/75.99/75.42% on 655.875 mm² substrate. Largest outer imbalance 40.06 pp in F2, inner 32.37 in D3. LX1 and LX2 remain 4.5773 and 4.8341 mm. Review bow and impedance on panel. |
| CAM and [mechanics](../../mechanical/revd/README.md) | Eleven artwork layers and drill exported for review. Ø0.20 plated ×175, Ø0.50 port ×1, Ø0.991 guides ×3. No thermal slot. 77 models, 2,926 package pairs, 313 case tests. Default artwork includes paste on empty tuning sites. Confirm authorized stencil omissions and rotations before producing any build set. |

The strict run promoted only the four ignored ERC and five ignored DRC categories to warnings in duplicate projects. The seven four-way junctions have matching physical sets and visible joins. The 21 naming filters cover L201, C401–414, L401–403, L405–406 and L501 using custom libraries. They repeat as parity warnings. Twelve track endpoints at seven unchanged via locations are off center on V_SYS, MIC_BCLK/WS, GNSS_EN/RX/TX and BAT control. One GNSS_EN segment has a new ID. All warning descriptions and positions agree across revisions. These remain review items, not evidence of an open or of a new mismatch. The other promoted categories were clear.

## Release holds in priority order

| Priority and first blocked stage | Owner and affected checks | Evidence, consequence and closure |
|---|---|---|
| 1 · Before using a real cell | Power, P01–P08, P10, B01/B04/B05 | [Power study](../power-c/README.md) shows a plausible 91 mA demand at 2.63 V and a persistent fault below the protector threshold. Test cold, aged and depleted source, insertion, inrush, cutoff, short protection and recovery on a current-limited emulator. Qualify thermal and pulse limits or redesign protection before a real cell. No onboard charger or USB source, so B02/B03/B06 are external to this PCB. |
| 2 · RF qualification | RF, I01/I09, H01/H02 | Close AE501 mark, split artwork and edge tolerance. Verify the stack and HSE startup, trim and burst drift above. Measure strap match, emissions and receiver protection before powered coexistence tests. |
| 3 · Panel and assembly | Manufacturing, L01–L06 | [D1 panel generated and checked](../panel/README.md). Confirm pricing, process, tab stress and placement. All Ø0.20 plated vias require epoxy fill and copper caps, including C503.2. Specify ENIG, Standard two-sided assembly, U501/U601 X-ray and special review of BT201/MK701. Verify C603 effective capacitance on first articles. |
| 4 · Bring-up | Firmware and electrical, P09, I02–I06, I10/I11, H03/H04 | [Sleep audit](sleep.md) specifies reset states, GPIO, DMA and timing work. Verify regulator and bias currents, mic logic margins, interrupts, stuck bus recovery, UART off-state and ADC settling. Probe local bypasses and R202 with short returns, J801 reset/SWD and TP501 recovery. Verify blank firmware recovery and flash/log/model/wear margins on the built image. No array or separate actuator, I07/I08. |
| 5 · Field use | Mechanical and compliance, E01–E04 | Verify finished envelope, contacts, sealing, acoustic response, heat, exposed pads, weather, breakaway and fault behavior off the animal. Qualify applicable US radio, EMC and battery requirements and delivery of a current fix under outage/retry conditions. |

### Cost and supply

[NDK snapshot](ndk.json) checked 20 December 2026 against [JLC C1986260](https://jlcpcb.com/partdetail/C1986260) and [LCSC](https://www.lcsc.com/product-detail/C1986260.html). Extended SMT, Economic and Standard listed, 44,316 retail and displayed, 43,878 screened, five minimum, zero fixed loss plus 0.2% indicated, no special X-ray flag. $0.4136 each at 1–9, $0.324 at 10–29, +$0.3090 at the first break versus SST. No stock reserved. Other rows retain their own check dates.

The unit BOM records the earlier design screen. Use [the later price and stock check](../panel/README.md#cost-and-availability) for the 46 codes, quantities, losses and order constraints. The total project cost remains unknown.

## Reproduction

From the root use KiCad 10.0.4, Poppler, rsvg-convert, the KiCad Python and a Python environment with Pillow, NumPy, SciPy, Matplotlib and Shapely 2. The [review script](../../tools/revd_review.sh) uses an archive of a224740, creates temporary CAM and retains review measurements. Production Gerbers are withheld pending approval. It does not change native design files.

```sh
export KICAD_PYTHON=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
python3 -B tools/check_collar.py
kicad-cli sch export pdf -o docs/collar-hierarchy.pdf hardware/collar/rogi-collar.kicad_sch
python3 -B tools/check_excerpts.py
sh tools/revd_review.sh
python3 -B tools/placement_rev_d.py
python3 -B tools/copper_report.py
```

Use the [3D rebuild](../models.md), [studio render](../blender.md) and [air comparison](../../em/revd/README.md#reproduction-and-test) for the remaining artifacts. For the extra audit repeat ERC/DRC as above with ignored checks promoted through Konnect on disposable copies. Compare warning types, positions, nets and items, allowing regenerated UUIDs. Re-exports may change document timestamps.
