# Collar wire and programming access

**Rev A update.** Use the [board and review](collar-review.md) for actual placement. J801 is rotated on the routed board. Pin numbers and functions below still apply, while the illustrated directions, distances and CAD are specific to the earlier trial.

**Bench proposal, December 19, 2026.** Put the US 915 MHz radiator inside the strap, keeping the rigid pod Ø31.60 × 7.92 mm in the study. This explicitly extends the antenna beyond the original all-inclusive AirTag envelope. The proposal needs an uninterrupted strap section on one side of the release. The old CAD, lid and print plate have no wire pass-through. No wearable design is released.

![Strap antenna and SWD pad study](strap-fit.png)

## What fits now

The [placement test](../tools/strap_fit.py) keeps the 29.10 mm board, battery bore, GPS antenna and flats from the [original study](pcb-feasibility.md). Move MAX-M10S 1.60 mm toward the lower flat, to (−6.95, 0.25). Its body allowance, keepout, lands and stencil combined clear the GPS exclusion by 0.90 mm, the proposed feed area by 1.35 mm, and the nearest cup feature by 0.40 mm in plan. That resolves the previous antenna overlap under these assumptions. The microphone shift from the earlier study is retained.

The original through-board 10 × 10 mm exclusion disappears. A trial 4 × 5.8 mm region near the lower edge provides space for a solder pad and feed transition. Its 23.2 mm² footprint overlaps 20.3 mm² of the former exclusion. A 4 × 7 mm top-side courtyard accommodates the rotated six-pin Tag-Connect. The feed reservation covers only the wire attachment and transition. Allow for the PA match, switch, filter, short controlled-impedance feed, tuning components, ground and probe access. Existing MCU support blocks still need relocation. Check effective return current paths, antenna-to-GPS isolation, full routing, assembly limits and lid clearances in the next iteration. See [measured gaps](strap-fit.json).

## Antenna

Use a single flexible, insulated stranded conductor connected to the antenna output after the radio's RF network. The opposite end is insulated and electrically open. The circuit board ground supplies the return. The [TI antenna guide, pp. 13–15](https://www.ti.com/lit/an/swra046a/swra046a.pdf#page=13) describes monopoles and ground dependence. Preserve the separate GNSS antenna. In the [US 902–928 MHz band](https://www.law.cornell.edu/cfr/text/47/15.247), 915 MHz is a useful test center. Confirm the compliant operating mode, channels, emissions and exposure before field use.

Free-space quarter wavelength is 299,792,458 / (4 × 915,000,000) = 81.91 mm. The tiny counterpoise, bending, wire jacket, sleeve, moisture, nearby metal and body all influence tuning. For bench trials start long and compare lengths from the feed to the insulated tip. A good impedance match can still dissipate energy in tissue.

| NEC2++ variant at 915 MHz | 82 mm S11 | 95 mm S11 | 100 mm S11 | 105 mm S11 |
| --- | ---: | ---: | ---: | ---: |
| Straight in air | −0.9 dB | −4.8 dB | −10.5 dB | −11.0 dB |
| Curved in air, assumed 45 mm radius | −0.7 dB | −3.7 dB | −9.1 dB | −17.9 dB |
| Straight above lossy plane, 2 mm case gap | −3.0 dB | −14.0 dB | −8.3 dB | −4.8 dB |
| Straight above lossy plane, 8 mm case gap | −1.2 dB | −7.9 dB | −22.5 dB | −8.0 dB |
| Straight in air, finer grid | −1.1 dB | −6.3 dB | −14.1 dB | −9.4 dB |

More negative S11 means less reflection. The best sampled lengths across these five cases span **95–105 mm**. Plan a removable 110 mm test piece if the actual strap permits. Compare a shorter sample too. Tune the assembled, curved and covered antenna with an RF network analyzer and verify packet delivery at collar height. Repeat with moisture and near a body surrogate. Do not cut a production wire on this evidence.

[Solver](../em/strap_wire.py) · [80 frequency and geometry samples](../em/strap_wire.json) · [environment](../em/README.md). The 50 Ω port at (−3.5, −12.45) drives a 0.125 mm radius perfect conductor over a restored wire-grid ground with a floating battery cage. The first 4 mm are straight. The numerical model compares curvature in air and flat loading separately. The planar half-space uses relative permittivity 40 and conductivity 0.9 S/m. It is not a feline anatomical model. No dielectric board, jacket, adhesive, real GNSS chip, installed matching components or cable is modeled. Maximum singular value reached 1.000008 and maximum absolute reciprocity discrepancy was 0.00271. Grid refinement moved the sampled best length by 5 mm. Use the sweep for test planning only. No gain, safe input level, 500 m coverage or superiority to the commercial chip has been established.

## Enclosure and collar

