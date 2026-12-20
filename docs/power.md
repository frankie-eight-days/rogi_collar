# How much battery does one outing need?

**Feasibility screen, December 19, 2026.** A 16-hour outing with the middle assumptions uses **62.92 mWh** from the battery, equivalent to **17.01 mAh at 3.7 V**. Reserving 30% of nameplate energy gives a **25 mAh** minimum. In difficult reception the same outing needs **66 mAh**. GPS acquisition accounts for 51.62 mWh of the middle case, about 82% of the total.

**Startup current is a separate constraint.** The GNSS supply must deliver up to 100 mA. Under the low-voltage assumptions below, the battery could see **132 mA**. Neither comparison cell is approved. No circuit, battery, regulator, radio setting or charging method has been selected.

## Outing results

Each regular five-minute slot ends with a status report even when GPS fails. The model includes motion and sound events, radio repeats and listening after uplinks. Optional frequent Find listening is off here. “Typical” is a planning scenario with no field measurements yet. The default assumes a **low-power +14 dBm path** that still needs a verified 915 MHz matching network. See the high-power comparison below before choosing an RF implementation.

| Hours | Scenario | Acquisition seconds per slot including retries | Battery mWh | Equivalent mAh | Minimum nameplate mAh | 40 mAh margin, mWh | 50 mAh margin, mWh |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 12 | Good | 5.17 | 17.50 | 4.73 | 7 | +86.1 | +112.0 |
| 12 | Typical | 19.89 | 47.24 | 12.77 | 19 | +56.4 | +82.3 |
| 12 | Poor | 56.25 | 126.85 | 34.28 | 49 | −23.2 | +2.7 |
| 16 | Good | 5.13 | 23.22 | 6.28 | 9 | +80.4 | +106.3 |
| 16 | Typical | 19.87 | 62.92 | 17.01 | 25 | +40.7 | +66.6 |
| 16 | Poor | 56.25 | 169.13 | 45.71 | 66 | −65.5 | −39.6 |
| 24 | Good | 5.09 | 34.66 | 9.37 | 14 | +68.9 | +94.8 |
| 24 | Typical | 19.85 | 94.29 | 25.48 | 37 | +9.3 | +35.2 |
| 24 | Poor | 56.25 | 253.70 | 68.57 | 98 | −150.1 | −124.2 |

Battery energy equals the sum of each load's volts × milliamps × seconds ÷ 3,600 ÷ conversion efficiency, plus direct battery loads. Minimum nameplate capacity rounds up battery mWh ÷ (3.7 V × 0.70). The assumed 70% usable fraction leaves a combined allowance for cold, age, cutoff, depth of discharge and reserve. It is **not** a measured worst-case fraction. The 40 and 50 mAh comparisons provide 103.6 and 129.5 mWh under this assumption. Replace it with integrated discharge energy to the system cutoff at the actual load and temperature.

### How long can GPS search?

Maximum mean acquisition seconds per five-minute slot before the energy margin reaches zero, holding the **Typical** radio, event, attempt and success counts fixed. Each extra second adds active GNSS and MCU service energy and removes one second of hardware backup. These are energy limits, independent of the software timeout. A larger limit does not imply successful fixes.

| Outing | 40 mAh | 50 mAh |
| ---: | ---: | ---: |
| 12 h | 48.0 s | 60.9 s |
| 16 h | 35.1 s | 44.8 s |
| 24 h | 22.2 s | 28.6 s |

The field test should record total acquisition seconds divided by **all scheduled slots**, including failures. Report the fraction with fresh fixes and the fraction received live at the Mac separately. Fast timeouts can save the battery while leaving holes in Pierogi's route.

## What the model assumes

| Scenario | Successful repeat acquisition | Chance an attempt times out | Extra transmission per report | SF, packet duration |
| --- | ---: | ---: | ---: | --- |
| Good | 5 s | 0% | 0% | SF7, 71.936 ms |
| Typical | 15 s | 10% | 10% | SF7, 71.936 ms |
| Poor | 30 s | 50% | 100% | SF10, 452.608 ms |

