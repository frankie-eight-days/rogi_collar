# Rev D · Populated board in 3D

See the [updated FreeCAD case and fit checks](../mechanical/revd/README.md) for the 7.90 mm trial around this board.

[Assembled STEP](../mechanical/rogi-revd.step) · [Removable cell STEP](../mechanical/LIR2032H.step) · [KiCad board](../hardware/collar/rogi-collar.kicad_pcb) · [21 fitted model types](../hardware/collar/Rogi.3dshapes/) · [Every placement](../hardware/collar/verification/models.csv)

| Component side | Battery side |
| --- | --- |
| ![Front of the PCB in perspective](assembly-top.png) | ![Unloaded coin-cell retainer](assembly-bottom.png) |
| [Top view](collar-top.png) | [Bottom view](collar-bottom.png) |

The [review BOM](collar-bom.csv) specifies 76 top components and one rear clip. Each has exactly one local STEP reference under `${KIPRJMOD}/Rogi.3dshapes`. The eight unmodeled sites are intentional. C407, C408, C413, C502 and C503 are unpopulated tuning sites. J801 is a six-pin Tag-Connect landing, TP401 is the strap wire pad and TP501 is a test point. A cable, a soldered wire and a removable battery are separate from the factory placements.

## Fit and access

The [assembly check](../tools/models/check_assembly.py) read back **359 solids**, validated the assembly, verified all **77** positions against the native board and tested **2,926** pairs. No two package bounding boxes overlap at nominal placement. The [report](../hardware/collar/verification/models.json) also records the board and STEP digests.

| Measured in the exported free assembly | Value |
| --- | ---: |
| Board outline including its GNSS flat | 29.100 × 28.800 mm |
| Lowest point, free battery clip | −3.686 mm |
| Highest point, ceramic antenna | +2.034 mm |
| Total free assembly height | **5.720 mm** |
| Geometric remainder to the 8 mm target | 2.280 mm |
| Radial allowance to Ø31.9 mm along the round edge, with the board centered | 1.400 mm per side |

The STEP origin is the center of the board circle at the lower face of the exported dielectric. KiCad exported 0.7292 mm of substrate between 0.085 mm mounting offsets on each side. The board specification is still **0.80 mm finished**. Use the exported solid for shape and the fabrication drawing for stack tolerances.

**The finished pod still needs a physical fit test.** The [Rev D case](../mechanical/revd/README.md) uses a 0.90 mm PCB allowance, 1.55 mm above the PCB, 4.05 mm below it, 0.40 mm of total internal clearance and two 0.50 mm skins. That totals 7.90 mm. It excludes a secure closure, sealing and strap hardware. The inductor's modeled height is 1.20 mm, below the front allowance. The earlier [8.10 mm budget](coin-fit.md) used different shell assumptions.

The clip model has relaxed springs. Simply superimposing the cell intersects them by 10.13 mm³. Keep the two STEP files separate until the springs can be measured under load. The positive face points out toward the clip. The insertion path passes near the microphone vent. The modeled port has only 0.0625 mm nominal radial margin. Verify the gasket and prevent the can from contacting exposed metal during travel. Program with the cell removed. Check the TC2030 cable nose, pin travel, insulation and vent access on an inert assembly.

## Model selection and attribution

Four models are stock KiCad packages, three are catalog CAD and fourteen are original package reconstructions. The cell is a fifteenth original model delivered separately. The [mechanical notes](models-mechanical.md) document the catalog clip and antenna, the T5848 microphone and cell. The [package notes](models-semiconductors.md) document the six original models for U201, U401, U501, U601, U702 and L501. They also explain which catalog heights failed the drawing checks.

| Other models | Source and intent |
| --- | --- |
| U301 · STM32WLE5CCU6 | [ST DS13105, Table 96](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=137). Original 7 × 7 × 0.55 mm UFQFPN48, 0.50 mm pitch, 5.6 mm exposed pad, indexed corner. |
| U202 · TPS63900 | [TI DSK0010A](https://www.ti.com/lit/ds/symlink/tps63900.pdf), ten leads plus exposed pad. [Original model](../tools/models/buck_boost.py) uses 2.50 mm nominal body width and 0.80 mm maximum height. |
| L201 · DFE201612E | [Original fit envelope](../tools/models/buck_boost.py) with 2.0 × 1.6 mm body and 1.20 mm height per TI Table 8-2. Contact detail is illustrative. |
| U701 · DBV0005A | [TPS7A02](https://www.ti.com/lit/ds/symlink/tps7a02.pdf). Original SOT-23-5, 0.95 mm pitch, 1.175 mm nominal representation. Use 1.45 mm upper package height for clearance. |
| LQW15 80D and 00D | Original 1.0 × 0.6 × 0.5 mm envelopes based on the Murata [80 series](https://docs.rs-online.com/5f24/0900766b814fc1aa.pdf#page=1) and [00 series](https://datasheet.octopart.com/LQW15AN10NG00D-Murata-datasheet-138757350.pdf#page=1). Windings, markings, colors and lead bends are illustrative. |
| Y301 | [Original NDK model](../tools/models/ndk.py) from [EXS00A-CS06465 p. 1](https://datasheet.lcsc.com/datasheet/pdf/0f4a170f8b3efa2349190a8115e046dc.pdf?productCode=C1986260). 2.00 × 1.60 × 0.45 mm nominal, 0.50 mm maximum height. Terminal 1 is lower left in board view. Cover detail illustrative. |
| Y501 | Unmodified EasyEDA official library file attributed to LCSC. [ECS C2450089](https://modules.easyeda.com/qAxj6KHrDKw4blvCG8QJPs7Y/f6a6c4e2b6064954863b1c1311af9424) requires a +0.010 mm seating correction in KiCad. Rights remain with their respective owners. |
| MLCCs, 0402 resistors, SC-70-6 devices | Unmodified KiCad C_0402, C_0603, R_0402 and SOT-363 models. Generic package envelopes do not control values, markings or vendor-specific height. Copyright kicad StepUp 2017–2018 and KiCAD 2025. See each STEP header, the [KiCad library license and exception](https://www.kicad.org/libraries/license/) and [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). |

## Reproduce

Open the [project](../hardware/collar/rogi-collar.kicad_pro) with its adjacent library folders. The assembly opens independently. For an updated assembly, run from the repository root using KiCad CLI 10. Set KICAD_PYTHON to the interpreter with pcbnew and run the second line with PythonOCC 7.8 available. The audit checks KiCad 10's STEP instance conventions, model offsets and placement transforms. A different origin or exporter version may require a deliberate update.

```sh
kicad-cli pcb export step --force --no-dnp --user-origin 100x100mm -o mechanical/rogi-revd.step hardware/collar/rogi-collar.kicad_pcb
python3 tools/models/check_assembly.py
```

Original sources include [radio and regulator](../tools/models/radio.py), [semiconductors](../tools/models/semiconductors.py) and [mechanical parts](../tools/models/mechanical_parts.py). Run the first two in the same PythonOCC environment. The third uses FreeCAD Core. See their individual notes for prerequisites. Regenerating geometry can change STEP timestamps or identifiers. Re-export the assembly and rerun the audit after any model change.
