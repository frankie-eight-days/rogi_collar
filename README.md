# Rogi Collar

![Blender render of the populated Rev B tracker and its reverse side with an empty coin-cell clip](docs/rogi-hero.jpg)

*Two views of the same board, rendered in Blender Cycles from the [KiCad design](hardware/collar/rogi-collar.kicad_pcb). The clip is empty. The insulated antenna wire and enclosure are separate.* [Open the packed Blender scene](mechanical/rogi-revb.blend) · [Rebuild the render](docs/blender.md)

Rogi is a GPS and LoRa tracker for Pierogi. The goal is to see his latest fix on the home Mac Mini while he's still out exploring, then fill in any gaps when radio coverage returns.

**Rev B is ready for review. Fabrication is on hold.** The four-layer PCB measures 29.10 × 28.80 mm. All 74 planned placements have 3D models. Battery pulse limits, loaded enclosure fit and radio performance still need bench evidence.

[KiCad 10 project](hardware/collar/rogi-collar.kicad_pro) · [Schematic PDF](docs/collar-hierarchy.pdf) · [Assembly STEP](mechanical/rogi-revb.step) · [Review BOM](docs/collar-bom.csv) · [Bring-up plan](docs/collar-review.md) · [Download repository](https://github.com/frankie-eight-days/rogi_collar/archive/refs/heads/main.zip)

## Inside the collar

![Rev B rear cup, populated board in a cup, and cap from the FreeCAD print models](mechanical/revb/enclosure.jpg)

The new [FreeCAD case](mechanical/revb/rogi-case.FCStd) is **Ø31.70 × 7.90 mm**. The [five-part print plate](mechanical/revb/rogi-fit-5m-pro.3mf) includes inert stand-ins for the PCB and loaded battery so the [height and joint](mechanical/revb/README.md) can be tested before ordering. The trial has no secure closure, seal or wearable attachment.

The STM32WLE5 sends fixes from the ZOE-M8Q over 915 MHz LoRa. A motion sensor and a digital microphone support event capture. Six exposed Tag-Connect pads provide programming access. A removable rechargeable LIR2032H candidate sits under the PCB. The strap carries a wire antenna soldered at TP401.

| View | What to inspect |
| --- | --- |
| [Component layout](docs/collar-placement.png) · [Top](docs/collar-top.png) · [Back](docs/collar-bottom.png) | RF path, GNSS clearance, acoustic port and programming access |
| [3D models and clearances](docs/models.md) · [Separate cell](mechanical/LIR2032H.step) | The unloaded STEP is 5.72 mm high. Check the loaded springs and seals against the 8 mm finished limit. |
| [Eight schematic sheets](docs/sheets/README.md) · [Manufacturer excerpts](docs/datasheet-excerpts/README.md) | Each sheet embeds an original datasheet crop. Every crop matched its pixels in the exported PDF. |
| [Electrical checks](docs/collar-review.md#verification) · [STM32 pins](hardware/collar/verification/stm32.csv) · [Copper](docs/collar-copper.png) | KiCad reported zero ERC and DRC violations, unrouted items or schematic differences under the saved rules. |

## How the strap changes the match

![Electric field of a simulated pulse traveling from the PCB along the antenna wire](em/revb/pulse.gif)

The [3D time-domain study](em/revb/README.md) compares four wire lengths on the routed PCB. In air, **92 mm** gave the lowest reflection at 915 MHz. Near the lossy test block, 82 mm looked better at the feed, but the block absorbed **83% of the accepted power**. Start long, measure the assembled pod and trim toward 87 mm before potting.

The [cross-section model](em/stack-b/README.md) puts the revised 0.15 mm feeds at 48.81–51.13 Ω on JLC04081H-3313. Five component changes move both radio ports closer to their targets in the [AC analysis](em/ac-b/README.md). Some harmonic rejection gets worse. The ceramic GNSS resonator is absent from the field model, so reception remains an open test.

[Modeled copper](em/revb/mesh.png) · [Launch fields](em/revb/launches.png) · [Wire sweep](em/revb/lengths.png) · [RF matching](em/ac-b/match.png) · [Harmonics](em/ac-b/harmonics.png) · [Simulation data](em/revb/results.csv)

## Power and protection

![Power margins, battery demand and fault simulations for Rev B](docs/power-rev-b.png)

Rev B uses the XB6166IS protector with a 1 kΩ input resistor and a TPS7A20 3.0 V regulator. The [power study](docs/power-rev-b.md) estimates **33.61 mAh over 16 hours** in the middle scenario. A difficult GPS start or an electrical fault can exceed the cell's documented tests even when total charge is adequate. Start with a current-limited battery simulator.

The [GPS switch-on study](docs/gnss-wake.md) found **2.653 V at the receiver** with a 3.0 V, 4 Ω source. That falls below 2.70 V even with TX off. A buck-boost would demand about 91 mA from the same weak source. The [regulator decision](docs/regulator-and-gnss.md) is open until the startup waveform and cell capability are established.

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
