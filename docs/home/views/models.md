# Station CAD references

[Mechanical assembly](../../../mechanical/home/rogi-home.step) · [Antenna assembly](../antenna.md) · [PCB project](../../../hardware/home/rogi-home.kicad_pro)

## Supplier packages used on revision G

These two catalog STEP files replace unresolved or generic package references in the station board. The first link in each row opens the component record. The second points to the exact EasyEDA model used for that part. Local copies are in [RogiHome.3dshapes](../../../hardware/home/RogiHome.3dshapes/). The model rotations in this table are KiCad **3D model offsets in degrees**, independent of the component's placement rotation. All X and Y offsets and all rotations about X and Y are zero.

| Ref | Order code and model | Rotate Z | Lift Z | Seated extents, mm |
|---|---|---:|---:|---:|
| U10 | [MAX17048G+T10](https://jlcpcb.com/partdetail/C2682616) · [C2682616](https://modules.easyeda.com/qAxj6KHrDKw4blvCG8QJPs7Y/9f88ab37f18741bd85a157cdee617c79) | +90° | 0.02 mm | 2.02 × 2.00 × 0.78 |
| U11 | [SHT40-AD1B-R3](https://jlcpcb.com/partdetail/C2848306) · [C2848306](https://modules.easyeda.com/qAxj6KHrDKw4blvCG8QJPs7Y/09d63d3bb21a495aa100cde68133c9fa) | 0° | 0.01 mm | 1.52 × 1.52 × 0.56 |

Both STEP shapes passed the FreeCAD shape validity check. The exported KiCad GLB put their lowest contacts on the top seating plane. U10's original mark at (−0.653, −0.556) mm lands at (−0.556, +0.653) in the local Cartesian top view.

The package models describe volume. Follow the manufacturer's land pattern, paste rules and the assembly preview for fabrication. In particular, the SHT40 model shows underside metal. Keep the pressure and humidity openings clear of adhesive and coating. The E77 catalog model is useful for locating its antenna socket but does not establish which plug mates with a production module.

### Download verification

The following SHA-256 digests cover the untouched supplier files retrieved on December 20, 2026.

```text
C2682616   9311ae3b0047f4ddf2f1efebbcbcc4660633caa09edeb5604e50502315e4b1e6
C2848306   2571108de20581446d2e022cb20185b8a50cbcd21c3830b200575c72f7fe64e2
```
