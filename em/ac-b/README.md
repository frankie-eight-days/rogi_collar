# Rev B radio match

The [provenance check](../revb/provenance.py) verifies that attaching the 3D models left the solved electrical geometry intact. The refreshed extraction changed only the PCB file hash.

**The revised network presents a load closer to ST’s 915 MHz target in both trace models.** The main improvement comes from the five changed parts. The shorter ground returns and 0.15 mm feeds address separate layout concerns. The passive model also predicts less rejection in parts of the second and third harmonic bands, so conducted testing remains a release gate.

![Simulated TX and RX target errors for both boards and the Rev B tolerance sweep](match.png)

## Same stack, same 50 Ω fixture

Each row reports the **largest** target error over 902–928 MHz at 0.25 MHz spacing. Both layouts use JLC04081H-3313. The middle column isolates the effect of revised routing by retaining Rev A component values. A low number means the impedance at the radio pins is closer to the target.

| Network model | Rev A | B copper with A parts | Rev B | Rev B pin impedance at 915 MHz |
| --- | ---: | ---: | ---: | ---: |
| TX to pad centers | 0.420 | 0.412 | **0.091** | 13.17 + j2.39 Ω |
| TX to pad edges | 0.205 | 0.202 | **0.103** | 16.55 + j0.21 Ω |
| Differential RX to centers | 0.189 | 0.183 | **0.063** | 63.41 + j98.38 Ω |
| Differential RX to edges | 0.127 | 0.126 | **0.081** | 57.34 + j94.24 Ω |

