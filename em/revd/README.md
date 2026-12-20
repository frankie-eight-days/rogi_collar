# Rev D · GNSS and radio comparison

**The new geometry clears the microphone target.** The narrow feeds retain ground. The passive field experiment gives mixed changes with frequency. Keep the antenna artwork, RF immunity and installed matching on hold.

[Same-scale plots](../../docs/rev-d/copper.png) · [C measurements](layout-C.json) · [D measurements](layout-D.json) · [Geometry checks](../../hardware/collar/verification/revd/geometry.json) · [Local field](fringe.csv) · [Two-port comparison with auxiliary load](comparison.csv) · [Solver inputs](runs.json)

Coordinates below are mm viewed from the top, X right and Y down. IPC exports use negative Y. Both boards were exported at precision 6 with KiCad 10.0.4. The earlier independent worktree was read-only.

| Board | Saved PCB SHA-256 |
|---|---|
| Rev C a224740 | `a38cc3afb9dfbd9f884debbf8b9036a254fadc620c8c66d6a8be00def47f20ff` |
| Rev D | `dc681422aecfe2d62eff0cec1709b9fb6206c550518fed93dccbbbf17cd760ac` |

## SD beside RF_IN

With MK701 and C503 fixed, the first proposed left jog at X 93.95 ran into V_MIC. The east face of MK701.7 is X 93.975. A 0.12 trace and 0.10 copper rule require center X ≥94.135 along that face. With the existing 0.05 mask growth and a 0.09 opening-to-trace target this becomes 94.175. A vertical jog inside those constraints cannot leave the requested 0.310 to the original land beginning at 94.320. The bare-copper limit for that straight passage is 0.125. Even the original 94.15 center left only 0.065 to the supply mask opening.

The final elbow is at X 94.18. C503 moved +0.36 in X to (94.99, 91.76), aligned with R501.2. The tuning node is still connected without the capacitor. The old diagonal branch is replaced by the shorter connection. RF_IN total routed length fell from 3.9405 to 3.7914. The measured minimum moved from (94.32, 91.42) to (94.68, 91.416) on C503.1. **Gap 0.110 → 0.440**, now with intervening top ground. The trace is 0.145 from MK701.7, 0.095 from its opening, 0.540 from WS land 1 and 0.760 from SCK land 6. No mic or port movement. C503.2 to the same GND via at (95.15, 92.25) is 0.160 center distance, previously 0.520. This creates an intentional drill overlap. Require filled and copper-capped processing even when DNP.

| Local mutual capacitance | C | D |
|---|---:|---:|
| 10 µm pitch | 7.861 fF | 1.222 fF |
| 5 µm pitch | 7.726 fF | 1.219 fF |

[fringe.py](fringe.py) solves the actual exported top copper in both drive directions. A 2.4 mm square around the original gap midpoint fits in a 3.2 mm periodic cell. All other copper is held at zero potential. Two charge sheets span the 35 µm copper thickness above a continuous reference 99.4 µm below. The model uses Dk 4.1 below, 3.8 in the trace gap and 15.24 µm overcoat, and air above. A spectral Green function and conjugate gradients give relative residual <2×10⁻⁸. Reciprocal results differ by <0.000001 fF. At 5 µm the drop is 84.2%. The earlier 2.52 fF translated-group experiment used different geometry. The weak 50 Ω columns are a sensitivity conversion only. The calculation omits finite conductor side walls, actual mask clearances, packages, drive spectrum, other return paths and receiver nonlinearities. Grid agreement is not a material or immunity tolerance.

## AE501 and returns

