# Rogi station · Mechanical draft F

[Mounted FreeCAD view](../../mechanical/home/rogi-home-mounted.FCStd) · [FreeCAD assembly](../../mechanical/home/rogi-home.FCStd) · [Complete STEP](../../mechanical/home/rogi-home.step) · [Populated 38 × 54 mm board](../../mechanical/home/rogi-home-pcba.step) · [Antenna and cable](antenna.md)

![Open station with its radio, coax, battery and solar leads](views/open.jpg)

[Closed station](views/station.jpg) · [Exploded assembly](views/exploded.jpg) · [SMA and cable](views/antenna-guide.png) · [With solar panel](views/solar.jpg)

The housing is 68 mm narrower than Rev D. The tray measures **66 × 93 × 43 mm with the front installed**. Allow approximately **69.4 × 102 × 49.4 mm** for the drip edge, two tether ears and the weather hood. The vertical whip takes the installed height to about 268 mm before the cable loop. The separate solar panel can face the sun while the white cover, battery and sensors stay in shade.

The revised deck locates the board 11 mm from the left and 36 mm below the top of the tray. The mounting posts and sideways programming slot follow the new PCB. The hood sits over the two sensors at upper left. With the lid off and loose cables removed, a 1.6 mm probe can approach each of the [twelve test points](layout.md#probe-access) from above. The model allows 2.5 mm for tails under the board. Check any added header against the closed lid separately.

In FreeCAD, switch off **Removable front cover and optics** to see the electronics. Switch on **External solar study** to see the separate panel. The STEP contains the station and solar study. Both FreeCAD files include a **Pole and two cable ties** group. The mounted file opens with that group visible and the optional panel leads hidden. The shapes are generated from [the dimensions](../../mechanical/home/interfaces.json) and [FreeCAD build script](../../mechanical/home/build.py).

## Pole mount

![Mounted station with the entire whip and a close view of the ties](views/pole-pair.png)

[View both locks and the rear of the tray](views/pole-side.jpg) · [Open the mounted assembly](../../mechanical/home/rogi-home-mounted.FCStd)

Thread two ties sideways through the rear wall before putting the tray against the pole. Each tunnel has a **6.0 × 2.2 mm** clear section and 1.1 mm radiused exits. Measured from the USB end, the centers are **10.2 mm and 82.2 mm** up the tray. The mounting surface stays flat. The channels do not enter the battery bay or intersect the magnet pockets. There is 2.0 mm of material behind the straight part of each channel and 1.2 mm between its roof and the battery.

The fit study uses a **76.2 mm (3 in) outside diameter** cylinder tangent to the back. Each 4.8 × 1.3 mm band follows the exit radii and runs tangent to the pole. The two paths are 72 mm apart. Each closed path is 269.7 mm long. For this diameter, try 350 mm outdoor ties to leave about 80 mm for the lock and pulling the tip through. Check the dimensions of the actual strap and pole before cutting. The modeled head represents the outside dimensions only.

With the whip up, tighten the ties evenly, keep both locks accessible at the side and trim the tails flush. The lid, USB-C port, solar entry and weather hood remain accessible. Attach a separate tether through the top ears at an authorized mount. The flat back can rock on a round surface. Check for twisting, sliding and loosening on a sample, including after heat and wet exposure. Test the radio with the whip beside the actual pole.

The model includes four Ø12 × 3 mm magnets and their recessed retainers. They remain available for flat magnetic mounting. The pole fit assumes the ties carry the station. No magnetic holding force or strap load has been established.

## Air and water

![Bottom connector openings and dimensions, viewed from the underside](../../mechanical/home/ports.svg)

- **Mount vertically, antenna up.** A 3 mm overlapping skirt and 0.35 mm side clearance shield the joint. The printed hood bonds over the small front window with its mouth down. Its hollow well brings shaded air to the SHT40 and barometer. Keep the pressure port and humidity membrane free of adhesive or coating. Leave room under the housing for air and for the USB and solar cables to turn downward.
- **Keep the electronics dry.** The upward-facing SMA uses an inside shoulder, 2.4 mm wall, external gasket, washer and nut. Prefer a replaceable seal. For extra protection, use a small amount of electronics-safe neutral-cure RTV at the fixed joint. Keep the threads and connector faces clean. Seal the solar jacket, secure it against pullout and plug unused openings for a field build. A connector cap and positive cable clamp are still to be qualified. The enclosure has no ingress rating.
- **Validate outdoors.** Check the closed case for moisture and compare the weather readings against a shaded reference while charging and while transmitting. Separate the weather port from charger heat. Allow for condensation even when power is off.

## Assembly sequence

1. Check the inert gauges, ream the SMA bore to match the supplied part and hand-tap the 2.05 mm blind screw pilots M2.5 × 0.45. Check each screw against the actual depth. The modeled screw heads are 5.06 mm across and 1.72 mm tall.
2. Fit four Ø12 × 3 mm disc magnets from inside. Centers are 16.4 mm apart horizontally and 48 mm apart vertically. Insert the magnets and bond each captive keeper into its counterbore before the electronics go in. The CAD checks the vertical insertion path of both parts in the bare tray. The 0.8 mm printed back skin separates magnets from the mounting surface. Fit an independent safety tether to an authorized mount. Test slip and pull on the actual surface, especially on a round pole. Flat magnet spacing cannot establish holding force on a curved surface.
3. Install the protected battery behind the PCB, pass its lead through the upper deck notch, then screw down the deck. The [GlobTek BL3000F9031781S1PCNC drawing, pp. 3–5](https://www.globtek.com/pdf/manual-datasheets/BL3000F9031781S1PCNC.pdf#page=4) provides a 31 × 78 × 9.3 mm maximum envelope for a 3 Ah pack with a 10 kΩ thermistor. The deck leaves **3.3 mm** over this maximum. The study reserves 2.5 mm of that for growth. The stock Molex 51021 plug cannot mate to J4. Specify a pack with a suitably long JST SH three-pin lead or a verified, properly insulated adapter. Check positive, thermistor and negative in that order. Qualify the cell, protection and [charging limits](solar.md) before connecting a live battery.
4. Guide the USB receptacle into the bottom opening before lowering the board onto its four posts. Program at J2 with the cover off and the loose leads clear. The [TC2030 no-legs drawing, p. 2](https://www.tag-connect.com/wp-content/uploads/bsk-pdf-manager/2019/12/TC2030-IDC-NL-Datasheet-Rev-B.pdf#page=2) gives a 3.811 × 7.239 mm nose and a 6.096 × 9.906 mm body. The check reserves the larger body from 5 mm above the PCB and a 7.2 mm guide travel zone measured from the top. There is a clearance slot in the insulating deck. No rear clip is required.
5. Check the [keyed JST SH connectors](connectors.md) while unpowered. Plug J4 into a qualified pack harness. Fit the lead to regulated 5 V solar at J3 if used. J5 is optional. The adapter body for a stock Molex pack still needs a physical fit trial.
6. Install the [bulkhead and whip](antenna.md) and lead the coax around the head of the board. The model uses a 100 mm free centerline and a 7 mm minimum bend radius. Confirm the seller’s length convention, bend rating, connector standard and actual thread engagement on a sample. Avoid pulling on the E77 socket.
7. Fit two clear ⅛-inch PMMA rods cut to 14.9 mm. The modeled tips are 0.56 mm above the LED package tops. The TX rod sits 0.42 mm toward RX to clear the radio. Verify brightness and light spill on a print. Fit and align the hood, seal around the rods and fit the cover. One dash marks RX and two mark TX. Check all wires for pinching before tightening the four lid screws.

## Hand-installed hardware

| Item | Quantity | Fit requirement |
|---|---:|---|
| Stainless pan-head M2.5 × 6 | 4 | PCB to deck |
| Stainless pan-head M2.5 × 8 | 6 | Four lid screws and two deck screws |
| Outdoor cable ties | 2 | Nominal 350 × 4.8 × 1.3 mm on the modeled Ø76.2 mm pole. Check the tip and head before use. |
| Encapsulated Ø12 × 3 mm discs | 4 | Bond retained, plus a separate tether |
| Clear Ø3.175 mm optical rod | 2 | 14.9 mm long in Ø3.45 mm bores |
| Power leads | As fitted | [JST SH plugs](connectors.md) for the battery and the solar input |
| 915 MHz whip and standard SMA female pigtail | 1 set | [Candidate kit, drawings and checks](antenna.md) |
| SMA gasket and solar grommet | 1 set | Check the barrel length and cable diameter on samples |
| Protected 1S pack with NTC | 1 | J4, 1 mm JST SH. Supplier connector adaptation remains open |
| Optional remote panel | 1 | [160 × 120 mm size reference](https://linksolar.net/products/3w-camera-solar-panel-3m-usb-dc5521). The draft shows a separate regulated 5 V output, 4 mm cord and a drip loop. Verify open-circuit voltage and current limiting at J3 |

Only the PCB components are included in the [assembly BOM](assembly.csv). The panel, pack, cables, gasket stock, tether, sealant and fasteners need separate sourcing. The pack and panel links are dimension references. The precise Amazon US or McMaster-Carr order list, installed charge protection and assembled cost remain open.

## Print and verify

[Single fit plate · ten pieces](../../mechanical/home/rogi-home-5m-pro.3mf) · [Slice report](../../mechanical/home/plates.json)

This **PLA fit trial** fits the Adventurer 5M Pro with a 0.4 mm nozzle and textured PEI plate. The 0.20 mm profile uses four walls, no brim and no supports. Flash Studio reports no skipped parts or warnings. The tray, cover, deck, weather hood, four magnet retainers, inert PCB and pack gauges take an estimated 111.61 g and 2 h 58 min 30 s. The slice bridges both 6 mm tunnel roofs across their short direction. Pass the actual ties through from both sides and inspect for sag before fitting electronics. Check the USB opening, screw fit, seal surfaces and rod bores on a print. Qualify the outdoor material and reslice with its own profile before deployment. No print has been sent.

The [FreeCAD run](../../mechanical/home/fit.json) checked all 82 placed part models, the enclosure, JST insertion corridors, USB overmould, programming access, cable routes and 2.5 mm of battery growth. None of [7,748 modeled checks](../../mechanical/home/fit-pairs.txt) found overlap above 0.0001 mm³. The 432 mount checks include the two bands, cylinder and a straight 5.4 × 1.8 mm feeding gauge. Intended contact, friction, printed tolerances and pulling a curved tip through are separate physical checks. Confirm cable bends, drip resistance and magnet strength on samples.

Regenerate from the repository root on the original Mac with FreeCAD 1.1 and Flash Studio installed. The final command produces the local 3MF file.

```sh
env QT_QPA_PLATFORM=offscreen PYTHONPATH=/Applications/FreeCAD.app/Contents/Resources/lib /opt/homebrew/bin/python3.11 -B mechanical/home/build.py
python3 -B mechanical/home/ports.py
python3 -B mechanical/home/plates.py
```
