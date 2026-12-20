# Rev A RF paths under a 50 Ω test load

**Archived Rev A.** Reproduce this run against [the original board](https://github.com/frankie-eight-days/rogi_collar/blob/7620098e8ab960e67ac9d0997eb84582c82e9836/hardware/collar/rogi-collar.kicad_pcb). The current design has separate [wire simulations](../revb/README.md) and [AC results](../ac-b/README.md).

**Check the transmit match first.** At 915 MHz the schematic gives nearly the load ST selected for the low-power PA. Adding the lengths and widths of the routed copper changes that result substantially in both pad models. The layout merits a conducted test and a tuning pass before relying on it for range. A 50 Ω load stands in for each antenna throughout the main sweeps.

| Looking out of the IC | Reference | Schematic only | Trace to pad edges | Trace to pad centers |
| --- | ---: | ---: | ---: | ---: |
| U301.22 TX, 915 MHz | 14.25 + j1.24 | 14.86 + j1.12 | 10.19 + j5.10 | 7.47 + j9.36 |
| U301.20–21 differential RX, 915 MHz | 60 + j100 | 60.52 + j97.56 | 76.66 + j91.45 | 80.68 + j85.46 |
| U501.A4 GNSS, 1575.42 MHz | 50 | 50 | 51.21 + j6.78 | 51.26 + j6.10 |

All entries are impedances in ohms. [ST AN5457 Rev 3, Table 14 point 2](https://www.st.com/resource/en/application_note/DM00690797-.pdf#page=61) is one low-power UFQFPN48 load-pull operating point. [Table 17](https://www.st.com/resource/en/application_note/DM00690797-.pdf#page=64) gives the optimal differential source presented to the LNA. These targets describe different quantities from a 50 Ω antenna match. The [receiver reference](../../docs/gnss-reference.md) describes the ZOE-M8Q input and Pulse launch.

![Calculated impedance error versus frequency for the TX, RX and GNSS networks, with a separate antenna-load sweep](response.png)

The dimensionless comparison is `|Γₜ| = |(Z − T) / (Z + conjugate(T))|`, where T is the target held fixed across each plot. Zero means the network presents exactly T. This is a convenient comparison to a complex reference. For the PA and LNA it cannot predict delivered power, harmonic compliance, noise figure or sensitivity. Neither antenna efficiency nor GPS acquisition is determined here.

## What the board contributes

![IPC-2581 top copper and ground layers at the switch and GNSS feed](layout.png)

[The extracted network](layout.json) comes from the [collar project](../../hardware/collar/) via two KiCad CLI exports. The script checks the schematic terminal list against every modeled top net, merges overlapping centerlines and clips each segment to its own net's lands for the pad-edge case. It preserves branches, including the short runs to unpopulated capacitors.

- All selected 915 MHz traces lie on F.Cu with no signal vias. Their centerlines stay inside the exported In1.Cu ground fill even after shrinking it by one dielectric height. This geometric check does not establish RF return-current density. The individual RX trees to C411 and C412 measure 4.272 and 2.290 mm. They feed an asymmetric matching network.
- C401, C403 and C405 share the same nearest via on their connected top ground island. Center distances are 1.58, 0.52 and 0.70 mm. U401.2 has a 1.58 mm path to its nearest via on the same island. C410's nearest ground via is 1.71 mm away in a straight line, and that line crosses a gap in top ground. Favor more local returns, especially at C401 and C410, during layout revision.
- C406 and the R402 link lead to TP401. The strap is removed for the simulated 50 Ω termination there. For GNSS the termination is at **x = 97.50, y = 90.26 mm** in KiCad coordinates, where the 0.17 mm line enters the broad launch. The GNSS feed has 4.957 mm of centerline beyond the In1 ground edge. Its 0.75 mm wide section, transition, split lands and chip are excluded from the line solve. The export contains 0.620 mm of overlapping U501 RF input trace, counted once here.
- Confirm the final fabrication cross-section before changing widths. Keep the impedance-controlled antenna feed distinct from the components and short interconnects doing the impedance transformation. A blanket widening of the matching network would change that network again.

## Cross-section solution

![Solved electrostatic potential of the side-ground case and characteristic impedance curves for three stack scenarios](sections.png)

The IPC-2581 stack is marked **PROPOSED**. It describes 35 µm copper above 0.213333 mm FR-4 with relative permittivity 4.5 and 10 µm mask with relative permittivity 3.3. The mask is approximated by a rectangular coating on the laminate and metal. The two environments below assume either no top ground or uninterrupted grounded rails on both sides at a 0.20 mm edge gap. Actual top copper is intermittent. The cases illustrate sensitivity and do not bound the manufactured impedance.

| Width | Use in the model | Open sides | Side rails |
| ---: | --- | ---: | ---: |
| 0.14 mm | Differential RX branches treated separately | 75.7 Ω | 68.6 Ω |
| 0.17 mm | Main RF runs | 70.5 Ω | 64.1 Ω |
| 0.22 mm | TX bias junction | 63.4 Ω | 57.9 Ω |
| 0.23 mm | VR_PA decoupling | 62.2 Ω | 56.8 Ω |

The calculated 50 Ω widths are approximately **0.360 mm open** and **0.306 mm with side rails**. An illustrative 0.100 mm dielectric would instead give 47.5 Ω at 0.17 mm width with open sides. Verify dielectric thickness, Dk, mask, etch and the available gap with JLC before assigning a width.

[section.py](section.py) solves the 2D electrostatic equation on a nonuniform finite-volume mesh. The strip is at 1 V, the return conductors at 0 V. The centerline is a symmetry boundary and the distant boundaries have zero normal flux. Integrating discrete electric field energy gives the per-length capacitance C and the all-air value C₀. The quasi-TEM solution uses `εeff = C/C₀` and `Z₀ = 1/(c√(C C₀))`. Halving the 6 µm core mesh changes the 0.17 mm answers by 0.15 and 0.17 Ω respectively. Doubling the exterior extent from 20 to 40 dielectric heights changes them by less than 0.06 Ω. See [mesh checks](convergence.csv) and [width sweeps](sections.csv).

## Circuit solution and limits

[solve.py](solve.py) stamps each lossless line into a complex nodal admittance matrix. With electrical length θ, a line's two diagonal entries are `−j cot(θ)/Z₀` and the mutual entries are `j csc(θ)/Z₀`. A unit test current at the IC pins gives the driving-point voltage, differential for RX. Pad-center lines include the copper under the lands at track width. Pad-edge lines give that portion zero electrical length. Neither case resolves the real pad fields, coupling between adjacent lines, near-edge fringing or mutual inductance.

The selected BGS12SN6 path and 0 Ω links are ideal shorts in the main cases. The unused switch branch is isolated. The bias choke and bypasses remain in circuit, with no internal VR_PA small-signal termination. C407, C408, C413, C502 and C503 are open. The [schematic calculation](../../docs/radio-reference.md) provides a separate series/parallel check. The solver asserts agreement within 0.00001 Ω in the lumped limit and checks each nodal residual. An independent cascade of line transformations and two open stubs reproduces the GNSS center result within 0.0000001 Ω. The script also checks the sampled 2:1 load extrema against the exact lossless two-port reflection-circle limits.

| Archived calculation | Interpretation |
| --- | --- |
| [Center points](centers.csv) and [full sweeps](sweeps.csv) | 902–928 and 1559–1606 MHz. Cases include ±20 µm width offsets, a thinner dielectric and alternate return geometries. |
| [Part perturbations](component_sweep.csv) | One nominal value at a time moves ±5%. C401 changes the TX comparison from 0.456 to 0.405 or 0.505. L405 changes RX from 0.179 to 0.140 or 0.227. These are sensitivity tests, independent of purchased tolerance. |
| [Load phases](load_sweep.csv) | A 2:1 VSWR substitution rotates Γ through 360 one-degree samples at each center frequency. The resulting TX comparison ranges from 0.145 to 0.685. The installed load is unknown. |

The extra stress cases use explicit assumptions. `pad_C` adds 0.08 pF per selected signal land including DNP lands. `return_L` adds 0.4 nH per populated shunt capacitor. `loss_ESL` uses inductor Q 35, capacitor ESR 0.08 Ω and ESL 0.25 nH, a 3 Ω switch and links of 0.05 Ω plus 0.35 nH. `combined` applies all three. These are arbitrary perturbations, with no fitted component or package models. The main line calculations neglect conductor and dielectric loss. A favorable result from cancellation of several assumed parasitics has little predictive value.

**On the bench**, characterize a de-embedded conducted fixture with the strap disconnected. Verify TX current, output and harmonics and RX sensitivity across the band. Use actual package data or measurements to tune the network. Measure the installed antenna impedances and 915 MHz coupling into a protected GNSS fixture with the cell, holder, shell and collar present. Follow the [receiver protection checks](../../docs/gnss-reference.md) before powered coexistence tests.

## Reproduce

From this folder, use Python 3.11 with NumPy, SciPy and Matplotlib. The archived snapshot supports the electrical solve without KiCad. Refresh the snapshot and copper figure with KiCad CLI 10 and Shapely 2 if the layout changes.

```sh
python3 extract.py    # optional, exports the current board and schematic into a temporary folder
python3 solve.py      # recalculates all six CSV files and verifies limiting cases
python3 charts.py     # rebuilds the section and circuit figures
```

Tested with KiCad 10.0.4, NumPy 1.26.4, SciPy 1.16.3, Shapely 2.1.2 and Matplotlib 3.10.8. Coordinates in the JSON follow IPC-2581, with positive Y upward. Each segment contains x₁, y₁, x₂, y₂, width and exposed length, all in mm. The GNSS cut, figure viewports, expected lumped impedances and terminal names are revision-specific. Revisit those when changing the board.
