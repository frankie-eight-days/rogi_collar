# Rogi Rev C · Buck-boost capacitor check

**Fit 22 µF at both C202 and C203.** The original 10 µF candidate would provide only about 3.46 µF at the fully charged cell voltage. The selected Samsung CL10A226MO7JZNC retains about 8.27 µF under the same conditions and uses the same 0603 land pattern.

![Samsung DC bias curves and TI reference targets](capacitance.png)

## What the schematic connects

The KiCad XML netlist places C202 across PACK_P and protected GND. C203 and the accelerometer bulk capacitor C603 are both connected directly from V_SYS to protected GND. Both remain connected when the GNSS load switch U204 is off. The calculation excludes all other V_SYS bypass capacitors.

| Placement | DC bias | Nominal | Typical after bias | With negative initial tolerance |
|---|---:|---:|---:|---:|
| Original input candidate | 4.20 V | 10 µF | 3.46 µF | 3.11 µF |
| C202 at VIN | 4.20 V | 22 µF | 8.27 µF | 6.62 µF |
| C203 at VOUT | 3.00 V | 22 µF | 11.51 µF | 9.21 µF |
| C603 at the accelerometer | 3.00 V | 10 µF | 4.88 µF | 4.40 µF |
| C203 and C603 in parallel | 3.00 V | 32 µF | 16.40 µF | 13.60 µF |

Totals use the unrounded values. The [TI TPS63900 datasheet, SLVSET3D, §6.3, p. 4](https://www.ti.com/lit/ds/symlink/tps63900.pdf#page=4) specifies 5 µF effective input and 10 µF effective output for 2.5–5 V input, 3.3 V output and a 0.4 A load. Those are comparison targets for this 3.00 V design. [Sections 8.2.2.3–4, p. 20](https://www.ti.com/lit/ds/symlink/tps63900.pdf#page=20) call for local capacitors and discuss extra input buffering for high-impedance sources.

**The local output capacitor alone can fall below 10 µF in this estimate.** The center of C603 is 1.48 mm from C203. Its opposite orientation and plane connection introduce additional loop inductance. It adds bulk charge at low frequencies. Trace and via inductance limit how much it helps during fast switching. Confirm the local capacitor under bias and scope VIN, V_SYS and V_GNSS at cold startup, GNSS enable and radio transmit. Check a near-empty cell and a cold, high-resistance cell. Keep GNSS startup separate from radio transmit until measured margins support overlap.

## Method and limits

The calculation linearly interpolates the manufacturer's typical change in capacitance at 25 °C from the DC Bias Characteristics chart. Multiply nominal capacitance by one plus the fractional change. The last column applies a further factor of 0.80 or 0.90 for initial tolerance. It is a sensitivity estimate. Temperature, aging, AC amplitude, frequency and lot variation can change the result.

- [Samsung CL10A226MO7JZNC](https://product.samsungsem.com/mlcc/CL10A226MO7JZN.do) is 22 µF, ±20%, X5R, 16 V. The curve uses 120 Hz and 0.5 V RMS.
- [Samsung CL10A106KP8NNNC](https://product.samsungsem.com/mlcc/CL10A106KP8NNN.do) is 10 µF, ±10%, X5R, 10 V. The curve uses 1 kHz and 1 V RMS.

The [calculation](capacitance.py) reads the manufacturer charts and optionally checks a KiCad XML netlist supplied with `--xml`. The [calculated data](capacitance.json) records the inputs and outputs. Reproduce with Python, NumPy and Matplotlib. Sources checked December 20, 2026.