- Place the exit along the strap axis. Use a smooth, rounded passage and compliant strain relief gripping the insulated jacket. Carry pull and flex loads into the case, away from the solder joint. Keep the first bend beyond the rigid solder-wicked section.
- Hold the full wire in a closed, flexible sleeve on the outward face. Enclose the free tip independently. Avoid any exposed wire, loops, tensioned reinforcement, or cable crossing the quick release, adjustment slider or metal hardware. Never cut or weaken load-bearing webbing. Preserve the [quick-release function](https://www.cats.org.uk/help-and-advice/caring-for-your-cat/choosing-a-cat-collar/).
- Hot glue can hold a temporary bench mock-up. For a wearable trial, evaluate a compliant electronics-compatible sealant at the exit, with mechanical retention and material compatibility verified. Keep adhesive away from the battery and vent, acoustic port, RF tuning parts and debug pads. Test flex, pull, moisture, temperature and breakaway operation off-animal before considering wear.
- Direct solder attachment after SMT adds one manual wire operation plus enclosure assembly. A turnkey alternative would need an assembler-approved wire process or a fitted connector with a manually mated harness. Neither is quoted.

## Flashing and recovery

Use a **six-pin Tag-Connect TC2030, no legs** on the outward face. Flash the supported board before attaching the strap and installing it in the enclosure. The [TC2030-CTX-NL-STDC14 cable](https://www.tag-connect.com/product/tc2030-ctx-nl-stdc14-for-use-with-stm32-processors-with-stlink-v3) plugs directly into the STLINK-V3MINIE's STDC14 port. The vendor listed the cable at $43 on December 19, 2026. Count the cable and probe once as tools. Use the same interface on the gateway if it uses the STM32. Mark the board position DNL and exclude it from fitted BOM and pick-and-place exports. It needs no soldered header.

### Target pinout

The [CTX target pin table](https://www.tag-connect.com/wp-content/uploads/bsk-pdf-manager/TC2030-CTX_1.pdf), [STM32WLE5CCU6 DS13105 Rev 12, table 20](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=53) and [STLINK-V3MINIE UM2910 Rev 5, table 4](https://www.st.com/resource/en/user_manual/dm00813040-.pdf#page=11) define the signal mapping. Positions below are viewed from above the **board** in the rotated study. The probe's mating face is mirrored.

| TC2030 | Shown at | Target | STDC14 signal pin |
| ---: | --- | --- | --- |
| 1 | Bottom right | VTref senses MCU VDD | 3 |
| 2 | Bottom left | PA13 / SWDIO, UFQFPN48 pin 36 | 4 |
| 3 | Middle right | NRST, pin 18 | 12 |
| 4 | Middle left | PA14 / SWCLK, pin 42 | 6 |
| 5 | Top right | GND | Ground return, pins 5 and 7 on probe |
| 6 | Top left | PB3 / TRACESWO, pin 1 | 8 |

Reserve PB3 for optional trace when allocating microphone, memory and other peripherals. SWD flashing and recovery need no trace output. Check cable continuity and keying before first power. With the cell disconnected, power the board from its intended input using a current-limited supply. Pin 1 senses the running I/O rail. Never apply raw battery voltage or USB power to it. Use [STM32CubeProgrammer](https://dev.st.com/stm32cube-docs/prog/2.24.0/en/docs/markup/CubeProg_UserManual/Main_window.html) to read the chip ID, program, verify, reset and test connect-under-reset. Check normal boot and sleep current with the plug removed.

### Footprint and access check

- **Library candidates.** The installed KiCad symbol `Connector:Conn_ARM_SWD_TagConnect_TC2030-NL` inherits the six CTX signals in the order above and specifies `Connector:Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical`. The IDC name describes the shared mechanical footprint. Use the CTX-STDC14 cable for this debugger.
- **Dimensions.** [Tag-Connect Rev B, sheets 1–3](https://www.tag-connect.com/wp-content/uploads/bsk-pdf-manager/2019/12/TC2030-IDC-NL-Datasheet-Rev-B.pdf) matches the library's Ø0.7874 mm exposed copper on 1.27 mm pitch and three Ø0.9906 mm unplated through holes. The drawing specifies ±0.076 mm for both diameters. Keep paste, silkscreen and adhesive off the contacts. Check finished hole tolerance and use a flat gold finish.
- **Placement.** Center at (1.95, −8.65) mm, rotated 90° counterclockwise in the outward view with +Y up. Pin 1 is lower right, with one guide below the pair of bottom contacts. The paired guides are above the top row. The [coordinate file](strap-fit.json) lists all nine centers and the central exclusion. The 4 × 7 mm courtyard clears the board cut by 1.30 mm. The nearest guide-hole edge clears the modeled rear receiver and microphone by at least 2.00 mm.
- **Routing.** Keep tracks and vias out of the shaded central rectangle on the front layer. Keep unrelated tracks and signals at least 0.508 mm from each contact. The installed footprint blocks vias and pours there but allows tracks. Add a front-layer track exclusion in KiCad and inspect the plot. Six straight 0.10 mm trial traces exiting left and right to the courtyard edge clear other contacts by at least 0.887 mm and guide holes by 0.724 mm. This only checks the first segment of each net.
- **Plug access.** Using the Rev B no-legs drawing as a mechanical proxy, a centered 6.096 × 9.906 mm rectangle enclosing the wider housing clears the feed reservation by 0.402 mm and top blocks by 0.452 mm. Its projection extends 0.153 mm beyond the lower flat. Support the 0.80 mm board around the contact area with an opening beneath the guide pins. Do not press against components or the cell. No retaining clip or in-case access is assumed.
- **Still open.** This is a planar study. The earlier FreeCAD rear probe reservation is obsolete. Verify a disposable KiCad placement, rendered pad numbering, keepouts, netlist, drill and paste plots, then check the real cable, support jig, wire, seal and tolerances. The earlier wire EM model does not include the new drill holes or routed debug nets.

## Reproduce

From the project root, use the Shapely environment from the board study, librsvg and the PyNEC environment from the simulation study.

```sh
env PYTHONPATH=/Applications/FreeCAD.app/Contents/Resources/lib/python3.11/site-packages /opt/homebrew/bin/python3.11 -B tools/strap_fit.py
/private/tmp/rogi-em/bin/python -B em/strap_wire.py
```
