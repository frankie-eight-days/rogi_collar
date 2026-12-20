# Removable coin-cell feasibility

**Pre-schematic dimensional study only.** The [routed Rev A board](collar-review.md) supersedes the positions in this study. The height table remains a tolerance estimate. The old placement coordinates, drawing, isolated study library and CAD bodies are reference material. No enclosure change has been approved.

![Top and underside study](coin-fit.png)

## Diameter and height

The MY-2032-12 solder lands span 25.10 mm, which rules out a 20 mm PCB. A sweep over 20–30 mm diameters in 0.10 mm steps, with 0–5 mm of rear offset in 0.01 mm steps, first fits the **underside only** at 28.3 mm. It checks the clip outline plus 0.20, tab copper setback 0.20, cell float 0.50 and clearance 0.25 to the 5 × 6 GPS window. This result applies to the assumed orientation and flat. The full trials use a 29.1 mm PCB with the holder 2.70 mm below center and a 31.6 mm exterior.

| CAD trial | Shell faces | PCB upper thickness | Loaded holder allowance | Top envelope | Gaps | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [MAX-M10S](../mechanical/coin-max.FCStd) | 1.44 | 0.90 | 4.05 | 2.80 | 0.31 | 9.50 |
| [MAX thin](../mechanical/coin-max_thin.FCStd) | 1.20 | 0.70 | 4.05 | 2.80 | 0.25 | 9.00 |
| [ZOE-M8Q](../mechanical/coin-zoe.FCStd) | 1.44 | 0.90 | 4.05 | 1.40 | 0.31 | 8.10 |

The 4.05 mm allowance adds 0.10 mm solder and 0.15 mm provisional deflection to the clip's 3.80 mm upper free height. The cell sits inside the clip. Loaded height and spring force remain unmeasured. The [JLC thickness tolerance](https://jlcpcb.com/capabilities/pcb-capabilities) adds 0.10 mm to nominal 0.80 or 0.60 mm. Check stiffness, actual stackup and impedance before considering a thinner board. The [compact receiver](coin-gnss.md) is discontinued. The original 8.0 mm thickness is unproven. The CAD shell bounds omit retention, seal, strain relief, strap mount and printing tolerances.

## What the studies establish

The [front placements](coin-placement.csv) include the GNSS lands, MCU lands and exposed pad, microphone port, six SWD contacts, guide holes and individual 0402 sites. Power, protection, switch, filters and clocks use provisional allocations. The 0402 count is a space budget. The clip and rear negative contact need sample verification. The [FreeCAD checks](../mechanical/coin-checks.json) found no intersecting solids in the assumed envelopes. A removable board is assumed for exchanging the cell. [Holder and assembly evidence](coin-holder.md) and [Amazon cell evidence](coin-retail.md) cover sourcing and unresolved peak current.

The [planar checks](coin-fit.json) give a minimum 0.22 mm front gap and 0.45 mm from assumed rear metal to the GPS window. A single row of 48 potential MCU via sites falls in the rear clip or insertion zone. With an assumed flush, insulated surface and 0.15 mm clearance from the actual rear lands, 41 sites are individually possible and a spaced subset has 21 sites. These are optional geometric exits only. Verify insulation, wear, grounding and the exposed pad. No RF routes, return plane, matching circuit or netlist have been validated. The wire pad moved from the earlier simulation. Re-evaluate with the actual feed and cell installed.

[Adventurer 5M Pro comparison plate](../mechanical/coin-sizes.3mf) contains inert 31.9 × 8.0, 31.6 × 9.0 and 31.6 × 9.5 mm gauges. Flash Studio estimated 27 min 11 s and 10.77 g generic PLA with a 0.4 mm nozzle. Nothing was sent to the printer. Compare by hand only.

Reproduce with the Shapely environment in [the earlier study](pcb-feasibility.md) for tools/coin_fit.py and tools/draw_coin.py. Use the [FreeCAD environment](../mechanical/README.md) for mechanical/build_coin.py and pass `--gauges` to mechanical/slice_plate.py for the comparison plate.
