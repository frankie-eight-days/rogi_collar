# Earlier printed antenna study

**Current Rev B results** · [Board and wire FDTD](revb/README.md) · [AC analysis](ac-b/README.md) · [Cross-section and ground returns](stack-b/README.md)

**For the routed Rev A board, use the [strap wire FDTD study](reva/README.md) and [RF layout and AC analysis](ac/README.md).** The printed meander below belongs to the prior placement trial.

**December 19, 2026 · Retain the printed meander as a control only.** Two methods predict a strongly capacitive feed at 915 MHz. The detailed model predicts material loss large enough that tuning the input alone is a poor strategy. The [commercial chip](../docs/antenna-choice.md) warrants an independent test. That earlier [PCB placement](../docs/pcb-feasibility.md) also fails before routing.

**The actual chip antennas were not simulated.** No validated internal electromagnetic model was available for either the Pulse GNSS chip or the Amphenol 915 MHz chip. The second port below uses two explicitly different copper pickups to test model sensitivity. These results cannot qualify the GPS input, reception, gain, legal channels, radiated power, or the range to the Mac Mini. See the [fixture ambiguity calculation](../docs/gnss-em.md).

![Calculated sensitivity of antenna input power to matching, load and feed movement](sensitivity.png)

## What the 915 MHz calculations say

The 3D time-domain model uses the [M7 centerline](../docs/lora-em.md) on the proposed Ø29.1 mm board with the battery hole, segmented metal boundaries, an electrically floating cell, a simplified polymer shell and a single return plane. The source is an ideal 50 Ω feed. The loss study integrates the modeled material currents at 915 MHz.

| FDTD case at 915 MHz | Feed impedance, Ω | Available power entering unmatched port | Board loss as % of accepted power | Residual as % of accepted power |
| --- | ---: | ---: | ---: | ---: |
| [Baseline](field_main.json) | 2.21 − j184.00 | 1.21% | 97.28% | 2.66% |
| [Finer XY grid](field_fine.json) | 2.27 − j182.13 | 1.26% | 97.53% | 2.43% |
| [Boundary farther away](field_far.json) | 2.21 − j184.00 | 1.21% | 97.40% | 2.54% |
| [Lossy cylinder 2 mm below case](field_load.json) | 2.34 − j180.40 | 1.32% | 89.95% | 0.91% |
| [Lower feed, 1.70 mm shift](field_revised.json) | 2.14 − j166.61 | 1.41% | 97.85% | 2.11% |

Accepted power is the fraction 1 − |S11|² of incident power at the antenna reference plane. The residual subtracts computed board, phantom and pickup dissipation from accepted power. It includes outgoing fields and numerical error. There is no far-field integration or measured radiation efficiency. The lossy cylinder dissipated another 9.05% of accepted power in that case. The tiny residual is a difference of large quantities. Do not assign those percentages to the physical product.

**Matching.** The [network calculation](audit.py) fits a series inductor with a source-side shunt capacitor once for the baseline at 915 MHz. The purely lossless fit passes 100% to that input by construction. The same network passes about 32% at 902 MHz, 30% at 928 MHz and 6% at 915 MHz after the 1.70 mm feed change. Fitting again on the original board with hypothetical inductor Q = 40 gives 30.5% reaching the antenna at 915 MHz. The remaining power is dissipated in the inductor at that center match. At Q = 80 the corresponding figure is 47.1%. The nominally lossless 33 nH and 2.7 pF reference from a different antenna passes only 18.9% here. These are idealized circuit experiments. Capacitor loss, tolerances, parasitics, self-resonance, conductor loss and the radio matching path need separate evaluation.

The lower-feed variant changes the launch and the return boundary from Y = −3.45 to −5.15, shortening the vertical stem. This corresponds to the tentative [receiver rearrangement](../docs/pcb-feasibility.md). It does not include the relocated module or its lands. That variant's reduced area cannot be assumed for the Amphenol drawing.

## GNSS and coupling

