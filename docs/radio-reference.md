# STM32WLE5 low-power 915 MHz front end

**Rev A reference.** Rev B keeps this topology and changes five matching parts. Use the [routed comparison](../em/ac-b/README.md) and [review BOM](collar-bom.csv) for current values.

**December 19, 2026 · Schematic starting point.** Use the low-power PA and an external transmit/receive switch. The component topology follows [ST AN5457 Rev 3, Fig. 67, p. 47](https://www.st.com/resource/en/application_note/an5457-rf-matching-network-design-guide-for-stm32wl-series-stmicroelectronics.pdf#page=47). The values below are a project calculation using ST’s **UFQFPN48, 915 MHz** data. They require tuning on the assembled board.

[ST DB4597, pp. 5–7](https://www.st.com/resource/en/data_brief/stdes-wl5u4sbb.pdf#page=5) identifies [MB1720 / STDES-WL5U4SBB](https://www.st.com/en/evaluation-tools/stdes-wl5u4sbb.html) as the four-layer discrete reference with an 864–928 MHz, 15 dBm option. The [schematic](https://www.st.com/resource/en/schematic_pack/mb1720_schematics.zip), [BOM](https://www.st.com/resource/en/bill_of_materials/mb1720_bom.zip) and [layout](https://www.st.com/resource/en/board_manufacturing_specification/mb1720_bdp.zip) downloads timed out. Compare those files with the final placement before release. AN5457 Table 4 combines an 868 MHz QFN transmitter example with a 915 MHz BGA receiver example. Its values cannot be assumed correct for this package and band. The corresponding integrated part would be [BALFHB-WL-05D3](https://www.st.com/resource/en/datasheet/balfhb-wl-05d3.pdf), for which I did not verify a JLC listing. The previously screened -02D3 serves the high-power PA.

## Connectivity

Names below follow the application note for cross-checking and are local to this document. All capacitor values are pF except where marked. All inductors are nH. DNP means provision the pads and omit the component on the first build.

| Function | Connect |
| --- | --- |
| MCU supply | Tie STM32WLE5CCU6 lead 25 VDDPA and 29 VDDRF1V55 externally to 45 VFBSMPS, nominal 1.55 V. Lead 28 VDDRF follows VDD and VDDSMPS. Ground exposed pad 49. Keep 23 RFO_HP unconnected and never select the HP PA. Follow the chosen regulator configuration for the rest of the MCU supply and local bypass network. |
| PA bias | 24 VR_PA to C9 47 nF and C10 68, each to ground. Connect L6 47 between VR_PA and TX_A. Never drive VR_PA from a supply rail. |
| PA output | 22 RFO_LP through L1 3.9 to TX_A. C1 6.8 from TX_A to ground. The choke L6 joins **after L1**. |
| Second harmonic trap | L2 3.0 **in parallel with** C2 2.5, both from TX_A to TX_B. C3 4.7 from TX_B to ground. |
| TX branch | TX_B through C4 68 to TX_C, then L3 9.1 to SW_TX. C5 3.3 from SW_TX to ground. |
| RX branch | SW_RX through C11 5.6 to lead 20 RFI_P. L5 11 between 20 RFI_P and 21 RFI_N. C12 3.0 from 21 to ground. Optional C13 from SW_RX to ground, DNP. |
| BGS12SN6 | 1 RF2 to SW_TX, 2 to ground, 3 RF1 to SW_RX, 4 Vdd to RF_SW_EN, 5 RFin to RF_COM, 6 CTRL to RF_TX_EN. Trial 1 nF from 4 to ground. |
| Wire launch | RF_COM through C6 68 to ANT_A. C7 DNP from ANT_A to ground. Fit a 0 Ω link at L4 from ANT_A to ANT_B. C8 DNP from ANT_B to ground. ANT_B leads to the retained wire feed. Tune C7/L4/C8 separately from the PA and receiver match. |

[ST DS13105 Rev 12, pp. 20–25 and 51–56](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=20) defines the regulator and pins. [AN5457 §5.1.4](https://www.st.com/resource/en/application_note/an5457-rf-matching-network-design-guide-for-stm32wl-series-stmicroelectronics.pdf#page=21) specifies the choke and bypass values. C4, C11 and C6 keep DC off the three switch RF ports. Do not drive the antenna directly from RFO_LP.

## Switch control and land pattern

**Rev A wiring** uses PA5 through R403 (220 Ω) to switch pin 4 with 1 nF local bypass. PA4 drives pin 6 through R404 (10 kΩ) with R401 (100 kΩ) to ground. Allow 20 µs after the supply has settled before use. Verify both rails and the control timing on the bench. The wire link in the table is R402 on the board. The unpopulated tuning capacitors are C407, C408 and C413.

The [Infineon BGS12SN6 Rev 2.3, Tables 2–8 and Figs. 2–7](https://datasheet.lcsc.com/datasheet/pdf/ac3e9e07eb09803f35261a40b46b0e8a.pdf?productCode=C114953#page=8) specifies supply current of 100 µA typical, 180 µA maximum. The [proposed MCU assignments](../hardware/collar/verification/stm32.csv) use PA5 lead 13 to power the switch and PA4 lead 12 to select TX. These differ from the MB1720 example firmware.

1. Keep the PA off. Set RF_TX_EN low before raising RF_SW_EN. Wait at least 15 µs **after the supply is valid**. Low selects RX.
2. For TX, raise RF_TX_EN, allow at least 0.5 µs for selection plus implementation margin, then enable the low-power PA. Stop the PA before changing paths.
3. Return RF_TX_EN low before turning off RF_SW_EN. Check GPIO levels and reset behavior on the assembled unit. The switch requires 1.8–3.5 V at pin 4. CTRL high must be at least 1.35 V and at most the actual switch supply. A nominal 1.8 V GPIO leaves no allowance for rail tolerance or GPIO drop. Confirm sequencing and margins or change the supply arrangement.

Body 0.70 × 1.10 mm nominal, 0.40 high maximum. For Fig. 2 orientation, viewed from the top with +y upward, pins 4, 5, 6 run down the left at x = −0.20 mm and 3, 2, 1 down the right at +0.20. Row centers are +0.40, 0, −0.40. The lower-right pad is pin 1. Use six 0.25 mm square non-solder-mask-defined lands. Fig. 5 shows a common mask opening and Ø0.25 mm stencil apertures for a 100 µm stencil. Check the assembled rotation and stencil with JLC.

## 915 MHz calculation

[AN5457 Tables 14 and 17, pp. 61 and 64](https://www.st.com/resource/en/application_note/an5457-rf-matching-network-design-guide-for-stm32wl-series-stmicroelectronics.pdf#page=61) give a TX load of 14.25 + j1.24 Ω at point 2 and a differential RX source of 60 + j100 Ω. The TX measurement is 13.8 dBm, 24.46 mA at 3.3 V under ST’s load-pull conditions. ST uses PA duty cycle 0x04, HpMax 0, PaSel 1 and power 0x0E. The point is an impedance target, not an installed output or current guarantee.

The ideal circuit below computes impedances looking **outward** at the MCU pins, with an ideal selected switch and 50 Ω termination. At 915 MHz it gives 14.86 + j1.12 Ω TX and 60.52 + j97.56 Ω RX. The L2/C2 parallel resonance is 1.838 GHz. These results exclude PCB, package interconnect, inductor loss, parasitics, wire mismatch and body loading. They give no measured harmonic attenuation, radiated power or receiver sensitivity.

```python
from math import pi

def parallel(*values):
    return 1 / sum(1 / z for z in values)

for mhz in (902, 915, 928):
    jw = 2j * pi * mhz * 1e6
    def L(nh): return jw * nh * 1e-9
    def C(pf): return 1 / (jw * pf * 1e-12)
    line = 50 + C(68)
    b = parallel(C(4.7), C(68) + L(9.1) + parallel(line, C(3.3)))
    a = parallel(C(6.8), L(47) + C(47000 + 68), b + parallel(L(3), C(2.5)))
    tx = L(3.9) + a
    rx = parallel(L(11), C(5.6) + line + C(3))
    print(mhz, tx, rx)
```

## Assembly screen

[Stock checks](../tools/check_stock.py) ran on December 20 at 05:35–05:37 UTC, still December 19 in California. Each exact MPN matched both storefronts. All were listed SMT for Economic and Standard with no review or X-ray flag. The jumper is Basic, all other rows Extended. Quantities are the lesser of JLC’s display and `canPresaleNumber`, followed by separate LCSC retail stock. Dollar prices are JLC first-tier unit prices. The last column gives the matching order and placement minimum fields, then the fixed loss field. The reported loss ratio was 0.4% except switch and L3 at 0.2%. Check actual small-run minimum charges and placement eligibility in the assembled quote.

| Reference | MPN | JLCPCB | JLC / LCSC | USD through quantity | Minimum / loss |
| --- | --- | --- | ---: | ---: | ---: |
| Switch | BGS12SN6E6327XTSA1 | [C114953](https://jlcpcb.com/partdetail/C114953) | 31,677 / 31,733 | 0.5194 to 9 | 5 / 0 |
| L1 | LQW15AN3N9B80D | [C1329507](https://jlcpcb.com/partdetail/C1329507) | 9,527 / 9,480 | 0.1008 to 49 | 5 / 2 |
| L2 | LQW15AN3N0B80D | [C2041661](https://jlcpcb.com/partdetail/C2041661) | 7,912 / 7,575 | 0.1340 to 49 | 5 / 4 |
| L3 | LQW15AN9N1G80D | [C7216818](https://jlcpcb.com/partdetail/C7216818) | 6,057 / 6,060 | 0.1075 to 49 | 5 / 0 |
| L5 | LQW15AN11NG00D | [C113109](https://jlcpcb.com/partdetail/C113109) | 34,041 / 34,630 | 0.0722 to 99 | 5 / 4 |
| L6 | LQW15AN47NG00D | [C22334](https://jlcpcb.com/partdetail/C22334) | 197,116 / 197,130 | 0.0476 to 99 | 20 / 8 |
| C1 | GJM1555C1H6R8WB01D | [C2169817](https://jlcpcb.com/partdetail/C2169817) | 4,290 / 4,320 | 0.0772 to 99 | 5 / 4 |
| C2 | TCC0402COG2R5B500AT | [C18164595](https://jlcpcb.com/partdetail/C18164595) | 9,938 / 9,920 | 0.0017 to 99 | 20 / 10 |
| C3 | GJM1555C1H4R7WB01D | [C88894](https://jlcpcb.com/partdetail/C88894) | 34,478 / 34,520 | 0.0585 to 199 | 5 / 4 |
| C4, C6, C10 | GRM1555C1H680GA01D | [C237510](https://jlcpcb.com/partdetail/C237510) | 9,379 / 9,500 | 0.0183 to 499 | 20 / 10 |
| C5 | GJM1555C1H3R3WB01D | [C88892](https://jlcpcb.com/partdetail/C88892) | 1,158 / 1,860 | 0.0313 to 199 | 5 / 4 |
| C9 | GRM155R71C473KA01J | [C2168391](https://jlcpcb.com/partdetail/C2168391) | 7,230 / 7,300 | 0.0062 to 999 | 20 / 10 |
| C11 | GJM1555C1H5R6WB01D | [C882559](https://jlcpcb.com/partdetail/C882559) | 8,588 / 8,580 | 0.0635 to 99 | 5 / 4 |
| C12 | GJM1555C1H3R0WB01D | [C161318](https://jlcpcb.com/partdetail/C161318) | 6,369 / 6,530 | 0.0790 to 99 | 5 / 8 |
| Switch bypass | GRM1555C1H102JA01D | [C76947](https://jlcpcb.com/partdetail/C76947) | 1,035,339 / 991,400 | 0.0067 to 999 | 20 / 12 |
| L4 jumper | 0402WGF0000TCE | [C17168](https://jlcpcb.com/partdetail/C17168) | 11,744,908 / 5,541,800 | 0.0010 to 999 | 20 / 10 |

First-tier arithmetic for 18 fitted placements is $1.3615 per set before minimums, loss, extended feeder charges, assembly and shipping. This omits MCU, wire, feed hardware and protection.

## Layout checks

- Place the RF passives on the MCU side directly at pins 20–24. Keep each tuned section short. Put the RX bridge across the differential pins. Give C12 a short ground return. Keep the PA path away from the input pair and GNSS. Connect shunts and switch ground directly to a continuous adjacent reference plane. Avoid common inductive returns, long test stubs and parallel coupled inductors. Calculate the 50 Ω sections from the actual fab stack.
- The [Murata LQW15AN 80 series, p. 12](https://datasheet.lcsc.com/datasheet/pdf/0a7bda8eaed625bb682e5c44cc66fe1b.pdf?productCode=C1329507#page=12) uses 0.41 × 0.66 mm lands centered at ±0.505 for L1/L2/L3. The [00 series, p. 9](https://datasheet.lcsc.com/datasheet/pdf/256bf35431937fe991a11221377bb239.pdf?productCode=C113109#page=9) uses 0.35 × 0.65 centered at ±0.425 for L5/L6. Both are imperial 0402. The recommended stencil thickness ranges meet at 100 µm.
- A trial capacitor land 0.42 × 0.52 mm centered at ±0.42 gives a 0.42 gap within the [Murata 15-size reflow guide, Table 2](https://datasheet.lcsc.com/datasheet/pdf/bb7c7daf22f40d74dc9493dcdcae707d.pdf?productCode=C88892#page=176) and [CCTC 0402 reflow guide](https://datasheet.lcsc.com/datasheet/pdf/71a9f8eccc4da164324d4a716182c5e3.pdf?productCode=C18164595#page=50). Verify mounted Q and self-resonance, especially the notch capacitor.
- First check conducted TX current, output and harmonics and conducted RX sensitivity into a controlled fixture across 902–928 MHz. Infineon’s 824–915 MHz insertion-loss row stops at 915. Check the upper channels explicitly. Then tune the [strap wire](strap-wire.md) in the sealed, loaded enclosure and verify [GNSS isolation](antennas.md#protect-the-gps-input-before-transmitting) before powered coexistence tests.
