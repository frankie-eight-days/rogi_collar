# Rogi D1 · Five individual collar boards

**First bench build · 20 December 2026.** Use the four files below for one design. Request five finished, individually separated boards with turnkey assembly on both sides. JLCPCB handles all production framing, optical marks, tooling and separation. Keep the original u-blox ZOE-M8Q-0. The six-up and partial panel files are for later work.

**[Live pricing and placement review](../../../../docs/panel/five-quote-2026-12-20.md)** · $418.82 USD for five, before separation and shipping. See the [combined U.S. estimate](../../../../docs/home/jlcpcb/README.md#joint-cost) for both boards. The cart uses the [reviewed CPL](../../../../docs/panel/placement-review/Rogi-D1-review-CPL.csv). The [saved remarks](../../../../docs/panel/placement-review/README.md#instructions-saved-in-the-jlcpcb-cart) request antenna and RF switch checks. Both jobs await approval. No order placed.

**Hold for the [factory placement proof](../../../../docs/panel/placement-review/README.md).** Check AE501 against the physical antenna pattern and U401 against the mask and stencil files. The original `Rogi-D1-single-CPL.csv` here is retained for comparison only. It predates eleven angle corrections. The other panel layouts require separate placement checks.

| Purpose | Single-board file | Coverage |
|---|---|---|
| PCB | [Gerbers and split drills](Rogi-D1-single-Gerbers.zip) | 11 artwork layers and 2 drill files |
| Assembly | [BOM](Rogi-D1-single-BOM.csv) | 46 part codes |
| Placement review | [R2 CPL](../../../../docs/panel/placement-review/Rogi-D1-review-CPL.csv) · [Pin-one guide](../../../../docs/panel/placement-review/pin-one.svg) | 76 top and 1 bottom |
| Fabricator reference | [Fabrication drawing](../drawings/Rogi-D1-single-FAB.pdf) | Via treatment, profile and stack |

Select **Single PCB**, PCB quantity **5**, Standard PCBA quantity **5**, top and bottom. Keep the BOM and CPL at one board each. The five assemblies total 380 top placements and five underside clips. If JLCPCB creates a production array, verify single-piece replication, the delivered quantity and all extra costs.

## Fabrication and assembly reference

> Quote five individual completed boards. Provide rails, fiducials, tooling and separation. Return boards individually, with the routed 29.10 × 28.80 mm profile intact. Keep tabs away from the GPS antenna, microphone and programming contacts. Use JLC04081H-3313, 4 layers, FR-4, 0.80 mm, outer 1 oz and inner 0.5 oz, ENIG, green LDI mask and white silk. Preserve 50 ohm RF geometry and antenna clearance.

> Epoxy-Filled & Capped / POFV, IPC-4761 Type VII. Fill all 175 plated Ø0.20 mm through vias per board with nonconductive epoxy, planarize and copper plate both faces. Keep all four nonplated holes open, including the microphone port and three programming guides. See Rogi-D1-single-FAB.pdf.

> Standard lead-free assembly on both sides. Preserve 12 independent accelerometer paste apertures and the split regulator pad stencil. Print only the two retainer feet on the rear. Keep the central cell contact free of paste. No battery, cable or antenna wire. Confirm placement, paste and tab locations before fabrication.

## Review before purchase

- Check all 77 locations in the engineer-prepared proof. Verify that BT201 and MK701 remain selected after any BOM/CPL reprocessing. Confirm U501 type and orientation, sensor pin 1, antenna marking, microphone port, underside clip opening and X-ray coverage. Verify the [assembly details and exclusions](../README.md#assembly-note).
- The [board and assembly checks](../../../../docs/panel/assembly-check.json) and [local layer review](../../../../docs/panel/single-cam.png) cover the single PCB. Confirm the manufacturer's actual rails and routing keep the edge clear. The single PCB's Excellon files require the explicit [via covering selection](https://jlcpcb.com/help/article/pcb-via-covering) and drawing.
- The [five-unit cost model](../../../../docs/panel/README.md#cost-and-availability) estimated $315.23–360.43 for parts and assembly. JLCPCB quoted $334.53 for that portion. Confirm supply, review fees, freight, duties and taxes before purchase. The cell, strap wire, charger, programmer, enclosure and base station are outside this assembly.
- [JLCPCB's process rail rules](https://jlcpcb.com/help/article/common-pcba-after-sales-issues-and-faq) and [rail removal terms](https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order) were checked on 20 December 2026. Request removal explicitly and include its fee.

## RF stack check for the first five

**Keep JLC04081H-3313 at 0.80 mm.** The collar has used that total thickness since Rev A. Rev B replaced the preliminary 0.2133 mm dielectric assumption with 0.0994 mm of 3313 between the top traces and the first ground plane. The current [Rev D export](../../../../em/revd/layout-D.json) and the selected [JLCPCB stack](https://jlcpcb.com/impedance) agree on 0.0994 mm, Dk 4.1 and 35 µm nominal outer copper. The [fit study](../../../../mechanical/revd/README.md) budgets 0.90 mm including tolerance. The 1.60 mm specification belongs to the home station.

On 20 December 2026 the [KiCad extractor](../../../../em/ac/extract.py) re-read Rev D IPC-2581 and schematic XML. The radio trace segments and matching values agree with Rev B. The receiver-side GNSS branch changed. All narrow RF feeds retain their first-plane reference. The [etched cross-section solver](../../../../em/stack-b/femcheck.py) used 1.5 µm mesh pitch, 32 dielectric heights of extent and the [finished copper and mask assumptions](../../../../em/stack-b/README.md#fabrication-inputs).

| Top trace over ground | Width | 0.1605 mm side gaps | No side copper |
|---|---:|---:|---:|
| 915 MHz switch common through TP401 and backed GNSS feed | 0.15 mm | 48.83 Ω | 51.13 Ω |
| STM32 receive branches, each in isolation | 0.14 mm | 50.36 Ω | 52.78 Ω |
| Radio matching sections | 0.17 mm | 46.04 Ω | 48.15 Ω |
| Wider transmit section | 0.22 mm | 40.37 Ω | 42.09 Ω |
| PA bias | 0.23 mm | 39.41 Ω | 41.07 Ω |

Only the first row targets a 50 Ω transmission line. These are uniform examples, with actual side copper varying along the route. They exclude pad transitions, mutual coupling, tolerance and the 4.957 mm GNSS launch over the antenna opening. Preserve the launch and matching geometry. Confirm the exact stack and any proposed width changes before fabrication.

| Impedance looking out of the IC | Design target | Model to pad centers | Model to pad edges |
|---|---:|---:|---:|
| STM32 LP TX at 915 MHz | 14.25 + j1.24 Ω | 13.17 + j2.39 Ω | 16.55 + j0.21 Ω |
| STM32 differential RX at 915 MHz | 60 + j100 Ω | 63.41 + j98.38 Ω | 57.34 + j94.24 Ω |
| ZOE RF_IN at 1575.42 MHz | 50 Ω | 47.93 − j3.93 Ω | 49.33 − j1.75 Ω |

The [network calculation](../../../../em/ac-b/network.py) used the Rev D extraction with the [JLC parameters and centers/edges cases](../../../../em/ac-b/trials.py). It substitutes a 50 Ω load at TP401 or the GNSS ground edge. Targets follow [ST AN5457 tables 14 and 17](https://www.st.com/resource/en/application_note/DM00690797-.pdf#page=61) and [u-blox section 2.11](https://content.u-blox.com/sites/default/files/ZOE-M8_HIM_UBX-16030136.pdf#page=19). The selected stack alone provides no contractual impedance tolerance. Verify the [installed antennas](../../../../em/revd/README.md#reproduction-and-test) on the bench.
