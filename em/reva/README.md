# The strap wire on the routed collar

**Archived Rev A.** Reproduce this run against [the original board](https://github.com/frankie-eight-days/rogi_collar/blob/7620098e8ab960e67ac9d0997eb84582c82e9836/hardware/collar/rogi-collar.kicad_pcb). The current design has separate [wire simulations](../revb/README.md) and [AC results](../ac-b/README.md).

**December 20, 2026 · Engineering simulation**

[Board](../../hardware/collar/rogi-collar.kicad_pcb) · [Port data](results.csv) · [Solver checks](checks.json) · [Matching network](../ac/README.md) · [Bench checklist](../../docs/collar-review.md)

**Keep wire length adjustable.** At 915 MHz a straight 92 mm wire was the best of three lengths in air. Placing a lossy block behind the board changed its feed impedance from 46.7 − j1.2 Ω to 139.5 + j88.1 Ω. The 82 mm wire then gave the smallest reflection, but the block dissipated about 86% of the power accepted at that port. A good input match alone cannot show whether Pierogi’s collar will get a packet home.

![An actual pulse, viewed above the PCB and along the wire](pulse.gif)

The animation shows two electric-field slices from the time-domain solver. Each frame samples the same excitation and the same run. The lower-left trace compares the source with the driven port. The wire starts at TP401, at the bottom of the PCB when viewed with the GNSS flat at the top. Here the wire runs to the right along positive y. The colors use one fixed, signed inverse-hyperbolic-sine scale. Fields saturate beyond ±60 mV/mm. [Still frame](instant.png) · [Recorded frames and traces](pulse.npz)

## What changed with wire length

The comparison is at R402 pad 2, looking toward the wire. Both ports are referenced to 50 Ω. More negative S11 means less reflected power. None of these are measurements.

| Straight length | Air, Ω | S11 in air | With block, Ω | S11 with block |
| --- | ---: | ---: | ---: | ---: |
| 82 mm | 20.0 − j50.7 | −3.34 dB | 51.8 + j9.6 | −20.39 dB |
| 92 mm | 46.7 − j1.2 | −28.83 dB | 139.5 + j88.1 | −4.42 dB |
| 100 mm | 114.2 + j60.9 | −5.93 dB | 362.5 + j94.5 | −2.25 dB |

![Simulated wire length and loading sweeps](lengths.png)

The 92 mm air match is particularly sensitive to discretization. A second run with smaller XY cells and a 16 ns record gave 43.4 − j5.2 Ω and −20.89 dB. The 22 ns base record gave −28.83 dB. The two runs also have different durations, so this comparison bounds sensitivity to both changes. Do not select a final cut length from the depth of this null.

For 82 mm with the block, the [volume-loss replay](loss82.json) integrated conductivity times squared electric field over the block, apportioned equally among the four parallel edges per cell per component. The normalized result is 86.32% of accepted port power. The remaining fraction includes radiation, substrate loss, pickup and numerical error. It is **not** an efficiency or exposure measurement. The homogeneous block is an artificial load with no anatomical calibration.

## Exactly what went into the mesh

![KiCad artwork and retained conductor nodes](mesh.png)

[Geometry extraction](extract.py) reads the saved PCB through KiCad's Python API and renders all four copper layers with the CLI. The [manifest](board.json) stores the PCB SHA-256, pad locations and all 169 via centers and nets. The [model](simulate.py) rejects a mismatched board hash. The plotted footprint is 29.10 × 28.80 mm with the 0.30 mm flat, three guide bores and the sound hole. X increases to the right and y toward the strap. Z increases away from the component face.

- **Conductors.** The mesh samples connected copper at approximately 10 µm source-image resolution. It retains top-side nets from R402.2 to TP401 and R501.1 to AE501, grounded pours associated with the 71 GND vias, the principal supply pour as a floating conductor, and a floating 20 × 3.2 mm metal cell can centered 2.70 mm toward the wire. Sampled metal is represented by connected perfect-conductor edges. Via barrels are vertical filaments. Isolated ground fragments are removed. Raster resolution is much finer than the solver mesh. Some narrow features disappear or change width. The solver checks continuity of both launches, the strap tip, the GNSS ground terminal, shared return and absence of port shorts.
- **Dielectric.** The nominal model uses 0.80 mm total thickness, relative permittivity 4.5 and 0.00458 S/m, approximating loss tangent 0.020 at 915 MHz. The electrical gap from each outer conductor to its adjacent reference is 0.213333 mm. Copper is zero-thickness and the remaining thickness is assigned to the interior. This approximation differs from a physical foil stack. The [section solver](../ac/README.md) separately models 35 µm top copper. The installed fab stack remains open.
- **Ports.** Vertical Thévenin sources span the top-to-In1 gap at the resistor lands, with the opposite port terminated. The source is a Gaussian derivative centered at 1.10 ns with 0.12 ns width. The straight wire is a single grid-edge chain from TP401 along +y. The jacket, bend, potting, clip, case, component bodies, unselected signal nets, battery contacts and IC impedances are omitted. The air case includes the floating can. The no-can control removes it.
- **Artificial load.** The block covers x = ±34 mm, y from −28 to +126 mm and z from −31.6 to −6.6 mm before cell discretization. Assumptions are relative permittivity 40 and conductivity 0.9 S/m. Its nominal gap to the can is 2.4 mm. It represents a strong change in the surroundings. It does not model a particular animal or predict absorption in tissue.
- **Numerics.** The [3D Yee solver](../yee.cpp) advances staggered fields with graded Cartesian spacing, a 0.92 Courant factor, conductivity averaging, first-order Mur boundaries and a cosine taper over the last 45% of the record. The main 82 mm case is 87 × 113 × 51 nodes, 55,795 steps, 0.3943 ps per step. Most comparison records are 22 ns. The Fourier samples every 5 MHz and selected channels use the same record. Sampling this densely does not resolve arbitrarily narrow resonances.

## GNSS and coupling limits

![Normalized near fields at the two feeds](launches.png)

The right panel drives the open GNSS land from R501 at 1575.42 MHz. It reveals the field at the broad transition across the ground window. The model omits the Pulse ceramic element's internal resonator. The computed 1.7 − j176.6 Ω describes **the open feed fixture only**. It cannot establish the antenna match, realized gain, receiver sensitivity or time to first fix. A validated component model or actual mounted sample is needed. Likewise the 915 MHz port excludes the on-board PA network. The [AC study](../ac/README.md) analyzes that network separately against known loads.

The nominal transfer into the other 50 Ω port was −35.98 dB at 915 MHz. Mesh refinement changed it to −39.18 dB. Do not use this as a receiver desense or isolation specification. Check harmonics, supply coupling, receiver blocking, chip orientation and acquisition with the real assembly.

## Numerical checks

| Comparison | Observation |
| --- | --- |
| 82 mm, 22 ns vs first 75% of that record | Complex S11 difference 0.00040 at 915 MHz |
| 82 mm, finer XY mesh | 112 × 150 × 51 nodes, 17.8 − j53.6 Ω, −2.81 dB |
| 82 mm, enlarged boundary | Minimum target distance increased from 124 to 193 mm, 19.4 − j52.5 Ω, −3.12 dB |
| 82 mm, can removed | 19.7 − j53.4 Ω, −3.10 dB |
| Forward and reverse excitation, 650–1900 MHz | Largest absolute difference in complex transfer 1.17 × 10⁻⁹, largest scattering singular value 0.9950 |
| Instrumentation controls | Recording the transient planes and the volume-loss probes left the respective reference voltage records unchanged |

These tests check implementation consistency and numerical sensitivity. First-order boundaries, uncertain effective wire radius, material properties and omitted detail still limit the physical accuracy. The wire mesh changes with refinement. No calibrated uncertainty interval is inferred.

## Reproduce

The archived PNG masks and board manifest allow the solver to run without opening KiCad. To regenerate them, run `extract.py` with KiCad 10's bundled Python and have `kicad-cli` and `rsvg-convert` on PATH. Use the repository root and a Python 3.11 environment with NumPy, SciPy, Pillow and Matplotlib. The animation also needs FFmpeg.

```sh
export ROGI_YEE="$(mktemp -d)/yee"
clang++ -O3 -std=c++17 -ffast-math -mcpu=native em/yee.cpp -o "$ROGI_YEE"
python3 -B em/reva/simulate.py long long92 long100 long_load long92_load long100_load
python3 -B em/reva/simulate.py long_reverse long_fine long_far long_free fine92 loss82
python3 -B em/reva/simulate.py nominal reverse loaded strap82 gps
python3 -B em/reva/capture.py
python3 -B em/reva/movie.py
python3 -B em/reva/plates.py
```

Each NPZ contains the time series, complex frequency data, XY and YZ Fourier fields and conductor mask. The five shorter 9 ns records are startup checks. The two named `strap82` and `gps` use a 0.125 mm test gap and permittivity 4.2. They are excluded from the headline comparisons. The plotter exports the summary CSV and asserts reciprocity, passivity and replay consistency.

For bench work, prepare interchangeable 82, 92 and 100 mm wire samples, fixture the actual routing and keep the last part of the wire accessible. Measure the matching network and wire separately, then repeat with the cell, housing, bend and potting. Compare received packet rate and GNSS quality in several orientations before using the field results to choose a final length.
