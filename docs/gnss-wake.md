# Rev B · Can GPS start without losing power?

> **Earlier revision.** The [current Rev C power design](power-c/README.md) uses a TPS63900. Reproduce this study with the [Rev B files](https://github.com/frankie-eight-days/rogi_collar/tree/b36f775).

**Hold the order.** A weak source can take GPS out of specification while the LDO continues to conduct. The radio controller can also reset, depending on its brownout setting. Switching to a buck-boost does not by itself qualify the proposed rechargeable coin cell.

[270 ngspice cases and comparison calculations](gnss-wake.csv) · [Raw traces](gnss-wake-traces.csv) · [Source](../tools/gnss_wake.py) · [Power sheet](https://github.com/frankie-eight-days/rogi_collar/blob/b36f775/docs/collar-hierarchy.pdf#page=2) · [GNSS sheet](collar-hierarchy.pdf#page=5) · [Fault and inrush review](power-rev-b.md)

![GNSS soft ramp and a close-up of how the three rails respond to the receiver load](gnss-wake.png)

## Where the voltage is lost

At **3.0 V open circuit, 4 Ω source resistance, 5 mA host and 67 mA GPS**, 72 mA draws the modeled cell down to **2.712 V**. The other 0.10 Ω in the battery and protection path leaves **2.705 V** at U202. This 3.0 V linear regulator has already lost the headroom needed to regulate. The modeled pass transistor drops another 35 mV, giving **2.670 V on V_SYS**, and the GPS switch and traces lose about 17 mV more. The receiver gets **2.653 V**, about 47 mV below its specified minimum.

| Cell at rest | Source resistance | GPS + TX current, excluding host | LDO input | V_SYS | GPS rail after ramp | Interpretation |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 3.70 V | 2 Ω | 67 + 0 mA | 3.549 V | 2.999 V | 2.982 V | Voltage margin in this model |
| 3.20 V | 4 Ω | 67 + 0 mA | 2.905 V | 2.870 V | 2.853 V | Dropout, GPS above floor |
| 3.20 V | 4 Ω | 100 + 0 mA | 2.770 V | 2.719 V | **2.694 V** | Hypothetical startup stress fails |
| 3.00 V | 2 Ω | 67 + 0 mA | 2.849 V | 2.814 V | 2.797 V | Dropout, high MCU brownout setting at risk |
| 3.00 V | 2 Ω | 67 + 45.5 mA | 2.753 V | 2.696 V | **2.680 V** | Overlapping transmit fails |
| 3.00 V | 4 Ω | 67 + 0 mA | 2.705 V | 2.670 V | **2.653 V** | GPS out of spec even without TX |

Rows use the 1.25 ms sensitivity ramp with the load applied 0.20 ms later. All voltages are simulations. The resistance values are hypothetical, not measurements of the EEMB cell. The pulse is a sizing test, not a recorded GNSS startup waveform.

At 3.0 V with the radio quiet, the model reaches the GPS floor at about **3.35 Ω** of cell resistance. That follows from `(3.0 − 2.70 − 0.25 × 0.067) / 0.072 − 0.10 − 0.483`. A real board needs margin for ripple, component tolerances and fast peaks. Measure the pulse response at the relevant duration and temperature before using this boundary.

### Four different limits

- **U202 dropout.** [TI TPS7A20, §§5.5, 6.3.3 and 6.4.3](https://www.ti.com/lit/ds/symlink/tps7a20.pdf#page=6) gives 145 mV maximum dropout for the 3 V DBV device at 300 mA. The simulation uses its equivalent slope of 0.483 Ω. That extrapolation is approximate. TI specifies the ±1.5% output tolerance for this version from 3.30 V input. Below 3.30 V, the arithmetic model alone cannot guarantee the rail.
- **U202 shutdown.** The [falling UVLO limit](https://www.ti.com/lit/ds/symlink/tps7a20.pdf#page=7) is 1.30 V typical and 1.55 V maximum. None of the simulated input minima reaches that limit. Low GPS voltage can precede LDO shutdown by a wide margin.
- **Receiver and controller.** The [ZOE-M8Q, pp. 21–22](https://content.u-blox.com/sites/default/files/ZOE-M8_DataSheet_UBX-16008094.pdf#page=21) requires at least 2.70 V at J1/J2 and specifies 50 mV peak-to-peak ripple. Crossing 2.70 V means operation is unspecified. The receiver’s exact reset behavior is unknown. [STM32WLE5, p. 77](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=77) gives falling thresholds of 2.76–2.86 V for BOR4 and 2.47–2.57 V for BOR3. A sustained 2.670 V system rail crosses BOR4 but is above BOR3. The programmed option bytes and transient filtering need verification. Lowering BOR would leave the receiver problem intact.
- **U201 and the cell.** [XB6166IS protection](power-rev-b.md#fault-containment) can disconnect the entire system on sustained undervoltage. Its 2.70–2.90 V detection band overlaps the weak-cell example. The ten-millisecond load does not establish that it trips. The [EEMB tests](coin-retail.md) end at 2.75 V and describe discharges through 70 mA. A 72 mA demand already exceeds that documented test point. No safe pulse limit, source resistance or cold-start margin has been established.

## What was actually switched on?

The earlier [load step](power-rev-b.md#gnss-load-step) began with the GPS drawing 28 mA. These additional runs start with U202 supplying a 5 mA host, U204 off and the GPS bypass empty. U204 starts a linear output target after 0.60 ms. The switch model draws charge from V_SYS and the LDO draws from its input. Both have finite series resistance. The intentional rise from zero is excluded from the post-enable minimum.

The [TPS22919 timing table](https://www.ti.com/lit/ds/symlink/tps22919.pdf#page=5) gives typical 10–90% rises of 750 µs at 1.8 V and 1100 µs at 3.6 V with its specified test circuit. The simulation sweeps **0–100%** ramps of 0.90, 1.25 and 1.70 ms. With only 1.10 µF and no receiver load during precharge, 3 V over 1.25 ms requires about 2.64 mA in addition to the host. The active receiver demand dominates this simplified test. The receiver may draw significant current earlier in a real start.

Five resting voltages × three resistances × three load cases × three ramps × two onset times give **270 cases**. A 1 µs edge applies the load at 90% of the commanded ramp or 0.20 ms after it, holds for 10 ms and returns to 28 mA GPS with TX off. **36 cases** go below 2.70 V after ramp. This count describes the chosen grid and carries no probability estimate. Each minimum agreed with the independent steady-state estimate within 0.3 mV. That checks the simulation arithmetic. It does not validate the device models.

The 67 mA figure was measured with 1 Hz bandwidth. The actual fast peak and timing are unknown. The 100 mA case is hypothetical. The simplified models omit internal feedback, high-frequency impedance, cell relaxation, cold chemistry, startup sequencing inside the receiver, protection turnoff and reset logic. The 300 mA numerical caps are not physical current limits. The separate [battery insertion test](power-rev-b.md#insertion-and-startup) covers turning on U202 with the main capacitor bank.

## Should a buck-boost replace U202?

A converter can help when the cell still has enough power but the LDO has run out of voltage headroom. To test that distinction, solve for battery current using a fixed 90% efficiency and the **same** series resistance. The CSV uses the lower-current root of `I × (Vrest − I × (Rcell + 0.10 Ω)) = 3.0 V × Iload / 0.90`. This is a steady-state power balance. The ngspice traces above are for the fitted LDO.

| For a 72 mA output load | LDO battery demand | Converter demand | Cell terminal voltage with converter |
| --- | ---: | ---: | ---: |
| 3.7 V / 2 Ω | ≈72 mA | 67.4 mA | 3.565 V |
| 3.2 V / 4 Ω | ≈72 mA | 84.1 mA | 2.864 V |
| 3.0 V / 2 Ω | ≈72 mA | 85.1 mA | 2.830 V |
| 3.0 V / 4 Ω | ≈72 mA | 91.4 mA | **2.634 V** |

A weak cell might trip protection before delivering that much power. A regulator change alone cannot guarantee the last example. Conversely, the high-voltage example shows why it is worth comparing both topologies after measuring the load. See the [TI converter circuit and charge comparison](regulator-and-gnss.md).

## Decision before ordering the collar

1. **Measure startup on an instrumented evaluation setup.** Use a current-limited battery simulator with characterized impedance and local bypass matching [Rev B](power-rev-b.md). Use the same GPS part and DC/DC straps, load switch and regulator, or identify any differences. No real cell is needed for the stress tests. Start with adequate voltage. Capture battery current, U202 IN, V_SYS and V_GNSS at the receiver, aligned to U204 enable. Record receiver resets, MCU reset flags and BOR option bytes. Capture both fast edges and the full acquisition interval.
2. **Derive the acceptable operating range.** Repeat cold and warm starts, weak-signal retries and the worst allowed host activity. Separate TX from acquisition. Verify GPS stays at or above 2.70 V after startup, ripple stays within 50 mVpp and the MCU has margin at the selected BOR level. A conservative first screen for the LDO's specified accuracy is `Vrest ≥ 3.30 V + Ipeak × (Rcell + 0.10 Ω)`. At 4 Ω that is 3.595 V for 72 mA or 3.731 V for 105 mA, **before** tolerance and dynamic margin. These are test boundaries, not firmware cutoff settings.
3. **Qualify the source independently.** Require specified pulse amplitude, duration, repetition, temperature and aging, plus safe fault protection. Check the usable time to an early stop against the outing goal. If source current or impedance is limiting, change the cell or receiver first. If the source is qualified and dropout alone shortens useful time, test the buck-boost coupon including noise and transients. Do not authorize a wearable build from this sweep.

Run `python3 tools/gnss_wake.py` with ngspice, NumPy and Matplotlib. Run `python3 tools/power_rev_b.py --check-only` first after any schematic or board change.
