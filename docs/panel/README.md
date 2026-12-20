# Rogi collar • Six boards on a 100 mm square

**Saved for future runs.** The first build uses [five individual boards with JLCPCB handling the frame and separation](../../hardware/panel/jlcpcb/single/README.md).

[Open the KiCad panel](../../hardware/panel/rogi-6up.kicad_pcb) · [Project](../../hardware/panel/rogi-6up.kicad_pro) · [Verification](verification.json) · [DRC](drc.json) · [Drill report](drill.txt)

**D1 local prototype · 20 December 2026.** [JLCPCB candidates and order notes](../../hardware/panel/jlcpcb/README.md) · [Fabrication drawing](../../hardware/panel/jlcpcb/drawings/Rogi-D1-6up-FAB.pdf) · [Gerber viewer](six-up-cam.png) · [Current cost and availability](#cost-and-availability)

This 100 × 100 mm manufacturing derivative repeats the [Rev D collar](../../hardware/collar/rogi-collar.kicad_pcb). Edit the single board and regenerate the panel for any electrical change. All units face the same direction. Each has its own pair of opposed tabs connecting it to the frame. The adjacent populated boards stay supported when one unit is removed.

| Component side | Retainer side |
| --- | --- |
| ![Top of the six-up KiCad panel, with individually supported boards A through F](top.png) | ![Bottom of the KiCad panel with six rechargeable-cell retainers and no cells](bottom.png) |

## Why six

Three columns of 29.10 mm units, two 1.60 mm gaps and two 5 mm conveyor rails already total **100.50 mm** before clearing the units from the rails. Even rotating the boards to their 28.80 mm dimension needs 102.80 mm with four 1.60 mm channels and those rails. Six fit in a regular array with room to support each board independently.

| Feature | Nominal geometry |
| --- | --- |
| Profile | 100.00 × 100.00 mm on the outline centreline, four copper layers, 0.80 mm total |
| Unit centres, top view | x = 26.625 and 73.375 mm, y = 19.05, 49.85 and 80.65 mm from upper left |
| Frame | 6.50 mm continuous left and right rails, 6.50 mm central spine, 2.80 mm end webs |
| Routing | Eight internal cutouts with 2.00 mm between boards, R0.80 inside tab corners, R1.00 window corners and R2.00 rim blends |
| Tooling | Four Ø2 mm unplated corner holes, centres 3.85 mm from both edges |
| Optical alignment | Three asymmetric Ø1 mm copper marks with Ø2 mm mask openings per face on the rails, 3.85 mm from the long edges |
| Unit numbers | A/B, C/D, E/F in rows. Add 1000 through 6000 to each reference number. U202 becomes U1202 through U6202. |
| Origins | The drill and placement origin in KiCad is lower left. Review Gerbers, drill files and placement records use the same absolute CAD origin. Confirm offsets and rotations on both faces in the assembly preview. |

## How to reach the tabs

![Dimensions of the straight tab and the open cutter approach at unit A](access.png)

The two outer rails shrank from 10.45 to 6.50 mm and the spine from 12.90 to 6.50 mm. The closest rim-to-frame space grew from 2.00 to **5.575 mm**. Every tab has parallel, horizontal sides. The Gerber check measured all twelve tabs at three positions each and found a **5.02 mm** width at every station.

The tab attachments are offset from the unit centreline by 24.8° so the bores miss the routed copper. A centred pair at the same drill radius would put a hole wall 0.090 mm from a trace, 0.129 mm from a pad bound and 0.204 mm from a via. All three fall below the 0.25 mm project rule. The positions of the boards on the panel changed, and their orientation stays the same as the single board.

## How the break works

![KiCad profile and actual drilling at the left tab of unit A, before and after a simulated cut](breakaway.png)

Each row has **six Ø0.80 mm unplated holes** following R14.44 mm, 0.11 mm inside the original rim. The 1.10 mm pitch leaves five 0.30 mm webs. The cutter has to sever **1.50 mm of laminate per tab**, down from 2.10 mm across seven webs. This reduces the remaining material by 29%. The calculation does not predict the force required or the panel's strength during handling and reflow.

JLC specifies a 5 mm minimum width for perforated tabs without defining a separate throat and contact width. The straight neck keeps that full width. At the 0.30 mm web, six Ø0.65 mm holes would span only 5.40 mm before accounting for curvature and the offset. They leave uncut material between the end bores and the routed pockets at the ends of the arc. Five bores span even less. The larger holes, R0.80 pockets and 0.135 mm inboard relief open all 24 row ends into the milling channels by at least 0.112 mm nominally. The deepest scallops are 0.510 mm inboard.

The profile and drill simulation cuts along the five webs in each row. It produces six independent units and one continuous frame. **The maximum simulated radius is 14.550 mm.** This checks geometry only. It cannot predict glass fibres, tool wear, drill misregistration, flex or fracture paths.

Support the laminate on both sides of the cut, leave the cell out and use a supported PCB separator or cut the webs individually. Avoid twisting the populated board against the frame. Inspect the nearest retainer joints, ceramics, exposed fibres, and fit in the printed housing on the first sample. A light deburr may still be necessary. Fit the strap wire and test radio performance after separation.

## What was checked

**KiCad 10.0.4, 20 December 2026.** The [source PCB](../../hardware/collar/rogi-collar.kicad_pcb) is dc681422aecfe2d62eff0cec1709b9fb6206c550518fed93dccbbbf17cd760ac. The [six-up](../../hardware/panel/rogi-6up.kicad_pcb) is 5ce283a0b037c74875f70e55736546b263186b6e2d86cd26678b53eb1c684cf3. The [manifest](sha256.txt) covers these files, scripts, reports, drawings and manufacturing candidates. The [source record](../rev-d/README.md) and [RF study](../../em/revd/README.md) distinguish Rev D from [Rev C](../../em/coupling-c/README.md).

- **Source first.** Matched all 96 original manifest entries before integration edits to documentation. Verified the same 85 references, 329 electrical pins, 97 connected sets including NCs, 77 fitted placements, MCU assignments and eight exact PDF excerpts. The saved [source ERC](source-erc.rpt) and [refilled DRC](source-drc.json) have zero findings, parity differences and unrouted items. Saved rules ignore four ERC and five DRC categories. See the [strict source review](../rev-d/README.md) for promoted findings and dispositions. The newer [buck layout review](../power-c/layout-review.md) was run in isolation against D. The [D results](buck-D.json) match the C report except for the board hash, including 1.414 and 1.429 mΩ modeled local DC ground spreading resistance. Switching noise and cell behavior remain bench questions.
- **Panel connectivity.** [Refilled DRC](drc.json) has zero findings and unconnected items under the same saved board rules. Konnect preflight passed on the source and returned **NOT READY** for the panel solely because no panel schematic exists. The panel's empty schematic-parity list is untested. Do not create a duplicate electrical authority to silence it. Instead [the native comparison](verification.json) checked 582 named nets, 510 translated unit footprints plus 22 auxiliary footprints, 2,388 pads, 5,640 tracks and vias including locks, 462 resolved models, all 54 rule contours and restrictions and the layers, net assignments and priorities of 24 fills. Each unit gets its own nets. The four source pours per unit are trimmed at the breaks, then refilled.
- **CAM.** [IPC-2581 and plot checks](cam-check.json) compare all four mask/paste layers as translated flashes and rectangular regions. Every U601 has 12 independent mask and 12 paste regions, 72 of each total. The mask opens 0.020 mm per edge and paste is 90% linear. The full 2.10 mm body box has zero top fill or via overlap and no track beyond the inner land toes. Y301 retains four 0.85 × 0.75 mm lands and the five exclusions per unit. In the 0.35 × 2.88 mm band, F/In2/B fill is zero, In1 retains about 0.53716 mm². Both HSE routes and 14 RF/bias paths retain ground outside the intentional window. Every antenna window has 5.77839 mm² top copper, none below. SD to C503.1 is 0.440 mm on A–F. C503.2 contains the ground via. The TC2030 restriction, all 18 guide holes and six mic port centers follow the source. See the [signal study](../../em/revd/README.md) for the split AE501 artwork, unchanged pending mark and installed tests.
- **Routing and separation.** 54 lines and 98 arcs form nine contours with at most 35.85 nm endpoint rounding. Minimum edge-to-copper gap is 0.5005 mm. From a bite bore wall the nearest via is 0.3105 mm away, fill 0.360, retainer pad bound 0.379 and trace 0.7424. These use conservative pad bounds. The clearance, 36 neck measurements and seven-piece simulated cut are nominal. The nearest bore margin, tolerance of the tabs and cut end openings need CAM acceptance and physical inspection.
- **Viewer.** Opened both submitted-format archives in Gerbonara 1.5.0. Inspected the [six-up](six-up-cam.png), [single](single-cam.png), [layer inventory](viewer.json) and native front and rear renders. All four copper layers, outline, paste, mask, silk and split drills register. Both CAM rear views look through from the front. The parser warns about KiCad placing G90 after the Excellon header. It still reads metric absolute coordinates and every hit. Independent Excellon parsing and X2 coordinates agree. These local views cannot substitute for the assembler's placement preview.
- **Assembly.** [Assembly checks and member hashes](assembly-check.json) recorded both incomplete automated package attempts. The schematic export includes five DNP-value parts and three bare features absent from placements. The panel has no schematic BOM. The checked join uses the [reviewed unit BOM](../collar-bom.csv), all 85 schematic references, every nonempty schematic LCSC field and the 77 actually exported sites. This removes exactly C407/C408/C413/C502/C503/J801/TP401/TP501 per unit. Every MPN matches both catalogs. The resulting sets have 46 lines and 77 or 462 unique matching designators with at least 0.983 mm center separation. Panel placement is 456 top plus six rear. Both native and Konnect coordinates use one absolute metric origin with negative Y. No axis flip or new offset. Konnect's JLC output normalizes angles and converts rear BT201 from native 0° to 180°. No vendor-specific footprint corrections matched. **PREVIEW_REQUIRED** for every orientation, including retainer opening and sensor pin 1. The auto-generated raw BOMs are excluded from the candidates.

### Filled vias and fabrication export

The [panel fabrication drawing](../../hardware/panel/jlcpcb/drawings/Rogi-D1-6up-FAB.pdf) and [single drawing](../../hardware/panel/jlcpcb/drawings/Rogi-D1-single-FAB.pdf) specify all Ø0.20 plated drills. Review [the exact order note and exclusions](../../hardware/panel/jlcpcb/README.md) in addition to the artwork.

KiCad [via protection](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html) can record fill and cap independently of solder-mask artwork. The unchanged D source inherits front and rear tenting, with board fill and cap off and no overrides on its 175 vias. Its Gerber drill test produced just PTH and NPTH. Konnect 0.12.1 had no protection setter. Its library preparation verified both project-relative libraries and the break footprint. The project's native typed panel generator set filling and capping explicitly **on the derivative only**. The saved file reloaded with 1,050 of each. Mask and paste artwork parity was then measured against the original board.

KiCad CLI 10.0.4 pcb export drill --format gerber generated PTH, NPTH, **Other/Filling** and **Other/Capping**. Results were the same with and without --generate-tenting. The two auxiliary files each contain 1,050 Ø0.20 flashes at the exact native via locations. Their coordinates also match all ordinary X2 via hits and the metric Excellon PTH file to its precision. [Drill inventory](drill.txt) includes 100 separate NPTHs. Normal Gerber layer plots and the Excellon pair alone do not request resin, planarization or plating. Keep the process selection and drawing even with these auxiliary maps. No artwork was edited to simulate filling.

## Cost and availability

**The selected run is five individual assemblies.** The [public checks](stock.jsonl) on 20 December 2026 distinguish retail stock from JLC's displayed number and the smaller applicable quantity limit. The scenarios below use published pricing. The two-panel row assumes all twelve units are populated. [Panel options](../panel-options/README.md) remain available for future runs.

| Scenario | Placements | Fitted parts | Catalog minimums | With fixed losses | Partial build estimate |
|---|---:|---:|---:|---:|---:|
| 2 individual boards | 154 | $60.72 | $71.91 | $73.26 | $219.68–262.79 |
| **5 individual boards** | **385** | **$151.79** | **$153.31** | **$157.47** | **$315.23–360.43** |
| 1 six-up | 462 | $182.15 | $183.47 | $187.74 | $339.44–394.48 |
| 2 six-ups | 924 | $332.51 | $333.21 | $337.69 | $502.22–544.77 |

- [U501 ZOE-M8Q-0](https://jlcpcb.com/partdetail/C7398634) is discontinued. [LCSC](https://www.lcsc.com/product-detail/C7398634.html) showed 10, JLC displayed 10 and its presale limit was **9**. Two panels are short three before spares. Six modules at $12.3832 cost $74.2992. No other fixed-loss shortages for 2, 6 or 12 singles. NDK Y301 C1986260 screened at 43,878 against 44,316 displayed and retail. Its first tier is $0.4136 at 1–9, five minimum. U201 C94310 screened at 47. Use the [order lines](orders.csv) and [cost detail](cost.csv) for all tiers, special processes, losses and limits, with full breaks and timestamps in stock.jsonl.
- [Published pricing](https://jlcpcb.com/help/article/pcb-assembly-price) checked 20 December 2026. Assume one design, double-sided Standard setup $51.12, stencil $16.42, 10 Basic plus 36 Extended feeders at $1.53 each, confirmation $0.45, packing $0.50 plus area, and $0.0016 per joint using 311 fitted electrical pins per unit as a proxy. Avoid double charging Economic extended fees. X-ray is modeled on U501 and U601 only, pooled versus per code, $1.64 per flagged component through ten and $0.82 at 11–50. Actual joint counts, inspections and fees may differ.
- Low case uses the greatest of the purchase minimum, placement minimum or fitted plus fixed losses at the applicable price break. The second scenario adds the more conservative of fixed losses and rounded-up large-use ratio, plus two rigid fixtures at $16.42 total and the higher X-ray estimate. These are sensitivities, **not price bounds**. Actual placement minimums and loss allocation need portal confirmation.
- **All-in cost is unknown.** Add bare boards and any minimum excess, stackup/RF control, four-layer POFV, ENIG, panel routing, possible special handling, freight, taxes, programmer, wire, charger, cell, case and base station. Two singles leave only $37.21–80.32 below the $300 total target before those costs. Even one full panel already exceeds $300 in the low case. Discuss any stretch toward $400 before spending.
- Confirm [perforated tabs](https://jlcpcb.com/capabilities/pcb-capabilities), [rails and marks](https://jlcpcb.com/help/article/specifications-for-adding-process-edges-and-positioning-holes) and [panel acceptance](https://jlcpcb.com/help/article/panelizing-your-pcb-for-assembly). A 100 mm custom panel is smaller than JLC's suggested 150–200 mm sides. The 5.02 mm tabs only exceed the nominal 5 mm minimum by 0.02 mm. Confirm two-sided support, cutter clearance and open end bores before authorizing a build.

## First article

1. Use the [assembly and fabrication instructions](../../hardware/panel/jlcpcb/README.md). Check JLC placement confirmation, rotations, power polarity, POFV and both stencils. Reconcile [ZOE's 80 µm recommendation](../coin-gnss.md) with [the microphone and sensor](../sensor-reference.md) and U202. No battery in reflow or during separation. Support both sides while cutting. Inspect scallops, fibers, joints and microcracks.
2. Start with **no real cell**. Check resistance, insulation and polarity, then use a current-limited cell emulator at the pack contacts. Keep the debugger ground on protected ground and VTref sense-only. Avoid bypassing low-side protection with grounded instruments. Check inrush, cutoff, fault persistence, restart, rail ripple and heating. Keep GNSS acquisition separate from TX. Verify C603 effective capacitance and local transient performance. U201 is fitted for evaluation. Its [fault limits](../collar-review.md#what-blocks-release) remain an engineering hold for battery use. No on-board charging.
3. Perform pulse tests on the bench, microphone logic margin and dual Stop 2 wake tests, six orientation checks on U601 before and after cutting and enclosure installation, NDK startup/trim and +14 dBm thermal drift. Use a suitable load for TX. Check the installed strap match, emissions and GNSS immunity after separation. Follow the [sleep contract](../rev-d/sleep.md) and [RF precautions](../../em/revd/README.md). These tests can use the first articles.
4. Keep off the animal. The [trial enclosure](../../mechanical/revd/README.md) remains Ø31.70 × 7.90 mm nominal. Verify loaded height, battery expansion, sealing, insulation, strap, print tolerances and breakaway function independently before wearable use.

## Reproduction

Start at the project root with KiCad 10.0.4, its bundled Python in KICAD_PYTHON, Konnect, and a separate scientific Python with NumPy, SciPy, Matplotlib, Shapely 2, Gerbonara 1.5.0 and ReportLab. Drawings use macOS Arial and the viewer uses rsvg-convert. Close the affected editors before rebuilding. For a new derivative, first verify the [unit](../rev-d/README.md), then run prepare.py followed by build.py with the KiCad interpreter for build.py only. The generator checks locks, project settings and source SHA. Rebuilding can assign fresh UUIDs. Never reuse earlier exports or manifests for a new derivative.

~~~sh
python3 -B tools/check_collar.py
python3 -B tools/check_excerpts.py
shasum -a 256 -c hardware/collar/verification/revd/sha256.txt
work=$(mktemp -d)
python3 -B tools/panel/collect.py "$work"
python3 -B tools/panel/detail.py "$work/run"
python3 -B tools/panel/accept.py "$work"
python3 -B tools/panel/package.py "$work" "$work/candidates"
python3 -B tools/panel/view.py "$work/candidates" "$work"
python3 -B tools/panel/fab.py "$work" "$work"
python3 -B tools/panel/cost.py "$work"
~~~

The collection and detail steps update the project review images and reports. Compare generated files before replacing the candidates. Use screen.py with docs/collar-bom.csv to refresh stock separately. Archives contain creation dates. An independent second run reproduced both BOMs, both CPLs and the parsed CAM comparison exactly.
