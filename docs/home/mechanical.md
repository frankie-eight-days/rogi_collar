# Rogi station · Mechanical draft G

[Mounted FreeCAD view](../../mechanical/home/rogi-home-mounted.FCStd) · [FreeCAD assembly](../../mechanical/home/rogi-home.FCStd) · [Complete STEP](../../mechanical/home/rogi-home.step) · [Populated 38 × 54 mm board](../../mechanical/home/rogi-home-pcba.step) · [Antenna and cable](antenna.md)

![Open station with its radio, coax, battery and solar leads](views/open.jpg)

[Closed station](views/station.jpg) · [Exploded assembly](views/exploded.jpg) · [SMA and cable](views/antenna-guide.png) · [With solar panel](views/solar.jpg)

The housing is 68 mm narrower than Rev D. The tray measures **66 × 93 × 43 mm with the front installed**. Allow **69.4 × 102 × 49.4 mm** for the drip edge, two tether ears and the weather hood. The pole rails add 8.97 mm at the back, bringing overall depth to **58.37 mm** before straps, pole and wiring. The vertical whip takes the installed height to about 268 mm before the cable loop. The separate solar panel can face the sun while the white cover, battery and sensors stay in shade.

The board stays 11 mm from the left and 36 mm below the top of the tray. The Rev G deck follows J2 by 0.14 mm toward the USB end. The new back keeps the deck, battery bay, fasteners, sensors, hood and USB opening in place. Print the revised tray and smaller keepers together. The old two-column magnet pattern and retainers are incompatible. The hood sits over the two sensors at upper left. With the lid off and loose cables removed, a 1.6 mm probe can approach each of the [twelve test points](layout.md#probe-access) from above. The model allows 2.5 mm for tails under the board. Check any added header against the closed lid separately.

In FreeCAD, switch off **Removable front cover and optics** to see the electronics. Switch on **External solar study** to see the separate panel. The STEP contains the station and solar study. Both FreeCAD files include a **Pole and two cable ties** group. The mounted file opens with that group visible and the optional panel leads hidden. The shapes are generated from [the dimensions](../../mechanical/home/interfaces.json) and [FreeCAD build script](../../mechanical/home/build.py).

## Pole mount

[Mounted FreeCAD assembly](../../mechanical/home/rogi-home-mounted.FCStd) · [Mount STEP](../../mechanical/home/rogi-home-mount.step) · [Tray STL](../../mechanical/home/tray.stl) · [Rail STL × 2](../../mechanical/home/saddle.stl) · [Keeper STL × 4](../../mechanical/home/keeper.stl)

![Station and whip on the reference pole with two black ties](views/pole-pair.png)

| Back with the pole hidden | Installed on the pole |
| --- | --- |
| ![Cutaway showing both rails, four discs and two ties](views/saddle.jpg) | ![The two locks face the same accessible side](views/pole-side.jpg) |

The center strip is transparent in the cutaway. The real tray keeps 0.8 mm of plastic over the four magnets. The two outer rails seat against a **76.2 mm outside diameter** pole. Verify the actual diameter and whether the pole attracts a magnet before making parts. The drawing uses the existing three-inch reference pole.

![FreeCAD sections across the magnet and the lower strap](../../mechanical/home/pole-section.svg)

1. **Fit the curved back.** Print two identical rails on end. Turn the second 180° in the plane of the back. Dry-fit their keys in the two rear slots and check that both R38.1 faces seat together. The keys are 5 × 1.4 mm in section, with 0.25 mm clearance per side and underneath, and 0.30 mm at each end. Bond them with a material-compatible adhesive, keeping the shoulders flush and both tunnels clear. Let the joint cure before loading. A flat-surface trial can omit the rails.
2. **Fit the magnets.** Use the center row described below. The magnets can assist alignment on magnetic steel. Each disc center is nominally 1.0 mm from the model pole, including 0.2 mm of center relief. Paint, coating, warpage and radius error affect that gap. No holding force has been measured.
3. **Thread both ties.** The tray carries the ties independently of the bonded rails. Feed them sideways before seating the case. Each 6.0 × 2.2 mm tunnel has 1.1 mm exit radii and stays outside the battery bay. The centers are 10.2 and 82.2 mm from the USB end. The straight passages leave 2.0 mm of outer skin and a 1.2 mm roof. A minimum 1.7 mm web separates the rail sockets from the tie slots.
4. **Check retention.** The closed centerline is 270.1 mm per tie. Trial two 350 × 4.8 × 1.3 mm outdoor ties and check the actual heads and tips. Seat both rails, tighten evenly with the locks accessible on the side and trim the tails flush. Fit an independent tether through the ears. Test for sliding, rotation, loosening and rail movement after wet and warm cycles. Check whip performance beside the actual pole. Keep the cover, antenna, cable exits and weather hood accessible.

The [14-solid STEP](../../mechanical/home/rogi-home-mount.step) isolates the shell, rails, retainers, magnets, two bands with lock envelopes and reference pole. The [station STEP](../../mechanical/home/rogi-home.step) includes the electronics and both rails. The full assembly with the pole is in the mounted FreeCAD document.

## Air and water

![Bottom connector openings and dimensions, viewed from the underside](../../mechanical/home/ports.svg)

- **Mount vertically, antenna up.** A 3 mm overlapping skirt and 0.35 mm side clearance shield the joint. The printed hood bonds over the small front window with its mouth down. Its hollow well brings shaded air to the SHT40 and barometer. Keep the pressure port and humidity membrane free of adhesive or coating. Leave room under the housing for air and for the USB and solar cables to turn downward.
- **Keep the electronics dry.** The upward-facing SMA uses an inside shoulder, 2.4 mm wall, external gasket, washer and nut. Prefer a replaceable seal. For extra protection, use a small amount of electronics-safe neutral-cure RTV at the fixed joint. Keep the threads and connector faces clean. Seal the solar jacket, secure it against pullout and plug unused openings for a field build. A connector cap and positive cable clamp are still to be qualified. The enclosure has no ingress rating.
- **Validate outdoors.** Check the closed case for moisture and compare the weather readings against a shaded reference while charging and while transmitting. Separate the weather port from charger heat. Allow for condensation even when power is off.

## Assembly sequence

1. Check the inert gauges, ream the SMA bore to match the supplied part and hand-tap the 2.05 mm blind screw pilots M2.5 × 0.45. Check each screw against the actual depth. The modeled screw heads are 5.06 mm across and 1.72 mm tall.
2. Insert the four Ø12 × 3 mm magnets from inside the bare tray. Their centers are 33 mm from the left, at 22.2, 38.2, 54.2 and 70.2 mm from the USB end. Seat and bond four Ø14.10 × 1.05 mm keepers in the Ø14.70 mm counterbores, keeping adhesive below the battery plane. The CAD checks both insertion paths and leaves a 1.30 mm web between recesses. Check retention, polarity, adhesive compatibility and cure before fitting the pack.
3. Install the protected battery behind the PCB, pass its lead through the upper deck notch, then screw down the deck. The [GlobTek BL3000F9031781S1PCNC drawing, pp. 3–5](https://www.globtek.com/pdf/manual-datasheets/BL3000F9031781S1PCNC.pdf#page=4) provides a 31 × 78 × 9.3 mm maximum envelope for a 3 Ah pack with a 10 kΩ thermistor. The deck leaves **3.3 mm** over this maximum. The study reserves 2.5 mm of that for growth. The stock Molex 51021 plug cannot mate to J4. Specify a pack with a suitably long JST SH three-pin lead or a verified, properly insulated adapter. Check positive, thermistor and negative in that order. Qualify the cell, protection and [charging limits](solar.md) before connecting a live battery.
4. Guide the USB receptacle into the bottom opening before lowering the board onto its four posts. Program at J2 with the cover off and the loose leads clear. The [TC2030 no-legs drawing, p. 2](https://www.tag-connect.com/wp-content/uploads/bsk-pdf-manager/2019/12/TC2030-IDC-NL-Datasheet-Rev-B.pdf#page=2) gives a 3.811 × 7.239 mm nose and a 6.096 × 9.906 mm body. The check reserves the larger body from 5 mm above the PCB and a 7.2 mm guide travel zone measured from the top. A 9.1 × 5.3 mm clearance slot in the insulating deck opens behind the guide pins. No rear clip is required. Program before connecting the coax or attaching the pack leads.
5. Check the [keyed JST SH connectors](connectors.md) while unpowered. Plug J4 into a qualified pack harness. Fit the lead to regulated 5 V solar at J3 if used. J5 is optional. The adapter body for a stock Molex pack still needs a physical fit trial.
6. Install the [bulkhead and whip](antenna.md) and lead the coax around the head of the board. The model uses a 100 mm free centerline and a 7 mm minimum bend radius. Confirm the seller’s length convention, bend rating, connector standard and actual thread engagement on a sample. Avoid pulling on the E77 socket.
7. Fit two clear ⅛-inch PMMA rods cut to 14.9 mm. The modeled tips are 0.56 mm above the LED package tops. The TX rod sits 0.42 mm toward RX to clear the radio. Verify brightness and light spill on a print. Fit and align the hood, seal around the rods and fit the cover. One dash marks RX and two mark TX. Check all wires for pinching before tightening the four lid screws.

## Programming clearance

The FreeCAD check matched all 84 component centers to the [KiCad placement table](placement.csv) and verified the 3 guide bores, 12 test holes and 4 mounting holes in the STEP export. The J1 shell center includes its 0.30 mm footprint offset. The measurements below are nominal CAD gaps with the cover removed.

| Measurement | Rev F | Rev G |
|---|---:|---:|
| Closest pair of part models | 0.110 mm (R31 and U1) | 0.310 mm (R31 and U1) |
| J2 center from the PCB top edge | 2.16 mm | 2.30 mm |
| Plug envelope to nearest component | 0.856 mm (C6) | 0.856 mm (C6) |
| Rear guide gauge to rounded slot | 0.322 mm | 0.322 mm |
| Guide gauge to pack with 2.5 mm growth | 2.00 mm | 2.00 mm |

The proximity test screened all 3,486 component pairs using their STEP bounding boxes and measured exact distances for pairs that could set the minimum. Confirm placement tolerance and solder clearance separately. Check the 8 × 4.2 mm guide envelope on the printed deck and verify the actual cable seats without pressing on adjacent parts. Confirm J2 copper clearance separately in the [electrical review](layout.md).

## Hand-installed hardware

| Item | Quantity | Fit requirement |
|---|---:|---|
| Stainless pan-head M2.5 × 6 | 4 | PCB to deck |
| Stainless pan-head M2.5 × 8 | 6 | Four lid screws and two deck screws |
| Outdoor cable ties | 2 | Nominal 350 × 4.8 × 1.3 mm on the modeled Ø76.2 mm pole. Check the tip and head before use. |
| Encapsulated Ø12 × 3 mm discs | 4 | Center row, bonded retainers and an independent tether |
| Clear Ø3.175 mm optical rod | 2 | 14.9 mm long in Ø3.45 mm bores |
| Power leads | As fitted | [JST SH plugs](connectors.md) for the battery and the solar input |
| 915 MHz whip and standard SMA female pigtail | 1 set | [Candidate kit, drawings and checks](antenna.md) |
| SMA gasket and solar grommet | 1 set | Check the barrel length and cable diameter on samples |
| Protected 1S pack with NTC | 1 | J4, 1 mm JST SH. Supplier connector adaptation remains open |
| Optional remote panel | 1 | [160 × 120 mm size reference](https://linksolar.net/products/3w-camera-solar-panel-3m-usb-dc5521). The draft shows a separate regulated 5 V output, 4 mm cord and a drip loop. Verify open-circuit voltage and current limiting at J3 |

Only the PCB components are included in the [assembly BOM](assembly.csv). The panel, pack, cables, gasket stock, tether, sealant and fasteners need separate sourcing. The pack and panel links are dimension references. The precise Amazon US or McMaster-Carr order list, installed charge protection and assembled cost remain open.

## Print and verify

[Single fit plate · twelve pieces](../../mechanical/home/rogi-home-5m-pro.3mf) · [Slice report](../../mechanical/home/plates.json)

This **PLA fit trial** fits the Adventurer 5M Pro with a 0.4 mm nozzle and textured PEI plate. The 0.20 mm profile uses four walls, no brim and no supports. Flash Studio reports no skipped parts or warnings. The tray, cover, deck, weather hood, two 62 mm rails, four magnet retainers and two inert gauges take an estimated 120.95 g and 3 h 32 min 29 s. Inspect the 5.5 mm key recess bridges and the bed adhesion of both upright rails. The slice bridges both 6 mm tunnel roofs across their short direction. Pass the actual ties through from both sides and inspect for sag before fitting electronics. Check the USB opening, screw fit, seal surfaces and rod bores on a print. Qualify the outdoor material and reslice with its own profile before deployment. No print has been sent.

The [FreeCAD run](../../mechanical/home/fit.json) checked all 84 placed part models, the enclosure, JST insertion corridors, USB overmould, programming access, cable routes and 2.5 mm of battery growth. None of [8,208 modeled checks](../../mechanical/home/fit-pairs.txt) found overlap above 0.0001 mm³. The 448 mount checks include the two bands, cylinder and a straight 5.4 × 1.8 mm feeding gauge. Intended contact, friction, printed tolerances and pulling a curved tip through are separate physical checks. Confirm cable bends, drip resistance and magnet strength on samples.

Regenerate from the repository root on the original Mac with FreeCAD 1.1 and Flash Studio installed. The second command reads the saved native assembly to generate the mount STEP and both cross sections. The final command creates a local 3MF.

```sh
env QT_QPA_PLATFORM=offscreen PYTHONPATH=/Applications/FreeCAD.app/Contents/Resources/lib /opt/homebrew/bin/python3.11 -B mechanical/home/build.py
env QT_QPA_PLATFORM=offscreen PYTHONPATH=/Applications/FreeCAD.app/Contents/Resources/lib /opt/homebrew/bin/python3.11 -B mechanical/home/pole_detail.py
python3 -B mechanical/home/ports.py
python3 -B mechanical/home/plates.py
```
