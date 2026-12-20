# Removable 20 mm cell retainer

**December 19, 2026 · Backside placement study.** Two MYOUNG metal clips have matching manufacturer numbers in the JLCPCB assembly and LCSC retail catalogs. **MY-2032-12** has the lowest nominal height and shaped stops. **MY-2032-16** uses less board area along the insertion axis and has no JLC review flag, but requires mechanical stops. Neither drawing guarantees the height with the thickest [LIR2032H](coin-retail.md) installed. Keep the cell out of reflow and insert it manually after assembly and inspection.

## Assembly and sourcing

The [saved dual check](coin-stock.jsonl) ran at 05:05 UTC on December 20, still December 19 in Los Angeles. The [stock checker](../tools/check_stock.py) reports the smaller of JLC’s displayed stock and its `canPresaleNumber`. Quantities can change. A parts listing cannot confirm a particular two-sided assembly, footprint or order allocation.

| Retainer | JLC displayed → screened | LCSC retail | JLC part price, USD | JLC review |
| --- | ---: | ---: | ---: | --- |
| [MY-2032-12 · C964833](https://jlcpcb.com/partdetail/MYOUNG-MY_203212/C964833) | 8,216 → 6,995 | [8,215](https://www.lcsc.com/product-detail/C964833.html) | $0.1072 at 1–49 | Flagged |
| [MY-2032-16 · C2902340](https://jlcpcb.com/partdetail/MYOUNG-MY_203216/C2902340) | 40,092 → 39,970 | [40,090](https://www.lcsc.com/product-detail/C2902340.html) | $0.0784 at 1–49 | No flag |
| [Keystone 3034TR · C5213768](https://jlcpcb.com/partdetail/KEYSTONEELECTRONICS-3034TR/C5213768) | 1,849 → 1,427 | [No exact retail record](https://www.lcsc.com/product-detail/C5213768.html) | $0.3859 at 1–9 | No flag |

All three were listed as Extended SMT, Economic and Standard, with no X-ray flag. All showed a minimum order and placement quantity of two. JLC’s loss fields were 1 and 0.4% for either MYOUNG, 0 and 0.2% for Keystone. The package fields were blank. Verify library outlines, solder lands, side, rotation and assembly fees in the actual preview. Prices above exclude attrition, setup, placement, shipping and taxes.

## Land patterns and height

Dimensions below are in mm, looking at the component side as pictured in each drawing. Place the origin midway between side lands. The mounting feet are **both positive**. Orient the cell with its positive face toward the spring clip and its negative terminal against exposed PCB copper. Mirror the view when checking positions through the board.

| Manufacturer drawing | Retainer body, tabs and free height | Positive lands at y = 0 |
| --- | --- | --- |
| [MY-2032-12, MY-CP-0120 A/0](https://datasheet.lcsc.com/datasheet/pdf/29faee62236b2a75c4d95bac879f9a78.pdf?productCode=C964833) | 21.30 × 15.22, tabs span 24.10 ±0.30, height 3.60 ±0.20. Mass 0.74 g. | x = ±11.35, each 2.40 × 6.10. Outer span 25.10. |
| [MY-2032-16, MY-CP-0209 A/0](https://datasheet.lcsc.com/datasheet/pdf/c1b7d36663d5572c4b087c1d9eb43d0f.pdf?productCode=C2902340) | 20.90 ±0.30 × 9.00, tabs span 24.90 ±0.30, height 3.75 ±0.20. | x = −11.45, 3.00 × 3.50. Forked side x = +11.45, 3.00 × 5.00. Outer span 25.90. |
| [Keystone 3034 Rev F](https://store.comet.bg/download-file.php?id=30694), [3034TR reel version](https://www.keyelco.com/product.cfm/Surface-Mount/3034TR/product_id/3904) | 21.21 reference × 16.41, extending 7.77 toward the + mark and 8.64 toward the scallop. Tabs span 23.24 ±0.38, height 4.06 ±0.25. | x = ±10.985 for minimum 1.27 × 5.08 lands. Outer span 23.24. Use Rev F over rounded [catalog Fig. 3](https://ken.keyeuro.eu/cat/3034TR.pdf). |

Both MYOUNG drawings show only the positive terminal. A **4 × 4 centered, exposed, paste-free negative land** is a trial assumption based on Keystone’s 3.96 square minimum. Confirm actual cell contact diameter, rim isolation, surface finish and contact force. KiCad 10’s `BatteryHolder_Keystone_3034_1x20mm` uses a much larger Ø17.8 negative land. Recheck it against the exact cell before use. Keep other pads, test points, exposed vias and solder ridges out of the insertion sweep.

The cell nests under the spring. Starting with 3.40 maximum cell thickness and 0.25 stock, a flat cover over the cell needs at least **3.65** from the contact surface before extra compliance. The -12 nominal inside height is only 3.35 by subtraction and the -16 is 3.50. At their minimum free heights these figures fall to 3.15 and 3.30. This simple check omits formed springs, plating, solder stand-off, PCB flex and loaded bow. Measure assembled height, insertion force and retention with a nonconductive gauge at both thickness limits. Budget the upper free heights of 3.80, 3.95 or 4.31 plus installation allowances until measured.

## Insertion and exclusions

For the -12 and Keystone, the shapes suggest sliding the cell in from the scalloped edge toward the turned-down stops. Confirm on samples. The -16 is open at both ends. Provide insulating stops and positive enclosure capture. For a centered Ø20 cell entering from outside a radius 14.55 board, move the gauge center from at least 24.55 away to the seated position. Check the full 20 mm wide sweep, including the rim and contact tabs. If the case wall obstructs the path, insertion requires access to the removed board. Do not bend the board against solder joints or let a loose cell escape.

[CR2032-BS-6](https://datasheet.lcsc.com/datasheet/pdf/77e002a0853f5a785aad9598d819c694.pdf?productCode=C22363833) and [BS-06-B4AK005](https://datasheet.lcsc.com/datasheet/pdf/124bb5bda75894c9e52e307afe369a3b.pdf?productCode=C964766) span 31.9 and 31.55 respectively, already beyond the PCB diameter. Keystone 3000 is a 12 mm cell clip. The [cell current limits and protection questions](coin-retail.md) remain separate from these mechanical checks.
