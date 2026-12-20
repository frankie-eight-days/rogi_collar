# Six package models for the collar

The [generator](../tools/models/semiconductors.py) builds original, dimensioned AP214 STEP models from the package drawings below. Each file has its own colored solids for case, terminals and markings. These are fit and orientation aids. Mold radii, plating appearance, internal layer splits and laser legends are illustrative. No third-party STEP geometry is embedded in these six files.

All dimensions are in mm. The local origin is the footprint center on the PCB seating plane. X points right, Y up in top view and Z away from the board. Use unit scale, zero translation and zero rotation in the footprint. KiCad applies the component's board-side transform and placement angle.

| Ref and model | Part and controlling drawing | Modeled X × Y × Z | Upper height limit before solder | Contacts and orientation |
|---|---|---:|---:|---|
| U501 [ZOE_M8Q](../hardware/collar/Rogi.3dshapes/ZOE_M8Q.step) | u-blox ZOE-M8Q-0 · [UBX-16008094 R10, Fig. 5, p. 24](https://content.u-blox.com/sites/default/files/ZOE-M8_DataSheet_UBX-16008094.pdf#page=24) | 4.50 × 4.50 × 1.045 | 1.165 | 51 lands, Ø0.270 at 0.50 pitch, [populated sites](zoe-leads.csv) only. A1 at upper left, (−2, +2). |
| U601 [LIS2DW12](../hardware/collar/Rogi.3dshapes/LIS2DW12.step) | ST LIS2DW12TR · [DS11811 Rev 9, Fig. 18, p. 56](https://www.st.com/resource/en/datasheet/lis2dw12.pdf#page=56) | 2.00 × 2.00 × 0.700 | 0.700 | 12 lands, 0.275 × 0.250 at 0.50 pitch. Dot and clipped first land at upper left. |
| U201 [XB6166IS](../hardware/collar/Rogi.3dshapes/XB6166IS.step) | XySemi XB6166IS · [Rev 0.6, pp. 2, 11](https://datasheet.lcsc.com/datasheet/pdf/fb54fa59b6066619a307bc28c0f3cd58.pdf?productCode=C94310#page=11) | 2.00 × 2.00 × 0.750 | 0.800 | Six 0.350 × 0.275 terminals at 0.65 pitch plus exposed pad 7. Upper-left pin 1. The modeled 0.70 × 1.20 center pad lies within the drawing limits. |
| U401 [BGS12SN6](../hardware/collar/Rogi.3dshapes/BGS12SN6.step) | Infineon BGS12SN6E6327XTSA1 · [Rev 2.3, Table 1, Figs. 3–4, pp. 7, 13](https://datasheet.lcsc.com/datasheet/pdf/ac3e9e07eb09803f35261a40b46b0e8a.pdf?productCode=C114953#page=13) | 0.70 × 1.10 × 0.375 | 0.400 | Six 0.20 squares on 0.40 pitch. **Pin 1 is lower right** at (+0.20, −0.40). The TSNP-6-2 triangle and T mark are shown. TSNP-6-8 uses a dot in the same corner. |
| U702 [TXU0304_RUT](../hardware/collar/Rogi.3dshapes/TXU0304_RUT.step) | TI TXU0304RUTR · [SCES935A, package addendum and RUT0012A outline 4220310/A](https://www.ti.com/lit/ds/symlink/txu0304.pdf) | 1.70 × 2.00 × 0.550 | 0.550 | 12 terminals, 0.50 × 0.20 nominal. Two five-pin rows on 0.40 pitch, with pins 6 and 12 at the ends. Upper-left pin 1 and 1J6 device code. |
| L501 [LQM2MPN](../hardware/collar/Rogi.3dshapes/LQM2MPN.step) | Murata LQM2MPN2R2NG0L · [product drawing, p. 1](https://datasheet.lcsc.com/datasheet/pdf/1874493e4a964c94ad87318c83398b50.pdf?productCode=C83998#page=1) | 2.00 × 1.60 × 0.900 | 1.000 | Two 0.50 nominal wraparound ends, with pad 1 to the left. Nonpolar. |

### Clearance and assembly

The ZOE model sums a nominal 1.00 body and a 0.045 land projection. For a conservative limit, the drawing gives 1.10 + 0.065 = 1.165. Retain the [1.27 mounted allowance](coin-gnss.md#placement-and-escape) until the assembly house confirms solder height. The metal contact faces lie at Z = 0 in all six models. None includes solder fillets, board warpage, placement tolerance or enclosure clearance. Use package limits and the installed tolerance stack for fit decisions.

The catalog meshes and solids were screened before modeling. For example, the C189624 catalog model stood 1.021 high versus ST's 0.700 maximum. The C94310 model stood 0.92 high versus 0.80 maximum. The C114953 and C2959768 outlines had swapped axes relative to these local footprints. The generator keeps the mechanical limits and terminal orientation explicit.

### Rebuild and verify

Run from the repository root with Python 3.11, pythonocc-core 7.8.1.1 and `kicad-cli` on PATH. The script can load the OCC bindings in the standard macOS FreeCAD bundle without opening FreeCAD. It uses Arial from the system fonts. Set `ROGI_FONT` to a compatible TrueType file on other hosts. Fonts may change the decorative geometry.

```sh
python3.11 -B tools/models/semiconductors.py --check-only
python3.11 -B tools/models/semiconductors.py
```

The first command reads the existing files. The second rebuilds them, tests each temporary STEP and then replaces its destination. Both request a fresh IPC-2581 export from the collar board. Pass `--ipc /path/to/export.xml` to reuse a saved export, or `--out /path/to/models` to use a separate model directory.

The six-file verification read back **132 valid solids, 132 presentation styles and 90 numbered contacts**. It checks the seating plane and overall bounds within 0.00001 mm, matches every terminal number against the exported package and requires projected overlap of at least 95% of the smaller span on each axis. The overlap test uses contact and land bounding boxes. It cannot establish paste coverage, solder quality, pickup rotation or clearance to neighboring parts.
