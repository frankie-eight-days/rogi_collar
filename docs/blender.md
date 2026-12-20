# Rev D studio render

[Full-size image](rev-d/rogi-hero.jpg) · [Editable Blender scene](../mechanical/rogi-revd.blend) · [Assembly STEP](../mechanical/rogi-revd.step) · [Model inventory](../hardware/collar/verification/models.csv) · [Source](../tools/render/hero.py)

The two boards show opposite faces of the same assembly, placed separately so the battery clip and the radio components are both visible. This is a synthetic product view generated in Blender Cycles. The retainer is empty. The wire antenna, cell, case and potting are outside this rendering.

## What comes from the design

KiCad CLI exports the populated board in glTF with the board profile, holes, copper, via barrels, pads, mask openings and project STEP models. The scene builder checks all 77 component identifiers and their X and Y positions against the assembly inventory. Blender uses the KiCad mesh transforms and surface normals. Linked geometry keeps both copies identical.

Copper, silkscreen and stencil artwork come from separate front and back SVG plots, rasterized at 4096 pixels across the board. The SVG silk avoids a self-intersection warning from KiCad's GLB silk conversion. The importer discards the GLB silk geometry. The plated openings and stencil areas select gold and solder finishes. The curved solder surfaces are illustrative extrusions of the paste apertures. They cannot establish solder volume, wetting or assembly quality. Green mask, colors, package markings, grain, reflectivity, lighting and depth of field are visual approximations.

The [packed scene](../mechanical/rogi-revd.blend) contains all six artwork textures. Press F12 in Blender to reproduce the camera view without requiring the temporary KiCad exports. Its render path is relative to the scene.

## Rebuild

The tested tools are KiCad CLI 10, `rsvg-convert` from librsvg, and Blender 5.2.2 LTS. The renderer uses Blender's bundled Python and NumPy. No external environment map or texture library is needed. Run from the repository root.

```sh
ROGI_BLEND="$PWD/mechanical/rogi-revd.blend" sh tools/render/hero.sh docs/rev-d/rogi-hero.jpg 2400 96
```

Pass a path, pixel width and sample ceiling to make a preview. Set `BLENDER` to a custom executable path if needed. Set `ROGI_BLEND` to an absolute path to also save a packed editable scene.

```sh
ROGI_BLEND=/tmp/rogi.blend sh tools/render/hero.sh /tmp/rogi.jpg 1100 12
```

The material mapping and plot origin are specific to this revision and the tested exporter. Recheck them after board or exporter changes. The build runs headlessly in a temporary directory and leaves the KiCad files untouched.