With a short L-shaped pickup the calculated transfer at 915 MHz is −51.6 dB. Changing only the pickup shape to a five-pass serpentine gives −47.9 dB. At 1575.42 MHz the raw pickup impedances are 2.43 − j291 and 1.60 − j188 Ω respectively. The input mismatch at both ends suppresses transfer. These numbers are **not** evidence for safe GPS isolation. Neither pickup represents the ceramic or includes real matching, filters, module shield or routing. The [RF input test](../docs/antennas.md#protect-the-gps-input-before-transmitting) remains necessary.

## Model and numerical checks

- [Python setup](fields.py) and [C++ field update](yee.cpp) implement an in-house graded Cartesian Yee finite-difference time-domain screen. The feed goes vertically through one 0.80 mm edge, with 50 Ω Norton excitation and a 50 Ω termination on the second port. Sample the centered voltage, then use S11 = 2V₁/Vs − 1 and S21 = 2V₂/Vs. Each reverse run swaps the source. A differentiated Gaussian drives 16 ns records with the final 45% cosine tapered. Frequency samples are discrete Fourier evaluations of those records. The frequency spacing does not imply independent 1 MHz resolution.
- The baseline 81 × 87 × 54 grid uses 0.50 mm spacing across the meander and one PEC edge line per strip. The finer 95 × 104 × 54 case changes the XY spacing and effective wire thickness. Neither resolves the 0.40 mm copper width, foil thickness, multilayer stack or package pads. Z remains coarse. A first-order Mur boundary starts about 146 mm from the origin, extended to at least 220 mm in the boundary comparison. This is a sensitivity test with a custom solver, not a validated sign-off simulation.
- Assumptions include board relative permittivity 4.2, conductivity 0.004 S/m (loss tangent about 0.019 at 915 MHz), shell relative permittivity 2.7, and a floating Ø12.7 × 4.72 PEC can with no terminals. The separate phantom is a nominal Ø50 × 25 cylinder with relative permittivity 40 and conductivity 0.9 S/m. Its discretized surfaces approximate the nominal dimensions. These are sensitivity inputs, without anatomical or supplier validation. Test the actual laminate and case. The shell omits supports, lead exits and ports.
- An early mesh accidentally bonded the can to the return. Those runs were discarded. The final generation requires both endpoints of each metal edge on the intended conductor, retains the connected ground, and checks distinct antenna, pickup, can and ground networks. Forward and reverse results over 700–2000 MHz agree to within 2 × 10⁻⁹ absolute transfer for the paired cases. Their largest scattering singular value is below one. This checks consistency, not physical accuracy.
- A 156.8 mm dipole check gives 81.3 + j19.1 Ω at 915 MHz versus 73.4 + j5.8 Ω from NEC2++ for a 0.25 mm radius, 61-segment wire. The grid conductor has no calibrated radius. This discrepancy is a warning against exact tuning predictions. Changing the time record from 16 to 12 ns changes the baseline 915 MHz impedance by under 0.001 Ω. XY refinement shifts reactance by about 1.87 Ω, comparable to the feed resistance. Even the ideal tuned peak is mesh sensitive.
- For the loss calculation the code weights each electric edge by the adjacent quarter-cell volumes and material conductivity. It uses the same centered time samples as the feed. Integrating σ|E|²/2 over material volume and dividing by |Vs|²/(8 × 50) gives loss relative to available power. Dividing by 1 − |S11|² gives the displayed share. The homogeneous load and lossy board use separate conductivity bins. [Half-loss](field_halfloss.json) and [zero-loss](field_zero.json) controls keep geometry and permittivity fixed. Reducing board conductivity from 0.004 to 0.002 to 0 S/m moves the real part of the 915 MHz feed from 2.21 to 1.14 to 0.060 Ω while the reactance stays within 0.03 Ω of −184 Ω. The apparent resistance in this model is dominated by the assumed board loss.
- The independent [NEC2++](https://github.com/tmolteno/necpp) wire-grid [sweep](solve.py) uses a 0.085 mm radius, 1.8 mm grid and an isolated can cage. It omits the PCB dielectric and enclosure. Its 915 MHz feed is about 0.20 − j506 Ω. The baseline forward/reverse coupling differs by about 1.06 dB and the largest singular value is 1.00026 at 915 MHz. Reject its absolute coupling, small resistance and efficiency estimates. The [NEC modeling guidance](https://www.nec2.org/part_3/secii.html) cautions about wire-grid near fields. The [larger spiral](../docs/lora-em.md) also conflicts with hardware. These screens agree on poor direct matching and disagree strongly on impedance magnitude.

## Reproduce locally

Use Python 3.11, a C++17 compiler and an isolated environment. The checked files include the raw complex port data in real/imaginary pairs, residual diagnostics and source settings. The scripts below write only local files. From the repository root on the development Mac:

```sh
/opt/homebrew/bin/python3.11 -m venv /private/tmp/rogi-em
source /private/tmp/rogi-em/bin/activate
python -m pip install PyNEC==2.4.1 numpy==2.4.6 scipy==1.17.1 matplotlib==3.11.2
export ROGI_YEE=/private/tmp/rogi-em/yee
clang++ -O3 -std=c++17 -ffast-math -mcpu=native em/yee.cpp -o "$ROGI_YEE"
python -B em/fields.py --loss main fine far load revised halfloss zero
python -B em/fields.py reverse load_rev revised_rev fold fold_rev dipole
for variant in base dense coarse nocell fold stub short long wide thin body2 body8
do
    python -B em/solve.py "$variant"
done
python -B em/alternate.py
python -B em/audit.py
python -B em/plot.py
```
