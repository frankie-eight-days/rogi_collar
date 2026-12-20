# Collar models · battery, GNSS antenna and microphone

All dimensions are in mm. The local origin is the center of the footprint on its mounting surface. At zero rotation, +X points right and +Y points up when looking at the component side. +Z points away from the board. KiCad flips BT201 onto the back. Use unit scale and zero additional rotation or translation for all three board models.

| Part | STEP source | X × Y × height above mounting plane |
| --- | --- | --- |
| [BT201 · MYOUNG MY-2032-12](../hardware/collar/Rogi.3dshapes/MY_2032_12.step) | Exact catalog model, unloaded | 24.100 × 15.694 × 3.601 |
| [AE501 · Pulse ANT3216LL15R1575A](../hardware/collar/Rogi.3dshapes/ANT3216.step) | Exact catalog model, contact datum corrected | 3.200 × 1.601 × 1.220 |
| [MK701 · MMICT5848-00-012](../hardware/collar/Rogi.3dshapes/T5848.step) | Original model from TDK drawings | 3.500 × 2.650 × 0.980 |
| [EEMB LIR2032H](../mechanical/LIR2032H.step) | Original, separate removable cell | Ø20.000 × 3.200 nominal, allow 3.400 height |

**Catalog credit.** The two downloaded models come from the [JLCEDA](https://lceda.cn/) / [EasyEDA](https://easyeda.com/) Official Library, contributed by LCSC. Original rights remain with JLCEDA/EasyEDA. The links below identify the exact downloaded files. Catalog CAD is a placement reference. The manufacturer drawings govern tolerances.

## Battery and service access

[MY-CP-0120 A/0, sheet 1](https://datasheet.lcsc.com/datasheet/pdf/29faee62236b2a75c4d95bac879f9a78.pdf?productCode=C964833) specifies 0.25 nickel-plated phosphor bronze, 24.10 ±0.30 across the tabs and 3.60 ±0.20 free height. The [C964833 STEP](https://modules.easyeda.com/qAxj6KHrDKw4blvCG8QJPs7Y/b962eb0cc23e4f85beb1df3a50f31402) is unmodified. Allow for its folded rear stops extending to Y +8.084, beyond the 15.22 body dimension centered on the footprint. The four tab faces lie entirely on the two positive 2.40 × 6.10 lands at X ±11.35. The clip carries the positive potential. The negative button seats against the separate exposed center pad.

The [EEMB drawing, ZJQM-RD-SPC-H0346 p. 3](https://eemb.oss-accelerate.aliyuncs.com/uploads/20230323/c78122539901620bb2589815c08bc231.pdf#page=3) sets the maximum diameter, height range and polarity. The modeled negative face is at Z 0 and the positive can faces +Z toward the springs. The seal, lip, contact diameters and marking details are illustrative. The cell stays outside the KiCad component assembly.

Slide the cell in from local −Y, through the scalloped opening toward the two folded stops. With the clip flipped onto the back at the current 0° placement, the opening faces the GNSS edge. Keep the rear cover removable and protect the microphone vent during insertion. BT201 is the only rear component. A straight insertion sweep can pass across the microphone opening even though the seated cell clears it.

**Do not use the free clip as a loaded fit check.** At the common datum, its undeflected spring fingers intersect the nominal cell by 10.13 mm³. A 3.40 mm cell plus 0.25 mm metal already needs at least 3.65 mm above the contact surface. Verify actual spring travel, insulation, removal clearance, retention and loaded height with gauges and samples before freezing an enclosure. See the [holder review](coin-holder.md).

## GNSS antenna and microphone

The [Pulse drawing and evaluation-board orientation, pp. 2–3](https://yageogroup.com/content/datasheet/asset/file/DATASHEET_ANT3216LL15R1575A#page=2) put S1 over the split left feed land and S2 over the right ground land in the p. 3 orientation. The asymmetric top metal was checked against that fixture. The [C5561910 STEP](https://modules.easyeda.com/qAxj6KHrDKw4blvCG8QJPs7Y/f02f8ac1899a404d894126cef0ac11dd) has 0.010 mm of metallization beyond each broad face. Its four solids were translated +0.010 in Z to seat the contacts. No rotation was added. The overall height remains within the specified 1.20 ±0.10. This mechanical model cannot predict RF tuning.

[TDK DS-000479 Rev 1.0, figures 33 and 35–36](https://invensense.tdk.com/wp-content/uploads/2024/04/DS-000479-T5848-Datasheet-v1.0.pdf#page=39) defines the microphone body, terminals, port and pin 1 corner. The model has a hollow lid, pin 1 dot at upper right, seven rectangular lands and the terminal 3 annulus (Ø1.625 / Ø1.025). The Ø0.375 inlet at X −0.708, Y 0 aligns with the board’s Ø0.500 hole. Nominal radial margin is 0.0625 before tolerance and assembly shift. Pins 4 and 5 use drawing X −1.475, 0.002 away from the footprint centers. Shield profile, plating thickness, colors and markings are illustrative. The internal transducer and acoustic transfer path require separate verification.

## Rebuild and check

[Source](../tools/models/mechanical_parts.py) uses FreeCAD Core without a GUI. It verifies catalog hashes, reloads each STEP, checks solid validity and dimensions, checks the four clip feet, checks antenna contact orientation and probes the inlet. The two generated models also undergo pairwise solid overlap and volume checks.

```sh
PYTHONPATH=/Applications/FreeCAD.app/Contents/Resources/lib \
  /opt/homebrew/bin/python3.11 -B tools/models/mechanical_parts.py
```

The tested setup uses FreeCAD 1.1.3 and the macOS Arial font. Use `--font /path/to/font.ttf` to substitute another outline font. For offline rebuilds pass `--catalog DIRECTORY` containing the original `C964833.step` and `C5561910.step`. The generator stops if either catalog file changes.
