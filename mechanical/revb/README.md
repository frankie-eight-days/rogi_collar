# Rev B · 7.90 mm enclosure trial

> The [current Rev C case](../revc/README.md) uses the revised power-stage geometry. Rebuild this older trial from the [Rev B snapshot](https://github.com/frankie-eight-days/rogi_collar/tree/b36f775).

[FreeCAD assembly](rogi-case.FCStd) · [Assembly STEP](rogi-case.step) · [Adventurer 5M Pro plate](rogi-fit-5m-pro.3mf) · [Dimensions and intersection checks](fit.json)

![Empty cup, Rev B board seated in a second cup, and cap facing up](enclosure.jpg)

*Blender render using the FreeCAD print meshes and the populated KiCad model. The two cups show the same part empty and with the PCB in place. Colors distinguish the parts. The sliced plate uses one PLA filament.*

**This is an inert fit trial.** It checks the 31.9 × 8.0 mm target before buying electronics. There is no positive lock, waterproof seal, strain relief, acoustic membrane or collar attachment. The clip is empty. Keep the loose pieces away from Pierogi and children. Do not wear the trial or insert a live cell. [Electrical release remains on hold](../../docs/gnss-wake.md).

## What fits in the height

![Measured shell section showing clearances, the board and mounted component allowances](height.png)

The previous trial allowed 0.72 mm per face. This one uses 0.50 mm, printed flat on the bed. That saves 0.44 mm across both faces. Increasing the device allowance from 1.40 to 1.55 mm and the combined air gaps from 0.31 to 0.40 mm brings the [earlier 8.10 mm stack](../../docs/coin-fit.md) to **7.90 mm**. Only 0.10 mm remains before the height limit. The two internal clearances are already included. Measure flex, bow, print variation and the installed clip before counting on this geometry.

| Item | Designed dimension | What to verify |
| --- | ---: | --- |
| Outside body | Ø31.70 × 7.90 mm | Leaves 0.20 mm on diameter and 0.10 mm on height. No allowance for protruding closure or mount. |
| PCB pocket | Ø29.60 mm, flat at Y +14.50 | 0.25 mm radial clearance from the 29.10 mm PCB, 0.25 at the flat. |
| Rear seat | Z 4.70 mm | 4.05 mm mounted clip and cell budget above the 0.50 mm floor, plus 0.15 mm air. |
| Three stops | Z 5.80 mm | 0.20 mm above a 0.90 mm maximum PCB seated on the ledges. They limit board lift. |
| Cap underside | Z 7.40 mm | 0.25 mm remaining over the 0.90 mm board plus 1.55 mm mounted device allowance. |
| Joint | Z 5.60 mm, 0.60 mm tongue | 0.15 mm radial slip, 0.10 mm axial relief. Thin lips are about one extrusion wide. This joint registers the parts without locking them. |
| Microphone | X −8.358, Y +9.05 mm | Ø1.80 mm chimney with a 0.20 mm gap to the underside. Check the 0.50 mm PCB bore, eventual gasket and port alignment. |
| Wire exit | 1.60 × 1.42 mm opening | Aligned with TP401. An illustrative Ø0.60 mm wire bends over the rim. Check the actual jacket, solder joint and retention before designing the final gland. |

The height values are engineering allocations. In particular the 4.05 mm rear value includes mounting and spring travel but has no measured loaded sample behind it. Fit is unresolved if either face needs reinforcement or the seal adds height. Do not force the cap or put pressure on the battery.

## Print and check before ordering

Open the [Flash Studio project](rogi-fit-5m-pro.3mf) and confirm the machine, nozzle, material and plate. The local slice used Flashforge Adventurer 5M Pro, 0.4 mm nozzle, PLA, textured PEI, 0.20 mm first layer and 0.10 mm layers, no supports. Flash Studio accepted all five objects without warnings, 61 layers, **4.91 g** and **20 min 23 s** estimated. No physical print was made.

1. Print the [cup](cup.stl) and [cap](cap.stl) with their exterior faces flat on the plate. Both STL files are already oriented. Check that the three alignment interruptions, vent and antenna opening printed cleanly. Close the empty case by aligning the opening in the cap with the narrow slot in the cup. The three internal stops must enter the matching breaks in the lip.
2. Join the [rear gauge](rear-gauge.stl) to the underside of the [board gauge](board-gauge.stl) using the two different-sized posts. Those locating features exist only on the gauges. The rear gauge is 4.10 mm thick below the board. The board is 0.90 mm thick with 1.60 mm high trial bosses. Each allowance rounds up 0.05 mm to whole layers. This leaves 0.10 mm behind the rear gauge and 0.20 mm over the front. The boss layout samples tall and edge locations. The CAD test checks all 73 upper placements.
3. Lower the pair into the cup with the board flat toward the GNSS end, microphone hole over the chimney, small raised blocks beside the wire exit and rear gauge down. Close without squeezing. If the lid sits high, check the lip and stops before changing the seat. The [separate Ø20 × 3.40 mm blank](inert-coin.stl) is for checking a loose clip later. Never stack it under the rear gauge.
4. Measure the closed height unloaded and with the gauges at three positions. Record largest height and diameter, face bow, visible seam, radial play, vent alignment and rubbing. If either exceeds 8.00 or 31.90 mm respectively, or the lid bows or rocks, the trial fails. A flat gauge fit still leaves the loaded spring, contact insulation, cell retention, seal, wire flex and breakaway attachment open.

## Inspect the assembly

The [native document](rogi-case.FCStd) has separate shell, substrate, front component, rear clip, wire and clearance groups. Hide the translucent cap to see the board. KiCad's exported dielectric is centered in the 0.80 mm finished nominal board. All 74 placement bounds were checked against the [KiCad inventory](../../hardware/collar/verification/models.csv). The STEP assembly contains the 344 original solids plus the two shell pieces and the internal wire gauge.

Hide BT201 before showing the optional nominal cell. The two overlap by 10.13 mm³ when the free spring model is left at rest. The rear limit is a separate occupied volume built from the convex outline of the formed clip with 0.20 mm XY padding and a Ø20 mm coin with 0.50 mm float. It is a clearance test, not a spring model. The front limit applies 0.15 mm XY padding and 1.55 mm mounted height to every top placement at the 0.90 mm board thickness. The slot test uses the nominal feed plane.

The builder performed **301 exact intersection tests** after excluding disjoint bounding boxes. No positive-volume interference above 0.000001 mm³ was found between case halves, case and modeled hardware, case and the independently tested occupancy limits, or wire and packages. The intentional unloaded-spring conflict is recorded separately. Fixed, centered placements cannot establish every board translation, rotation, fabrication tolerance, insertion path or strain relief.

## Regenerate

Use FreeCAD 1.1.3 Python bindings with the matching Python version, Flash Studio with the installed 5M Pro profiles, NumPy and Matplotlib. The view uses Blender 5.2 with the [packed PCB scene](../rogi-revb.blend). Run from the repository root. Generation replaces this study's outputs. The board and all prior studies are read-only inputs.

```sh
export QT_QPA_PLATFORM=offscreen
export PYTHONDONTWRITEBYTECODE=1
PYTHONPATH=/Applications/FreeCAD.app/Contents/Resources/lib python3.11 mechanical/build_revb.py
PYTHONPATH=/Applications/FreeCAD.app/Contents/Resources/lib python3.11 mechanical/build_gauges.py
python3 mechanical/draw_revb.py
python3 mechanical/slice_plate.py --revb
blender -b mechanical/rogi-revb.blend --python-exit-code 1 --python tools/render/fit.py
```

[Shell builder](../build_revb.py) · [Inert gauges](../build_gauges.py) · [Slicer](../slice_plate.py) · [Section plot](../draw_revb.py) · [Render](../../tools/render/fit.py)
