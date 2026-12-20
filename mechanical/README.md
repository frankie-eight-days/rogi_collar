# Ø31.60 × 7.92 mm tracker study

**Current Rev B fit trial** · [FreeCAD assembly and tolerance budget](revb/README.md) · [Adventurer 5M Pro inert print](revb/rogi-fit-5m-pro.3mf)

**This page covers an earlier fit study.** The [current populated STEP](rogi-revb.step) and [removable cell](LIR2032H.step) have separate [model and fit notes](../docs/models.md).

**Status after footprint review.** The [electrical placement check](../docs/pcb-feasibility.md) rejects this arrangement. Use the model for housing and battery fit trials only. The receiver lands, microphone port and radio support parts require changes.

[FreeCAD assembly](rogi-fit.FCStd) · [STEP](rogi-fit.step) · [Four-piece Flash Studio plate](rogi-bench.3mf) · [Measured CAD results](fit.json)

The board has a **Ø13.40 mm opening**. A cylindrical allowance passes through it, freeing the full internal height for a cell beside the GPS module. In this cross-section a conventional stack would take 4.72 + 0.80 + 2.80 = 8.32 mm inside a 6.48 mm cavity, before any growth allowance or terminal. The opening removes the vertical overlap. Standard straight battery legs still fail. See [battery evidence](../docs/battery.md) and [the pouch alternative](../docs/pouch-fit.md).

![Outward view and cross-section](fit-study.png)

## Assembly datums and clearances

Dimensions in mm, +Z outward from the collar, origin on the center of the flat exterior base. The long straight edge faces −Y in the plan. The GPS edge is rotated 14° counterclockwise from +Y. Dimensions are nominal study limits unless identified as manufacturer data.

| Feature | Value | Implication |
| --- | --- | --- |
| Outside | Ø31.60 × 7.92 | Only 0.30 on diameter and 0.08 on height to the limit. Printed variation, closure, finishes and any protruding attachment must fit that budget. |
| Cavity | Ø29.60, Z 0.72 to 7.20 | Two 0.72 skins, 1.00 side wall. No adhesive thickness or production seal credited. |
| PCB | R14.55, Z 3.96 to 4.76 | 0.25 nominal radial float before the flats, 514.0 mm² remaining substrate. The narrowest radial web beside the opening is 0.792. Confirm routing, edge clearance, handling and panelization with JLC. |
| Cell center | X 6.10, Y 3.55 | Ø13.00 × 4.72 **allocation**, with 0.20 radial clearance. A termination could consume this allowance. |
| Cell height stack | 0.10 + 1.50 + 4.72 + 0.16 = 6.48 | Gap, conservative vent travel, body and upper gap. It lacks a qualified growth, retention and pressure-relief design. |
| Terminal trial | Two 0.60 × 0.22 paths, spaced 0.92 center to center | Trial side exits toward the landing at (0, −2.25). They represent reserved space only. No validated cell interconnect, connector, bend radius or strain relief. |
| GNSS | X −6.95, Y 1.85, envelope 11.30 × 9.80 × 2.80 | [MAX-M10S drawing, p. 17](https://content.u-blox.com/sites/default/files/MAX-M10S_DataSheet_UBX-20035208.pdf#page=17) gives 10.7 max plus 0.6 tab, 9.8 width and 2.7 height. Includes a provisional 0.10 solder allowance and leaves 0.44 below to the flat floor. Nearest housing surface is a stitch boss at 0.40. |
| RF | 10 × 10 printed antenna region, 5 × 6 GPS region | Both are intact substrate with specific copper restrictions. See [antenna study](../docs/antennas.md). |
| Ports | Two flush contact allowances and a microphone axis through board and lid | The T5848 body and vent are approximate. Verify its exact bottom-port offset before creating the footprint. Contacts are a space-saving study choice. No charging circuit or cable has been selected. |

The receiver is below the MCU on the opposite face. The cell stays clear of both antenna volumes. The RF match, preselection, oscillator, charger, conversion, protection, tab and programming blocks are space allowances. No electrical routing or guaranteed I/O escape is represented. The current model assumes internal logging. If external flash is required it needs a new placement check.

The [builder](build_fit.py) checked all 25 solids for shape validity, interference, both antenna exclusions and the overall cylinder. Each main board item was checked against the board boundaries. The builder sampled 40 vertical positions at 0.20 mm intervals as the assembled internals enter the cup, then 40 as the lid closes over both. All nominal checks passed. These are discrete, straight insertions with perfect alignment. No flexible leads, board bow, production tolerance stack, final seal or snap action is modeled. The STEP contains 22 solids, omitting the two antenna marking films and vent relief. The native file was reopened and all shapes rechecked.

## Print the inert fit gauges

Use the [Adventurer 5M Pro plate](rogi-bench.3mf) for a **dry bench trial only**. No battery or live electronics. The loose lid has no latch, the ports are open and the stitch anchors have not been load tested. Keep the small pieces away from Pierogi. The model is unsuitable for wear.

1. Inspect the plate in Flash Studio. It uses a 0.4 mm nozzle, generic PLA, textured PEI, 0.12 mm layers after a 0.24 mm first layer, four walls, no support or brim. The PLA bed temperatures are 55 °C initially and 50 °C thereafter, matching the prior keyboard fit prints. Reslice for different equipment or material. The plate is local only.
2. The [cup](bench-cup.stl) prints outside down. The [lid](bench-lid.stl) prints outside down and needs flipping. The [board proxy](bench-board.stl) prints on its outward face. Flip it so the large GPS block and the small microphone block face the cup floor. The [dummy cylinder](bench-cell-space.stl) includes the 1.50 relief, making the gauge 6.22 high. It is a space check, not a cell replica.
3. Measure before assembly. Record outside diameter, floor and lid thickness, assembled height, board web, hole diameter and dummy diameter. Try the cylinder in the board independently. Check for fused stitch tunnels or blocked ports. The nominal board thickness is 0.80, so layer rounding affects the printed proxy. Do not force parts.
4. Point the board's long flat toward you, cell opening at upper right. Orient the cup with a ledge on the left and the two stitch tunnels left and right. Lower the proxy onto all three seats. Drop the inert cylinder through the opening. Align the lid's two charging holes near the left front, single acoustic hole right front. Check that the lid seats without rocking. The proxy omits upper-side components, wiring and final retention. It tests clearance, alignment and printability only.
5. Reject a measured assembled envelope above Ø31.90 or 8.00. Log sag, interference, print settings and actual gaps. Do not infer waterproofing, acoustic response, radio range or attachment safety from this test.

## Rebuild on the development Mac

Run from the repository root. FreeCAD 1.1.3 uses the local 3.11 Python bindings. Blender and librsvg generate the two views. Flash Studio slices the local files without submitting a print job.

```sh
export ROGI_MESH_DIR=/private/tmp/rogi-fit-ref/render
env QT_QPA_PLATFORM=offscreen PYTHONPATH=/Applications/FreeCAD.app/Contents/Resources/lib /opt/homebrew/bin/python3.11 mechanical/build_fit.py
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --threads 6 --python-exit-code 1 --python mechanical/render_fit.py
python3 -B mechanical/draw_study.py
python3 -B mechanical/slice_plate.py
```

The assembly and checks derive from the generator. Regeneration replaces the study files. The illustration uses the CAD data plus fixed annotations and section geometry for this revision. Recheck callouts after geometry changes.
