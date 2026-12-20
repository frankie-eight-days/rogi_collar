# Rev B · RF cross-section and ground returns

The **0.150 mm feed** is close to 50 Ω in both modeled surroundings. The [independent triangular FEM](femcheck.py) uses the etched trapezoid and the solder mask. The [network analysis](../ac-b/) uses a separate solver.

| Ground on either side of the trace | Impedance | Effective permittivity |
| --- | ---: | ---: |
| 0.160 mm gap, nominal board pour rule | 48.81 Ω | 3.153 |
| 0.200 mm gap, comparison | 49.72 Ω | 3.182 |
| No side copper, intact ground below | 51.13 Ω | 3.272 |

The [full sweep](femcheck.csv) leaves the gap blank for open microstrip. A fresh IPC-2581 export showed a 0.1605 mm **minimum** lateral ground gap on the switch common, both sides of R402 and the receiver input. The actual sides vary along the line. These uniform sections omit launches, pad fields, coupling, losses, tolerances, the antenna clearance and finite ground edges. Confirm impedance with the fabricator and measure the populated match.

## Fabrication inputs

Select **JLC04081H-3313** explicitly under [JLCPCB’s four-layer stackup selector](https://jlcpcb.com/impedance), with 0.8 mm finished thickness, 1 oz outer and 0.5 oz inner copper. The default choice uses 7628. The nominal top-to-bottom thicknesses in mm are 0.035 / 0.0994 / 0.0152 / 0.500 / 0.0152 / 0.0994 / 0.035. The [NP-155F table](https://rs.jlcpcb.com/static/image/blog/pcb/nan-ya-plastics-np-155f.png) gives Dk 4.1 for the 3313 prepreg and 4.48 for the core. In1.Cu screens the core in this cross-section.

The [JLCPCB calculator guide](https://jlcpcb.com/help/article/user-guide-to-the-jlcpcb-impedance-calculator) models finished outer copper at 40.64 µm with the top 17.78 µm narrower than the base. The model splits that taper evenly. Mask Dk is 3.8 with 30.48 µm above laminate and 15.24 µm over the trace. The side coating is approximated at 15.24 µm. These are independent calculations using vendor inputs.

## Return paths

[Measurements](returns.csv) use polygon geometry from the saved fills, avoiding pixel sampling. Each pad center has a straight copper path on F.Cu to the assigned 0.40/0.20 mm ground via. In1.Cu covers the full via land at all three sites. The nearest foreign copper to a drill edge is the In2.Cu supply pour at 0.2505 mm. Distances below use the nearest edge of **any** component pad for the drill gap.

| Ground pin | Via X, Y in KiCad mm | Center distance | Drill gap |
| --- | --- | ---: | ---: |
| C401.2 | 108.05, 106.77 | 0.500 mm | 0.140 mm |
| C409.2 and C410.2 | 109.75, 104.50 | 0.559 mm each | 0.143 mm |
| U401.2 | 106.50, 109.91 | 0.483 mm | 0.245 mm |

These are nominal drawing clearances. The shared via and switch return still have finite inductance. The audit measures continuity and spacing, leaving high-frequency current distribution and drill registration for separate checks.

## Reproduce

Run from the repository root with Python, NumPy, SciPy, Shapely 2 and KiCad CLI. The geometry check accepts an optional project directory and reads saved fills. Refill the board before using it to assess changes.

```sh
python3 -B em/stack-b/femcheck.py
python3 -B em/stack-b/returns.py
```

The FEM solves unit-voltage electrostatics with the physical dielectrics and with vacuum. From the per-length capacitances it calculates `Z₀ = 1 / (c √(C C₀))`. The outer boundaries have zero normal flux. For the three 0.150 mm cases, refining the interface mesh from 3 to 1.5 µm changed impedance by at most 0.061 Ω. Doubling the exterior extent from 32 to 64 dielectric heights at 3 µm changed it by at most 0.029 Ω.

Audited board SHA-256 `f7611c22c11b3e5e30a5607c761d90ff22285ba2754161213ba55791dc707cf0`.

The [model-save comparison](../revb/provenance.json) links this electrical revision to the populated assembly. KiCad re-exported identical copper on all four layers.
