# Rev D · Inert fit verification

[FreeCAD assembly](rogi-case.FCStd) · [Enclosed STEP](rogi-case.step) · [Populated board](../rogi-revd.step) · [Test report](fit.json) · [Model audit](../../docs/models.md) · [Previous print study](../revc/README.md)

The Rev D assembly was regenerated from the saved KiCad PCB and 77 fitted local models. No dimension of the shell, lip, ledges, acoustic path, guide holes or wire exit was changed. The FreeCAD report differs from the previous trial only in the source STEP digest. The [cup](cup.stl), [cap](cap.stl) and [inert coin](inert-coin.stl) meshes compare byte-for-byte with the Rev C meshes. The Rev C Adventurer 5M Pro print study remains useful for an inert fit trial. No new slicer, print or physical fit result is claimed.

| Check | Result |
|---|---|
| Free assembly | 359 solids, 2,926 package pairs checked, no nominal package-box overlap |
| Enclosed STEP | 362 valid solids after reimport, 313 fit tests, no positive intersection in tested states |
| Trial envelope | Ø31.70 × 7.90 mm inside Ø31.90 × 8.00 mm. Only 0.10 mm radial and 0.10 mm total height margin |
| Design gauges | Two 0.50 mm skins, 4.05 rear allowance, 0.90 board, 1.55 top packages, 0.15 rear and 0.25 front clearance |
| Vent | Ø0.50 PCB port at (91.642, 90.950), FreeCAD (−8.358, +9.050), Ø1.80 bore, 0.20 gap |
| Strap exit | (1.75, −12.90) relative to PCB center at TP401, 1.60 × 1.42 mm slot. Illustrative bend only |
| GNSS | Nominal antenna to cap 0.6304 mm. Loaded rear XY gauge clears the exclusion by 0.44 mm |

The spring in its free state intentionally overlaps the separate cell model by 10.131 mm³. Use one display state at a time. This is not a loaded clip model. Verify actual spring travel, contact pressure, swollen cell, insulation, reseating, vent membrane and acoustic seal. Check case bow, closure, water barrier, strap mounting, solder joint, strain relief and TC2030 access. Program before inserting the cell. Keep the insulated wire entirely on one side of the release. Check separation in multiple pull directions off the animal with a fully dressed prototype. No secure wearable assembly is approved.

Regenerate from the repository root after the [STEP audit](../../docs/models.md) with FreeCAD 1.1.3 Python bindings.

```sh
QT_QPA_PLATFORM=offscreen PYTHONPATH=/Applications/FreeCAD.app/Contents/Resources/lib python3.11 -B mechanical/build_revc.py --revd
```

The option writes only the D study. Use commit a224740 for the C version and its matching verification files.
