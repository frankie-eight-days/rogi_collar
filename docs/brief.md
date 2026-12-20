# Pierogi's tracker

Confirmed in conversation on December 19, 2026. Pierogi weighs about 13–14 lb. His previous AirTag felt bulky. The goal is to see where he is **while he is outside**, then review the day's route at home, without depending on nearby phones.

## First field trial

1. With Pierogi still away, show a fresh, timestamped collar GPS fix on the Mac Mini over the home LoRa link. Start with about one update every five minutes. Show fix time and reception time separately, so a delayed point cannot look live.
2. Preserve the track through a deliberate radio outage and upload missing points once contact resumes. Backfill must not displace newer fixes. Keep a failed GPS fix distinct from a lost transmission.
3. Demonstrate one full outing between charges. Nightly charging is acceptable. Exact hours remain open. The expected roaming radius of roughly 500 m in a US suburb with mixed trees, buildings and open yards is a field-test target, not a coverage guarantee.
4. Prove fit, thermal behavior, weather protection, secure battery retention and breakaway operation off the animal before a supervised trial. Test RF at collar height and at several orientations with the battery and enclosure present.

## Boundaries

| Area | Decision |
| --- | --- |
| Collar | Finished tracker must fit the original [AirTag envelope](https://support.apple.com/en-us/111847), Ø31.9 × 8.0 mm. Measure mass as well. The original tag's 11 g is a reference only. A curved rectangular alternative would require revisiting the brief and measuring neck curvature. |
| Radio | US deployment. Bidirectional LoRa is desirable for a find request. No UWB. Verify operating band, modulation, airtime, power, antenna and applicable US requirements before transmission. |
| Home | An always-on Mac Mini with a USB-C LoRa base station hosts the local map and history. Do not require a cloud service or collar docking for fresh positions. |
| Sensors | Fit a motion-wake accelerometer and MEMS microphone in Rev A. Later work can identify runs, jumps, impacts, meows and hisses and temporarily increase sampling. An acoustic trigger does not identify a sound. Prefer event summaries over transmitting raw audio. |
| Storage | Verify spare MCU flash after firmware and model allocation. Add external SPI NOR if needed. Account for failed fixes, bursts, power loss and erase endurance. |
| Power | Minimize time awake. Audit regulator and charger quiescent current, divider paths, input states, pull-ups held low, internal pulls, leakage through powered-down devices and receiver listening. Charging method remains open, including USB-C or inductive charging. |
| Mechanics | FreeCAD and the Adventurer 5M Pro for printable housings and mounts. Buy mechanical hardware from Amazon US or McMaster-Carr. Retain an effective breakaway mechanism. |
| Fabrication | KiCad and JLCPCB PCBA with LCSC-coded parts. All board components should arrive assembled. |
| Programming | Six-pin Tag-Connect. The [current selection](strap-wire.md#flashing-and-recovery) uses the no-legs CTX cable for STM32 SWD. Budget the reusable cable and debugger once. |
| Cost | Target under $300 total for prototypes, with $400 as a possible stretch. Count both boards, minimum build quantities, programming hardware, batteries, antenna hardware, mechanical parts, shipping and taxes. No spending approved. |

## Later milestones

An on-demand find request is desirable. Establish acceptable command latency against receiver power before promising instantaneous response. Expand coverage with repeatable outdoor relay stations, weatherproof printed housings and magnetic mounting where authorized. A roughly two-week swap interval is a goal for remote relays only. Explore solar and multi-hop forwarding after measuring the direct link.

## Reference projects

The following files informed the local instructions. Paths are relative to `~/Documents/vibecoding/` on the original development Mac.

| Prior work | Reusable evidence |
| --- | --- |
| `mechKeyboard/.agents/skills/redraw-kicad-schematics/SKILL.md` | Functional symbol arrangement, plotted review and pin-set comparisons |
| `mechKeyboard/design/schematic-release-checklist.md` | Evidence for component, power, battery, firmware and manufacturing review |
| `mechKeyboard/design/layout-constraints.md` | Layer-pair plots, tiled copper balance, return paths and routing iteration checks |
| `mechKeyboard/electronics/check-stock.py` | Separate LCSC retail and JLC assembly inventory checks |
| `anthropic_hardware_test/docs/layout_principles.md` | Owner's criteria for placement, EMC, signal integrity and power integrity |
| `anthropic_hardware_test/hw/mainboard/LAYOUT_RULES.md` | Stackup-derived net classes, keepouts, stitching and thermal constraints |
| `anthropic_hardware_test/kb/datasheets/index.md` | Datasheet evidence organized by part and source page |
