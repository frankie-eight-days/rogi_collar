# Six-up panel options for future runs

**The first build uses [five individual boards](../../hardware/panel/jlcpcb/single/README.md).** The following study covers a possible later six-board run. All six boards on the [customer panel](../panel/README.md) use the same u-blox ZOE-M8Q-0.

**Fallback for a two-panel assembly minimum** — quote two identical six-up panels with only **A, D and E** populated on both. The alternating pattern puts one fitted unit in each row. B, C and F receive no parts or paste. This gives six assembled collars and six bare circuits across the two panels. Additional bare fabrication minimums would be separate.

| Assembly plan | Full panel | Partial, only if confirmed |
|---|---:|---:|
| Positions to assemble | A–F | A, D, E |
| Complete panels sent through assembly | 1 | 2 |
| Top components per panel | 456 | 228 |
| Bottom clips per panel | 6 | 3 |
| GPS modules per panel | 6 | 3 |
| Purchase codes | 46 | 46 |
| Plated vias to fill and cap per panel | 1,050 | 1,050 |

## Partial quote only

Use the [unchanged six-up Gerber and drill ZIP](../../hardware/panel/jlcpcb/six-up/Rogi-D1-6up-Gerbers.zip) with the [fabrication drawing](../../hardware/panel/jlcpcb/drawings/Rogi-D1-6up-FAB.pdf) and [assembly addendum](Rogi-D1-6up-ADE-Assembly.pdf). Use the [ADE BOM](Rogi-D1-6up-ADE-BOM.csv) and [ADE placement file](Rogi-D1-6up-ADE-CPL.csv) **as a pair**. Each CSV describes one panel. Set the assembly quantity to two customer panels if JLC confirms this route. Never combine a full BOM with an ADE placement file or request another 2 × 3 repeat. The [checks](checks.json) bind this option to its original full-panel files.

[JLC lists a minimum of two pieces for Standard PCBA](https://jlcpcb.com/capabilities/pcb-assembly-capabilities). Its [component matching rules](https://jlcpcb.com/help/article/component-matching-guidelines-for-pcba-orders) and [stencil process](https://jlcpcb.com/help/article/smt-stencil-data-prepared-for-smt-orders) tie placement and paste to selected components. These rules do not guarantee acceptance of partially populated customer panels. Get explicit confirmation of the assembly quantity, intact delivery, no automatic duplication, and the two stencil faces before using this variant. If JLC requires identical population on all six positions, use the [single-board quote option](../panel/README.md) for a smaller run.

### Order remarks for the partial option

> Quote two identical customer panels. Fit only A, D and E on each using the ADE files. Do not repeat the placements. No parts or paste on B, C or F, including the underside. The full panel paste plots show available sites. This assembly instruction takes precedence for the stencil. Keep all six PCB circuits and solder mask unchanged. Use Epoxy-Filled & Capped on all 1,050 plated 0.20 mm vias on each panel per Rogi-D1-6up-FAB.pdf. Leave all nonplated holes open. No solder paste on the center battery contact. Confirm both placement and stencil faces before production. Hold for clarification if unsupported.

Verify 231 placements per panel including U1501, U4501 and U5501, the three GPS receivers. Check rotation and pin 1, microphone alignment, the twelve custom stencil apertures per accelerometer, clip polarity and both battery contact pads on each fitted unit. Check B, C and F on both faces. Keep the full [fabrication requirements](../panel/README.md) and [single-board engineering notes](../rev-d/README.md) in force.

## Later parts

The [distributor CSV](Later-six-bare-collars.csv) lists exact MPNs, manufacturers, per-unit counts, and fitted quantities for the **six bare boards only**. It includes the clip and excludes the cell, wire antenna, charging equipment, programming tools, unused tuning positions and spare allowances. Map the manufacturer part number and quantity fields when checking a distributor. Confirm exact suffixes and package matches before buying. Prices, cut tape, minimums and stock at other distributors remain unverified.

**Check U501 before buying the rest.** [DigiKey lists it as obsolete](https://www.digikey.com/en/products/detail/u-blox/ZOE-M8Q-0/7931798). The [20 December assembly screen](../panel/orders.csv) found nine usable units at JLC. The separate retail listing may draw from the same inventory. Six additional kits cannot be assumed available. Completing bare boards also requires fine-pitch assembly, controlled reflow and hidden-joint inspection.

The [cost model](../panel/cost.csv) estimates $339.44–394.48 in parts and assembly scenarios for one fully assembled panel. The partial route uses the same six fitted sets. Its additional panel processing, potential handling or fixture charges and vendor acceptance need a quote. Neither scenario includes PCB fabrication, via processing, freight, tax, later kits, batteries, accessories or the home station. The complete prototype total is unknown and already exceeds the $300 target in this model.

To regenerate the option, run `python3 -B tools/panel_population.py` from the project root with ReportLab installed. The [generator](../../tools/panel_population.py) checks both board digests, the fabrication archive contents, each designator and its physical panel position. It preserves original rotations and emits the addendum, paired CSVs, distributor list and hashes.
