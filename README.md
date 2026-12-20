# Rogi Collar

Pierogi spends most of the day exploring the neighborhood. His AirTag relied on nearby devices to report a sighting. In a quiet backyard, we could be looking at an old location with no idea where he’d gone next.

**Rogi is a GPS collar designed to answer two questions. Where is Pierogi now, and where did he go today?** The collar calculates its own position and sends it home over 915 MHz LoRa. The goal is to see a fresh fix while he's still out, without depending on a passing phone.

## How a fix gets home

![Planned system. The GPS collar sends fixes directly or through outdoor LoRa mesh relays to a home station. USB-C connects the station to an always-on Mac mini that stores the route and serves the local map.](docs/system.svg)

The first link to prove is the direct radio path from the collar to the home station. The station plugs into an always-on Mac mini over USB-C. The Mac will keep a local trip history and show the time of the last fix, so an old position is easy to spot.

For yards beyond direct range, the plan is to use the same station hardware outdoors as a **solar-powered mesh relay** with battery backup. If no receiver hears a packet, the collar will save the fix and send it when contact returns. The relays, map and automatic backfill are planned features.

## Collar prototype

![Blender render of the populated Rev C tracker and its reverse side with an empty coin-cell clip](docs/rogi-hero.jpg)

*Two views of the same board, rendered in Blender Cycles from the [KiCad design](hardware/collar/rogi-collar.kicad_pcb). The clip is empty. The insulated antenna wire and enclosure are separate.* [Open the packed Blender scene](mechanical/rogi-revc.blend) · [Rebuild the render](docs/blender.md)

**Rev C uses a TPS63900 buck-boost. Fabrication is on hold.** The four-layer PCB measures 29.10 × 28.80 mm. All 77 planned placements have 3D models. Battery pulse limits, loaded enclosure fit and radio performance still need bench evidence.

[KiCad 10 project](hardware/collar/rogi-collar.kicad_pro) · [Schematic PDF](docs/collar-hierarchy.pdf) · [Assembly STEP](mechanical/rogi-revc.step) · [Review BOM](docs/collar-bom.csv) · [Bring-up plan](docs/collar-review.md) · [Download repository](https://github.com/frankie-eight-days/rogi_collar/archive/refs/heads/main.zip)

## Inside the collar

![Rev C rear cup, populated board in a cup, and cap from the FreeCAD print models](mechanical/revc/enclosure.jpg)

The new [FreeCAD case](mechanical/revc/rogi-case.FCStd) is **Ø31.70 × 7.90 mm**. The [five-part print plate](mechanical/revc/rogi-fit-5m-pro.3mf) includes inert stand-ins for the PCB and loaded battery so the [height and joint](mechanical/revc/README.md) can be tested before ordering. The trial has no secure closure, seal or wearable attachment.

The STM32WLE5 sends fixes from the ZOE-M8Q over 915 MHz LoRa. A motion sensor and a digital microphone support event capture. Six exposed Tag-Connect pads provide programming access. A removable rechargeable LIR2032H candidate sits under the PCB. The strap carries a wire antenna soldered at TP401.

| View | What to inspect |
| --- | --- |
| [Component layout](docs/collar-placement.png) · [Top](docs/collar-top.png) · [Back](docs/collar-bottom.png) | RF path, GNSS clearance, acoustic port and programming access |
| [3D models and clearances](docs/models.md) · [Separate cell](mechanical/LIR2032H.step) | The unloaded STEP is 5.72 mm high. Check the loaded springs and seals against the 8 mm finished limit. |
| [Eight schematic sheets](docs/sheets/README.md) · [Manufacturer excerpts](docs/datasheet-excerpts/README.md) | Each sheet embeds an original datasheet crop. Every crop matched its pixels in the exported PDF. |
| [Electrical checks](docs/collar-review.md#verification) · [STM32 pins](hardware/collar/verification/stm32.csv) · [Copper](docs/collar-copper.png) | KiCad reported zero ERC and DRC violations, unrouted items or schematic differences under the saved rules. |

## What happens when GPS wakes

![Averaged simulation showing the receiver rail and loaded cell at a GPS current step](docs/power-c/wake.png)

Rev C replaces the main LDO with a **3.0 V TPS63900**, a 2.2 µH inductor and two 22 µF capacitors. The regulator has a 100 mA average input setting. In the weak-source example, it would take **91.4 mA** from a 3.0 V, 4 Ω cell to keep the rail regulated. The resulting **2.634 V** at the cell could disconnect the collar. Keep GPS acquisition and LoRa transmit separate.

[Power design and bench criteria](docs/power-c/README.md) · [Power sheet](docs/collar-hierarchy.pdf#page=2) · [Copper and AC plot](docs/power-c/layout.png) · [Capacitor bias curves](docs/power-c/capacitance.md) · [Earlier LDO study](docs/gnss-wake.md)

## How the strap changes the match

![Rev C wire launch in air and near a lossy load](em/revc/comparison.png)

The [Rev C field simulations](em/revc/README.md) give **−17.04 dB S11 in air** and **−5.08 dB near a lossy block** for the same 92 mm wire at 915 MHz. The GNSS run checks the empty antenna feed. Measure the installed wire and compare GNSS reception with the converter enabled before potting.

The earlier Rev B studies cover [four wire lengths](em/revb/README.md), [a pulse traveling along the wire](em/revb/pulse.gif), [feed impedance](em/stack-b/README.md) and [RF matching](em/ac-b/README.md). Use [the Rev B snapshot](https://github.com/frankie-eight-days/rogi_collar/tree/b36f775) to reproduce those studies against the earlier board.

## Before ordering

1. Qualify the battery's pulse, fault and recovery limits. Measure startup, brownout and GNSS rail ripple. Keep transmit and receiver startup separate.
2. Secure the discontinued receiver, confirm the specified stack and filled, capped vias, and review the two-sided assembly quote. The part subtotal excludes manufacturing and the rest of the system.
3. Check cell insertion, spring travel, cable clearance, microphone vent, wire strain relief, seal and breakaway operation on an inert prototype.
4. Measure the installed antenna, harmonics, GPS acquisition and the link at collar height. The firmware, base station and Mac service still need implementation.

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
