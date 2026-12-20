# Rogi Collar

Read [the project brief](docs/brief.md) before making engineering decisions.
[The first parts screen](docs/parts.md) contains candidates, not approved parts.
Keep decisions, assumptions, calculations and unresolved questions separate.
Preserve the user's most recent instructions if they differ from these notes.

## What success means

- Pierogi's **current** GPS fix reaches the home Mac Mini via LoRa and a USB-C base station while he is still away. A trip log uploaded after he returns is only the backup.
- Fit the **finished tracker** inside a 31.9 mm diameter × 8.0 mm envelope. Count the enclosure, seals, battery, wiring, PCB, component heights and mounting protrusions. Preserve breakaway operation. Report fit problems instead of silently changing the shape or size.
- Revision A includes the accelerometer **and** MEMS microphone. Classification can follow. No UWB. Nightly charging is fine.
- Use **six-pin Tag-Connect** for programming. The [collar study](docs/strap-wire.md#flashing-and-recovery) selects the no-legs TC2030 with the ARM CTX pinout. Reserve the plug approach and rear guide-pin clearance. Enforce the vendor's top-layer routing keepout separately in KiCad.
- Aim below $300 for the complete prototype effort. Show the all-in total and discuss any stretch toward $400 before spending. Research never implies permission to buy, order a build, or publish tracking data.

## Toolchain and sourcing

- Use KiCad for electronics and FreeCAD for mechanical design. All custom enclosure parts must print on a Flashforge Adventurer 5M Pro. Source other mechanical items from Amazon US or McMaster-Carr.
- Use the installed Konnect workflow for KiCad edits. Never hand-edit native KiCad files or library tables. Check the correct project, active toolsets, saved state and tool coverage. Use KiCad exports, reports and rendered plots for verification. Keep libraries project-relative.
- Specify turnkey JLCPCB assembly. Identify the exact manufacturer suffix, package, LCSC C-number, assembly tier, special process, price break, stock and check date for each fitted part. Prefer Basic parts when technically equivalent. Verify orderable JLC quantity separately from LCSC retail inventory. Include attrition, minimums, extended fees, X-ray, setup, shipping and taxes. Flag any hand assembly or special sourcing explicitly.
- Compare symbols and land patterns to manufacturer drawings, including pin 1, exposed pads, NCs, polarity, paste, connector mating direction and microphone port. Retain datasheet revision and page references for electrical and layout decisions.

## Drawing standard

- Use the installed `redraw-kicad-schematics` and `review-schematic-release` skills. Make the root a navigable system diagram with actual child sheets, interface pins on facing edges, power across the top and readable data paths below. Use buses for parallel signals and index omitted shared controls.
- Give each sheet one purpose and a clear title. Draw source to load left to right, supply up, ground down. Group IC pins by function. Wire bypasses, pull networks, bootstrap capacitors, sensing, feedback and compensation where they act. Avoid disconnected groups of labels for local circuits.
- Align symbols and fields. Keep branches short, mark junctions clearly, avoid ambiguous crossings and keep notes clear of wiring and margins. Annotate thresholds, active levels, defaults and provisional values.
- Embed original full-resolution manufacturer crops in each sheet and cite the source revision and page. Preserve the original pixels and colors. Never trace or retype the artwork. Run `python3 -B tools/check_excerpts.py` on the exported PDF.
- Plot the complete hierarchy. Inspect every page at fit-to-page and zoom into dense regions. Trace normal, disabled and fault paths. Fix collisions and replot. Compare connected sets of physical (reference, pin) pairs across redraws, explain intentional changes and check ERC exclusions.

## Board standard

- Start with the enclosure, connector access, radio clearances and actual orderable fab stackup. Derive net classes, layer roles, widths, gaps and via rules from that stackup, current, impedance and component guidance. Previous projects' layer counts and density targets are examples only.
- Aim for compact functional groups, aligned passives, consistent orientations, clean routing and legible silk. Preserve assembly, programming and probe access. Place ESD at entries, bypasses at supply pins and inductors at switch pins. Minimize hot loops and switching copper. Protect sensitive analog and GNSS paths.
- Route and lock RF, clocks, differential pairs and critical power paths deliberately. Limit any autorouter trial to lower-risk nets in a separate copy. Compare locked geometry, return paths, vias and connectivity after import.
- Use continuous ground references, deliberate power zones and grounded outer pours with stitching. Give layer transitions a nearby return. Remove isolated copper, slivers and bottlenecks. Respect the actual antenna's ground and exclusion rules on every layer. Avoid unintended via-in-pad.
- Refill zones before checks. Plot opposing layers at the same scale and measure copper coverage globally **and locally** over the drilled and milled substrate. Scale the analysis grid to this board. Preserve antenna fields and return continuity when balancing. Check actual voltage drop, loop geometry, impedance and thermal margins where relevant.

## Before release

- Review reset and sleep defaults, every pull-up's DC path, unpowered interfaces, wake sources, GNSS backup, peak radio load, charging and pack protection. Budget acquisition retries and event bursts. Verify memory after firmware, model, log metadata and wear allowance.
- Check populated CAD against enclosure tolerances, battery expansion, cable bend, acoustic vent, antenna environment, service access and collar release. Verify a print and fit separately from CAD.
- Recheck ERC, DRC after refill, schematic parity, zero unrouted connections, exceptions, Gerbers, drilled profile, paste, BOM/CPL rotations and JLC assembly preview. Report evidence and remaining risks by revision. Keep bench-only claims open until measured.
- Keep home coordinates, actual routes, audio, device secrets and credentials out of git. Use synthetic telemetry in examples.

## Prior work on this Mac

The keyboard project contains the drawing workflow, release checklist and local copper-density method. The speaker project records the owner's layout principles and quantitative checks. See [the source index](docs/brief.md#reference-projects) for the on-disk locations. This guide is self-contained when those checkouts are absent.
