# Collar sensors — wiring and footprint reference

**Rev A uses 3.0 V for the LIS2DW12 and 1.8 V for the T5848.** U701 supplies the microphone. U702 translates the three outgoing signals and incoming data, and U703 translates wake. Keep 3.0 V off the T5848 pins. The lower-voltage alternatives below are design comparisons.

[Sensor land coordinates](sensor-leads.csv) are in mm, relative to each package center, looking at a component mounted on the **top** face with X to the right and Y down. Width runs along X. The CSV gives unrotated board copper. Pin 3 of the microphone includes a concentric separate nonplated sound hole. A board-side flip or placement rotation must transform all pads and that hole together. Net names are functional labels for the wiring below.

[Rev D hardware and assembly checks](rev-d/README.md) · [Actual 3.0 V / 1.8 V wake domains and timing](rev-d/sleep.md)

## Voltage domains

| Device | Supply and input thresholds | Output limits |
| --- | --- | --- |
| [TDK MMICT5848-00-012, DS-000479 rev 1.0, pp. 5–8](https://datasheet.lcsc.com/datasheet/pdf/d238399e4bf2efa674db85db7a27f06b.pdf?productCode=C20344623#page=7) | VDD 1.62–1.98 V. VIH ≥ 0.65 VDD, VIL ≤ 0.35 VDD. Absolute input range −0.3 V to the lesser of VDD + 0.3 V and 1.98 V. | VOH ≥ 0.7 VDD and VOL ≤ 0.3 VDD at 0.5 mA. At 1.8 V these limits are 1.26 and 0.54 V. |
| [ST LIS2DW12TR, DS11811 rev 9, pp. 7, 11](https://www.st.com/resource/en/datasheet/lis2dw12.pdf#page=7) | VDD 1.62–3.6 V. VDD_IO 1.62 V to VDD + 0.1 V in operation. VIH ≥ 0.7 VDD_IO, VIL ≤ 0.3 VDD_IO. | VOH ≥ VDD_IO − 0.2 V and VOL ≤ 0.2 V at 4 mA. |

If the MCU runs at **2.8 V**, the simplest voltage partition for these parts is both accelerometer rails at 2.8 V and the mic alone at 1.8 V. Translate WS, SCK and THSEL down. Translate SD and WAKE up. Preserve wake during host sleep, define reset states, and prevent back-powering through disabled domains. An MCU input marked 5 V tolerant still needs valid high and low levels. If both sensors run at 1.8 V with a 2.8 V MCU, account for the accelerometer's bidirectional bus and INT1 as well.

At a common rail the T5848 output limits meet the STM32's production-tested 0.7/0.3 VDD thresholds exactly at the stated load, leaving no guaranteed margin by that comparison. [STM32WLE5 DS13105 rev 12, Tables 73–75](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=111) gives separate design limits and operating conditions. Check actual rail tolerance, drive strength, GPIO speed and receiver loading before accepting direct wiring. Avoid an MCU pull-up on either interrupt output.

## T5848 — acoustic wake and capture

Use [TDK Figure 3 and Table 10, p. 10](https://datasheet.lcsc.com/datasheet/pdf/d238399e4bf2efa674db85db7a27f06b.pdf?productCode=C20344623#page=10) for the pin functions. The manufacturer document contains two contradictions. Section 7.4 calls pin 5 VDD and the order table calls this a five-terminal part. Figures 3, 33 and 35 and Table 10 identify eight terminals with **VDD on 7 and THSEL on 5**. Reconcile JLC's package and orientation preview for [C20344623](https://jlcpcb.com/partdetail/C20344623) against these drawings before fabrication.

| Pad | Connection |
| --- | --- |
| 1 WS | Host I²S word-select output. Hold low when idle. |
| 2 LR | Ground for the left slot. Right-slot operation would use the mic's own VDD. |
| 3 GND | Continuous copper annulus around the acoustic port, tied to ground. |
| 4 WAKE | Active-high microphone output to a wake-capable MCU interrupt. Capture its rising edge. It falls when the acoustic condition ends. |
| 5 THSEL | Dedicated MCU output for the acoustic activity detection (AAD) programming waveform. |
| 6 SCK | Host clock output. Must also generate a slow clock during AAD setup. Hold low while armed and during power-off. |
| 7 VDD | Always powered while listening. Place 100 nF X7R ceramic close to pin 7 with a short local ground return. |
| 8 SD | I²S data output to the host. Add 100 kΩ from SD to ground on the microphone side because the output releases the bus outside its slot. |

### Arming and waking

[Sections 5.2.5–5.5.4, pp. 16–21](https://datasheet.lcsc.com/datasheet/pdf/d238399e4bf2efa674db85db7a27f06b.pdf?productCode=C20344623#page=16) provide a reproducible analog activity example. The microphone typically draws 20 µA in this armed, clock-off mode. It detects acoustic energy and provides no audio history or classification.

1. Power the mic and supply a 100 kHz clock on SCK. Drive THSEL using the one-wire pulse protocol. Each write starts with a pilot high for ten SCK periods, followed by 0xA6, register and data, MSB first. For this pilot, high times of 100 and 300 µs encode zero and one. Separate symbols with 100 µs low and finish with a high longer than 1.28 ms. The address byte is part of this pulse sequence, independent of I²C.
2. Write zero to 0x5C, 0x3E, 0x6F, 0x3B and 0x4C in that order. The example writes 0x01 to 0x35 and 0x04 to 0x36 for a typical 4.4 kHz low-pass cutoff and 70 dB SPL threshold. Set 0x29 to 0x08. Mask the approximately 12 µs WAKE acknowledgment so it cannot become a false event.
3. Keep SCK between 50 and 200 kHz for 2 ms, then stop it and hold both SCK and WS low. Clear pending interrupts and arm wake detection. Check WAKE level too, in case an event started while masked. A full power cycle or sleep with all AAD modes disabled clears configuration.
4. After WAKE, start audio clocks and allow for the typical 6 ms settling interval plus host wake time. The beginning of a short sound can be lost. Restore the clock-off state after capture. Bench-check false events and missed onsets with the final vent.

### I²S compatibility

The microphone is a Philips I²S slave, two's-complement, MSB first, one-clock delay after WS. The left word follows the WS falling edge. [TDK pp. 29–34](https://datasheet.lcsc.com/datasheet/pdf/d238399e4bf2efa674db85db7a27f06b.pdf?productCode=C20344623#page=30) and [STM32WLEx RM0461, SPIx_I2SCFGR and SPIx_I2SPR](https://www.st.com/resource/en/reference_manual/dm00530369.pdf#page=1193) establish a significant clock constraint.

| T5848 capture | Required stereo frame | Host implication |
| --- | --- | --- |
| High quality, 310 µA typical | 24 useful bits in each 32-bit slot, 64 SCK per frame at 2.0–3.7 MHz | Native SPI2S2 master receive supports this. Example with HSI16, MCKOE = 0, I2SDIV = 3 and ODD = 0 gives 2.667 MHz SCK and 41.667 kHz sample rate nominally. Use the actual clock in processing. |
| Low power, 120 µA typical | 16 useful bits in each 24-bit slot, 48 SCK per frame at 600–800 kHz. 768 kHz yields 16 kHz. | SPI2S2 CHLEN permits only 16- or 32-bit slots. This mode needs a separately validated clock and capture method. The [power study](power.md) uses this lower current as an assumption. |

One QFN48 routing option is PA8 pin 16 AF5 for CK, PA9 pin 17 AF3 or PB12 pin 32 AF5 for WS, and PA10 pin 33 AF5 for SD. Check UART, I²C, DMA and clock conflicts before allocation. The three pins can share their jobs sequentially with GPIO control for slow AAD setup. [STM32WLE5 datasheet, Table 18 and pin tables](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=49) describes SPI2S2 and the package alternatives.

### Microphone lands and acoustic port

The CSV mirrors the underside of [Figure 35, p. 39](https://datasheet.lcsc.com/datasheet/pdf/d238399e4bf2efa674db85db7a27f06b.pdf?productCode=C20344623#page=39) horizontally, placing pin 1 at upper right. The nominal body is 3.50 × 2.65 × 0.98 mm with a general ±0.15 mm tolerance. Figure 3 is rotated relative to this orientation. The center of pin 3 and the sound hole are **0.708 mm left of the body center**. The land-center chain from the right edge is 0.125 + 0.522/2, then another 0.820, 1.252 and 0.765 mm moving left.

- [Figures 33–34, p. 37](https://datasheet.lcsc.com/datasheet/pdf/d238399e4bf2efa674db85db7a27f06b.pdf?productCode=C20344623#page=37) call for a ground ring with 1.625 mm OD and 1.025 mm ID around the 0.375 mm package port. TDK recommends a 0.5–1.0 mm board hole. The CSV and Rev A PCB use a 0.500 mm nonplated hole. The [coin-cell trial](../tools/coin_fit.py) used 0.600 mm. Nominal radial clearance to the port is 0.0625 mm on Rev A. Check drill and placement tolerances, seal, vent and both faces for occlusion.
- Stencil openings are 0.422 × 0.500 mm for pads 1, 2, 6, 7 and 8, and 0.270 mm square for 4 and 5. For 3 use four paste sectors, OD 1.625 and ID 1.125 mm, separated by 0.100 mm gaps on the axes. Keep paste out of the hole. Keep the copper ring continuous. Avoid board wash entering the port, compressed air and ultrasonic cleaning.

## LIS2DW12TR — motion wake

Use the [ST pin table, pp. 4–5, and Figure 6, p. 19](https://www.st.com/resource/en/datasheet/lis2dw12.pdf#page=19). The reference wiring uses I²C, with the accelerometer powered through sleep.

| Pad | Connection |
| --- | --- |
| 1 SCL and 4 SDA | Open-drain I²C bus. ST shows 10 kΩ pull-ups to VDD_IO. Use one pair per bus and check rise time with actual capacitance and bus speed. |
| 2 CS and 3 SDO/SA0 | Tie both to VDD_IO for I²C address 0x19, seven-bit. Grounding SA0 selects 0x18 and would draw about 37 µA through its typical 49.2 kΩ pull-up at 1.8 V. |
| 5 NC | Leave unconnected. |
| 6 GND, 7 RES, 8 GND | Ground all three, including RES. |
| 9 VDD | 100 nF ceramic and 10 µF local bulk to ground. ST specifies aluminum for the bulk part. Qualify any smaller ceramic substitution for effective capacitance and supply behavior. |
| 10 VDD_IO | Separate 100 nF ceramic to ground even when the rails are tied. |
| 11 INT2 and 12 INT1 | Leave INT2 unused in this configuration. Route INT1 to a separate wake-capable MCU interrupt. Choose a different EXTI line number from MIC_WAKE. |

Example starting point for testing, based on [ST registers 0x20–0x23 and 0x34–0x3F](https://www.st.com/resource/en/datasheet/lis2dw12.pdf#page=36). Select LP1, 12.5 Hz, low noise disabled, ±2 g. CTRL1 = 0x20 gives about 1 µA typical. Set CTRL3.LIR for a latched active-high push-pull interrupt. Set WAKE_UP_THS[5:0] and WAKE_UP_DUR[6:5] for the desired sensitivity. At ±2 g one count is 31.25 mg, and each duration count represents 80 ms at 12.5 Hz. Route CTRL4_INT1_PAD_CTRL.INT1_WU and enable CTRL7.INTERRUPTS_ENABLE. Read WAKE_UP_SRC after wake and check the interrupt clears. Collect labeled recordings before choosing thresholds. A 12.5 Hz wake stream can miss the peak of a short impact.

### Accelerometer lands

[Figure 18, p. 56](https://www.st.com/resource/en/datasheet/lis2dw12.pdf#page=56) gives a 2.00 ± 0.10 mm square body, 0.70 mm maximum height and 0.50 mm pitch. Mirror the bottom view horizontally so pin 1 is at upper left. The side-pad center offset is 1.0 − 0.100 − 0.275/2 = 0.7625 mm. The terminal dimensions are 0.275 × 0.250 mm, with the long dimension normal to the edge.

[ST TN0018 rev 8, Figure 13 and sections 3.7–3.10](https://www.st.com/resource/en/technical_note/tn0018-surface-mounting-guidelines-for-mems-sensors-in-an-lga-package-stmicroelectronics.pdf#page=12) adds 0.100 mm to each copper dimension for nominal terminal gaps above 0.200 mm. This gives **0.375 × 0.350 mm** on the sides, rotated on top and bottom. Copper clearance is 0.150 mm between neighbors. ST's additional 0.100 mm total mask expansion would leave a 0.050 mm web. Rev D instead uses +0.020 mm per side for a 0.110 mm web and 81% paste area. Require green LDI mask and confirm registration with the actual fab process. Stencil area guidance is 70–90% of each land. Use symmetric escape traces, connect ground through short traces, and avoid routing or vias underneath on the mounting face. Review [JLC C189624](https://jlcpcb.com/partdetail/C189624) orientation, X-ray and assembly constraints.
