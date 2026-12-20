# Rev A component search

**Later finding.** The [antenna comparison](antenna-choice.md) and [real land patterns](pcb-feasibility.md) supersede the initial antenna choice and receiver-placement assumptions.

**December 19, 2026, 8:06–8:08 PM Pacific.** The first ten entries are leads for fit and electrical review. The remaining nine are comparisons. No circuit, assembly order or purchase has been approved.

**Update after the fit study.** The [FreeCAD model](../mechanical/README.md) uses an 11.30 × 9.80 × 2.80 mm allowance for the MAX-M10S including the tab and solder. The table below retains nominal catalog dimensions. The [first antenna study](antennas.md) reserved a printed trial area. The [EM screen](../em/README.md) moved that trace to comparison status. The listed balun uses the high-power path. The lower-current [power estimate](power.md) depends on a separate low-power matching network. See the [battery screen](battery.md) before choosing a charger.

## Live stock comparison

MPNs link to JLCPCB. C-numbers link to LCSC. All 19 JLC records listed Extended SMT assembly. The LIS2DW12TR and MIA-M10Q-00B were Standard only. The other records indicated Economic and Standard at part level. Eligibility for an entire board is separate.

| Function | Manufacturer part | LCSC | Retail | JLC displayed | JLC limit | Screen | Constraint |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| LoRa + MCU | [STM32WLE5CCU6](https://jlcpcb.com/partdetail/C2888218) | [C2888218](https://www.lcsc.com/product-detail/C2888218.html) | 1,905 | 2,016 | 1,954 | **1,954** | 7 × 7 mm QFN, verify audio and RF integration |
| GNSS receiver | [MAX-M10S-00B](https://jlcpcb.com/partdetail/C4153167) | [C4153167](https://www.lcsc.com/product-detail/C4153167.html) | 1,404 | 1,485 | 1,409 | **1,409** | 9.7 × 10.1 × 2.5 mm, antenna separate |
| Accelerometer | [LIS2DW12TR](https://jlcpcb.com/partdetail/C189624) | [C189624](https://www.lcsc.com/product-detail/C189624.html) | 3,682 | 3,278 | 4,130 | **3,278** | Motion wake, Standard only, X-ray flag |
| MEMS mic | [MMICT5848-00-012](https://jlcpcb.com/partdetail/C20344623) | [C20344623](https://www.lcsc.com/product-detail/C20344623.html) | 678 | 1,023 | 782 | **782** | Acoustic wake, JLC review flag, verify package |
| GNSS antenna | [ANT3216LL15R1575A](https://jlcpcb.com/partdetail/C5561910) | [C5561910](https://www.lcsc.com/product-detail/C5561910.html) | 77 | 77 | 76 | **76** | 3.2 × 1.6 × 1.2 mm, needs RF test |
| 915 MHz antenna | [ACAG1204-915-T](https://jlcpcb.com/partdetail/C3284804) | [C3284804](https://www.lcsc.com/product-detail/C3284804.html) | 461 | 461 | 461 | **461** | 12 × 4 × 1.6 mm, needs RF test |
| RF matching/filter | [BALFHB-WL-02D3](https://jlcpcb.com/partdetail/C5350082) | [C5350082](https://www.lcsc.com/product-detail/C5350082.html) | 158 | 164 | 161 | **161** | QFN four-layer option, X-ray flag |
| Optional SPI NOR | [GD25Q16EEIGR](https://jlcpcb.com/partdetail/C2986331) | [C2986331](https://www.lcsc.com/product-detail/C2986331.html) | 2,606 | 2,606 | 2,472 | **2,472** | 2 MiB, 2.7–3.6 V, only if needed |
| Home USB–UART | [CH340C](https://jlcpcb.com/partdetail/C84681) | [C84681](https://www.lcsc.com/product-detail/C84681.html) | 52,917 | 53,751 | 53,751 | **53,751** | Verify reconnect and programming access |
| Home USB-C | [TYPE-C-31-M-12](https://jlcpcb.com/partdetail/C165948) | [C165948](https://www.lcsc.com/product-detail/C165948.html) | 213,125 | 236,045 | 219,830 | **219,830** | Two placements minimum, check shell tabs |
| Smaller LoRa + MCU | [STM32WL55JCI6](https://jlcpcb.com/partdetail/C2969982) | [C2969982](https://www.lcsc.com/product-detail/C2969982.html) | 1,000 | 1,000 | 999 | **999** | 5 × 5 mm BGA, X-ray, matching part below unavailable |
| Matching part for BGA | [BALFHB-WL-01D3](https://jlcpcb.com/partdetail/C5456127) | [C5456127](https://www.lcsc.com/product-detail/C5456127.html) | 1 | 1 | 0 | **0** | Zero screen quantity, X-ray |
| Smaller GNSS module | [MIA-M10Q-00B](https://jlcpcb.com/partdetail/C6990279) | [C6990279](https://www.lcsc.com/product-detail/C6990279.html) | 0 | 0 | 0 | **0** | 4.5 × 4.5 × 1 mm, no stock |
| Bare GNSS chip | [AT9850-F7N36](https://jlcpcb.com/partdetail/C49330025) | [C49330025](https://www.lcsc.com/product-detail/C49330025.html) | 32 | 32 | 31 | **31** | 5 × 5 mm plus external RF and clock circuitry |
| 915 MHz alternate | [MAN915C103](https://jlcpcb.com/partdetail/C42432011) | [C42432011](https://www.lcsc.com/product-detail/C42432011.html) | 356 | 356 | 356 | **356** | 10 × 3.2 mm, five placements minimum, test geometry unverified |
| 915 MHz alternate | [BW915MNX1304](https://jlcpcb.com/partdetail/C49330096) | [C49330096](https://www.lcsc.com/product-detail/C49330096.html) | 4,480 | 4,485 | 4,484 | **4,484** | Listed 10 MHz bandwidth cannot establish full 902–928 MHz coverage |
| 915 MHz alternate | [0915AT43A0026E](https://jlcpcb.com/partdetail/C2895677) | [C2895677](https://www.lcsc.com/product-detail/C2895677.html) | 0 | 0 | 0 | **0** | No stock |
| PDM mic alternate | [MMICT5838-00-012](https://jlcpcb.com/partdetail/C7230692) | [C7230692](https://www.lcsc.com/product-detail/C7230692.html) | ? | 1 | 0 | **0** | No immediate supply indicated, retail unresolved |
| Analog mic alternate | [MSM381ACB022](https://jlcpcb.com/partdetail/C51928209) | [C51928209](https://www.lcsc.com/product-detail/C51928209.html) | 3,495 | 3,496 | 3,471 | **3,471** | Requires analog capture, no autonomous wake |

**Reading the counts.** Retail is LCSC's separate inventory. The JLC limit is a storefront field interpreted by the keyboard project's checker. The screen takes the smaller of JLC's displayed stock and that limit. This is a conservative indicator, not manufacturer confirmation of allocation. A question mark means the exact part record was unavailable. Before ordering, reconcile quantities after attrition and minimums, actual JLC tier, review flags, feeder fees, rotations, stock and quoted cost in the uploaded assembly preview. No stock is reserved.

## What could change the shortlist

- **Radio and processor.** The [STM32WLE5CC datasheet](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf) lists 256 KiB flash, 64 KiB RAM and an I²S-capable SPI. Verify simultaneous digital audio, GNSS, radio, debug and storage use with a concrete pin and DMA map. The [matching component guidance](https://www.st.com/resource/en/application_note/an6322-guidelines-to-select-the-right-ipd-balfhblbwl0xd3-for-stm32wl5xex-reference-design-stmicroelectronics.pdf) ties a candidate to the package, RF path and stackup. No layer count is fixed yet. The smaller [STM32WL55](https://www.st.com/resource/en/datasheet/stm32wl55jc.pdf) has a different implementation cost.
- **GNSS.** The [MAX-M10S datasheet, pp. 5, 12–13 and 17](https://content.u-blox.com/sites/default/files/MAX-M10S_DataSheet_UBX-20035208.pdf) shows why a module is attractive if it fits. Verify backup supply, real acquisition time, startup peak and antenna clearance. The smaller [MIA-M10Q](https://content.u-blox.com/sites/default/files/documents/MIA-M10Q_DataSheet_UBX-22015849.pdf) has no immediate stock. The [AT9850 specification](https://atta.szlcsc.com/upload/public/pdf/source/20251203/9D4AD748C1F00F22E63BBDA4B725B068.pdf) needs suffix verification and a full supporting-parts comparison before claiming an area saving.
- **Antennas.** The [Pulse GNSS reference board, p. 3](https://yageogroup.com/content/datasheet/asset/file/DATASHEET_ANT3216LL15R1575A#page=3) is 90 × 40 mm. The [Abracon 915 MHz evaluation board, p. 2](https://abracon.com/datasheets/ACAG1204-915-T.pdf#page=2) is 90 × 50 mm. These are test setups, not minimum dimensions. Neither establishes performance inside Ø31.9 mm. Inspect matching, antenna interaction, ground geometry and orientation. Verify both fixes and packet delivery with a representative battery and enclosure near a body surrogate.
- **Motion and sound.** The [LIS2DW12 datasheet](https://www.st.com/resource/en/datasheet/lis2dw12.pdf) supports motion wake. The [TDK T5848 datasheet, pp. 5–7 and 19](https://datasheet.lcsc.com/datasheet/pdf/d238399e4bf2efa674db85db7a27f06b.pdf?productCode=C20344623) lists a typical 20 µA analog activity mode at 1.8 V with clock off and a 60 dB SPL minimum threshold at 1 kHz in that mode. Verify sensitivity to actual vocalizations through the enclosure, false wakes, I²S clocking and logic voltages. JLC's 3.5 × 2.5 mm description conflicts with the manufacturer's 3.50 × 2.65 × 0.98 mm drawing. Check the land pattern and bottom acoustic port before layout. The [analog alternative](https://atta.szlcsc.com/upload/public/pdf/source/20250928/500D3A118D8DBE9E809F2759F28F34FA.pdf) trades the digital interface for an analog path.
- **Mac Mini.** A USB–UART bridge and receptacle are candidate parts from the previous speaker project. The radio MCU lacks native USB. Verify both plug orientations, shell soldering, [macOS serial support](https://www.wch-ic.com/downloads/CH341SER_MAC_ZIP.html), automatic reconnection and access to SWD and [boot recovery](https://www.st.com/resource/en/application_note/cd00167594-stm32-microcontroller-system-memory-boot-mode-stmicroelectronics.pdf). The USB parts here are for the home station. Collar charging is undecided.
- **Battery and charging.** Still open. A [301020 listing](https://www.amazon.com/dp/B07TWHGHW4) did not establish maximum installed pack dimensions or allowable pulse current. Obtain the protected pack drawing including termination and expansion allowance, charge limits, pulse and continuous ratings, and temperature limits. Verify load transients and cutoff behavior before choosing a charger. Do not infer a pack's safety or capacity from a size code.

## First calculations to verify

These examples show the scale of the tradeoffs. They are not runtime predictions.

- **Height is the first fit check.** If the cell sits behind the 2.5 mm GNSS module, an illustrative 0.8 mm PCB and two 0.8 mm enclosure walls leave 8.0 − 2.5 − 0.8 − 1.6 = **3.1 mm** for the cell and everything else in that cross-section. That is before solder height, tolerances, insulation, sealing, leads, compression clearance and swelling. These are trial dimensions only. Compare an offset cell arrangement before committing to a board outline.
- Five-minute intervals give 144 scheduled readings in 12 hours, or 288 in 24 hours. At an illustrative 32 bytes per record, that is 4,608 or 9,216 bytes. Check the compiled firmware and model size, erase-page layout, wear, metadata and burst storage before deciding on [external flash](https://www.gigadevice.com/product/flash/spi-nor-flash/gd25q16e). One second of 16 kHz, 16-bit mono audio alone takes 32,000 bytes.
- For the MAX-M10S default constellation at 3 V, typical acquisition draws 11.5 mA on VCC plus 2.3 mA on V_IO. In a 12-hour example, 144 attempts averaging 5 seconds consume **8.28 mWh** at the receiver rails. At 30 seconds they use **49.68 mWh**. Energy in mWh equals 3 V × 13.8 mA × 144 × seconds / 3,600. Include timeouts, backup, startup, MCU, audio, motion, power conversion and LoRa separately. Measure acquisition and failures under trees and near houses.
- The WLE5's typical 4.82 mA receive current at 3 V would take about **174 mWh** over 12 hours of continuous listening. Compare brief receive windows after ordinary reports with the desired find-request delay. A sleeping radio cannot hear an arbitrary request instantly.
- [JLCPCB's published fee table](https://jlcpcb.com/help/article/pcb-assembly-price) lists Standard single-sided setup plus stencil at $25.56 + $8.21 per design, or $33.77, before boards, components, placement, feeders, X-ray, freight and taxes. Double-sided Standard setup plus stencil alone is $67.54. Quote the actual collar and base separately. The complete $300 target remains unverified.

## Repeat the stock screen

Run from the repository root with Python 3.9 or later. This sends only public part numbers to supplier storefronts and uses no credentials. It does not create a cart.

```sh
python3 tools/check_stock.py C2888218 C4153167 C189624 C20344623 C5561910
python3 tools/check_stock.py C3284804 C5350082 C2986331 C84681 C165948
```

Each line is a JSON record. A nonzero result signals incomplete or mismatched identities or an invalid request. A zero exit code means the supplier identities matched, even if stock is zero. Recheck the dated counts before any procurement decision. The storefronts can change. [LCSC's official API](https://www.lcsc.com/agent/) is optional and requires approved credentials.
