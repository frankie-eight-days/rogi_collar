# Rev C · GPS power and the battery limit

**The 3.0 V buck-boost is on the board. Keep the order on hold.** A regulated receiver rail can hide an exhausted cell. The old [LDO simulation](../gnss-wake.md) dropped the receiver to 2.653 V with a 3.0 V, 4 Ω source. In the new averaged model the receiver stays above 2.95 V in the corresponding example, **provided the source keeps supplying power**. The cell would have to deliver 91.4 mA at 2.634 V. Protection could disconnect the entire collar.

[Power schematic, page 2](../collar-hierarchy.pdf#page=2) · [PCB](../../hardware/collar/rogi-collar.kicad_pcb) · [BOM](../collar-bom.csv) · [360 cases](wake.csv) · [Waveforms](traces.csv) · [AC data](passive-ac.csv)

![GPS wake and loaded cell voltage from the averaged circuit](wake.png)

## Parts and connections

| Location | Fitted part | Function |
|---|---|---|
| U202 | [TPS63900DSKR](https://jlcpcb.com/partdetail/C1518762) | 3.0 V buck-boost. EN tied to VIN, SEL and CFG1 grounded. Pin 11 goes to protected ground. |
| L201 | [DFE201612E-2R2M=P2](https://jlcpcb.com/partdetail/C337893) | 2.2 µH between LX1 and LX2. TI Table 8-2 lists 2.4 A saturation and 116 mΩ. |
| R205 | [511 Ω](https://jlcpcb.com/partdetail/C25124) | CFG2 to ground selects a typical 100 mA average input limit. |
| R206 | [13.3 kΩ](https://jlcpcb.com/partdetail/C122547) | CFG3 to ground selects 3.0 V at SEL low. SEL high would select 1.8 V. |
| C202, C203 | [CL10A226MO7JZNC](https://jlcpcb.com/partdetail/C2762594) | 22 µF 0603 ceramic on each side of the converter. See the [manufacturer bias curves](capacitance.md). |

The [TI data sheet](https://www.ti.com/lit/ds/symlink/tps63900.pdf) defines the pin straps in Tables 7-2 and 7-3. Keep the 1% ±100 ppm/°C resistors and check the 10 pF CFG pin limit. The input limit applies to the converter, including startup. It does not constrain the initial charge of C202, a fault ahead of U202 or all individual current peaks. TI lists a **0.15–0.51 A Q1 peak limit** under the 100 mA setting at its 3.6 V to 3.3 V test point. This is switch current, distinct from battery current. U201 remains the negative-side protector. The separate 1.8 V microphone LDO U701 and the STM32 internal LDO configuration are unchanged.

The [catalog snapshot](stock.jsonl) records exact LCSC identities, JLC assembly availability and price tiers on December 20, 2026. These six placements total approximately **$1.25** before assembly, attrition, package minimums, fees or shipping. The quantity screen is a snapshot. Recheck JLC's actual two-sided assembly preview, especially pin 1, solder paste, inductor terminals and filled vias.

## How far the converter can help

For a fixed rail load, input power is approximately output power divided by efficiency. At 72 mA and 3.0 V that is 240 mW at 90% efficiency. The model solves `I × [VOC − I × (Rcell + 0.10 Ω)] = 0.240 W` on the low-current branch. The 0.10 Ω represents contacts, copper and protection. The receiver switch contributes another 0.25 Ω on the output side. The input current rises as the source voltage falls.

| Open circuit | Cell resistance | Radio | Cell current after settling | Loaded cell | Minimum GPS |
|---:|---:|---|---:|---:|---:|
| 4.2 V | 0.5 Ω | Idle | 57.6 mA | 4.171 V | 2.957 V |
| 3.7 V | 2 Ω | Idle | 67.4 mA | 3.565 V | 2.957 V |
| 3.2 V | 4 Ω | Idle | 84.1 mA | 2.864 V | 2.957 V |
| 3.0 V | 4 Ω | Idle | 91.4 mA | 2.634 V | 2.957 V |
| 3.7 V | 2 Ω | Transmitting | 100 mA | 3.500 V | **2.656 V** |

These are simulated examples for the fitted limit with 90% efficiency, a 10 µs response assumption and 13.60 µF effective rail capacitance. The identical receiver minima in the first four cases follow from the assumed controller while it has power available. The simulation continues below the receiver and battery limits to flag failures. It does not model protector timing, MCU reset or subsequent load shedding. The 4 Ω source is hypothetical.

| Condition | Cases | GPS fell below 2.70 V | Loaded cell settled below 2.90 V |
|---|---:|---:|---:|
| 100 mA setting, GPS only | 180 | 0 | 36 |
| 100 mA setting, GPS and TX | 90 | 75 | 18 |
| Alternative 50 mA setting, GPS only | 90 | 90 | 6 |

These are sensitivity cases with repeated source conditions, not failure probabilities. **Serialize GPS acquisition and transmission.** The 50 mA setting cannot sustain the GPS stress load even from a full cell in this sweep. Increasing the input limit to allow overlap would place more demand on the coin cell. No firmware interlock is implemented in this hardware change.

The [EEMB LIR2032H specification, pp. 3–5](https://eemb.oss-accelerate.aliyuncs.com/uploads/20230323/c78122539901620bb2589815c08bc231.pdf#page=3) tests 14 and 70 mA down to 2.75 V at 25 °C. It does not qualify these pulses. In 132 of the 180 GPS-only cases at the fitted setting the settled demand exceeds 70 mA. The [XB6166IS fault review](../power-rev-b.md#fault-containment) still applies to the unchanged protection branch. Its 2.70–2.90 V detection band and 0.4–1.5 A overcurrent threshold cannot establish safe pulse operation for this cell. **Do not use 2.90 V as a firmware setting based on this screen.** Qualify a cell with documented pulse and fault behavior or change the source before a battery-powered build.

## Output impedance and layout

![Native Rev C top copper, switch routes and passive output network simulation](layout.png)

Buck-boost operation removes the LDO's dropout constraint. It does not guarantee lower closed-loop output impedance at all frequencies. The [ngspice AC deck](passive.cir) injects 1 A into two parallel RLC branches. C203 uses 9.21 µF, 12 mΩ and 0.65 nH. C603 uses 4.39 µF, 28 mΩ and 1, 3 or 8 nH including interconnect. With 3 nH, the passive impedance is approximately 117 mΩ at 100 kHz, 11.7 mΩ at 1 MHz and 33.6 mΩ at 10 MHz. These parasitics are assumptions. The model excludes other decouplers and the regulator. It cannot predict switching ripple, closed-loop stability or GNSS interference.

The [geometry audit](../../hardware/collar/verification/power-layout.json) measures 4.58 and 4.83 mm on LX1 and LX2, both locked on F.Cu. The cap supply lands sit about 1.13 mm from the converter pin centers. The ground ends go through filled vias to In1.Cu and return through the exposed pad's four vias. This differs from TI's preferred short top-side ground connection in §10.1. Verify return inductance, near-field coupling and ripple on the populated assembly. The [RF simulation](../../em/revc/README.md) covers the passive antenna ports only.

At 4.2 V, C202 gives about 6.62 µF after a negative initial tolerance applied to typical bias data. At 3.0 V, C203 alone can give 9.21 µF using this method, below TI's 10 µF reference target. The AC screen rounds the C603 contribution down to 4.39 µF. The benefit through the plane depends on frequency. Measure effective capacitance over temperature and age. If local margin is insufficient, add local capacitance before release.

## Scope of the simulation

The [generator](../../tools/buck_wake.py) checks fitted parts and net membership, then runs ngspice with the 3 V rail already settled. C202 is modeled at 6.62 µF. The 1.10 µF receiver load charges over a commanded 1.25 ms ramp. A 1 µs edge 0.20 ms later adds 67 mA for 10 ms, then 28 mA. The host draws 5 mA. Concurrent TX adds 45.5 mA. The [ZOE-M8Q data sheet](https://content.u-blox.com/sites/default/files/ZOE-M8_DataSheet_UBX-16008094.pdf#page=21) gives a 67 mA maximum with 1 Hz bandwidth. The chosen fast edge and hold time are synthetic stresses.

The averaged stage balances input and output power, limits average input current and applies a first-order lag to load current plus voltage feedback. It sweeps 2, 10 and 40 µs for the response, 80 and 90% efficiency, 9.21 or 13.60 µF on the fitted GPS-only branch, five resting voltages and three cell resistances. The control law is illustrative. Every settled rail is checked against the independent power equation within 2 mV. [Representative deck](weak-cell.cir) · [Sampled waveforms](traces.csv).

TI supplies an encrypted [PSpice transient library, SLVMDC0A](https://www.ti.com/lit/zip/slvmdc0). The [prepared PSpice fixture](vendor-wake.cir) targets its published interface and has **not been run**. It uses the library's ICL and voltage parameters because the model does not decode the straps. Check startup, settling and the load schedule in PSpice before interpreting results. The ngspice sweep uses no TI silicon model.

## Bench criteria before ordering

1. Use a current-limited battery emulator on an evaluation fixture. Keep a real cell out. Test insertion, quiescent current, regulated startup, receiver enable, cold acquisition, transmit and recovery. Measure cell current and loaded input, V_SYS, the actual receiver pins and NRST together. Keep instruments from bridging CELL_N and protected GND.
2. Verify the receiver stays in its specified supply range after settling, including **≥2.70 V and ≤50 mV peak-to-peak ripple**. Test fast edges with a short ground spring. Compare impedance by injecting a small calibrated AC current at each DC load and measuring ΔV/ΔI. Check the STM32 BOR configuration and log reset cause.
3. Verify cell pulse, recovery and fault limits across temperature and age. Design a measured low-battery inhibit with margin and hysteresis. Compare GNSS acquisition and carrier-to-noise on clean external power versus the converter before approving the antenna and enclosure.

Run from the repository root with ngspice, NumPy, matplotlib and Pillow. Use KiCad's Python for the layout audit.

```sh
python3 tools/buck_wake.py
"$KICAD_PYTHON" tools/buck_layout.py
python3 tools/buck_plots.py
```