[Pulse YNH0049_1 pp. 2–3](https://yageogroup.com/content/datasheet/asset/file/DATASHEET_ANT3216LL15R1575A#page=3) labels **S1 feed, S2 GND**. Page 2 views the underside with S2 left. Mirroring horizontally puts S1 left in board view. The top artwork has an asymmetric step. The placement sketch on p. 3 appears rotated relative to the p. 2 top view. It shows the matching line entering the inner left island. The evaluated PCB is 90 × 40, substantially different from this round board. Two continuous end terminations on the underside and split left solder lands in the evaluation sketch do not unambiguously specify the inter-land copper.

- Kept the local land pattern at (100.375, 87.20), top 0°. Left pad 1 is two 0.90 × 0.74 lands at X 99.175, Y 86.67 and 87.73. The 0.32 gap has a 0.14 copper link, both on the feed. The lower land meets the 0.75 approach at X 98.875. Right pad 2 is 0.90 × 1.80 at (101.575, 87.20). Its top return is 0.48 wide to (102.90, 87.20), 1.325 center distance. No new connection to ground or isolated pad was inferred.
- The outermost copper begins at Y 86.30, 0.55 from the flat at 85.75. The drawing's 0.30 appears edge-to-land, not edge-to-body. Moving 0.25 toward the edge violates the project 0.50 minimum. The existing 0.05 margin still needs profile and registration confirmation. Retain three paste apertures. Before release obtain exact evaluation artwork, the physical mark relative to S1 as placed, whether the two S1 lands are PCB-linked, intended S2 tongue width and setback datum. Confirm orientation against a sample and the assembly preview. Hold tuning until those are known.
- Over X 97.50–102.50 and Y 85.75–91.75, F.Cu covers 3.93039 mm² of feed and 1.84800 mm² of ground in **each** revision. In1, In2 and B.Cu have zero copper there. No via center inside, nearest ground via center 0.400 away. The loaded rear clearance gauge misses the window by 0.440 and nominal coin by 0.950. Keep metal, battery motion, fasteners, fixture and strap out.
- [layout.py](layout.py) finds zero off-plane track area on all 12 sub-GHz/bias paths and R501.2 to A4. On R501.1 to S1 only the intentional window loses centerline reference (4.957 of 7.691). Four 0.15-wide reference sections have 0.1605 side gaps. In1 fill under the 4.5 mm ZOE footprint covers 96.15%. A3 reaches (95.15, 92.25) along 1.079 of top ground. A5 reaches (97.30, 92.95) along a feasible 1.142 path. These are continuity checks. Confirm the 0.80 mm JLC04081H-3313 stack, foil, mask and impedance with fabrication.

## Passive three-port check

Repeated the independent **air1** and **air2** excitations using the new layer plots and via coordinates. P1 is the TP401 side of R402, P2 the ceramic side of R501, P3 a raised PEC bridge with a 50 Ω test gap between S1 and S2. All other ports are terminated. The 92 mm straight open wire and simplified cell are present. The ceramic, actual matching parts, powered ICs, receiver-side C503 and SD are outside these launch ports. The method retains selected metal, including grounded features and the dominant power plane. It does not model arbitrary digital coupling.

| dB, drive P1 | C at 915 | D at 915 | C at 1575.42 | D at 1575.42 |
|---|---:|---:|---:|---:|
| S11 | −17.08 | −16.98 | −0.45 | −0.45 |
| S21 | −40.29 | −39.59 | −61.30 | −62.77 |
| S31 | −41.11 | −42.12 | −72.37 | −69.24 |

The standard mesh was 87 × 116 × 51, 82,703 steps over 22 ns. As in the comparison, one missing C502 connection was restored **only in the numerical grid**. Reverse S12 agrees with S21 within 0.00001 dB. Truncation at 75% changes D S21 by 0.14 and 0.29 dB respectively. These are numerical checks. Differences of this scale may reflect sampling of changed ground on the coarse grid. P3 pickup even moves opposite to P2 at L1. Same-frequency response cannot establish transmitter emissions at L1, damage margin or acquisition performance.

## Reproduction and test

Run [the export procedure](../../docs/rev-d/README.md#reproduction). For the two-frequency comparison use the independent study's em directory as STUDY. [Run metadata](runs.json) identifies the exact source and reference CSV hashes. Stage it in temporary storage to keep both revision studies intact. The directory named revc inside this sandbox is the solver's historical import path.

```sh
STUDY="$PWD/em"
work=$(mktemp -d)
mkdir -p "$work/em/revc" "$work/em/coupling-c" "$work/hardware"
cp "$STUDY/fields.py" "$STUDY/yee.cpp" "$work/em/"
cp "$STUDY/revc/simulate.py" "$work/em/revc/"
cp "$STUDY/coupling-c/run.py" "$STUDY/coupling-c/perturb.py" "$work/em/coupling-c/"
cp em/revd/*.Cu.png em/revd/board.json "$work/em/revc/"
ln -s "$PWD/hardware/collar" "$work/hardware/collar"
c++ -std=c++17 -O3 -ffast-math "$work/em/yee.cpp" -o "$work/yee"
ROGI_YEE="$work/yee" python3 -B "$work/em/coupling-c/run.py" air1 air2 --folder "$work/results"
python3 -B em/revd/compare.py "$STUDY" "$work/results"
```

Keep R402/R501 0 Ω, C407/C408/C413/C502/C503 empty. Start with 92 mm insulated, open-ended wire. Route and retain it on one side of the breakaway, never across the release. First disconnect the ICs and measure de-embedded S11, S22 and S21 at the series links, with each network included once. Suppress cable common mode and change cable routing. Sweep 902–928 MHz and around L1 with real ceramic, loaded clip, enclosure, bent strap and representative fixture. Tune on the assembly.

Before powered coexistence tests substitute a protected analyzer or dummy at U501. Measure carrier leakage and actual L1 emissions. [UBX-16008094 R10 Table 8](https://content.u-blox.com/sites/default/files/ZOE-M8_DataSheet_UBX-16008094.pdf#page=20) gives 0 dBm at 1525–1650 MHz and +15 dBm at 777–915 MHz as absolute limits. Resolve higher channels and unpowered limits separately. Only after protection is demonstrated compare C/N₀, time to first fix, fix success, recovery and packet latency across audio quiet/capturing, transmitter idle/burst and lab supply/U202. Serialize normal GNSS and TX. Repeat at collar height and multiple orientations. Keep all tests off the animal.
