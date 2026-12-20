# Rev B power review

> **Earlier revision.** The [current Rev C power design](power-c/README.md) uses a TPS63900. Reproduce this study with the [Rev B files](https://github.com/frankie-eight-days/rogi_collar/tree/b36f775).

**Ordering hold** · [GPS enable, LDO dropout and controller reset analysis](gnss-wake.md)

[Converter circuit, efficiency sweep and GNSS amplifier options](regulator-and-gnss.md) · [Current schematic](https://github.com/frankie-eight-days/rogi_collar/blob/b36f775/docs/collar-hierarchy.pdf#page=2) · [Review BOM](collar-bom.csv)

**The new regulator supports the capacitor bank. The coin cell remains unqualified.** The modeled 16-hour middle case uses 33.61 mAh, leaving 11.89 mAh from a 65 mAh cell after a 30% reserve. A single stressful fix can still pull the rail below 2.70 V. A moderate electrical fault can exceed the cell's published discharge tests without triggering U201. Keep the prototype on a limited bench supply until both are resolved.

[Simulation data](power-rev-b.csv) · [Reproduce the checks](../tools/power_rev_b.py) · [Supplier records](protection-stock-b.jsonl) · [Rev A comparison](power-rev-a.md)

![GNSS supply margin, startup current, ADC settling and fault current from the Rev B simulations](power-rev-b.png)

## Changes and sourcing

Fresh KiCad 10.0.4 schematic XML and IPC-2581 board exports agreed on the 11 checked values and 51 targeted power connections. The schematic also matched five MPN and LCSC pairs from the stock records and four intentional NCs. See the [saved verification record](power-rev-b-check.json). Scope is limited to the power paths. The [KiCad project](../hardware/collar/rogi-collar.kicad_pro) remains the design authority.

| Location | Exact manufacturer part | JLC displayed / screened | LCSC retail | Library and first unit price |
| --- | --- | ---: | ---: | --- |
| U201 | XySemi XB6166IS [JLC C94310](https://jlcpcb.com/partdetail/C94310) · [LCSC](https://www.lcsc.com/product-detail/C94310.html) | 47 / 47 | 45 | Extended, $0.3032 at 1–49 |
| R201 | 1 kΩ UNI-ROYAL 0402WGF1001TCE [JLC C11702](https://jlcpcb.com/partdetail/C11702) · [LCSC](https://www.lcsc.com/product-detail/C11702.html) | 21,188,276 / 17,868,021 | 8,910,900 | Basic, $0.0010 at 1–999 |
| U202 | TI TPS7A2030PDBVR [JLC C963429](https://jlcpcb.com/partdetail/C963429) · [LCSC](https://www.lcsc.com/product-detail/C963429.html) | 30,001 / 29,492 | 30,000 | Extended, $0.3038 at 1–49 |
| R203 | 100 kΩ UNI-ROYAL 0402WGF1003TCE [JLC C25741](https://jlcpcb.com/partdetail/C25741) · [LCSC](https://www.lcsc.com/product-detail/C25741.html) | 11,833,331 / 9,648,466 | 3,660,800 | Basic, $0.0009 at 1–999 |
| R204 | 47 kΩ UNI-ROYAL 0402WGF4702TCE [JLC C25792](https://jlcpcb.com/partdetail/C25792) · [LCSC](https://www.lcsc.com/product-detail/C25792.html) | 3,959,438 / 3,410,430 | 1,931,100 | Basic, $0.0017 at 1–999 |

Checked December 20, 2026, at 16:52 UTC using [the storefront checker](../tools/check_stock.py) and JLC's public detail records. All five are listed for Economic and Standard SMT with per-part X-ray and review flags false. IC minimums are five each, zero fixed loss and 0.002 large-order loss ratio. Resistors show minimum 20 each, fixed losses 10/12/12 in table order and ratio 0.004. Recheck actual stock, BOM allocation, stencil, X-ray, service and fees in the complete quote.

[XB6166IS Rev 0.6, pp. 2–7 and 10–11](https://datasheet.lcsc.com/datasheet/pdf/fb54fa59b6066619a307bc28c0f3cd58.pdf?productCode=C94310#page=2) uses the original DFN-6-EP 2 × 2 mm, 0.65 mm pitch pin geometry. Pin 1 senses PACK_P through R201. C201 remains 100 nF to CELL_N. Pins 2, 3 and EP 7 go only to the raw negative domain. Pins 4–6 carry the switched system return. The new 1 kΩ matches the application drawing. See the [threshold and pad comparison](power-rev-a.md#interchangeability) for dimensions and tolerances.

The IPC-2581 export still shows full-area paste on U201.7. The U201 sense bypass route is 5.67 mm. U202 input and output routes to C202 and C203 are 7.08 and 4.23 mm. U204 to J1 spans 11.51 mm of routed line segments with two layer changes. The limited trace graph cannot resolve the full U201.7 return to C201.2 or U701.1 to C701.1 through shared copper. Verify return geometry, standby leakage, effective bypass and transient response. These values describe track centerlines, excluding barrel length and copper spreading.

### Why U202 changed

[TI TPS7A20 Rev H, pp. 4–7](https://www.ti.com/lit/ds/symlink/tps7a20.pdf#page=4) gives the DBV SOT-23-5 pin order IN, GND, EN, NC, OUT. Pin 3 is tied to PACK_P and pin 4 is isolated. Input range is 1.6–6.0 V. Output is 3.0 V, rated to 300 mA, with ±1.5% regulation specified at 3.3–6 V input and 1–300 mA. Maximum DBV dropout is 145 mV at 300 mA. Treat operation below 3.3 V input as a headroom check. The [unchanged TPS7A02](https://www.ti.com/lit/ds/symlink/tps7a02.pdf#page=5) at U701 supplies only V_MIC.

- V_SYS carries 26.91 µF nominal across 15 capacitors. Adding C205/C501 through U204 brings the screen to 28.01 µF. Even +10% initial tolerance and +15% temperature change applied together give 35.43 µF. The TPS7A20 requires 0.47–200 µF effective with output ESR up to 100 mΩ. Verify mounted values over bias, frequency and temperature. C202 is 1 µF nominal, with ≥0.47 µF effective recommended at IN. V_MIC has 1.30 µF nominal. Keep each local bypass loop short.
- The original TPS7A02 limit was 22 µF effective. Reducing C603 to 4.7 µF leaves 22.71 µF nominal with GNSS enabled. At 1 µF the total would be 19.01 µF, or 24.05 µF at the same positive corners. [ST's LIS2DW12 Fig. 6](https://www.st.com/resource/en/datasheet/lis2dw12.pdf#page=19) recommends 100 nF ceramic plus 10 µF aluminum. Keep 10 µF at C603 and validate the proposed ceramic substitution for effective capacitance, vibration and supply behavior. Preserve the [MCU bulk and per-pin bypasses](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=64). The old regulator's no-load current advantage is only about 0.10 mAh per 16 hours.
- The switch to TPS7A20 makes these capacitances plausible without relying on DC bias to meet an upper bound. Actual loop stability and inrush still require measurements.

## What current and voltage permit

The [EEMB LIR2032H specification, pp. 3–5](https://eemb.oss-accelerate.aliyuncs.com/uploads/20230323/c78122539901620bb2589815c08bc231.pdf#page=3) tests 14 and 70 mA to 2.75 V at 25 °C. It does not give a qualified peak, duration, repetition or impedance envelope. The [ZOE-M8Q tables, pp. 20–22](https://content.u-blox.com/sites/default/files/ZOE-M8_DataSheet_UBX-16008094.pdf#page=21) give 2.70 V minimum, 50 mVpp maximum ripple and a 67 mA supply-sizing figure based on **1 Hz bandwidth**. Actual fast startup remains unknown.

### GNSS load step

The powered receiver steps from 28 mA to the indicated demand in 1 µs for 10 ms. Host current is 5 mA. The stress cases add a hypothetical 100 mA receiver demand or simultaneous 45.5 mA radio current. All voltages below are simulated at the receiver.

| Cell at rest / source resistance | 67 mA GNSS | 100 mA GNSS | 67 mA GNSS + TX |
| --- | ---: | ---: | ---: |
| 3.2 V / 2 Ω | 2.982 V | 2.904 V | 2.880 V |
| 3.2 V / 4 Ω | 2.853 V | **2.694 V** | **2.645 V** |
| 3.0 V / 2 Ω | 2.797 V | 2.704 V | **2.680 V** |
| 3.0 V / 4 Ω | **2.653 V** | **2.494 V** | **2.445 V** |

At 3.0 V / 2 Ω the 72 mA case gains about 77 mV over [Rev A](power-rev-a.md#receiver-load-step). A 100 mA receiver would retain only 4 mV, too little for a 25 mV symmetric ripple trough. Keep TX and GNSS separate. Measure actual startup, ripple and rail minima at J1/J2. One cannot convert these results into guaranteed state of charge or usable capacity.

The ngspice model uses a swept cell resistance, 100 mΩ total additional input path including the protector, 1 µF input and 18 µF effective V_SYS, 250 mΩ for U204 plus traces and 1.10 µF GNSS bypass. U202 is a unidirectional behavioral pass element with 20 mΩ in regulation, 0.483 Ω in dropout from TI §6.3.3, and a 300 mA modeling cap. Models omit feedback dynamics, ESR, ESL, cell polarization, latch behavior, active-load variation with voltage and fast internal current spikes. The 300 mA cap is a calculation limit, **not a guaranteed hardware ceiling**. Each load-step minimum is checked against an independent DC calculation.

### Insertion and startup

[TI Fig. 5-84](https://www.ti.com/lit/ds/symlink/tps7a20.pdf#page=21) shows an example near 190 mA with a fast enable edge, 3.8 V input and 10 µF. The 750 µs typical time to 95% includes internal delay and is specified with 1 µF. Neither value bounds the collar. [The original regulator's Fig. 6-56](https://www.ti.com/lit/ds/symlink/tps7a02.pdf#page=17) also shows about 100 mA with 22 µF and 1.8 V output.

In 27 cases the model starts after C202 has charged. It sweeps 0.5/2/4 Ω, 50/100/126.5% nominal V_SYS and three voltage ramps. The fast profile uses a 150 µs exponential time constant after 300 µs delay. The other two are linear sensitivity cases. A 5 mA host turns on across 1.6–1.8 V. A simplified second regulator charges 1.3 µF to 1.8 V. GNSS stays off.

At 3.7 V / 2 Ω and 26.91 µF, the fast ramp reaches the imposed 300 mA cap for part of the event and exceeds 70 mA for 320 µs. The 0.75 ms ramp reaches 118 mA. A 2 ms ramp gives 47 mA, or 58 mA at the largest bank. **Rev B has no 2 ms slew control.** The EN pin is tied high and an RC delay alone would not guarantee a slow output ramp. No result includes holder contact bounce or the initial current into C202. A later controlled-slew stage would have to isolate the downstream bank while preserving the regulator's local bypass. Coordinate host reset, restart and shutdown on every power transition.

### Is a buck-boost necessary?

**The topology decision is open.** The [switch-on study](gnss-wake.md) found that weak cells can pull the LDO into dropout and the GPS below minimum voltage. A buck-boost may recover capacity if the cell can support the higher current. The comparison below assumes a fixed loaded voltage and 216 mW at 90% efficiency. The new study also includes voltage sag from source resistance.

| Loaded battery | 4.2 V | 3.7 V | 3.3 V | 3.0 V | 2.75 V |
| --- | ---: | ---: | ---: | ---: | ---: |
| Buck-boost input | 57.1 mA | 64.9 mA | 72.7 mA | 80.0 mA | 87.3 mA |
| LDO supplying 72 mA | ≈72 mA | ≈72 mA | ≈72 mA | In dropout | No useful GNSS margin |

The crossover is 3.33 V for regulated 3.0 V output at that efficiency. The table uses loaded voltage, distinct from the open-circuit voltage in the transient sweep. The LDO loses voltage in dropout and no longer delivers the same output power.

[TI TPS63900DSKR, Rev D, pp. 1, 5 and 12–19](https://www.ti.com/lit/ds/symlink/tps63900.pdf#page=5) supports 1.8–5.5 V input, 3.0 V selection and 75 nA typical unloaded non-switching current under its stated conditions. [JLC C1518762](https://jlcpcb.com/partdetail/C1518762) screened 10,098 and [LCSC](https://www.lcsc.com/product-detail/C1518762.html) showed 9,615, Extended SMT at $0.9899 for 1–9. A 2.5 × 2.5 mm WSON-10-EP, 2.2 µH switching inductor, local capacitors, configuration straps and new high-current loops require a layout change and GNSS/RF retest. The 50 mA average setting is insufficient even at 4.2 V for this load. The 100 mA setting permits a higher average than the cell's published test, with Q1 peaks up to 510 mA at TI's specified test point. Switch peak current is distinct from cell-terminal current.

## Fault containment

**A nominal 65 mA limiter cannot guarantee operation.** Even with no host load, the receiver sizing current exceeds it. An isolated ideal 28.01 µF bank at 3.0 V lasts just 1.20 ms before 2.70 V under a 72 mA demand with 65 mA available. With 19.1 µF effective that falls to 0.82 ms. The 105 mA case lasts 0.21 ms at nominal capacitance. An ideal 10 ms bridge for the 7 mA shortfall requires 233 µF effective, already beyond U202's 200 µF limit. These twelve capacitor-only ngspice cases use full 300 mV headroom, zero losses and constant current to the first crossing, cross-checked against C × ΔV / ΔI.

- [TPS22946YZPR](https://www.ti.com/lit/ds/symlink/tps22946.pdf#page=5) is small and has automatic restart. [C130053](https://jlcpcb.com/partdetail/C130053) screened 57 JLC / 53 retail, DSBGA-6 with X-ray. Its nominal 70 mA mode permits 60/80/115 mA at 3.3 V. The initial inrush exception is 375–685 mA at the specified test point. It cannot bound this source.
- [MAX4995AAVB+T](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX4995A-MAX4995C.pdf#page=3) offers a programmable limit and retry. [C7456778](https://jlcpcb.com/partdetail/C7456778) screened only one JLC / two retail. Typical IQ is 170 µA. Even a perfect programming resistor gives 58.5–71.5 mA at a 65 mA setting under the ±10% test conditions. The typical 5 µs reaction interval allows overshoot.
- U201 is a separate low-side protector. Its 0.4–1.5 A discharge trip at 3.6 V has 10 ms typical / 20 ms maximum delay. Its UV trip is 2.70–2.90 V with 40 ms typical / 60 ms maximum delay and no specified minimum. With 1 kΩ / 100 nF and a 2.8 µA bias, a simulated 3.3 → 2.6 V step crosses the UV range after 84–192 µs. A 20 ms sag can end before a typical trip. An 80 ms sag exceeds the maximum nominal delay if operating conditions remain valid. This models sensing only. No FET turnoff or restart has been established.
- With a 3.7 V ideal cell, 2 Ω source and the FET still on, an illustrative 10 Ω fault between PACK_P and protected GND draws 306 mA. U201 senses 3.086 V. This falls below the published current-trip range while staying above the highest UV threshold. The 47 and 20 Ω cases give 75 and 167 mA. The 5 Ω case reaches 521 mA and 2.655 V, where protection may intervene. These are prospective currents in a simulation. **Do not apply these faults to a cell.**

At a full 4.2 V regulator input and 72 mA load, U202 dissipates 86 mW, giving about 16 °C junction rise with TI's 187.1 °C/W DBV test figure. A sustained short at the typical 160 mA foldback current would imply 672 mW and 126 °C rise before thermal cycling. This exceeds the 125 °C operating junction limit at ordinary ambient and may still fall below U201's current threshold. Neither device monitors cell or enclosure temperature. Measure enclosure heating on a limited fixture. The JEDEC thermal figure cannot predict a sealed collar's surface temperature.

**Release condition.** Obtain a cell specification covering the measured peak, duration, duty, temperature and fault exposure. Select a hardware cutoff/limiter whose minimum passes valid startup and radio loads and whose maximum, overshoot and fault energy stay within that specification. Retain independent undervoltage and overcurrent coverage as needed. If the envelopes do not overlap, change the cell or load architecture. A higher current limit alone defeats the purpose. Protect contact polarity and upstream shorts mechanically. Keep CELL_N isolated from system GND. Check fresh insertion and recovery after UV shutdown because the protector can require charger-assisted activation. Charge externally only. [TI §6.3.7](https://www.ti.com/lit/ds/symlink/tps7a20.pdf#page=26) warns about charge flowing backward after supply collapse. Verify OUT ≤ IN + 0.3 V, limit brief reverse current to 15 mA, and keep debug VTref sense-only.

## Voltage monitor and operating time

Use PA0 to enable U203, wait **10 ms provisionally**, then sample PB2 at long acquisition time. Multiply the calibrated ADC voltage by 147/47. The 100 kΩ / 47 kΩ divider draws 28.6 µA only when enabled and gives 1.343 V at 4.20 V. Worst +1% Thévenin resistance is 32.29 kΩ, below the 50 kΩ limit for 160.5 cycles at 35 MHz in [ST DS13105 Rev 12 tables 73, 78 and 79](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=117). Recheck VREF+ against a calibrated internal reference as V_SYS drops.

The [TPS22919 timing proxy](power-rev-a.md#battery-sensing) and +1% / 11 nF case settle within 0.366 mV in 4.49 ms, down from 7.56 ms. Separate 36-case ngspice acquisition tests include opposite resistor tolerances, 9/11 nF, ±100 nA or zero pad leakage and a 5 pF sample capacitor initially at 0 or 3 V. Its modeled switch is 1 kΩ for 4.586 µs. The switch resistance is an assumption. At 4.2 V the cell-referred error spans −69 to +70 mV before reference error, quantization, gain and offset. A longer delay cannot fix ratio error. Calibrate and set the shutdown guard using loaded voltage, acquisition history and worst-case measurement error.

| Outing | Good | Middle | Poor |
| --- | ---: | ---: | ---: |
| 12 hours | 8.27 mAh | 25.23 mAh | 69.84 mAh |
| 16 hours | 10.97 mAh | 33.61 mAh | 93.12 mAh |
| 24 hours | 16.35 mAh | 50.36 mAh | 139.68 mAh |

These are modeled charge integrals using [the Rev A duty-cycle scenarios](power-rev-a.md#runtime-with-the-actual-ldo-architecture), including five-minute slots, one retry on GNSS timeout, six two-second sensor events per hour and STM32 internal-LDO radio currents. Rev B adds 6.5 µA nominal U202 quiescent current, a 1% load-related allowance, 2.8 µA for U201 and a 10 ms measurement per scheduled fix. The 16-hour middle case uses 19.87 seconds mean acquisition per slot and breaks even near 27.65 seconds against the 45.5 mAh planning allowance. Voltage sag can exhaust usable capacity earlier. No continuous find mode or bulk backlog is included.

## Reproduction and bench sequence

Run from the repository root with Python 3.9+, KiCad 10, ngspice 47 and Matplotlib. The default command checks the saved schematic and board through KiCad CLI exports, regenerates the CSV and draws the figure. It writes only report files and temporary simulation inputs. The CSV contains 620 transient or sampled results plus nine runtime estimates. Each row's test name identifies the relevant columns.

```sh
python3 -B tools/power_rev_b.py
python3 -B tools/power_rev_b.py --check-only
python3 -B tools/power_rev_b.py --plot-only
```

1. With the cell removed, use a source simulator with independent current and temperature limits. Verify isolation, polarity and reset defaults first. Measure the current into C202, regulator ramp, V_SYS, V_MIC and repeated insertion, including contact bounce.
2. Log voltage directly at the receiver, supply current and ripple through cold starts, aborted fixes and weak signals. Verify UART high impedance before disabling U204 and confirm the backup rail is retained. Measure TX separately and enforce non-overlap in firmware.
3. Check ADC scale, leakage, acquisition timing and voltage under known loads over temperature. Sweep the simulator downward, confirm an early shutdown before rail failure, then check recovery from rested and newly inserted sources. Use a dedicated protected fixture for fault validation. Never bypass U201 or use a real cell to reproduce simulated faults.