- Allow 30 s for the first successful cold attempt. On a 45 s timeout, allow one more power-up and search in that slot. The retry has the same assumed timeout probability, so expected attempts are 1 + p per slot and expected failures are p². Correlated failures under cover can be worse. Typical predicts 1.92 missed fixes per 192 slots in 16 hours, poor predicts 48. GPS failures and radio losses are different events.
- Reserve 0.5 s of tracking per success and a separate 10 ms at 100 mA for each startup. The width is a sensitivity input. The datasheet gives a current requirement without a pulse duration. Changing it to 100 ms raises the 16-hour Typical estimate from 62.92 to 64.89 mWh.
- Budget six two-second sensor captures per hour with both sensors active, CPU awake and one extra report each. No extra GNSS acquisition or raw audio upload per event. At 60 events per hour the 16-hour Typical result rises to 80.99 mWh. Classifier execution, flash erase/program and any extra high-rate fixes require separate measurements.
- Use 32 physical payload bytes, explicit header, CRC, eight preamble symbols, coding rate 4/5, 125 kHz bandwidth and low-data-rate optimization off. [ST UM2786, §2.7.2](https://www.st.com/resource/en/user_manual/um2786-stm32cubewl-demonstration-firmware-stmicroelectronics.pdf#page=8) gives the airtime equations. These are energy examples only. Confirm the US channel plan and applicable rules before transmitting.
- Open a 600 ms receive window after each transmission, including repeats. Over 16 hours Typical has 316.8 expected transmissions, 22.8 s TX and 190.1 s RX, about 0.040% and 0.330% of the outing. Count additional backfill separately. For example, replaying 192 individual SF7 reports with the same CPU and receive window would add about 1.73 mWh before retries or flash access.

### Rail assumptions and data

These are accounting rails. A real implementation must resolve conversion topology, input range, sequencing and logic levels. Derive efficiencies from measured curves at both sleep and active loads. Currents below are typical unless stated otherwise.

| Load | Accounting assumption | Basis |
| --- | --- | --- |
| GNSS active | 3.0 V, 85% efficient. 13.8 mA searching, 11.8 mA tracking, 100 mA startup screen | [MAX-M10S UBX-20035208 R08, pp. 5 and 12–13](https://content.u-blox.com/sites/default/files/MAX-M10S_DataSheet_UBX-20035208.pdf#page=13). Default GPS + Galileo + BeiDou B1I. VCC plus V_IO. Nominal cold/hot times are 27/1 s under the vendor conditions. |
| GNSS backup | 3.3 V, 70%. 28 µA while VCC and V_IO are off, roughly 3 µA while running | Same datasheet, table 17 and note 29. The running value is a proxy measured with 3.3 V main power. Verify backup retention, off-state I/O and startup in the actual circuit. |
| MCU and radio | 3.3 V, 85% active. Radio TX 23.5 mA at +14 dBm on the low-power path, LoRa RX 4.82 mA. Allow 1.07 µA Stop 2 + RTC at 70% efficiency throughout | [STM32WLE5 DS13105 Rev 12, pp. 1, 67 and 69–71](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=69). RX uses SMPS and normal gain. Stop 2 value measured at 3 V. Radio measurements leave the CPU in standby. |
| MCU incremental work | 0.4 mA averaged during GNSS search and tracking. 5 mA during startup, 120 ms more per attempt, 80 ms per packet, all TX/RX and sensor capture | Planning allowances for CPU, clocks and peripheral work. ST gives 3.45 mA run at 48 MHz and 3 V. Adding the sleep baseline throughout and summing overlapping work slightly overcounts shared time. |
| Motion | 1.8 V. 1 µA LP1 at 12.5 Hz, 90 µA high-performance capture | [LIS2DW12 DS11811 Rev 9, p. 7](https://www.st.com/resource/en/datasheet/lis2dw12.pdf#page=7), low-noise setting disabled. |
| Audio | 1.8 V. 20 µA analog activity detection with clock off, 120 µA low-power capture at 768 kHz | [T5848 DS-000479 Rev 1.0, p. 6](https://datasheet.lcsc.com/datasheet/pdf/d238399e4bf2efa674db85db7a27f06b.pdf?productCode=C20344623#page=6). Both sensors use 60% standby and 80% capture conversion assumptions. |
| Other leakage | 20 µA directly at the cell, always | Placeholder for protection, charger, regulator quiescent current, dividers, pulls, translation, switch leakage and any retained memory. Avoid counting regulator quiescent loss twice when measured efficiencies replace assumptions. |

The modeled quiet baseline is about 0.274 mW or 74 µA equivalent at 3.7 V. A single additional 10 kΩ pull-up held low at 3.3 V would add 330 µA at that rail, roughly 24.9 mWh over 16 hours at 70% efficiency. Verify every default state, including an unpowered GNSS interface, stalled bus, held interrupt and blank firmware.

## Can the receiver run at 1.8 V?

**Yes, conditionally.** The 3.0 V model above remains the baseline. The independent `--gnss-v 1.8` option changes only the MAX-M10S main and I/O supplies. It holds backup at 3.3 V, the radio and sensors at their prior voltages, and acquisition times and converter efficiencies fixed. Changing both GNSS pins to 1.8 V raises acquisition current to **16.5 + 2.2 = 18.7 mA** and continuous tracking to **13 + 2.2 = 15.2 mA**. At the receiver, acquisition power falls from 41.40 to 33.66 mW. These are default-constellation figures from [UBX-20035208 R08, tables 15–17, p. 13](https://content.u-blox.com/sites/default/files/MAX-M10S_DataSheet_UBX-20035208.pdf#page=13).

| 16 h, LP +14 dBm, ordinary listening | 3.0 V battery energy | 1.8 V battery energy | 1.8 V minimum nameplate |
| --- | ---: | ---: | ---: |
| Good | 23.22 mWh | 20.40 mWh | 8 mAh |
| Typical | 62.92 mWh | 52.94 mWh | 21 mAh |
| Poor | 169.13 mWh | 141.51 mWh | 55 mAh |

The 16-hour Typical saving of 9.98 mWh disappears with approximately 169 µA of additional average battery drain at 3.7 V. The model keeps the same leakage allowance and active backup-pin proxy. It does not separately price a different converter, level shifters, their bias networks, shutdown sequencing or changes in fix time. Recheck these against the actual circuit.

**Startup.** Retain the full 100 mA receiver-side requirement. At 3.0 V loaded battery voltage and 80% switching efficiency, the battery estimate falls from 132.09 to **82.09 mA**. A direct linear regulator would still draw about 100 mA for the receiver alone. The switched case leaves 15.91 mA against a 98 mA limit and 27.91 mA against a hypothetical 110 mA limit. [The GRP1240G1 listing](https://www.grepow.com/button-cell-battery/grp1240.html) does not establish that its 2C figure permits 110 mA continuous discharge. Startup overlapping LP +14 transmission would reach 114.40 mA, above both comparisons. A normal LP +14 report remains 39.40 mA. The high-power transmitter peaks with GNSS off also stay unchanged. Neither cell nor rail is qualified by these numbers.

**Conditions to resolve before using the lower voltage** follow [the MAX-M10S integration manual R04, pp. 64–65](https://content.u-blox.com/sites/default/files/MAX-M10S_IntegrationManual_UBX-20053088.pdf#page=64) and [datasheet R08, pp. 9–13](https://content.u-blox.com/sites/default/files/MAX-M10S_DataSheet_UBX-20035208.pdf#page=11).

- Ground VIO_SEL. Both VCC and V_IO must reach at least 1.76 V in operation. Keep V_IO at or below VCC and 1.98 V. The manual calls for 1.8 V ±2%, or 1.764–1.836 V. At the lower edge there is only 4 mV to the operating floor. Budget static error, temperature, line and load variation, switch and trace drops, ripple and transients **at the pins**. Even 0.2 Ω drops 20 mV at 100 mA. Check the V_IO ramp against 25–35,000 µs/V and scope startup, hot restarts, brownout and low-cell operation.
- Keep V_BCKP within 1.65–3.6 V and verify its handover transient. With a shared 1.8 V rail and backup powered, enter software standby using UBX-RXM-PMREQ before switching both pins off. With independent supplies an alternative is to remove V_IO 100 ms before VCC. Test failed commands and unexpected power loss. Retaining software standby alone would have a different budget. The 28 µA backup value requires both main pins at 0 V and V_BCKP at 3.3 V. The ~3 µA operating proxy was characterized with all three at 3.3 V.
- Do not drive 1.8 V receiver pins from 3.3 V logic or pull-ups. At nominal 1.8 V the guaranteed high output at 2 mA is only 1.4 V. Verify both directions against MCU thresholds and use suitable voltage translation and off-state isolation where needed. No receiver PIO may be driven during hardware backup. Measure translator leakage and backfeed through UART, reset, interrupt and bus pulls with either side unpowered.

## Optional Find mode

Normal reports already offer a chance to hear a command. A sleeping receiver has no immediate downlink. For sensitivity, add nine more 600 ms RX windows per ordinary five-minute slot, roughly a 30-second cadence. This assumes synchronization. A busy radio, missed packet or delayed GPS report can lengthen the wait.

| Typical 16-hour case | Battery mWh | Minimum nameplate |
| --- | ---: | ---: |
| Listen only after reports | 62.92 | 25 mAh |
| Add frequent listening | 73.90 | 29 mAh |
| Frequent listening plus one five-minute Find session | 77.38 | 30 mAh |

The session replaces one ordinary slot after the first. Assume a successful 30 s search and 270 s continuous tracking with 18 reports at 15 s spacing, each eligible for the usual repeat and RX. Real failed searches, retries, clock drift and coexisting RF interference require validation.

## Current and cell limits

For this screen the pack delivers 3.0 V **under load** and conversion is 80%. Divide simultaneous output power by 2.4 V and add direct leakage. Count the 5 mA active MCU, both sensors capturing and 28 µA backup allowance throughout each peak. No capacitor buffering credit. The 3.0 V point and efficiency are assumptions, not a low-voltage guarantee.

| State | Battery mA | Time basis |
| --- | ---: | --- |
| GNSS startup | 132.09 | Actual width unknown, 10 ms used for energy only |
| GNSS acquisition | 24.34 | Up to 45 s per attempt in this model |
| Normal TX with GNSS off | 39.40 | 71.936 or 452.608 ms before ramp and switching overhead |
| Find tracking plus TX | 54.15 | Each Find packet while tracking |
| Startup plus TX if sequencing fails | 164.40 | Pulse overlap unknown |

The model keeps TX away from normal GNSS startup and search. Check boot, repeated brownouts, interrupt races and Find transitions with a scope. A sensor-triggered report should queue while startup is underway. Additional converter inrush, changed TX power, capacitor recharge, protection trips and cell sag can raise these numbers.

### What changes with the RF matching network?

The [parts screen](parts.md) includes BALFHB-WL-02D3. [ST AN6322 Rev 2, table 1](https://www.st.com/resource/en/application_note/an6322-guidelines-to-select-the-right-ipd-balfhblbwl0xd3-for-stm32wl5xex-reference-design-stmicroelectronics.pdf#page=4) assigns that part to the 915 MHz four-layer QFN **high-power** design. Its +14 dBm setting can draw far more than the low-power path at the same setting. [DS13105 Rev 12, table 29](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=71) supplies typical 3.3 V TX currents for the following comparison. In each row, air time, receiver current and retries stay fixed to isolate transmitter demand.

| PA and setting | Radio TX mA | 16 h Typical battery mWh | Minimum mAh | Report TX battery mA | Find TX battery mA |
| --- | ---: | ---: | ---: | ---: | ---: |
| LP +14, matched for +14 | 23.5 | 62.92 | 25 | 39.40 | 54.15 |
| HP +14, matched for +22 | 92 | 64.60 | 25 | 133.59 | 148.34 |
| HP +22, matched for +22 | 120 | 65.29 | 26 | 172.09 | 186.84 |

The high-power +22 dBm case exceeds both comparison cells' current screens on an ordinary report. Even HP +14 with concurrent tracking exceeds the 147 mA comparison. Typical currents cannot establish maximum loads. Test the actual path, gain settings and antenna before relying on a pulse margin.

### Cell comparisons

See the [battery qualification notes](battery.md) for the historical VARTA SKUs' discontinuation, sourcing exceptions, mechanical allowances and protection requirements.

- **DTP301120SH, 40 mAh.** [Data Power specification, p. 4](https://cdn.robotshop.com/media/S/Spa/RB-Spa-2596/pdf/sparkfun_polymer_lithium_ion_battery_40mah_jst_sh_pdf.pdf#page=4) rates 40 mA continuous and specifies 8 mA standard discharge to 2.4 V. No pulse concession established. Normal TX leaves only 0.60 mA headroom. Startup and Find overlap exceed the documented continuous rating. Do not rely on this cell to supply those peaks directly.
- **VARTA CP1240 A4X, 50 mAh nominal.** [VARTA application data](https://www.varta-ag.com/it/industry/smart-watch) gives 98 mA continuous and 147 mA for two seconds. Startup would leave 14.91 mA pulse headroom only if duration and operating conditions qualify. Unintended overlap exceeds that limit. A [historical 63124201512 specification](https://catalogue.texim-europe.com/getfile.ashx?id=134493) lists 49 mAh rated at room temperature from 4.3 to 3.0 V and different current limits. At 49 mAh the 12-hour Poor margin shrinks to about 0.06 mWh. Confirm exact SKU, sourcing, protection, charge profile, temperature, pulse repetition and minimum loaded voltage. This bare cell is a comparison only.

**First measurements.** Use a current-limited bench source and representative source impedance before trying a pack. Capture current and minimum rail voltage through cold startup, repeated acquisition failures, report transmission and the overlap fault. Integrate energy per state, including sleep and log recovery. Repeat GNSS timing near a body surrogate with enclosure and cell present under trees, near buildings and in open yards. Re-run the model with measured distributions and confirm energy, live delivery and safe pack operation separately.

## Reproduce

Run from the project root with Python 3.9+ and no dependencies. The last two numeric columns show energy margin in mWh and mean acquisition seconds at break-even. In Find mode the limit applies to remaining regular slots.

```sh
python3 tools/power_budget.py --detail
python3 tools/power_budget.py --gnss-v 1.8
python3 tools/power_budget.py --gnss-v 1.8 --path hp14
python3 tools/power_budget.py --find listen
python3 tools/power_budget.py --find active
python3 tools/power_budget.py --path hp14
python3 tools/power_budget.py --path hp22
python3 tools/power_budget.py --events 60
python3 tools/power_budget.py --startup-ms 100
python3 -B -m unittest tools.test_power_budget
```
