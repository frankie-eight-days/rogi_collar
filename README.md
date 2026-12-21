# Rogi Collar

[![Watch the Rogi film on YouTube — Pierogi wearing the GPS collar](docs/rogi-film.jpg)](https://youtu.be/0D34Dtca648)

**[▶ Watch on YouTube](https://youtu.be/0D34Dtca648)** · A little closer to home · 1:20 · [Download 1080p at 60 fps](https://github.com/frankie-eight-days/rogi_collar/releases/download/rogi-film-v1/Rogi-1080p60.mp4)

A GPS collar for Pierogi and a 915 MHz LoRa station for the Mac mini at home. **Both boards are bench prototypes.** The first field goal is a fresh location while he’s still out, about once every five minutes.

| Hardware | Schematics | Design files | Download STEP | Download FreeCAD |
| :--- | :--- | :--- | :--- | :--- |
| **[Collar · D1](#collar)** | **[8-sheet PDF](docs/collar-hierarchy.pdf)** | [KiCad](hardware/collar/rogi-collar.kicad_pro) · [PCB](hardware/collar/rogi-collar.kicad_pcb) | [Board][collar-step] · [With case][case-step] | [Fit assembly][case-fc] |
| **[Base station · G](#base-station)** | **[5-sheet PDF](docs/home/schematic.pdf)** | [KiCad](hardware/home/rogi-home.kicad_pro) · [PCB](hardware/home/rogi-home.kicad_pcb) | [Board][home-step] · [Station][station-step] | [Assembly][home-fc] |
| **[Pole mount](#pole-mount)** | [Sections](mechanical/home/pole-section.svg) | [Fit checks](mechanical/home/fit.json) | [Tray and pole][mount-step] | [Mounted station][mount-fc] |

**Jump to** [How it works](#how-it-works) · [Design reviews](#design-reviews) · [Build files](#build-files) · [How we built it with Astra](#how-we-built-it-with-astra)

**Print files** [Station and mount · 3MF][station-print] · [Collar fit gauges · 3MF][collar-print] · **[Download the complete project][full-zip]** for KiCad sheets, local libraries and models.

[![Pierogi with the tracker at his nape and a close-up identifying the radio, GPS, sensors, power and programming interface](docs/rev-d/pierogi-nape.png)](docs/rev-d/pierogi-nape.png)

*AI placement concept using Pierogi’s photos.* The ceramic GPS antenna sits on the board. The orange wire along the strap is the LoRa antenna. The [actual layout](docs/collar-placement.png) and the renders below show the engineering geometry.

## How it works

Pierogi’s AirTag depended on a nearby phone reporting a sighting. In a quiet backyard, the most recent dot could already be old. Rogi is designed to calculate a GPS fix on the collar and send it directly to our own receiver.

![Proposed radio path from the collar to the USB-C station and Mac mini, with optional outdoor relays](docs/system.svg)

The first test is the direct link. The Mac mini should record both the time of the fix and the time the packet arrived. If Pierogi moves out of range, the collar should save fixes for later. Relay firmware, backfill and the local map are planned work.

## Collar

[![Blender render of both faces of the Rev D board, showing the populated front and the empty battery clip](docs/rev-d/rogi-hero.jpg)](docs/rev-d/rogi-hero.jpg)

**29.10 × 28.80 mm · Four layers · 77 placements.** The ZOE-M8Q receiver supplies positions to the STM32WLE5, which also handles LoRa. Motion and sound can wake the processor between scheduled fixes. The [sleep audit](docs/rev-d/sleep.md) estimates 43–48 µA at idle with those triggers enabled. GPS acquisition and radio bursts still need to be measured.

The removable LIR2032H candidate goes under the board. The [inert FreeCAD trial](mechanical/revd/README.md) measures **Ø31.70 × 7.90 mm**. Loaded battery clearance, the seal, the acoustic vent, strap attachment and breakaway operation all need physical tests before wear.

[Rev D changes](docs/rev-d/README.md) · [Schematic tour](docs/sheets/README.md) · [Bring-up](docs/collar-review.md) · [BOM](docs/collar-bom.csv) · [Blender scene][collar-blend] · [Render method](docs/blender.md)

## Base station

[![Populated Rev G board in Blender with the E77, USB-C, power inputs and exposed test points](docs/home/views/board.jpg)](docs/home/views/board.jpg)

**38 × 54 mm · Four layers · 84 placements.** At home, USB-C supplies power and carries data to the Mac mini. The same board can serve as a field relay with a protected pack and optional regulated 5 V solar input. A 16 MiB flash chip provides space for local logs.

[![Open Rev G base station with callouts for the protected battery, radio, sensors, power circuits, flash, connectors and test points](docs/home/views/open-callouts.png)](docs/home/views/open-callouts.png)

[Illustrated assembly review](docs/home/review.pdf) · [Board layout](docs/home/layout.pdf) · [Exploded view](docs/home/views/exploded.jpg) · [Cables and pinouts](docs/home/connectors.md) · [Antenna](docs/home/antenna.md) · [Power estimates](docs/home/solar.md)

## Pole mount

| Rear cutaway | Installed on the reference pole |
| :---: | :---: |
| [![Back with the pole hidden, showing four centered magnets, curved rails and two zip ties](docs/home/views/saddle.jpg)](docs/home/views/saddle.jpg) | [![Station seated on a 76.2 mm pole with both zip ties fastened](docs/home/views/pole-side.jpg)](docs/home/views/pole-side.jpg) |

Two keyed rails follow the **76.2 mm outside diameter** of the reference pole. Four magnets sit in a single row under the center of the back. The cutaway reveals them through the 0.8 mm skin. Two zip ties pass through the tray itself, 72 mm apart, so the cover can come off without disturbing the mount.

[![Cross sections from the mounted FreeCAD model showing the pole radius, central magnet gap and zip tie channel](mechanical/home/pole-section.svg)](mechanical/home/pole-section.svg)

The [fit check](docs/home/mechanical.md#pole-mount) found no overlaps in 8,208 modeled checks. Measure the actual pole and test sliding, rotation, heat, water exposure and magnetic pull on a sample. Use both ties and an independent tether. The [print plate](mechanical/home/plates.json) is a twelve-piece PLA fit trial.

## Design reviews

**Collar · How close is the microphone data line to the GPS feed?** The copper gap grew from 0.110 to 0.440 mm. The first row below shows the routing change. The other rows show the sensor and crystal updates. Receiver performance still needs a test on the assembled collar.

| [Collar copper · C → D](em/revd/README.md) | [Station placement · F → G](docs/home/layout.md) |
| :--- | :--- |
| [![Microphone clearance, accelerometer pads and crystal routing](docs/rev-d/copper.png)](docs/rev-d/copper.png) | [![Rev F and G placement and routing changes](docs/home/views/placement.png)](docs/home/views/placement.png) [![USB-C pair, connector links and protection placement](docs/home/physics/usb.png)](docs/home/physics/usb.png) |

**Station · Where does the flash clock pass the radio?** Rev G moves the clock trace from 0.200 to 3.362 mm away from the projected antenna socket axis. The comparison models magnetic field per unit current. A receiver test will tell us whether that change helps in use.

[![Rev F and G simulated magnetic field maps near the antenna connector](docs/home/physics/clock-field.png)](docs/home/physics/clock-field.png)

[Electrical review PDF](docs/home/physics/review.pdf) · [Calculations and limitations](docs/home/physics/README.md) · [Download interactive layout][layout-html] · [GPS power transients](docs/power-c/README.md) · [Strap antenna study](em/revd/README.md)

## Build files

**Prototype review only.** The [joint quote from 20 December 2026](docs/home/jlcpcb/README.md#joint-cost) lists **US$747.03** for fabrication and assembly of five collars and five stations, before freight, rail removal, import charges and tax. That already exceeds the $300 project target. No purchase or production approval has been made.

| Assembly | Fabrication and placement | Open checks |
| :--- | :--- | :--- |
| [Five individual collars](hardware/panel/jlcpcb/single/README.md) | [Gerbers](hardware/panel/jlcpcb/single/Rogi-D1-single-Gerbers.zip) · [BOM](hardware/panel/jlcpcb/single/Rogi-D1-single-BOM.csv) · **[Reviewed CPL](docs/panel/placement-review/Rogi-D1-review-CPL.csv)** · [Drawing](hardware/panel/jlcpcb/drawings/Rogi-D1-single-FAB.pdf) | [Antenna and RF switch proof](docs/panel/placement-review/README.md). Fill and copper-cap all 175 plated Ø0.20 mm vias per board. |
| [Five base stations](docs/home/handoff.md) | [Gerbers](docs/home/jlcpcb/Rogi-Home-G-Gerbers.zip) · [BOM](docs/home/jlcpcb/Rogi-Home-G-BOM.csv) · **[CPL r2](docs/home/jlcpcb/Rogi-Home-G-CPL-r2.csv)** · [Pin-one guide](docs/home/jlcpcb/pin-one.svg) | [USB-C origin and placement proof](docs/home/jlcpcb/README.md#review-before-production). Fill and copper-cap the four charger pad vias. |

Use the placement files linked above. Both original CPLs were superseded during assembly review. The [six-up panel](docs/panel/README.md) is a separate option for later runs. Start bench testing with a current-limited supply and a battery simulator. Check pack protection, pulse loads, oscillator drift, acoustic triggering and installed RF performance before field trials.

## How we built it with Astra

I vibe-coded Rogi with Astra. I brought the problem, Pierogi’s photos, the size of an AirTag and a lot of feedback. Astra turned those conversations into KiCad schematics and routed boards, FreeCAD enclosures, Blender renders and scripts that check the designs.

The review images helped me decide what to change. For example, the [first radio layout](docs/home/physics/README.md#flash-clock-and-radio) put a clock trace close to the antenna connector. We could change the route, run the same calculation again and compare the two pictures above. The next evidence has to come from real boards.

[Project brief](docs/brief.md) · [Mechanical source](mechanical/home/build.py) · [Radio analysis](em/revd/README.md) · [Station checks](tools/home/physics/) · [Back to top](#rogi-collar)

[collar-step]: https://github.com/frankie-eight-days/rogi_collar/raw/refs/heads/main/mechanical/rogi-revd.step
[case-step]: https://github.com/frankie-eight-days/rogi_collar/raw/refs/heads/main/mechanical/revd/rogi-case.step
[case-fc]: https://github.com/frankie-eight-days/rogi_collar/raw/refs/heads/main/mechanical/revd/rogi-case.FCStd
[home-step]: https://github.com/frankie-eight-days/rogi_collar/raw/refs/heads/main/mechanical/home/rogi-home-pcba.step
[station-step]: https://github.com/frankie-eight-days/rogi_collar/raw/refs/heads/main/mechanical/home/rogi-home.step
[home-fc]: https://github.com/frankie-eight-days/rogi_collar/raw/refs/heads/main/mechanical/home/rogi-home.FCStd
[mount-step]: https://github.com/frankie-eight-days/rogi_collar/raw/refs/heads/main/mechanical/home/rogi-home-mount.step
[mount-fc]: https://github.com/frankie-eight-days/rogi_collar/raw/refs/heads/main/mechanical/home/rogi-home-mounted.FCStd
[station-print]: https://github.com/frankie-eight-days/rogi_collar/raw/refs/heads/main/mechanical/home/rogi-home-5m-pro.3mf
[collar-print]: https://github.com/frankie-eight-days/rogi_collar/raw/refs/heads/main/mechanical/revc/rogi-fit-5m-pro.3mf
[collar-blend]: https://github.com/frankie-eight-days/rogi_collar/raw/refs/heads/main/mechanical/rogi-revd.blend
[layout-html]: https://github.com/frankie-eight-days/rogi_collar/raw/refs/heads/main/docs/home/layout.html
[full-zip]: https://github.com/frankie-eight-days/rogi_collar/archive/refs/heads/main.zip
