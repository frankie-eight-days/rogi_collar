# Collar schematic references

These eight small excerpts support specific checks on the [Rev A schematic](../collar-hierarchy.pdf). Each image opens at full resolution. The source links go to the original page for operating conditions, footnotes and surrounding instructions. References and pin assignments follow the [review BOM](../collar-bom.csv), [MCU mapping](../../hardware/collar/verification/stm32.csv) and [connectivity report](../../hardware/collar/verification/connectivity.json).

## 01 · System overview

[Sub-GHz radio architecture](overview.png) · [STMicroelectronics STM32WLE5/E4, DS13105 rev 12, Figure 2, p. 19](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=19)

U301 includes the radio modem and RF transceiver. The connection from the CPU to the radio is internal. The separate RF sheet shows the low-power output, differential receive pair, switch and passive network between that transceiver and the strap wire.

## 02 · Power and protection

[Load switch diagram](power.png) · [Texas Instruments TPS22919, SLVSEN5B, revised May 2019, p. 1, simplified schematic](https://www.ti.com/lit/ds/symlink/tps22919.pdf#page=1)

The diagram shows an optional external discharge resistor. U203 and U204 connect QOD pin 5 directly to output pin 6, so the external resistance is zero. [Table 2, p. 14](https://www.ti.com/lit/ds/symlink/tps22919.pdf#page=14) explains why each output discharges through the internal path when disabled. Check the switched divider and GNSS rail separately. The retained backup supply must stay outside that path.

## 03 · Radio controller

[PWR_CR5 bits 15 through 10](controller.png) · [STMicroelectronics STM32WLEx reference manual, RM0461 rev 11, §5.5.8, p. 218](https://www.st.com/resource/en/reference_manual/rm0461-stm32wlex-advanced-armbased-32bit-mcus-with-subghz-radio-solution-stmicroelectronics.pdf#page=218)

Keep SMPSEN, bit 15, clear. U301 leaves the switching node open. The sub-GHz radio also controls the regulator. Select LDO in its regulator-mode command and check both settings after low-power transitions. [DS13105 rev 12, Figure 8, p. 27](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=27) shows the corresponding LDO-only connection on the right. Preserve reserved bits at reset values.

## 04 · 915 MHz front end

[Switch truth table](radio.png) · [Infineon Technologies BGS12SN6, revision 2.3, 7 September 2016, Table 2, p. 8](https://datasheet.lcsc.com/datasheet/pdf/ac3e9e07eb09803f35261a40b46b0e8a.pdf?productCode=C114953#page=8)

U401 routes RF1 to the receive network and RF2 to the transmit network. Keep PA4 low before applying power with PA5. Allow the supply to settle and observe the [switch timing requirements](../radio-reference.md) before asserting transmit. The truth table assumes a powered switch.

## 05 · Satellite positioning

[UART and DDC columns](gnss.png) · [u-blox ZOE-M8 series hardware integration manual, UBX-16030136 R10, 14 October 2021, Table 2, p. 8](https://content.u-blox.com/sites/default/files/ZOE-M8_HIM_UBX-16030136.pdf#page=8)

U501 leaves D4 open for UART. Receiver J5 transmits to PA3 and J4 receives from PA2. The omitted column covers SPI with D4 grounded. The host must release the UART pins before the GNSS supply turns off. See [receiver power sequencing](../gnss-reference.md).

## 06 · Motion sensing

[CTRL4_INT1_PAD_CTRL register](motion.png) · [STMicroelectronics LIS2DW12, DS11811 rev 9, September 2024, §8.7, Table 36, p. 39](https://www.st.com/resource/en/datasheet/lis2dw12.pdf#page=39)

At address 0x23, INT1_WU is bit 5. This routes motion wake to U601 pin 12 and PB5. Also enable CTRL7.INTERRUPTS_ENABLE at 0x3F, configure the threshold and duration, and read WAKE_UP_SRC at 0x38 when servicing the interrupt. Check the idle and asserted levels before entering sleep.

## 07 · Acoustic wake and audio

[Five AAD unlock writes](audio.png) · [TDK InvenSense T5848, DS-000479 revision 1.0, 18 March 2024, §5.5.4, step 2, p. 21](https://datasheet.lcsc.com/datasheet/pdf/d238399e4bf2efa674db85db7a27f06b.pdf?productCode=C20344623#page=21)

The five rows unlock configuration on MK701. They precede the filter, threshold and enable writes at 0x35, 0x36 and 0x29. Send these via the clocked THSEL pulse protocol. Ignore the enable acknowledgment when arming the wake input. The [sensor reference](../sensor-reference.md) explains the remaining steps and the 64-clock high-quality capture format.

## 08 · Programming and recovery

[Top-face pad and guide-hole drawing](debug.png) · [Tag-Connect TC2030-IDC-NL-FP, rev B, sheet 1 of 3, PCB top layer](https://www.tag-connect.com/wp-content/uploads/bsk-pdf-manager/2019/12/TC2030-IDC-NL-Datasheet-Rev-B.pdf#page=1)

The image shows the shared no-legs mechanical pattern in the vendor orientation. Rotate the pattern to the board using the single guide hole as the key. Keep the hatched region free of tracks and vias, leave paste off the contact pads, and check the drawing's surrounding clearance notes. Verify J801 signal order against the [CTX electrical pinout](https://www.tag-connect.com/wp-content/uploads/bsk-pdf-manager/TC2030-CTX_1.pdf), since the mechanical drawing alone does not assign SWD signals.

## Reuse and print notes

These images are cropped PDF renders. The original publishers retain their respective rights. The project's license does not grant rights to the third-party artwork. No redistribution license was verified. For a public release, review the excerpts in the schematic and its exported copies together. A links-only edition can retain the checks above without distributing the artwork.

The [eight-sheet gallery](../sheets/README.md) shows the crops in context. The [PDF verification script](../../tools/check_excerpts.py) checks every pixel. Approximate print dimensions below use the exported PDF's image density at full page size.

| Sheet | Image in pixels | Printed size in mm |
| --- | ---: | ---: |
| System overview | 1605 × 774 | 62.6 × 30.2 |
| Power and protection | 1200 × 425 | 81.3 × 28.8 |
| Radio controller | 1134 × 429 | 79.6 × 30.1 |
| 915 MHz front end | 1090 × 325 | 81.4 × 24.3 |
| Satellite positioning | 1145 × 450 | 76.7 × 30.2 |
| Motion sensing | 1320 × 279 | 81.8 × 17.3 |
| Acoustic wake and audio | 1115 × 490 | 68.4 × 30.1 |
| Programming and recovery | 1521 × 810 | 56.8 × 30.3 |
