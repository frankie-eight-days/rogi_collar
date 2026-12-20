# Rogi Collar

Rogi is a GPS and LoRa tracker for Pierogi. The first field test is a live fix on the home Mac Mini while he is away. The collar should also fill in missing route points when coverage returns.

**Rev A is on hold for bench testing.** The four-layer board measures 29.10 × 28.80 mm at a nominal 0.80 mm thickness. A removable rechargeable coin cell sits underneath. The insulated 915 MHz wire extends into the strap. Neither radio performance nor safe battery operation has been demonstrated on hardware.

[KiCad 10 project](hardware/collar/rogi-collar.kicad_pro) · [Schematic PDF](docs/collar-hierarchy.pdf) · [All eight sheets as images](docs/sheets/README.md) · [Routed PCB](hardware/collar/rogi-collar.kicad_pcb) · [Review and bring-up plan](docs/collar-review.md) · [Download repository](https://github.com/frankie-eight-days/rogi_collar/archive/refs/heads/main.zip)

## Nearby material changes the antenna match

![Two planes of a simulated pulse crossing the board and strap wire](em/reva/pulse.gif)

The [3D FDTD study](em/reva/README.md) uses copper from the routed board. In air the 92 mm wire had the smallest reflection of the three lengths tested. Beside a lossy block, the 82 mm wire had the smallest reflection, but the block absorbed about 86% of the accepted power in that case. Leave the wire adjustable. The block is a sensitivity test. The model omits the GNSS chip antenna's internal resonator.

[Mesh and modeled conductors](em/reva/mesh.png) · [Launch fields](em/reva/launches.png) · [Wire length sweep](em/reva/lengths.png) · [Numerical checks](em/reva/checks.json) · [Port results](em/reva/results.csv)

## What to check on the bench

**RF.** The [layout and AC review](em/ac/README.md) estimates 64–71 Ω for nominal 0.17 mm RF traces under the assumed stack. The routed matching network shifts the load seen by the transmitter. Confirm the fabricator stack and measure the network and wire separately.

![Routed RF networks and return paths](em/ac/layout.png)

[Cross-sections](em/ac/sections.png) · [AC sweeps](em/ac/response.png) · [Copper balance](docs/collar-copper.png) · [Placement](docs/collar-placement.png) · [Front](docs/collar-top.png) · [Back](docs/collar-bottom.png)

**Power.** The [power review](docs/power-rev-a.md) found a stocked option for U201, XB6166IS, that also needs R201 changed to 1 kΩ. The current schematic and [review BOM](docs/collar-bom.csv) retain XB6096I2S and 100 Ω. A 72 mA receiver and host sizing case exceeds the cell's documented test range. Use a current-limited simulator first.

![Power simulations for operating margin and sensing](docs/power-rev-a.png)

## Schematic review

All eight KiCad sheets contain original manufacturer excerpts. The [sheet gallery](docs/sheets/README.md) pairs each circuit with its full-resolution crop. The [source index](docs/datasheet-excerpts/README.md) links to the exact pages and explains how the references apply. The [verification results](docs/collar-review.md#verification) include the [STM32 pin map](hardware/collar/verification/stm32.csv), electrical checks and PCB parity.

![Microphone wake, audio interface and the original T5848 unlock table](docs/sheets/page-7.png)

## Next checks before ordering

1. Validate the protection change and secure the discontinued ZOE-M8Q allocation. Confirm cell discharge limits, voltage sag and protection behavior against the actual 3.0 V LDO circuit.
2. Confirm the JLC stack, filled and capped vias, fine-pitch stencil, double-sided assembly, antenna tuning provisions and quote. Recheck any changes against the [saved connectivity](hardware/collar/verification/connectivity.json).
3. Check the complete assembly in CAD. Include the six-pin cable nose and guides, cell insertion, insulation, seal, mic vent and strain relief. The latest earlier height estimate of 8.10 mm exceeds the 8.0 mm requirement.
4. Validate cold start, GNSS sensitivity, the 915 MHz link at collar height and outage recovery. Clear heat, moisture, retention and breakaway tests off the animal.

<details>
<summary>Earlier design studies and mechanical prototypes</summary>

### Packaging and antenna studies

The board supersedes these placement studies. The CAD models and test prints still represent their respective trials.

**December 19, 2026 · Strap wire and six-pin Tag-Connect.** Moving the 915 MHz radiator into the collar clears the original GPS land conflict in a planar test. The [TC2030 no-legs programming study](docs/strap-wire.md#flashing-and-recovery) checks six pads, three guide holes, local trace exits and plug access before enclosure assembly. The wire extends beyond the pod and needs a separate attachment operation. The [FreeCAD model](mechanical/README.md) still shows the earlier antenna and programming areas.

![Wire routing and SWD pad proposal](docs/strap-fit.png)

**Previous on-board antenna layout · Placement blocked.** The simple package volumes fit inside Ø31.60 × 7.92 mm. The MAX-M10S solder pads conflict with both antenna clearances. The microphone port and MCU support parts also need changes. Do not use this geometry as a board outline for release.

![Measured pad conflicts and feed position](docs/pcb-feasibility.png)

Start with the [off-the-shelf antenna decision](docs/antenna-choice.md), [land pattern analysis](docs/pcb-feasibility.md) and [electromagnetic simulations](em/README.md). The first printed meander has a poor direct match and is retained as a comparison only. The GPS chip and commercial 915 MHz chip still need measurements on the actual board.

### Source files for earlier studies

| File | Purpose |
| --- | --- |
| [FreeCAD study](mechanical/rogi-fit.FCStd) · [STEP](mechanical/rogi-fit.step) | Inspect the two PCB faces, housing, battery opening and terminal corridors. The native file also shows the reserved RF regions and relief volume. |
| [Flash Studio project](mechanical/rogi-bench.3mf) · [Bench instructions](mechanical/README.md) | Four inert pieces on a single Adventurer 5M Pro plate. PLA, 0.4 mm nozzle, 3.70 g, estimated 14 min 42 s. No physical print has been made. |
| [Battery screen](docs/battery.md) · [Pouch placement search](docs/pouch-fit.md) | Compare supplier drawings, startup limits and the failed full-size pouch layouts. |
| [Antenna selection](docs/antennas.md) | Check the two reference windows, GPS input protection, range assumptions and field-test plan. |
| [Power budget](docs/power.md) · [Python model](tools/power_budget.py) | Reproduce 12, 16 and 24 hour estimates, acquisition retries, event capture, peak current and Find mode. |
| [Requirements](docs/brief.md) · [Initial stock screen](docs/parts.md) · [Working rules](AGENTS.md) | Retain constraints and the evidence behind candidate selection. The detailed studies above supersede the initial shortlist. |

</details>