The comparison uses `|Γₜ| = |(Z − T)/(Z + conjugate(T))|`. The fixed references are **14.25 + j1.24 Ω** for the low-power PA and **60 + j100 Ω** for the LNA, from [ST AN5457 Table 14 point 2](https://www.st.com/resource/en/application_note/DM00690797-.pdf#page=61) and [Table 17](https://www.st.com/resource/en/application_note/DM00690797-.pdf#page=64). The targets refer to different operating criteria at the IC pins. The score cannot be interpreted as a measured antenna S11, PA efficiency or receiver sensitivity. A 50 Ω test load replaces the wire at TP401 here.

[Metrics](metrics.csv) include the original Rev A stack as `A_archived`, the comparison stack as `A_on_JLC`, and both B cases. [Full sweeps](sweeps.csv) include the two pad cases and two parasitic scenarios. The [Rev A calculation](../ac/README.md) records the original proposal and its distinct dielectric height.

## Component substitutions

These are the five changes verified against the new schematic and both suppliers. All use existing 0402 lands and showed SMT assembly eligibility on the JLC Economic and Standard lines. Counts are from the [December 20, 2026 UTC screen](stock.jsonl). The JLC column uses the lesser of displayed stock and the presale limit. No allocation or finished-board quote is implied.

| Ref | Change | Murata MPN | JLC assembly | LCSC retail | First tier |
| --- | --- | --- | ---: | ---: | ---: |
| L401 | 3.9 → 3.3 nH | [LQW15AN3N3B80D](https://jlcpcb.com/partdetail/C341785) | 14,135 | [C341785](https://www.lcsc.com/product-detail/C341785.html) · 14,260 | $0.0888 |
| C401 | 6.8 → 5.1 pF | [GJM1555C1H5R1WB01D](https://jlcpcb.com/partdetail/C437506) | 14,562 | [C437506](https://www.lcsc.com/product-detail/C437506.html) · 14,790 | $0.0572 |
| C405 | 3.3 → 2.7 pF | [GJM1555C1H2R7WB01D](https://jlcpcb.com/partdetail/C88890) | 10,610 | [C88890](https://www.lcsc.com/product-detail/C88890.html) · 7,720 | $0.0582 |
| L405 | 11 → 10 nH | [LQW15AN10NG00D](https://jlcpcb.com/partdetail/C90642) | 30,896 | [C90642](https://www.lcsc.com/product-detail/C90642.html) · 31,200 | $0.0461 |
| C412 | 3.0 → 3.3 pF | [GJM1555C1H3R3WB01D](https://jlcpcb.com/partdetail/C88892) | 11,158 | [C88892](https://www.lcsc.com/product-detail/C88892.html) · 10,430 | $0.0456 |

One of each totals **$0.2959** before minimum quantities, loss allowances, feeders, tax and assembly. The [ranking](ranking.csv) reports the ten lowest-scoring eligible combinations per branch. [The search](trials.py) evaluated 15,000 TX and 400 RX choices. To keep the parallel trap unchanged and limit part churn, the final selection held L402/C402 at 3.0 nH / 2.5 pF and allowed up to three TX and two RX changes. These engineering choices left 708 and 148 combinations. Both fitted sets ranked first under that scoring rule. Only the fitted substitutions received the parts screen above.

The score weights the largest three-channel error across the four idealized routing cases at 45%, the mean of the first five cases’ RMS errors at 30%, the loaded edge case at 15% and the stress case at 10%. Each edit adds 0.004. The TX score also penalizes passive gain above −32 dB at H2 or −30 dB at H3 by 0.008 per excess dB. These weights favor a useful starting point across several models. They are engineering preferences, independent of regulatory limits.

## Routed geometry and tolerances

The [extraction](layout.json) records the board hash, schematic identifiers, copper geometry and GND return checks. Every selected 915 MHz centerline projects onto In1 ground. C401.2, C410.2 and U401.2 now have straight paths across connected top ground to via centers **0.500, 0.559 and 0.483 mm** away, down from 1.58, 1.71 and 1.58 mm. C410 previously crossed a gap in a straight line. These are distances. The circuit calculation assigns no automatic inductance credit for shorter returns.

- [JLC’s stack data](https://jlcpcb.com/impedance) give a 0.09940 mm 3313 dielectric, Dk 4.1 and 35 µm outer copper. The solve overrides KiCad’s exported 3.3 mask Dk with JLC’s 3.8 and uses 30.48 µm coating on the substrate and 15.24 µm above the traces. With 0.15 mm traces the [2D section solution](sections.csv) gives **50.71 Ω open** and **48.31 Ω** with continuous ground at the minimum 0.16 mm gap. A [calculator-style etch approximation](https://jlcpcb.com/help/article/user-guide-to-the-jlcpcb-impedance-calculator) using 40.64 µm copper with an 8.89 µm reduction in mean width gives **51.65 and 48.97 Ω**. These use a 3 µm mesh. The circuit runs use the nominal foil and 6 µm mesh. Side ground varies along each net.
- The model alternately carries each trace to the pad centers or clips out its length under the lands. Both are solved without side rails and with ideal 0.20 mm side gaps. Extra cases include 0.16 mm gaps, ±10% dielectric height and ±15 µm etch. For GNSS the same 50 Ω substitute at the ground edge gives **47.72 − j4.30 Ω** at U501.A4 at 1575.42 MHz with the center model, versus 46.85 − j6.02 Ω on A using the same stack. The 4.957 mm launch over the ground opening and the Pulse chip are outside this model. GPS reception remains unverified.
- The loaded edge case adds 0.055 pF per signal pad and 0.25 nH per shunt return. The stress case uses center lengths, 0.08 pF and 0.40 nH. Both assume inductor Q 35, capacitor ESR 0.08 Ω and ESL 0.25 nH, 3 Ω in the selected switch and 0.05 Ω plus 0.35 nH per link. These are trial parasitics. Lossless lines, ideal isolation of the unused switch branch and no internal VR_PA termination are common assumptions. Package measurements, inter-line coupling and self-resonance could alter the result.

[Corner sweeps](corners.csv) evaluate every low/high combination of 12 TX and four RX values at 902, 915 and 928 MHz. The largest sampled target errors for the two basic pad models are **0.160 TX and 0.125 RX**. Adding the stress assumptions raises those figures to **0.348 and 0.191**. The [individual perturbations](perturbations.csv) flag L401/L403 and L405 as useful bench checks. These extrema apply to the sampled corners and frequencies only.

The tolerance inputs are ±0.1 nH for L401/L402 and ±2% for L403/L405/L406, following the [Murata inductor list](https://www.murata.com/-/media/webrenewal/tool/library/common-pdf/static-model/component-list-ind-s-2506.ashx?cvid=20250805040459000000&la=zh-cn#page=29). The [GJM W capacitors](https://www.mouser.com/catalog/specsheets/Murata%20GJM%20Series.pdf#page=9) use ±0.05 pF and [C402, CCTC B](https://datasheet.lcsc.com/datasheet/pdf/71a9f8eccc4da164324d4a716182c5e3.pdf?productCode=C18164595) uses ±0.1 pF. The stress inputs for the 68 pF parts and 47 nF C409 are ±2% and ±10%, respectively.

## Harmonic tradeoff

![Passive gain at the second and third harmonic for the two layouts and the stress case](harmonics.png)

For comparison only, excite the passive TX network with a **real 14.25 Ω Thévenin source at each frequency**. With the nodal solution normalized to unit input current, transducer gain is `4 Rs |Vload / (Zin + Rs)|² / 50`. The highest gain across the two nominal pad models changes from **−57.1 to −49.6 dB** at H2 and **−63.0 to −54.3 dB** at H3. The shallowest rejection in the sampled B corners and parasitic cases corresponds to **−39.0 dB at H2 and −42.4 dB at H3**. The real PA has frequency-dependent source impedance and nonlinear harmonic generation. None of these numbers is a dBc prediction. Test power, current, harmonic emissions, RX sensitivity and GNSS isolation on hardware before field use.

## What happens at the wire feed

**Start the bench wire at 92 mm and measure while shortening toward 87 mm.** With the fitted 0 Ω link, 87 mm has the lowest worst-case error of the four paired lengths. Its advantage over 92 mm is just 0.008 and too small to treat as decisive. Leave room for mechanical and on-body detuning. Preserve breakaway operation and fully retain the conductor in the strap.

![AC responses using the complex 915 MHz loads of six independent Rev B field solutions](wire.png)

| Total wire | Air, maximum error | Lossy block, maximum error | Worse of both | Best one-part trial | Trial maximum |
| --- | ---: | ---: | ---: | --- | ---: |
| 82 mm | 0.798 | 0.143 | 0.798 | Series 8.2 nH | 0.575 |
| 87 mm | 0.620 | 0.432 | **0.620** | Series 3.3 nH | **0.482** |
| 92 mm | 0.309 | 0.628 | 0.628 | Series 8.2 pF | 0.625 |
| 100 mm | 0.552 | 0.791 | 0.791 | Series 12 nH | 0.756 |

Each length is evaluated at **902, 915 and 928 MHz** in air and with the lossy block, at both IC ports and with both pad models. The table takes the maximum over those 24 conditions. The figure shows only 915 MHz. The [full cascade](wire.csv) also includes 905, 910, 920 and 925 MHz and two parasitic scenarios. Only paired 22 ns air and loaded runs enter the ranking.

[The bench study](trim.py) compares the fitted network against 101 ideal, single-part perturbations. A shunt element at C407 uses its actual routed branch. A series element replaces R402. No shunt capacitor trial reduced the fitted maximum at these lengths. With 87 mm and a hypothetical 3.3 nH series element, the worst air and loaded values are 0.473 and 0.482 respectively. Retaining only the first 75% of each field record changes that overall maximum to 0.485. Across **all four lengths** a single series value of 12 nH scores 0.756 over 96 conditions, effectively tied with 15 nH. The 100 mm loaded case dominates this compromise. It worsens the 87 mm result compared with the fitted link. See [every trial](trim.csv), [winning cases by condition](trim_details.csv) and [all-length ranking](all_lengths.csv).

The reactive trials are sensitivity calculations only. R402 remains 0 Ω, C407 and C408 remain unpopulated. Verify the sealed assembly’s measured load, any trial part’s footprint, parasitics, current rating, radio output and harmonics before considering changes. A very low reflected signal can coincide with substantial loss in nearby material.

The [Rev B field solver](../revb/simulate.py) excites **R402 pad 2**, one network section before the 50 Ω TP401 fixture. The AC cascade cuts the graph at that same land. The supplied impedance already includes the downstream trace, open C408 land, TP401 and wire. Removing that tree from the circuit avoids counting it twice. The wire first rises 0.60 mm out of the board plane, then runs straight along +Y. The rise is included in the listed length.

The cascade checks each field run’s board hash, port, length, loading and complex reflection coefficient. An independent closed-form calculation replaces the downstream arms with a 50 Ω terminated line in parallel with the open C408 stub. It recovers the original TX and RX pin impedances within 0.000001 Ω across all 105 test tones with both pad conventions. This checks the connection between solvers. It cannot check whether the simulated antenna reproduces the installed wire or the animal’s environment.

## Reproduce

Run from this folder with NumPy, SciPy and Matplotlib. A fresh layout export also uses KiCad CLI 10 and Shapely 2. The calculation reads the archived [Rev A geometry](../ac/layout.json) and [Rev B geometry](layout.json). Leave the historical Rev A snapshot intact when regenerating Rev B.

```sh
python3 refresh.py           # optional, export the live PCB and netlist and check the five part identities
python3 trials.py            # recalculate the discrete search
python3 analyze.py --wire --include-100  # include all eight field runs
python3 trim.py              # score the four paired wire lengths and reactive trials
python3 figures.py --wire    # render match.png, harmonics.png and wire.png
```

Omit both `--wire` flags and `--include-100`, and skip the trim step, to work without the eight 22 ns Rev B field archives.

[network.py](network.py) builds the complex nodal admittance matrix from the routed graph, including open tuning stubs, lossless transmission lines, the switch path and the bias network. It projects the inverse matrix onto pairs of terminals, then updates the selected branch admittances with the Woodbury identity. This permits thousands of trials without refactoring the full graph. [The checks](analyze.py) compare the nominal, all-low and all-high projected results to direct node solves, check current residuals and reciprocity, and enforce input/output power balance for the lossless TX fixtures. [The stock checker](../../tools/check_stock.py) and [price lookup](prices.py) are independent of the simulations.
