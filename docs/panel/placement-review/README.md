# Rogi D1 · Five individual boards · Placement review

**20 December 2026 · Saved to cart · Hold for factory proof.** The [five-board cart item](../five-quote-2026-12-20.md) uses [Rogi-D1-review-CPL.csv](Rogi-D1-review-CPL.csv). The original [single-board Gerbers and BOM](../../../hardware/panel/jlcpcb/single/README.md) are unchanged. Keep the original CPL as a baseline only. The six-up, partial panel and base station are outside this review.

[Open the pin-one guide at full size](pin-one.svg) · [JLCPCB top-side readback](preview-top.csv) · [Konnect corrections](rotation-policy.json) · [Recheck script](../../../tools/panel/check_placements.py)

![D1 top-side assembly guide showing the physical pin-one lands and reviewed JLCPCB angles](pin-one.svg)

## Factory checks that remain open

1. **AE501 needs a physical orientation check.** Put S1 on the split left land, S2 on the grounded right land. With the flat GPS edge up, the broad blue ceramic area belongs at lower left and its short finger at upper right. The silver metal is the complementary pattern. [Pulse V1 pp. 2–3](https://yageogroup.com/content/datasheet/asset/file/DATASHEET_ANT3216LL15R1575A#page=3) and [Yageo V0 Fig. 4](https://media.digikey.com/pdf/Data%20Sheets/Yageo%20PDFs/ANT3216LL15R1575A_Rev_Feb_2017.pdf#page=4) agree. JLCPCB rendered that pattern at 180°. The catalog's numbered pad order instead favors 0°. Require a marked top view or part photo tying the actual S1 termination to the feed. Do not infer it from a generic dot, the printed reference or a numeric angle alone.
2. **U401 needs solder-mask review.** The plotted openings measure 0.35 mm across at 0.40 mm pitch, leaving 0.05 mm between them. [JLCPCB lists 0.10 mm for a green 1 oz solder-mask bridge](https://jlcpcb.com/capabilities/pcb-capabilities). [Infineon Fig. 5](https://datasheet.lcsc.com/datasheet/pdf/ac3e9e07eb09803f35261a40b46b0e8a.pdf?productCode=C114953#page=14) shows a common opening over six 0.25 mm square lands and six separate Ø0.25 mm stencil apertures. Confirm the actual mask treatment, nearby trace coverage and separate paste deposits on the production files. No mask edits were made.
3. **Review the engineer-prepared placement and fabrication files before release.** Keep both confirmation options enabled. [JLCPCB explains when the assembly file becomes available](https://jlcpcb.com/help/article/how-to-check-and-confirm-parts-placement-before-assembly). The quote preview is automatic and [its marker can have different meanings](https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2). Check the physical marks and lands below, including the port, clip, antenna and three capacitors that lacked detailed models. Do not apply the rotation corrections a second time.

### Instructions saved in the JLCPCB cart

Both remarks were read back from Product Details. JLCPCB has yet to confirm the antenna termination or mask treatment. Keep the collar in the cart pending the base station.

**Assembly remark** · 495 of 500 characters

> 5 singles, lead-free both sides. Keep tabs off GPS, mic & SWD. ZOE-M8Q-0 only. Keep 12 separate LIS2DW12 paste windows, split TPS63900 EP paste, BT201 paste on feet only, mic port clear. Confirm AE501 per Pulse p.3 with GPS edge up. S1 on split left pads, S2 GND right, broad blue lower left, blue finger upper right. Confirm U401 common mask opening per Infineon Fig 5 with 6 separate paste apertures. Check all rotations incl U301 pin 1 vs silk. Hold for approval of tabs, stencil & placement.

**PCB remark** · 196 of 200 characters

> 5 singles. Add/remove rails. JLC04081H-3313, 0.8 mm. Keep RF widths & antenna window. Epoxy fill + Cu cap 175 x 0.20 mm vias/PCB (IPC-4761 VII). Keep 4 NPTH open. Confirm U401 mask (0.05 mm webs).

## Orientation decisions

Six independent component reviews covered power, radio and clocks, GNSS, motion and sound, translators and retainer. A seventh reviewer checked the antenna conflict separately. **Eleven rotations changed** in the single-board CPL. The table uses **absolute [JLCPCB angles](https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly)** in degrees. The Konnect policy stores additive corrections modulo 360. Keep the top flat edge above the SWD contacts. Left and right refer to the mounted part viewed from above.

| Reference | First → reviewed | Physical check and drawing |
|---|---:|---|
| U201 | 0 → 270 | Upper left VDD, three lands per side, exposed pad 7 to CELL_N. [XB6166IS Rev 0.6 pp. 2, 10–11](https://datasheet.lcsc.com/lcsc/1809131533_XySemi-XB6166IS_C94310.pdf#page=2) |
| U202 | 180 unchanged | Lower right EN, VIN lower left, ground exposed pad with two paste windows. [TPS63900 SLVSET3D pp. 3, 37](https://www.ti.com/lit/ds/symlink/tps63900.pdf#page=3) |
| U203 and U204 | 0 → 180 each | IN upper left, GND middle left, ON lower left, NC lower right. [TPS22919 SLVSEN5B pp. 3, 24](https://www.ti.com/lit/ds/symlink/tps22919.pdf#page=3) |
| U301 | 0 → 270 | Upper left on the left edge, PB3/SWO at the triangle. RF pins 20–24 along the bottom. OSC pins 26–27 on the right. [STM32WLE5 DS13105 Rev 12 pp. 51, 137–138](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=51) |
| U401 | 90 → 180 | RF2_TX upper right. Top row 3, 2, 1. Bottom row 4, 5, 6. [BGS12SN6 Rev 2.3 pp. 12–15](https://datasheet.lcsc.com/datasheet/pdf/ac3e9e07eb09803f35261a40b46b0e8a.pdf?productCode=C114953#page=12) |
| U501 | 0 unchanged | A1 GND upper left, A4 RF_IN fourth from left on top, J1/J2 VCC lower left. [ZOE-M8 UBX-16030136 R10 Fig. 9](https://content.u-blox.com/sites/default/files/ZOE-M8_HIM_UBX-16030136.pdf#page=16) and [UBX-16008094 R10 §8.5](https://content.u-blox.com/sites/default/files/ZOE-M8_DataSheet_UBX-16008094.pdf#page=30) |
| U601 | 90 → 0 | SCL lower left, SDA lower right, VDD_IO upper left. Preserve 12 distinct paste windows. [LIS2DW12 DS11811 Rev 9 pp. 4, 56–57](https://www.st.com/resource/en/datasheet/lis2dw12.pdf#page=56) |
| U701 | 0 → 270 | IN upper left, GND and EN beneath, only two leads on the right. [TPS7A02 SBVS277C pp. 3, 45](https://www.ti.com/lit/ds/symlink/tps7a02.pdf#page=3) |
| U702 | 90 → 0 | VCCA lower left, OE at left and GND on right. [TXU0304 SCES935A pp. 4, 36–37](https://www.ti.com/lit/ds/symlink/txu0304.pdf#page=4) |
| U703 | 180 → 90 | VCCA lower right, GND middle right, VCCB lower left. [TXU0101 SCES940A pp. 3, 31](https://www.ti.com/lit/ds/symlink/txu0101.pdf#page=3) |
| MK701 | 0 → 180 | WS upper right, VDD lower right. Port to the left over the drill at X 91.642, Y −90.950 mm, 0.708 mm left of center. Eight Ø0.24 mm paste dots on the ground ring. [TDK T5848 DS-000479 Rev 1.0 pp. 10, 37, 39](https://invensense.tdk.com/wp-content/uploads/2024/04/DS-000479-T5848-Datasheet-v1.0.pdf#page=39) |
| AE501 | 0 → 180 | S1 split left, S2 right. The reviewed preview agrees with the physical motif. See the unresolved numbering conflict above. |
| Y301 | 0 unchanged | Pin 1 lower left on OSC_IN, pin 3 upper right, case grounds 2 and 4. [NDK NX2016SA 2018-03-26 p. 1](https://datasheet.lcsc.com/datasheet/pdf/0f4a170f8b3efa2349190a8115e046dc.pdf?productCode=C1986260) |
| Y501 | 0 unchanged | Two terminals on a horizontal axis. Pad 1 left on RTC_I. [ECS ECX-12 2022 p. 1](https://www.ecsxtal.com/store/pdf/ECX_12.pdf#page=1) |
| BT201 | 180 unchanged | **Rear view** with + OUT readable. Scallop toward the GPS edge, folded stops toward the RF edge, positive emboss on the left. Two PACK_P feet and an unpasted CELL_N center. [MYOUNG MY-CP-0120 A/0 sheet 1](https://datasheet.lcsc.com/datasheet/pdf/29faee62236b2a75c4d95bac879f9a78.pdf?productCode=C964833#page=1) |

## Evidence and limits

- **File identity.** The KiCad 10.0.4 board, 11 Gerbers and two drills match the quoted design. A fresh Konnect export reproduced the original CPL byte for byte. The second export with the [per-reference policy](rotation-policy.json) changed angles only. Gerbers and drills matched after excluding timestamps. The revised CPL SHA-256 is `e3a6e4b94b34ce6e3768785d9a6d1a1e6c70b502343a86f13081d85d7bd1cbcc`.
- **Electrical.** All 311 unique fitted reference/pin pairs agreed between the schematic netlist and IPC-2581 copper. Configured ERC and DRC after refill reported no errors, warnings, parity failures or unrouted items. Project check settings still apply. These checks do not prove physical placement.
- **Population.** The raw Konnect package reports an incomplete BOM/CPL match because its BOM also lists five empty tuning sites C407/C408/C413/C502/C503 and three PCB features J801/TP401/TP501. Use the [curated BOM](../../../hardware/panel/jlcpcb/single/Rogi-D1-single-BOM.csv). It has exactly the 77 fitted references. JLCPCB deselected BT201 and MK701 on reprocessing. Both were reselected, then all [46 part numbers, quantities and prices](../five-parts-2026-12-20.csv) matched. The five boards total 385 placements. Leave the empty sites unpopulated and check their retained paste openings.
- **Independent rotation check.** The [catalog snapshot](catalog.json) records package UUIDs, source response hashes and grouped pad offsets in mm from the [EasyEDA product endpoint](https://easyeda.com/api/products/C2888218/components?version=6.4.19.5) by C-number. For each PAD record, subtract the package origin, invert Y, multiply by 0.254 and average repeated pad numbers. Compare the four cardinal rotations with IPC-2581, using the same pin identifiers. All 11 ICs, the mic and both crystals favor the reviewed angles across 185 numbered contacts. RMS differences describe different land geometries. U703 has the largest of these at 0.263 mm versus 1.573 mm for the next rotation. This is an orientation check, independent of lead overlap or placement tolerances.
- **Passives.** All 61 unpolarized parts agree with the copper axes, 35 horizontal and 26 vertical. Of those, 58 also matched catalog geometry. C404/C406/C410 are Murata GRM1555C1H680GA01D, C237510. The catalog lookup returned no footprint and the 3D view showed checkerboards. Their centroids and horizontal axes were checked against IPC-2581 and the simplified view. Verify 0402 end alignment in the final proof.
- **Vendor readback.** The final clean upload used no manual placement offsets. The [76 visible top labels](preview-top.csv) were read from JLCPCB's simplified view. Use the unrotated label rectangle center, the negative of the SVG rotation and inverted Y. Register on U301 and calibrate X scale from U202 to U301, 4.47 mm at 30.2533532 display units/mm. Every angle agreed. The largest relative position residual was 0.000001 mm after rounding. This checks file interpretation, not pick-and-place accuracy. The sole bottom item was checked separately in the detailed view against the clip geometry. An intermediate alignment view showed displaced models. The draft was reloaded and the original reviewed file reapplied before the final checks.

## Repeat the comparison

Run from the repository root. The script reads the dated quote snapshot. Any new vendor upload requires a fresh placement inspection, including the two difficult parts. The script deliberately rejects a changed board, BOM or Gerber ZIP.

```sh
review_dir=$(mktemp -d)
kicad-cli pcb export ipc2581 --precision 6 -o "$review_dir/board.xml" hardware/collar/rogi-collar.kicad_pcb
kicad-cli sch export netlist --format kicadxml -o "$review_dir/sch.xml" hardware/collar/rogi-collar.kicad_sch
python3 -B tools/panel/check_placements.py "$review_dir/board.xml" "$review_dir/sch.xml"
```
