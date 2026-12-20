# Rogi station G · Assembly views

[FreeCAD](../../../mechanical/home/rogi-home.FCStd) · [Assembly STEP](../../../mechanical/home/rogi-home.step) · [Mechanical details](../mechanical.md) · [Antenna kit](../antenna.md) · [Schematic](../schematic.pdf)

These Blender renders show the draft geometry. The same 38 × 54 mm board serves the USB gateway and the outdoor relay. The cream lid has a shaded weather inlet, two light pipes and a recessed cat emblem. The green RX indication illustrates a received packet.

![Assembled station with a 170 mm vertical whip and down-facing entries](station.jpg)

## On a pole

![Rogi Home on a 76.2 mm pole, showing the overall height and the two ties](pole-pair.png)

[Full whip](pole-full.jpg) · [Front detail](pole.jpg) · [Reverse angle](pole-side.jpg) · [Mounted FreeCAD assembly](../../../mechanical/home/rogi-home-mounted.FCStd)

![Rear cutaway with a central row of four magnets, two curved rails and two ties](saddle.jpg)

The rear cutaway hides the pole and reveals four Ø12 mm magnets beneath a continuous center strip. The two keyed rails follow the 38.1 mm pole radius. Two independent ties pass through the tray 72 mm apart. The front and open views show the station before the pole rails are fitted. See the [section drawing](../../../mechanical/home/pole-section.svg), [mount STEP](../../../mechanical/home/rogi-home-mount.step) and [physical checks](../mechanical.md#pole-mount).

## Inside the enclosure

The E77 radio sits in the upper left. Its short black coax leads to the roof. The white headers accept [JST SH 1.0 mm plugs](../connectors.md). The board sits on an insulating deck above a removable protected battery.

[![Rev G base station with the lid off. Callouts identify the LoRa module, antenna, battery, charger, regulator, power monitor, fuel gauge, weather sensors, flash, USB bridge, ports and test points.](open-callouts.png)](open-callouts.png)

[Original render](open.jpg) · [Editable callouts](open-callouts.svg)

The exploded view moves the battery out to the left and separates the lid, carrier and deck vertically. The harnesses and whip are omitted here for clarity. The [mechanical assembly notes](../mechanical.md) describe the actual installation order.

![Exploded assembly with lid, board, printed deck, battery and tray](exploded.jpg)

## Populated board

This view uses the routed KiCad board, solder mask, silkscreen and front copper. All 84 fitted package models are present. The six bare gold pads are the Tag-Connect programming interface. [Model placement and supplier records](models.md)

![Routed PCB with the E77, USB-C, solar and pack inputs and service pads](board.jpg)

[Rev F and G at the same scale](placement.png) · [Probe locations](probes.png) · [Connector orientation](connectors.png)

J2 moved 0.14 mm toward the interior for programming clearance. C25 is the local bypass beside USB protection device D2. Both main serial traces stay on the component side. C26 sits beside translator U4 to provide a nearby return between the planes for the test branches. Confirm filling and capping of the four thermal vias under charger U5 before assembly.

## Antenna hardware

[Amazon US candidate](https://www.amazon.com/dp/B0DPSB5F8R) · [Pigtail](pigtail.jpg) · [Roof section](bulkhead.jpg) · [Installed cable](cable.jpg) · [Dimension and fit checks](../antenna.md)

![Three annotated views of the microcoax, SMA bulkhead and whip](antenna-guide.png)

## Solar top-up

Place the optional panel in sunlight and the station in shade. The solar entry expects a regulated 5 V supply. The rectangular panel, cable, battery and antenna represent fit assumptions. Check the actual parts before printing a production batch.

![Relay and separate photovoltaic panel with a cable drip loop](solar.jpg)

## Rebuild the images

From the repository root, run [tools/render/home_e.sh](../../../tools/render/home_e.sh) with FreeCAD's Python modules, Blender 5.2, KiCad 10 CLI and librsvg installed. Supply `FREECAD_PYTHON` and `BLENDER` when the script's default executable locations differ. For a single image, pass a mode such as `open`, `exploded`, `pole`, `pole_full` or `pole_side`. The standalone PCB view uses KiCad and Blender. The two stand-alone RF illustrations, `lead` and `stack`, need only Blender. The [annotation overlay](antenna-guide.svg) uses the generated photos in this directory.

To regenerate the [illustrated review](../review.pdf), [connector guide](connectors.png) and [same-scale placement comparison](placement.png), run `python3 -B tools/home/review_pdf.py` with Pillow, ReportLab and Poppler installed. The comparison uses the saved KiCad renders of [Rev F](board-f.png) and [Rev G](../board.png) at the same scale.
