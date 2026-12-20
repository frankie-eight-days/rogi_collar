# Rev A power and protection review

**Archived comparison.** The [Rev B power review](power-rev-b.md) covers the installed XB6166IS, divider and TPS7A20 changes.

**Hold for electrical validation.** The [reviewed schematic, sheet 02](https://github.com/frankie-eight-days/rogi_collar/blob/7620098e8ab960e67ac9d0997eb84582c82e9836/docs/collar-hierarchy.pdf#page=2) specifies XB6096I2S and 100 Ω. A stocked replacement uses the same pinout and a **1 kΩ** sense resistor. Its limits leave the rechargeable coin cell exposed to plausible faults. The receiver and host alone can draw **72 mA** in a sizing case. The [cell specification](https://eemb.oss-accelerate.aliyuncs.com/uploads/20230323/c78122539901620bb2589815c08bc231.pdf#page=3) documents tests through 70 mA and provides no qualifying pulse envelope. Start with a current-limited battery simulator, off the animal.

This review covers the saved Rev A exports with the original U201 and R201, R203 = 200 kΩ, R204 = 100 kΩ, C204 = 10 nF and C603 = 10 µF. The replacement is a proposed engineering change. Calculations use its quiescent current. No board has been measured.

## A stocked change for U201 and R201

JLCPCB and LCSC matched exact manufacturer numbers on December 20, 2026, 16:30–16:35 UTC. The [dated records](protection-stock.jsonl) include all price tiers, supplier fields and alternatives. [The stock checker](../tools/check_stock.py) takes the smaller of JLC's displayed and applicable limit counts. Neither storefront reserves parts. The [JLC detail record](https://cart.jlcpcb.com/shoppingCart/smtGood/getComponentDetail?componentCode=C94310) is independent of retail stock.

| Proposed location | MPN and sources | JLC displayed / screened | LCSC retail | SMT library and first price | Minimum / fixed loss / large-order ratio |
| --- | --- | ---: | ---: | --- | --- |
| U201 | XySemi XB6166IS [JLC C94310](https://jlcpcb.com/partdetail/C94310) · [LCSC](https://www.lcsc.com/product-detail/C94310.html) | 47 / 47 | 45 | Extended, $0.3032 at 1–49 | 5 / 0 / 0.002 |
| R201 | UNI-ROYAL 0402WGF1001TCE [JLC C11702](https://jlcpcb.com/partdetail/C11702) · [LCSC](https://www.lcsc.com/product-detail/C11702.html) | 21,188,603 / 17,868,313 | 8,911,000 | Basic, $0.0010 at 1–999 | 20 / 10 / 0.004 |
| Optional R203 | UNI-ROYAL 0402WGF1003TCE [JLC C25741](https://jlcpcb.com/partdetail/C25741) · [LCSC](https://www.lcsc.com/product-detail/C25741.html) | 11,833,686 / 9,648,871 | 3,660,900 | Basic, $0.0009 at 1–999 | 20 / 12 / 0.004 |
| Optional R204 | UNI-ROYAL 0402WGF4702TCE [JLC C25792](https://jlcpcb.com/partdetail/C25792) · [LCSC](https://www.lcsc.com/product-detail/C25792.html) | 3,959,490 / 3,410,482 | 1,931,100 | Basic, $0.0017 at 1–999 | 20 / 12 / 0.004 |

All four screened for Economic and Standard, with no per-part review or X-ray flag. Confirm assembly service, hidden-joint inspection, minimum placement, actual attrition, extended fee and stencil in the whole-board quote. Five U201s at the first break cost $1.516 before charges. The similar XB6096I2SV C2998744 and XB6096J2SV C2998745 both screened at zero. No verified exact XB6096I2S listing was found. Do not silently substitute a different suffix.

### Interchangeability

Compare [XB6096I2S Rev 0.4](https://www.pilover.com/wp-content/uploads/2023/06/XB6096I2S-datasheet.pdf#page=2) and [XB6166IS Rev 0.6](https://datasheet.lcsc.com/datasheet/pdf/fb54fa59b6066619a307bc28c0f3cd58.pdf?productCode=C94310#page=2). Both use the same pin arrangement on p. 2, application polarity on p. 10 and mechanical tolerances on p. 11. **Change both U201 and R201 together.** Figure 6 changes the input filter from 100 Ω / 100 nF to 1 kΩ / 100 nF, moving its nominal time constant from 10 to 100 µs. R201 feeds only the IC. At its specified 6 µA maximum normal current the nominal sense error is 6 mV. The resistance is outside the series load path.

| Pin | Board connection verified from export | Check |
| --- | --- | --- |
| 1 VDD | R201.2, C201.1 | R201.1 goes to PACK_P. Pin 1 is upper left in the placed top view. Check mark 6166IS plus date code. |
| 2, 3 GND and 7 EP | CELL_N, BT201.2, C201.2 | This is bare cell negative. Keep all three isolated from system copper and fixtures. |
| 4, 5, 6 VM | GND | The internal FETs interrupt the system return. J801.5 and U202.2 share this protected side. |

Both packages measure 1.95–2.05 mm square, 0.70–0.80 mm tall, 0.65 mm pitch. Terminals are 0.20–0.35 mm wide and 0.30–0.40 mm long. In the placed orientation the exposed metal spans 0.50–0.85 × 1.00–1.45 mm. IPC-2581 shows 0.52 × 0.32 mm lands centered at x = ±0.86 mm, y = 0 and ±0.65 mm around a 0.75 × 1.25 mm exposed pad. The EP-to-lead copper gap is 0.225 mm. Mask and paste repeat the nominal land sizes in this export, including one full-area EP aperture. Verify finished mask expansion, paste coverage, fillets, pin-1 rotation and inspection with JLC. P. 11 supplies package limits only. Retaining the land geometry still requires an assembly check.

| Electrical parameter, min / typical / max where given | XB6096I2S | XB6166IS |
| --- | --- | --- |
| Overcharge detect, V | 4.275 / 4.300 / 4.325 | 4.25 / 4.30 / 4.35 |
| Overcharge release, V | 4.05 / 4.10 / 4.15 | Same |
| Overdischarge detect, V | 2.725 / 2.800 / 2.875 | 2.70 / 2.80 / 2.90 |
| Overdischarge release, V | 2.90 / 3.00 / 3.10 | Same, conditional on recovery state |
| Discharge overcurrent at 3.6 V, A | 0.60 / 0.95 / 1.30 | 0.40 / 0.90 / 1.50 |
| Charge overcurrent at 3.6 V, A | 0.60 / 0.95 / 1.30 | 0.50 / 1.20 / 2.00 |
| Short detection at 3.6 V, A | 7 / 12 / 20 | 10 / 20 / 30 |
| Short delay, typical / max, µs | 200 / 600 | 75 / 150 |
| UV delay and discharge overcurrent delay, typical / max, ms | 40 / 60 and 10 / 20 | Same, no minima specified |
| Normal current, typical / max, µA | 1.8 / 2.3 | 2.8 / 6 |
| Power-down maximum, µA | 0.1 | 1 |
| FET resistance at 3.6 V, mΩ | 45 / 52 / 60 at 0.5 A | 40 / 45 / 55 at 1 A |
| Die overtemperature trip / recovery, typical, °C | 150 / 110 | 120 / 100 |

These are p. 3–4 values, generally at 25 °C. The original sheet gives a separate 1.5 V short-current row for small cells. The new sheet has no equivalent guarantee. A high-impedance coin can collapse before a large-current detector trips. Neither die-temperature figure measures cell or skin temperature.

## Power path and faults

1. **Normal operation.** BT201.1 feeds PACK_P directly. U202 IN and EN share PACK_P. U202 supplies 3.0 V to the host, radio and accelerometer, U701's always-on 1.8 V microphone domain, and R202 feeding U501.H9. U204 gates J1 and J2. The 0 Ω backup link retains time while U202 is up. Removing the cell or opening U201 loses retention.
2. **Sleep and reset.** U203 and U204 connect ON to PA0 and PA1, NC open, QOD directly to OUT. [TPS22919 Rev B, §§5–6 and 8.3.1](https://www.ti.com/lit/ds/symlink/tps22919.pdf#page=3) gives 0.35 V maximum low, 1 V minimum high, a 530 kΩ typical initial smart pull-down and 24 Ω typical discharge path. The internal pull-down disconnects when driven high. Drive both low before sleep and check reset while enabled. Release GNSS UART pins, including pulls, before cutting V_GNSS. Confirm that H9 remains valid and QOD does not sink phantom power. Keep microphone clocks defined and I²C lines idle.
3. **Low battery.** The proposed U201 can trip as low as 2.70 V at its sense pin. The [EEMB LIR2032H test endpoint](coin-retail.md) is 2.75 V. The GNSS rail can already be out of spec before either point. Use measured loaded voltage, brownout supervision and conservative firmware shutdown. Qualify a hardware cutoff and fault limit for the specific cell. Software cannot cover a locked MCU or an upstream short.
4. **Recovery.** XB6166IS pp. 5–7 describes charger-assisted recovery from power-down and a possible inactive first insertion. The 3.0 V release entry alone does not guarantee restart. The collar has no charger. Verify repeated insertion, contact bounce, deep cutoff and fresh-cell insertion with a simulator. If it can remain latched, require an approved startup circuit or different protector. Never bridge CELL_N to GND in use.
5. **Mechanical and fixture faults.** The advertised reverse-charger function does not establish reverse-cell tolerance. U201 VDD relative to CELL_N has a −0.3 V absolute minimum. Prevent reversed contact, exposed positive-to-CELL_N shorts, and bridging while sliding the cell under the retainer. An upstream short bypasses U201. Remove the cell for debug and use J801.1 as VTref sense only. Keep instrument grounds on the protected side or use appropriate isolation. Use a qualified external charger for the exact rechargeable chemistry only.
6. **Overload.** A 400 mA minimum discharge trip is 5.7 times the highest EEMB discharge test. U202 is a 200 mA regulator with separate foldback protection. Neither it nor the TPS22919 short limiter enforces the cell envelope. Do fault work on limited sources. Do not attempt short-circuit testing on a bare cell.

## Rail margins and placement

[TI TPS7A02 Rev C §§6.3–6.6, 7.3.5, 7.4.3 and 8.1](https://www.ti.com/lit/ds/symlink/tps7a02.pdf#page=5) requires **0.5–22 µF effective** output capacitance for stability. U202 has **26.91 µF nominal** directly on V_SYS. C203, C303 and C307 contribute 14.1 µF, C603 contributes 10 µF, and the other eleven capacitors contribute 2.81 µF. U204 can connect another 1.10 µF. U701 has 1.30 µF nominal on V_MIC. C202 is the sole 1 µF directly across PACK_P to protected ground.

The direct bank must retain at most 81.75% of nominal to be at or below 22 µF. Counting switched capacitance as fully parallel tightens this screen to 78.54%. Distributed impedance and DC bias matter. Use part-specific [10 µF](https://product.samsungsem.com/mlcc/CL10A106KP8NNN.do) and [4.7 µF](https://product.samsungsem.com/mlcc/CL10A475KO8NNN.do) curves, tolerance, temperature and startup behavior, then confirm stability or revise the regulator/capacitance plan. Preserve sensor and MCU local bypass requirements. The nominal sum alone cannot establish instability. A 26.91 µF bank charged to 2.7 V in 750 µs would require 96.9 mA average before loads. TI's 750 µs typical startup test uses 1 µF, so this is a sensitivity calculation only.

The [analysis script](../tools/power_rev_a.py) inspects saved KiCad XML netlist and IPC-2581 exports. These are planar trace lengths along connected line endpoints, allowing up to 0.10 mm from end to pad center. Layer changes add no barrel length. This screen excludes planes, copper spreading, return inductance and alternate paths through touching pad edges.

| Route | Center spacing, mm | Traced length, mm | Concern |
| --- | ---: | ---: | --- |
| U201.1 → C201.1 | 2.90 | 5.67 | The sense trace curls around U201. Put C201 by pins 1 and 2 on CELL_N. |
| U202.1 → C202.1 | 4.03 | 7.08 | Shorten the input loop and keep its return by pin 2. |
| U202.5 → C203.1 | 3.37 | 4.23 | Bring the local output capacitor to OUT. |
| U203.1 → C202.1 | 7.55 | 14.85 | Shared remote input bypass. Check the battery-monitor enable transient. |
| U204.6 → C205.1 | 1.76 | 1.77 | Local switched output. |
| U204.6 → U501.J1 | 6.39 | 11.51 | Two layer changes. Check return vias and droop at J1/J2. |
| U501.J2 → C501.1 | 1.13 | 1.13 | Local VCC bypass. |
| U501.G1 → C504.1 | 4.26 | 5.36 | Tighten the internal converter's inductor, core capacitor and ground loop. |
| U701.1 → C701.1 | 5.52 | Unresolved | Nominal input bypass is remote. Inspect the actual shared rail and return. |
| U701.5 → C702.1 | 2.61 | 2.62 | Keep V_MIC and its return away from RF and clocks. |

U201.7 to C201.2 spans 2.08 mm center to center. The simple line graph could not resolve that return through copper geometry. The [board review](collar-review.md#pcb-and-copper) flags potential drill overlaps at U202.2, U203.2/.6 and R202.2. Confirm filled and copper-capped fabrication or move the holes. Check each bypass loop on both supply and return before freezing placement.

## Transient analysis

![Behavioral ngspice estimates of minimum receiver voltage versus source resistance and time for the switched divider to settle](power-rev-a.png)

[Open full-size plot](power-rev-a.png) · [Download 936 simulation points](power-rev-a.csv) · [Plotting tool](../tools/plot_power_rev_a.py)

The left panel sweeps 32 source resistances per open-circuit voltage with the receiver supply already on. The right panel shows the slower RC cases. The [CSV](power-rev-a.csv) also includes the nominal divider traces. Each time series contains 210 ngspice samples at 50 µs spacing. The dashed limits come from the receiver supply specification and half of a 12-bit ADC step at 3.0 V. The **10 ms sampling delay is provisional**.

[Run the script](../tools/power_rev_a.py) from the project root with Python 3.9+, KiCad 10 and ngspice 47 on PATH. It uses temporary exports, checks critical connected sets, runs six switched-divider cases and twelve load steps, and checks the simulated steady values against independent DC equations.

```sh
python3 -B tools/power_rev_a.py
python3 -B tools/plot_power_rev_a.py
```

The plotter also needs Matplotlib. Add `--plot-only` to the second command to render the archived measurements without rerunning the simulations.

### Battery sensing

The [STM32WLE5 datasheet Rev 12, tables 78–79](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=117) gives a 50 kΩ ceiling at 12 bits, 35 MHz and 160.5 sampling cycles. Rev A presents **66.67 kΩ** at PB2. C204 supplies local charge, but the typical 5 pF ADC capacitor starting at zero could still disturb a 10 nF, 1.4 V node by about 0.70 mV through charge sharing. A 3 V, 12-bit LSB is 0.732 mV. Verify acquisition, leakage, calibration and the actual VREF+ voltage, particularly in dropout.

For a 4.2 V cell the simulation approximates U203 by a linear 0–100% ramp from 0.51 to 2.11 ms after enable. This reproduces TI's 5 V typical 1.95 ms turn-on to 90% and 1.28 ms 10–90% rise under the datasheet test load. It is a timing proxy. Actual voltage, load and temperature differ. The slower RC case sets both resistors to +1% and C204 to +10%. Timing covers settling to 0.366 mV of the final divider voltage before ADC sampling.

| R203 / R204 | Source | At 4.2 V | Enabled current | Nominal / slower settling | Slower error at 5 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 200 / 100 kΩ fitted | 66.67 kΩ | 1.400 V | 14.0 µA | 6.96 / 7.56 ms | 11.58 mV |
| 100 / 49.9 kΩ | 33.29 kΩ | 1.398 V | 28.0 µA | 4.33 / 4.61 ms | 0.129 mV |
| **100 / 47 kΩ, Basic pair** | **31.97 kΩ** | **1.343 V** | **28.6 µA** | **4.22 / 4.49 ms** | **0.087 mV** |

The original 5 ms delay can under-read the cell by 21–35 mV in the fitted cases before ratio or reference error. The revised target is **10 ms after PA0 assertion**, pending measurement over supply and temperature. At 10 ms, modeled residual error on PB2 falls to 0.014 mV in the slower fitted case. Waiting longer does not change the source impedance. Prefer 100 kΩ / 47 kΩ if changing the board. Update the firmware ratio to 147/47, allow settling, calibrate against a reference and verify multiple samples. Opposite 1% resistor tolerances can independently contribute roughly 1.35% ratio error. The 49.9 kΩ [C25897 alternative](https://jlcpcb.com/partdetail/C25897) is Extended.

### Receiver load step

This is a behavioral ngspice sensitivity test with U204 already on. The [ZOE-M8Q tables on pp. 20–22](https://content.u-blox.com/sites/default/files/ZOE-M8_DataSheet_UBX-16008094.pdf#page=21) specify 2.70 V minimum and 50 mVpp ripple. The 67 mA sizing figure uses 1 Hz measurement bandwidth. A **28 → 67 mA** step in 1 µs, held 10 ms beside a 5 mA host, is a stress assumption. Fast inrush and its duration remain unknown.

A swept ideal source and series resistance feed 0.10 Ω lumped path loss, C202 at 1 µF, a unidirectional behavioral regulator, 18 µF assumed effective V_SYS, 0.25 Ω for U204 plus routing, and C205 + C501 at 1.10 µF. The LDO uses 3.0 V, 0.02 Ω illustrative closed-loop resistance, a 200 mA modeling cap and 1.55 Ω dropout slope from TI's 310 mV maximum at 200 mA through 85 °C. The 0.25 Ω is an assumption near TI's 3.6 V resistance data. No vendor loop, ESR, ESL, cold-cell dynamics, fault latch, or fast inrush model is available here. At 72 mA the 55 mΩ protector alone would drop about 4 mV if that resistance holds.

| Open-circuit cell | 0.5 Ω source | 2 Ω source | 4 Ω source | 8 Ω source |
| --- | ---: | ---: | ---: | ---: |
| 3.7 V | 2.982 V | 2.982 V | 2.982 V | 2.982 V |
| 3.2 V | 2.982 V | 2.920 V | 2.776 V | **2.488 V** |
| 3.0 V | 2.828 V | 2.720 V | **2.576 V** | **2.288 V** |

Cells in the table give minimum receiver voltage. The source resistances are hypothetical. At 3.2 V and 4 Ω the modeled node drops from 2.992 to 2.776 V. At 3.0 V and 2 Ω only 20 mV remains above the floor, less than the 25 mV trough of a symmetric 50 mVpp ripple allowance. The load-step difference does not measure periodic ripple. Measure both directly at J1/J2. At full charge, 72 mA through U202 at 4.2 → 3.0 V dissipates about 86 mW, or 16 °C rise using TI's 181.9 °C/W DBV test figure. This board and its enclosure need thermal measurements.

## Runtime with the actual LDO architecture

The earlier [power study](power.md) covers different silicon and converters. Here battery charge approximately follows rail current through both LDOs. The minimum 65 mAh cell with a 30% reserve leaves 45.5 mAh. Each entry gives expected draw and minimum nameplate capacity after reserve, rounded up for the latter.

| Outing | Good, mAh | Middle, mAh | Poor, mAh |
| --- | ---: | ---: | ---: |
| 12 h | 8.20 / 12 | 25.16 / 36 | 69.76 / 100 |
| 16 h | 10.86 / 16 | **33.51 / 48** | 93.02 / 133 |
| 24 h | 16.19 / 24 | 50.20 / 72 | 139.52 / 200 |

The middle 16-hour case leaves **11.99 mAh** and allows a mean **27.71 s** acquisition per scheduled slot if other loads stay fixed. It models 19.87 s. At 24 hours that same case exceeds the reserve by 4.70 mAh. These calculations do not establish that real voltage or peak current is adequate.

- Every five minutes allow one fix plus one retry on timeout. Good, middle and poor assume 5/15/30 s successful acquisition, 0/10/50% timeout probability per attempt, 45 s timeout, first success target 30 s on the initial attempt, 0.5 s tracking per successful slot and a hypothetical 10 ms startup per attempt. Use 28 mA acquisition, 25 mA tracking, 67 mA startup and 15 µA hardware backup. U204 adds 8 µA while on.
- Use six two-second events per hour, one packet per event and slot, 0/10/100% extra packet attempts, 71.936/71.936/452.608 ms TX and 0.6 s RX per packet. [ST tables 28–29](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=70) give 8.90 mA LoRa RX and 45.5 mA low-power +14 dBm TX with SMPS off. TX is a 3.3 V reference for this 3.0 V board. Confirm actual power and current. Keep GNSS and TX separate. Their overlap with a 5 mA host would already reach 117.5 mA before overhead.
- Assume a 5 mA active host, 0.4 mA while waiting, 1.07 µA sleep baseline, 120 ms host setup per GNSS attempt, 80 ms work per packet, and active CPU during captures, TX, RX and startup. [Sensor modes](sensor-reference.md) use 20/310 µA microphone and 1/90 µA accelerometer standby/capture, with the active accelerometer figure an allowance. Add 1% per LDO for load-related ground current, 20 µA board allowance including translators and leakage, 2.8 µA for U201 and 10 ms of switched measurement per slot. No continuous Find mode or bulk backlog transfer is included. Check the actual MCU sleep state. Leaving the device in the 414 µA Stop 0 radio sleep condition from ST table 28 would cost about 6.6 mAh extra over 16 hours compared with the deep-sleep baseline.

**Bench exit criteria.** Establish the actual allowed pulse envelope first. Record cell-side current and voltage, V_SYS, V_GNSS, ADC error and reset behavior during insertion, GNSS starts, RF operation, brownout, cell replacement and sleep. Check weak-signal timeouts, supply ripple, minimum effective capacitance and worst-case temperatures. Demonstrate safe isolation, independent protection and repeatable recovery before considering field use.
