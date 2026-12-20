# Rev C RF experiments and reproduction

[Findings and bench plan](README.md) · [Layout facts](layout.json) · [Numerical checks](checks.json)

## Evidence and assumptions

The checkout was at `58ca0fca4cf37f59b4c23fea33fbf31fbe46ef97`. The last saved collar electrical revision was [a224740](https://github.com/frankie-eight-days/rogi_collar/commit/a224740882c5f30aa60bb1d3b9eec78100a1a84e), PCB SHA-256 `a38cc3afb9dfbd9f884debbf8b9036a254fadc620c8c66d6a8be00def47f20ff`. This study uses saved fills. The KiCad project, editor and release reports were left alone. The [existing DRC](../../hardware/collar/verification/drc.json) and [ERC](../../hardware/collar/verification/erc.rpt) belong to the previous review.

- [layout.py](layout.py) verifies all 175 via centers and nets using KiCad 10.0.4 IPC-2581, traces the schematic terminals from a new XML netlist, and compares four fresh SVG rasters at about 10 µm per pixel against the [saved masks](../revc/). The polygon checks use filled areas, buffered linework, pads and via lands. Ground-zone area includes drill centers. The via distances are center to center. A5 needs a bend, for which the search checks both legs after shrinking ground by 50 µm. A feasible path says nothing about its current distribution.
- Coordinates on the figure are KiCad millimeters, positive Y down. In the XML, Y is negated. Field coordinates and [via.csv](via.csv) subtract (100,100) from KiCad XY. Z increases away from the battery, with zero on front copper. The nearest S2, A5, A3 and C408 returns are (2.90,−12.80), (−2.70,−7.05), (−4.85,−7.75) and (0.05,10.25) respectively.
- The [proposed 3313 stack and etch assumptions](../stack-b/README.md) are common to the feed checks. The [finite-volume and triangular solves](line.py) exercise the measured gap with 35 µm rectangular foil and a separate 40.64 µm trapezoid, respectively. Both include mask at Dk 3.8. The first-inner charge integrates normal displacement on the plane for a 1 V uniform line. The vacuum and loaded capacitances give quasi-TEM impedance. These are straight section results. Local pad fields, currents in stitching vias and resonator impedance are separate questions.

## Local electric fields

Both spectral solvers eliminate the interior of each dielectric slab analytically, using its 2D Fourier modes in the board plane. For in-plane wavenumber k, slab thickness d and relative permittivity e, the diagonal coefficients mapping face potential to charge divided by ε₀ are e k coth(kd). The mutual coefficient is −e k csch(kd). Invert the assembled matrix at each k, then iterate on charge confined to the conductor pixels until the specified surface potentials are reproduced. Padding separates periodic copies. The tiny nonzero k used for DC evaluates the finite slab limits. These quasi-static tests leave out inductive, radiative and nonlinear paths.

**[GNSS window](window.py).** Fix the whole R501.1 feed tree at 1 V and other conductors at zero. Project each of the four actual copper layers onto a sheet, with 0.0994 / 0.6012 / 0.0994 mm between sheets at Dk 4.1 / 4.48 / 4.1. Use an 11 mm square crop on 12.8 mm period, with distant plates 12 mm above and below. The numerical controls enlarge the period and plate spacing, change dielectric constants and refine the pixel pitch. Check the matrix inverse, residual and total charge against both exterior plates. FR4 continues laterally through the edge in this approximation. Copper thickness, via sidewalls, case, cell and antenna are absent. The result is a **conditional self-capacitance** with other nets clamped. Adding it as another lumped part to the field model would double count the copper. The 0.5 mm lip and retreat move only the left edge of In1 over Y 86.31–91.75 mm. The fill covers X 97.5–102.5 over the same interval.

The `setback_030` trial moves the entire split S1 land pair and S2 land toward the board edge by 0.25 mm, extending the 0.75 mm feed while leaving the ground tongue and via in place. It isolates a copper change. The approximation of infinite lateral substrate is especially limiting here.

**[Microphone proximity](fringe.py).** Solve the two faces of 35 µm front foil on a solid reference 99.4 µm below. Approximate the gap dielectric with mask at Dk 3.8, with a 15.24 µm overcoat and open air above. The air trial instead uses Dk 1 throughout the gap and overcoat. The 2.4 mm square is centered on (94.265,91.420). Clamp SD to 1 V, RF_IN and all other top conductors to zero, then integrate signed induced charge on RF_IN. Reverse excitation checks reciprocity. Other trials change the crop, period, grid or nearby metal. The stub control clips the C503.1 region only. No board edit is implied. The actual solder openings, vertical sidewalls, routing beyond the crop and openings in In1 are omitted. The CSV's weak transfer is 20 log₁₀(2πf C × 50 Ω), a voltage ratio for a hypothetical small sinusoid on SD into 50 Ω. A digital signal's spectrum at either RF frequency is unknown.

The `move_100`, `move_200` and `move_300` controls translate the microphone-side conductors in the crop by 100, 200 or 300 µm toward decreasing X. Only ground crosses the cut at X = 94.265 mm. Extend that ground across the added space, preserve C503 and clip the displaced group to the same crop. No new guard trace or additional via is assumed. Actual component movement or rerouting needs a separate layout check.

## Three-port time-domain model

[run.py](run.py) reuses the [Rev C material and mesh builder](../revc/simulate.py) and [nonuniform Yee solver](../yee.cpp). Metal uses perfect-conductor edges. The two outer board regions use Dk 4.1 and the effective core uses 4.48. Conductivity matches tan δ 0.018 at 915 MHz and stays fixed. Fields see the main floating supply pour, connected ground, ground via filaments, the two antenna-side signal trees and a floating Ø20 × 3.2 mm conductive can centered at (0,2.7), Z −4.2 to −1 mm. A 92 mm PEC filament rises 0.60 mm from TP401 and extends in +Y. Its effective radius depends on the grid. The grid cannot resolve etch or insulation. The model excludes detailed component bodies, radio-generated noise, holder, battery connections, curvature and most other nets.

1. Ports 1 and 2 bridge In1 to the R402.2 and R501.1 lands. Port 3 is a 0.25 mm test gap at the base of a raised, 0.60 mm high PEC bridge from the S1 feed to the S2 return. Its horizontal span snaps to 2.260 mm on the standard mesh. This creates a controllable current path. No model of the Pulse ceramic is inferred. Opening the gap still leaves bridge metal. The separate empty control has no bridge.
2. Each port is 50 Ω. Inject a differentiated Gaussian from a resistive source at one gap, with the others terminated. Divide twice each measured voltage spectrum by the Thévenin waveform spectrum, subtracting unity only on the driving port. Use the same cosine taper over the last 45% of the full and truncated windows. Frequency bins interpolate the pulse response. They do not imply 1 MHz resolution of high-Q features. First-order Mur absorbing faces terminate the nonuniform air domain. The far run increases nominal clearance from 124 to 184 mm and keeps the positive Y boundary beyond the wire tip. [checks.json](checks.json) records actual extents.
3. For each monitored via integrate H around the dual face of the front-to-In1 PEC edge. The input current is (1 − Sii) times the incident port current. Via magnitudes divide by this current and include phase-dependent circulation. They cannot be added as percentages. The opened via in the stitches control is excluded. Coarse sampling can join or split nearby ground islands. Local current ratios are diagnostic only.
4. [perturb.py](perturb.py) reconnects the undersampled C502 stub and fine-grid S1 bridge on the exported paths. Both launch trees must each form a single connected component. The raw controls reproduce the earlier grid sampling with the added port. The unrepaired fine grid has to contact the lower S1 pad. Its difference includes a port shift. The corrected fine run retains Y = −12.80 mm. Perturbations change arrays in memory. The LoRa slot removes In1 at |X − 1.75| < 0.90, Y 11.30–13.65. The GNSS fill adds In1 at |X| ≤ 2.50, Y −13.70 to −8.25. The stitching control opens just the first segment of the via at (2.90,−12.80), leaving another connected return.
5. The dielectric case approximates the [Rev C fit shell](../../mechanical/revc/fit.json) with Ø31.70, height 7.90, 1.05 wall and 0.50 mm skins, Dk 2.7. A straight 10 × 1.5 mm strip at Dk 2.3 surrounds the outgoing wire. Both are lossless trials. The worn surrogate adds a nominal 68 × 154 × 25 mm block at Dk 40 and 0.9 S/m, its near face 6.6 mm below the front copper, 1.1 mm beyond the rear shell. Its edges snap to the grid. The block represents no particular animal. No exposure metric, gain or range follows from these fields.
6. [archive.py](archive.py) verifies full-matrix reciprocity and passivity on the coincident drive sets only. It retains full-resolution complex spectra and 32-sample block averages of the waveforms, then replays the latter. The empty forward control comes from [long92.npz](../revc/long92.npz). Terminating the auxiliary gap with reflection Γ gives S′ij = Sij + Si3 Γ S3j / (1 − S33 Γ). The sweep uses 360 lossless phases at each frequency independently. It tests a mathematical load family, with no claim that a real antenna lies inside its extrema.
7. [cascade.py](cascade.py) uses the [routed AC model](../ac-b/network.py) only after checking its pin graph, segments, stack, parts and cut against Rev C. It cuts both trees at the field ports so there is no duplicate land or tuning stub. Reconstruct each reciprocal network from two loaded solutions and check a third complex load. Solve for repeated reflections between the two networks and the field model. The 14.25 Ω **real trial source** uses the resistance scale in [ST AN5457 Rev 3, table 14](https://www.st.com/resource/en/application_note/dm00690797-rf-matching-network-design-guide-for-stm32wl-series-stmicroelectronics.pdf#page=61). It does not model the PA. A 50 Ω load replaces U501. Try center and edge line lengths with both ideal and [trial parasitics](../ac-b/README.md#routed-geometry-and-tolerances), including 0.25 nH shunt returns in the latter and no added pad capacitance. Direct pickup between upstream traces and intrinsic receiver filtering remain unknown.

## Reading the archive

The [original GNSS study](../../docs/gnss-em.md) demonstrates why a scalar return-loss curve on a different fixture is insufficient. The [strap study](../../docs/strap-wire.md) explored curvature on an earlier idealized board. The [previous Rev C runs](../revc/README.md) included the cell and a lossy block, but used empty GNSS lands, different wires in the two directions and no shell. The [earlier receiver protection estimate](../../docs/antennas.md#protect-the-gps-input-before-transmitting) used MAX-M10S limits. Use the ZOE-M8Q limits for this build.

- In [waves.csv](waves.csv) the suffix of each job is the driven port j. The three complex columns are S₁ⱼ, S₂ⱼ and S₃ⱼ in fixed physical order. [results.csv](results.csv) gives the driven impedance, the same three magnitudes in dB, absolute complex changes on truncation and the truncated magnitudes. [via.csv](via.csv) lists current relative to the driven current, with positive circulation about +Z.
- [checks.json](checks.json) records each grid, edited nodes, domain, decay and numerical diagnostics. In each [field record](records/) except the independent empty control, the full spectra and via phasors accompany decimated voltages, mesh axes, conductor labels and job metadata. Only the source and terminal voltages are preserved in the time domain. The `--geometry` option rebuilds the saved meshes and copper maps and checks them against the records. [test_solver.py](test_solver.py) checks legacy channel identity, three-port reciprocity and the H monitor against displacement current at an unsourced air edge.

## Reproduce from the repository root

Tested with Python 3.11.18, NumPy 2.4.6, SciPy 1.17.1, Pillow 13.0.0, Matplotlib 3.11.2, Shapely 2.2.0 and Apple Clang 21.0.0. Fresh exports use KiCad CLI 10.0.4 and rsvg-convert 2.62.1. Raster equality can depend on renderer versions. The first three commands check the saved runs, regenerate the network calculation and plot results without rerunning the time-domain solver.

```sh
python3 -B em/coupling-c/archive.py --geometry
python3 -B em/coupling-c/cascade.py
python3 -B em/coupling-c/compare.py
python3 -B em/coupling-c/layout.py
python3 -B em/coupling-c/line.py
python3 -B em/coupling-c/window.py
python3 -B em/coupling-c/fringe.py
```

The following complete field rerun is compute-intensive. Each job suffix selects the driven port. Independent jobs can run in separate processes targeting the same new directory. Keep the raw data outside the checkout.

```sh
export RF_TMP="$(mktemp -d)"
export ROGI_YEE="$RF_TMP/yee"
c++ -std=c++17 -O3 -ffast-math em/yee.cpp -o "$ROGI_YEE"
python3 -B em/coupling-c/test_solver.py
python3 -B em/coupling-c/run.py --folder "$RF_TMP" air1 air2 air3 fine1 far1 case1 worn1 nocell1 cut1 infill1 stitches1 raw1 raw2 raw3 rawfine1
PYTHONPATH=em/revc python3 -B -c 'import os,simulate; simulate.solve(os.path.join(os.environ["RF_TMP"],"empty2"),end=22.,length=92,drive=1)'
python3 -B em/coupling-c/archive.py --pack "$RF_TMP" --geometry
python3 -B em/coupling-c/cascade.py
python3 -B em/coupling-c/compare.py
```
