# Station power, charging and field diagnostics

**Rev G uses the same station for home reception and battery-powered relay service.** Start with current-limited bench supplies and a bidirectional battery simulator. A protected 3 Ah, 4.2 V single-cell pack is the first test target. Confirm the exact pack, charge limits, source transitions and temperatures in the finished enclosure before field use.

The station can start from external power with charging disabled. Source selection is automatic. USB has priority, and the panel is an optional top-up source. Use a **regulated 5 V solar output** with current limiting. The TPS2116 permits 5.5 V maximum operating input. A raw nominal 6 V panel can exceed that, especially when cold and unloaded. Check cable transients and open-circuit voltage on both connectors before connection.

## What should happen at each source

These are firmware requirements. EN2 is the most significant bit in the [BQ24074 mode table, SLUS810N p. 9](https://www.ti.com/lit/ds/symlink/bq24074.pdf#page=9). The low-power USB setting limits current into the charger only. The bridge and other loads also draw from the cable.

| Condition | EN2 EN1 | Charging policy | Expected source |
|---|---|---|---|
| Reset, startup or uncertain input | 00 | Off | Valid external input can start the system, even with an empty or missing pack |
| USB with default or unknown current | 00 | Off | USB powers receive mode. Keep charging and TX disabled |
| USB with a verified 1.5 A or 3 A Type-C advertisement | 10 | Enable for a qualified pack | USB supplies the station and can charge the pack even in full sun |
| USB absent, regulated solar supply valid | 01 | Enable if conditions permit | Solar has a 500 mA ceiling. The pack can supplement a weak supply |
| Neither external source valid | 00 | Off | Pack supplies the station |
| Deliberate charger suspend | 11 | Off | Only a usable pack can keep the station running through this state |

PC13 (U1 pad 26) reads active-low PGOOD_N. PA9 on J5 pin 5 is spare. Configure it as a high-impedance input until an accessory is defined. See the [SH cable guide](connectors.md).

### USB input and priority

- The [TPS2553DBVR](https://www.ti.com/lit/ds/symlink/tps2553.pdf#page=16) replaces the 500 mA resettable fuse. EN follows VBUS. With 24 kΩ ±1% on ILIM, TI's limit equations give about 0.99–1.17 A, nominally 1.07 A. This is a fault ceiling. It cannot establish the host's current allowance. The switch can thermally cycle under a sustained short. Its open-drain fault pin is unconnected, so firmware cannot uniquely identify a switch fault. A short upstream of this IC relies on source protection.
- The [TPS2116DRLR, SLVSFG1A pp. 6, 10–13](https://www.ti.com/lit/ds/symlink/tps2116.pdf#page=10) has USB on VIN1 and solar on VIN2. MODE follows VIN1. A 27 kΩ / 10 kΩ divider sets a nominal 3.70 V priority threshold, roughly 3.35–4.06 V with ±1% resistors and the reference limits. This threshold selects a path before the charger is guaranteed to operate at 4.35 V. A weak USB source can therefore hold priority and prevent solar charging. Check cable loss at peak draw. The mux provides reverse-current blocking. Measure transient reversal and dark leakage at both ports.
- ST high means VIN1 was selected. Cross-check input voltages, currents and charger power-good. Selection alone cannot establish current flow. Ignore ST with both inputs dead. The USB bridge should power down on removal and leave both UART directions isolated.
- Keep each 5.1 kΩ Rd at its own CC pin. PA10 and PA15 sample CC1 and CC2 through R12 and R13, each 27 kΩ. Use analog mode, no internal pulls, a calibrated reference and 160.5 sampling cycles for 12-bit conversions at 35 MHz. The [source resistance calculation](sheets/review.md#usb-current-detection) assumes a powered MCU. Check leakage, offset and unpowered pin loading separately. Require a stable, unambiguous elevated current advertisement on exactly one pin and a valid USB rail. Invalidate it on detach, reset, ADC errors or any downgrade. Verify both orientations, dead-board attachment and the [USB-IF current adjustment test](https://www.usb.org/sites/default/files/USB%20Type%20C%20Functional%20Test%20Specification%202024%2003%2003.pdf#page=26). A working serial port alone does not authorize charging.
- At 4.4 V SYS and 90% converter efficiency, 14 mA at 3.3 V needs about 11.7 mA from SYS. A 20 mA allowance for the USB interface leaves receive-mode margin. A 128 mA transmission needs about 107 mA before the bridge or a flash write. Keep TX off on an unqualified USB input unless a separately verified budget allows it. Measure attach inrush, reset, suspend and resume at the connector. The charger suspend bit alone cannot suspend the serial bridge. USB compliance is open.

### Charge control and fault handling

Q1, Q2 and Q3 are [AO3400A MOSFETs with specified 2.5 V gate drive](https://datasheet.lcsc.com/szlcsc/Alpha-Omega-Semicon-AOS-AO3400A_C20917.pdf#page=2). Q1 pulls active-low CE down when the MCU requests charge. A hardware pull-up to the charger input inhibits charge by default, and a gate pull-down keeps Q1 off at reset. When USB appears during solar charging, Q2 clamps Q1's gate until EN2 drives Q3. EN2 therefore grants permission to use the higher USB current. The MCU must clear it promptly when USB disappears or reduces its offer. The gate circuit cannot independently validate CC or recover from stuck firmware.

Start with the charge request low and both mode pins low. Change modes with the request low, clearing the previous mode bit before asserting the next one. Only enable after checking the source, battery and fault state. In solar mode the charger reduces input current as VIN approaches 4.35–4.63 V. The resistor-programmed USB mode lacks that input-voltage control. Back off on sustained sag. There is no maximum-power-point tracker.

| Charger setting | Value | Calculated behavior |
|---|---|---|
| ILIM | 2.00 kΩ ±1% | 805 mA nominal input limit in mode 10, about 743–869 mA |
| ISET | 1.50 kΩ ±1% | 593 mA nominal fast charge, about 526–657 mA when unrestricted. Precharge is about 46–71 mA |
| ITERM | Open | Typically 10% of programmed fast charge in modes 01 and 10 |
| TMR | 68 kΩ ±1% | Nominal 54.4 min precharge and 9.07 h fast charge. Estimated bounds 40.4–68.7 min and 6.73–11.45 h |

Calculations use [TI pp. 12–14](https://www.ti.com/lit/ds/symlink/bq24074.pdf#page=12) at the specified conditions. At nominal fast current, 3 Ah takes at least 5.1 hours before taper and losses. A 6 Ah pack would need at least 10.1 hours, already beyond the nominal timer. Qualify a depleted pack through precharge and taper, including temperature and load corners, before setting a recharge-time expectation.

Under [dynamic power management, pp. 27–29](https://www.ti.com/lit/ds/symlink/bq24074.pdf#page=27), the timer slows during specified current reductions and pauses in thermal shutdown or a pack temperature fault. PGOOD low indicates valid input. CHG low can persist during a temperature hold and CHG can stay high during a later recharge. Check battery current as well. Detect the approximately 2 Hz timer-fault indication by edges, latch and report it, and inhibit charging pending diagnosis. Never create a periodic CE, suspend or source-cycling retry loop. Test repeated cloud transitions and firmware restarts with a persistent fault.

## Pack, heat and voltage margins

Use an independently protected one-cell pack with a bonded 10 kΩ NTC to protected negative. Confirm connector polarity, charge current, 4.16–4.23 V regulation tolerance, overvoltage, undervoltage, short-circuit and **independent charge-temperature cutoff** against the actual pack specification. Do not bypass TS. With a 3435 K beta approximation, 75 µA bias and 2.1 V / 0.30 V thresholds, nominal cold and hot stops are +0.5 °C and +50.8 °C. With ±1% resistance and beta, 72–78 µA bias and TI's threshold limits, the estimates span −1.8 to +2.9 °C cold and +46.1 to +55.9 °C hot. These thresholds alone cannot enforce a cell's 0–45 °C charge window. Test NTC opens and shorts. An ambient weather sensor cannot replace a bonded pack sensor.

At 5.0 V charger input, 3.1 V at BAT and 593 mA, the linear charger sheds approximately 1.13 W before the system load. TI's 44.5 °C/W reference board suggests about 50 °C rise. Thermal regulation, enclosure sunlight and copper area can change the result substantially. Keep the grounded thermal pad connected with low thermal resistance. Verify the steady state on the final PCB, away from the ambient sensor, with the enclosure closed.

The [TPS63900DSKR, SLVSET3D Tables 7-2 and 7-3](https://www.ti.com/lit/ds/symlink/tps63900.pdf#page=14) runs from SYS_RAW with EN high. SEL, CFG1 and CFG2 are grounded. CFG3 uses 16.2 kΩ ±1% for 3.3 V. The 2.2 µH Murata DFE201612E-2R2M=P2 provides 2.4 A saturation against TI's 2 A minimum. Minimize both capacitor loops and keep the switching node away from the antenna.

At 25 °C, the [4.7 µF input ceramic](https://product.samsungsem.com/mlcc/CL21A475KAQNNN.do) previously screened at 2.54 µF effective at 6 V. The [22 µF ceramic](https://product.samsungsem.com/mlcc/CL10A226MO7JZN.do) screened at 6.01 µF at 4.59 V and 8.40 µF at 3.3 V after negative initial tolerance and typical bias loss. Two give 16.8 µF on the 3.3 V rail against a 10 µF minimum. Verify at least 4.7 µF effective at BAT and OUT for the charger and at least 5 µF at converter VIN after temperature and aging. Include cable resistance, path switches, shunts and battery protection in load-step tests.

## How to tell when to collect a relay

Use the [MAX17048](https://www.analog.com/en/products/MAX17048.html) for a model-based charge estimate, with pack-specific validation and temperature compensation. Suppress SOC when the pack is absent or the gauge is unavailable. The [INA3221, SBOS576C pp. 5 and 28–30](https://www.ti.com/lit/ds/symlink/ina3221.pdf#page=28) independently reads USB, solar and battery through three [100 mΩ, 1%, 1206 shunts](https://jlcpcb.com/partdetail/C25334). Use Kelvin connections. A 40 µV step represents 0.4 mA. A ±80 µV offset can contribute ±0.8 mA at the reference conditions, before shunt tolerance and temperature drift. At 0.8 A one shunt drops 80 mV and dissipates 64 mW. At 593 mA the battery shunt drops 59 mV, so the charger's BAT voltage differs from the cell voltage during charging.

**Positive battery current means discharge.** Channel 3 has IN+ on the pack and IN− on the charger side of R29. A negative value indicates charging. Its bus register reads the charger side. The MAX17048 supply and ADC divider sense the pack side directly. To reconstruct the pack voltage from channel 3, add the signed shunt voltage to its bus voltage.

The pack thermistor goes directly to U5. There is no separate battery-temperature channel for the MCU. An ambient temperature measurement can differ substantially from the cell temperature, especially during charging. Check the gauge against measured pack capacity over the intended temperature range before relying on a compensated SOC alarm. Treat a missing gauge, an absent pack and stale data as separate states.

Calibrate zero and polarity on all channels. Measure current with both sources present and during a real radio burst. Average multiple samples and integrate voltage times current over elapsed time to estimate daily solar energy. A single reading per minute can miss brief peaks. Store minute summaries [in local flash](logging.md), forward health every 15 minutes and forward faults immediately. Use a conservative no-sun discharge trend to warn about less than 48 hours to the chosen reserve. Flag stale observations separately from a low battery.

The planning model assumes a 3.7 V pack, 90% conversion, 80% usable capacity, 14 mA in RX, 128 mA in TX and a provisional 0.5 mA extra at the pack. With transmit fraction `f`, average pack current in mA is `(14 + 114f) × 3.3 / (3.7 × 0.90) + 0.5`. Measure the additional load of gauges, status pull-ups, weather sensors, LEDs, flash and the MCU before relying on these estimates.

| TX time | Pack per day | 3 Ah, no sun | 6 Ah, no sun | Capacity for 14 days |
|---:|---:|---:|---:|---:|
| 0% | 345 mAh | 6.96 days | 13.91 days | 6.04 Ah |
| 1% | 372 mAh | 6.45 days | 12.90 days | 6.52 Ah |
| 5% | 481 mAh | 4.99 days | 9.99 days | 8.41 Ah |

For the 1% case, replacing 372 mAh per day at 150 mA and 90% recovery would take about **2.76 equivalent charging hours per day**. Measure current, site shading and panel temperature before using solar to extend the swap interval.

## Sourcing snapshot

On December 20, 2026, the [stock checker](../../tools/check_stock.py) found the following lower-of-displayed-and-allocatable JLC quantities. LCSC retail stock is separate. All four entries support Economic and Standard SMT and showed no X-ray or review flag. The complete board requires Standard assembly for U1 and U12. The [full parts list](assembly.csv) covers all 84 fitted components.

| Part | Package | Library | JLC | LCSC | Price per part | Minimum / fixed loss |
|---|---|---|---:|---:|---:|---:|
| [TPS2553DBVR](https://jlcpcb.com/partdetail/C55266) | SOT-23-6 | Extended | 7,491 | 7,615 | $0.5373 at 1–9 | 5 / 0 |
| [TPS2116DRLR](https://jlcpcb.com/partdetail/C3235557) | SOT-583 | Extended | 38,970 | 39,964 | $0.3745 at 1–9 | 2 / 0 |
| [BQ24074RGTR](https://jlcpcb.com/partdetail/C54313) | QFN-16-EP 3 × 3 | Extended | 3,957 | 3,964 | $2.1556 at 1–9 | 1 / 0 |
| [AO3400A](https://jlcpcb.com/partdetail/C20917) ×3 | SOT-23 | Basic | 1,204,812 | 713,760 | $0.0780 at 1–49 | 5 / 4 |

These six devices total $3.30 per station at the listed prices. JLC's large-quantity loss fields are 0.2% for the three ICs and 0.4% for the MOSFET. Confirm the actual allocation and assembly quote, including minimums, attrition, passives, shunts, sensing, conversion, setup, shipping, tax, battery, harness and panel. No parts have been reserved.
