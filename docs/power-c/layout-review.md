# Rev C buck-boost layout review

**Keep the existing geometry for panel design. Hold fabrication.** The two short supply links and continuous inner ground under both switch nodes are good reasons to preserve placement. The main layout risk is the capacitor ground return. Confirm the assembly process and the [power and cell limits](README.md#bench-criteria-before-ordering) before committing to a build.

[Saved board](../../hardware/collar/rogi-collar.kicad_pcb) · [Measurements and check settings](review-layout.json) · [Reproduction script](../../tools/review_buck_c.py)

![Top copper, stencil windows and DC sheet-current maps for C202 and C203](review-returns.png)

## What the copper shows

[TI SLVSET3D, §10.1, p. 31](https://www.ti.com/lit/ds/symlink/tps63900.pdf#page=31) prioritizes both bypass capacitors ahead of the inductor and recommends short, wide top-side supply and ground connections. U202 meets the placement priority. Its ground connections depart from the example.

| Top-side path | Length | Width | Trace estimate at 20 °C |
|---|---:|---:|---:|
| C202 to VIN, pin 10 | 1.165 mm | 0.25 mm | 2.29 mΩ |
| C203 to VOUT, pin 6 | 1.185 mm | 0.25 mm | 2.34 mΩ |
| LX1, pin 9 to L201.1 | 4.577 mm | 0.28 mm | 8.05 mΩ |
| LX2, pin 7 to L201.2 | 4.834 mm | 0.28 mm | 8.50 mΩ |

These are centerline lengths at nominal 35 µm copper. The estimates use uniform widths and omit pad spreading. Both [locked switch routes](../../hardware/collar/verification/power-layout.json) stay on the front without vias. All 6.59 mm² of LX copper including lands project onto In1 ground across 0.0994 mm dielectric. The exposed VIN and VOUT strips also have complete coverage. Their supply via clearances interrupt the plane under the lands.

The closest front-layer separations from LX copper to the selected radio and GNSS nets are 2.33 mm to the R402.2 net and 13.05 mm to the U501.A4 net. These distances cannot predict receiver desensitization. Compare acquisition and carrier-to-noise with the converter running and with clean external power.

## Return paths

Pin 8 and exposed pad 11 share front copper on protected ground. C202 ground has no continuous top connection to this pad. C203 has an indirect top connection. Both have a solid via into In1, where the straight paths to the nearest pad vias cross the supply via clearances. The white lines illustrate verified 0.25 mm wide corridors around those openings, 3.82 and 3.86 mm long. Current spreads through the surrounding sheet.

The DC model injects 1 A at one capacitor drill, leaves the other floating and holds the four exposed-pad drill contacts at zero. It uses an insulated 7.5 × 5.3 mm crop of the actual 15.2 µm In1 pour at 1.134 mΩ per square. At 50, 25 and 12.5 µm grid spacing the results were 1.473, 1.426 and **1.414 mΩ** for C202 and 1.489, 1.440 and **1.429 mΩ** for C203. The maps use the middle grid. The model omits barrels, other layers, package impedance and inductance. A low DC drop leaves fast switching noise unresolved.

## Assembly and test decisions

* **Require planar filled and copper-capped vias.** Four 0.20 mm drills lie under U202 paste and one under each of the four capacitor lands. Verify [JLC's via process](https://jlcpcb.com/help/article/pcb-via-covering), 1:1 U202 mask openings and actual stencil in the panel preview. The 1.20 × 2.00 mm exposed pad has two 1.13 × 0.89 mm apertures, giving 83.8% area against [TI DSK0010A drawing 4218903/C, pp. 38–39](https://www.ti.com/lit/ds/symlink/tps63900.pdf#page=38). The optional via rows sit 0.62 and 0.66 mm from center versus TI's 0.75 mm example.
* **Check local capacitance first if ripple fails.** The [bias screen](capacitance.md) gives 6.62 µF input and 9.21 µF local output. [TI §6.3](https://www.ti.com/lit/ds/symlink/tps63900.pdf#page=4) specifies 5 and 10 µF effective at its 3.3 V, 400 mA reference condition. C603's contribution depends on interconnect impedance. Measure at the receiver with GPS and TX serialized. Require ≥2.70 V and ≤50 mV peak-to-peak ripple. If needed, add local capacitance and shorten ground returns before moving L201.
* **Check heat in the enclosure.** A 216 mW load at assumed 80–90% efficiency dissipates 24–54 mW across the stage. Assigning all loss to the die and applying TI's 64.6 °C/W reference gives 1.6–3.5 °C rise. Verify with the actual board, enclosure and source.
* **Keep breaks away from the lower-left protection group.** Conservative land-to-circle gaps are 2.74 mm at L201.1, 1.09 mm at U201.3 and 1.36 mm at U203.3. Validate stress on a sacrificial board.

## Verification record

At `a224740`, Konnect found zero Power-sheet shorts. KiCad 10.0.4 returned zero ERC, refilled DRC, unconnected and parity findings with the project's five disabled DRC checks listed in the JSON. XML and IPC-2581 agree on U202, its straps and local passives. Run `python3 -B tools/review_buck_c.py` from the root with KiCad CLI, NumPy, SciPy, Matplotlib and Shapely 2. The script checks a temporary copy and regenerates the measurements and figure.
