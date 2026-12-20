# Rev B · Wire length on the routed collar

**Start at 92 mm and measure as you trim toward 87 mm.** The closest simulated match in air came from 92 mm. The same wire next to a lossy block gave a much poorer match. Measure the wire in the real case, on the actual strap, before cutting or potting it.

![Time-domain electric field above the PCB and along the wire](pulse.gif)

[Single frame](instant.png) · [Numerical results](results.csv) · [Checks](checks.json) · [Routed matching network](../ac-b/README.md) · [Line impedance and return vias](../stack-b/README.md)

## Four lengths at 915 MHz

These are antenna-side quantities at **R402 pad 2**, referenced to 50 Ω. Length starts at TP401, includes a 0.60 mm vertical rise above the edge copper and continues straight away from the pod. The block is a deliberately strong perturbation to the fields.

| Length | Impedance in air | S11 in air | Impedance near the block | S11 near the block |
| ---: | ---: | ---: | ---: | ---: |
| 82 mm | 15.66 − j47.73 Ω | −2.80 dB | 49.24 − j0.69 Ω | −39.70 dB |
| 87 mm | 25.00 − j31.40 Ω | −6.13 dB | 88.88 + j25.84 Ω | −9.62 dB |
| 92 mm | 42.47 − j10.73 Ω | −17.03 dB | 166.44 + j37.67 Ω | −5.08 dB |
| 100 mm | 123.35 + j23.97 Ω | −7.11 dB | 287.79 − j137.82 Ω | −2.46 dB |

![Reflection and feed impedance from eight independent time-domain runs](lengths.png)

**Why the deep 82 mm dip is misleading.** In a separate [loss replay](loss82.json) the volume integral of conductivity times squared electric field, normalized to accepted port power at 915 MHz, assigns **83.2%** to dissipation in the block. The rest includes other losses, power at the second port and radiation. No gain, efficiency, link range, SAR or animal exposure was measured. The block represents no particular anatomy.

The [AC calculation](../ac-b/README.md#what-happens-at-the-wire-feed) uses the complex loads at 902, 915 and 928 MHz. Across both environments, pad models and radio paths, 87 mm and 92 mm are within 0.008 in worst target error. That difference is too small to choose a final wire length. R402 remains 0 Ω. Keep C407 and C408 open for tuning.

## What the solver sees

![Native copper compared with the conductors retained at the simulation resolution](mesh.png)

The [extractor](extract.py) takes the four copper plots from KiCad CLI. It reads pad centers and all 171 via coordinates from the board. [Mesh generation](simulate.py) retains the connected reference, two feeds, the main floating supply pour and a simple floating Ø20 × 3.2 mm conductive cell. The baseline resolves 73 distinct ground via sites. Small islands, individual signal tracks, component bodies, solder joints, clip, contact impedance, wire insulation, potting, case and collar curvature are omitted. The [3D assembly](../../docs/models.md) is a separate mechanical model.

The outer 0.0994 mm dielectric regions have relative permittivity 4.1 and the core region 4.48. Conductivity approximates loss tangent 0.018 at 915 MHz and is held fixed across frequency. Metal is represented by perfect conductor edges. The fine cross-section study includes mask and etch detail beyond this mesh. The optional block has relative permittivity 40 and conductivity 0.9 S/m. Its nearest face is 6.6 mm below the front copper.

![Launch fields for the strap feed and the unterminated GNSS antenna site](launches.png)

The reverse drive uses **R501 pad 1**. At 1575.42 MHz the modeled open antenna feed gives 1.33 − j144.25 Ω. This is a numerical control with the ceramic chip absent. The internal geometry and dielectric model of the Pulse antenna are unavailable. The open-feed result cannot establish GNSS match, sensitivity, desensitization or whether to add an LNA. See the [receiver test plan](../../docs/regulator-and-gnss.md#does-the-gps-antenna-need-an-amplifier).

## Checks on numerical sensitivity

The [3D Yee solver](../yee.cpp) advances staggered fields on a nonuniform grid, with first-order absorbing boundaries and two resistively terminated 50 Ω ports. A differentiated Gaussian excites one port at a time. The baseline grid is 87 × 113 × 51 at 0.266 ps per step for 82,703 steps, approximately 22 ns. The animation samples the simulated fields on two planes. Its voltage trace matched the saved samples exactly.

| 82 mm in air | Mesh | S11 at 915 MHz | Input impedance |
| --- | --- | ---: | ---: |
| Standard | 87 × 113 × 51 | −2.80 dB | 15.66 − j47.73 Ω |
| Finer XY | 112 × 149 × 51 | −2.38 dB | 13.59 − j49.02 Ω |
| More space to boundary | 101 × 127 × 65 | −2.63 dB | 15.07 − j49.03 Ω |

For the air pair, maximum forward / reverse transmission difference was 3.69 × 10⁻⁹ and maximum two-port singular value was 0.99459 over the sampled sweep. The largest absolute difference in complex reflection between the 75% and full time windows at 915 MHz was below 0.005 for the eight main runs. The short 9 ns control changes by about 0.040. Checks bound sensitivity to selected settings. The finer run still shifts the reactance and the mesh is too coarse for a manufacturing tolerance claim.

## Reproduce

[Electrical commit 4c2cd84](https://github.com/frankie-eight-days/rogi_collar/commit/4c2cd8409e048dc7f1bb565e3e652a9dfa048fda) holds the exact solved board. Adding STEP references caused KiCad to make default font strokes explicit. The [verification](provenance.py) compared the entire remaining board structure, pads, vias and four byte-identical copper masks. The [hash record](provenance.json) ties the archived runs to the model-equipped PCB. Each raw result retains its original source hash.

Run from the repository root. The extraction needs KiCad 10, its Python bindings and rsvg-convert. Set KICAD_PYTHON to that interpreter. Use NumPy, SciPy, Pillow, Matplotlib, FFmpeg and sexpdata for the analysis. The saved plots and audit can be reproduced without compiling the solver. The provenance comparison needs the electrical commit in local Git history.

```sh
"$KICAD_PYTHON" em/revb/extract.py
python3 em/revb/provenance.py
python3 em/revb/plates.py
python3 em/revb/movie.py
```

For fresh field runs, the following writes new arrays and per-run metadata into this folder. Keep completed runs together before rerunning the audit.

```sh
export ROGI_YEE="$PWD/yee-revb"
c++ -std=c++17 -O3 -ffast-math em/yee.cpp -o "$ROGI_YEE"
python3 em/revb/simulate.py long long87 long92 long100 long_load long87_load long92_load long100_load long_reverse long_fine long_far loss82 nominal
python3 em/revb/capture.py
python3 em/revb/plates.py
python3 em/revb/movie.py
```
