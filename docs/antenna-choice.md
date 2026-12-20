# Buy or print the 915 MHz antenna?

**December 19, 2026 · Test the Amphenol chip first.** Keep the US 915 MHz radio study separate from the antenna geometry decision. Retire the present printed meander as the default. Neither the chip nor the trace has demonstrated the 500 m link. No part has been ordered or reserved.

## Best stocked chip to test

[Amphenol ST0643-00-N02-A](https://www.amphenol-cs.com/product/st064300n02a.html) · [LCSC C26426258](https://www.lcsc.com/product-detail/C26426258.html) · [JLCPCB assembly](https://jlcpcb.com/partdetail/C26426258)

The independent storefront checks at 8:41 pm Pacific returned **10 LCSC, 10 screened for JLC assembly**. These inventories may overlap. JLC lists Extended SMT, Economic and Standard at component level. Confirm attrition, total part demand and stock at quote. The [dated raw records](antenna-stock.json) include the comparable codes and the individual quantity fields. Recheck with `python3 -B tools/check_stock.py C26426258`.

The [Amphenol drawing, pp. 1–2 and 5–6](https://datasheet.lcsc.com/datasheet/pdf/b0a224ccf975919088ea36f4f0443774.pdf?productCode=C26426258#page=5) shows why this is worth a test and why it cannot be a direct substitution.

- The ceramic body is 5.0 × 3.0 × 0.5 mm, each dimension ±0.15. It fits the height allowance. Retain the full **10 × 10 mm** antenna region and the particular patterned copper, plus space for the feed and matching network beside the opening. Its six 0402 positions include one unpopulated position on the reference design. The printed meander would be absent on this board.
- The vendor specifies **915–919 MHz**. That is a subset of 902–928 MHz. Select the intended legal US channels and modulation first. Recheck bandwidth under load. This device should be dropped if the chosen channel plan needs wider coverage than it can demonstrate. See the [US mode discussion](antennas.md#what-500-m-requires).
- The 65% efficiency and 1.8 dBi peak gain are vendor fixture results. The fixture is **80 × 40 × 1.2 mm**, with a specific ground, feed and matching circuit. Our board is Ø29.1 × 0.8 mm with a large aperture. Full-wave performance of the chip here is unknown. Neither a scalar fixture plot nor a nominally 50 Ω part defines that performance.
- The published opening occupies the original 100 mm² in the [placement test](pcb-feasibility.md). The alternate MAX position reclaims 17 mm² of that area. It cannot be combined with the vendor reference by assumption.

## Does moving the battery help?

The [additional numerical search](../tools/chip_fit.py) kept the 10 × 10 opening, Ø13.40 battery bore, 0.79 web and 5 × 6 GPS area. It allowed the cell and receiver to move, the receiver to turn and the GPS flat to move within the upper semicircle. It kept 0.20 mm edge clearance on copper. The receiver allowance combines the body with narrower, continuous rectangles over the land rows and optional stencil. The eight seeds per case use the same SciPy environment as the [pouch search](pouch-fit.md). Run `python3 -B tools/chip_fit.py`.

| Receiver envelopes | Best extra clearance | Interpretation |
| --- | ---: | --- |
| MAX body, lands and recommended stencil | −0.005 mm | Essentially tangent, some constraints violated. No robust solution found. |
| MAX body and lands only | +0.084 mm | Marginal even before checking stencil, routing or assembly. |
| Hypothetical 6 × 6 receiver allocation | +1.439 mm | Gives more room. The smaller [MIA-M10Q](https://jlcpcb.com/partdetail/C6990279) had zero JLC stock. |

This is a different search from the fixed-cutout exclusion proof. The extra clearance is a minimum over mixed constraints, including the remaining web margin. The search omits all other components, housing supports, matching pads and feed, and cannot prove general impossibility. A new receiver and placement both need a complete review.

## Other candidates

| Part | LCSC / JLC screen | Assessment |
| --- | --- | --- |
| [Abracon ACAG1204-915-T](https://abracon.com/datasheets/ACAG1204-915-T.pdf#page=2) · [C3284804](https://jlcpcb.com/partdetail/C3284804) | 461 / 461 | 15 × 15 corner region on its drawing. Larger than our allocation. |
| [MEGSINE MAN915C103](https://datasheet.lcsc.com/datasheet/pdf/a0ea430ffa7e79c38ebbf04ae3fa1b17.pdf?productCode=C42432011#page=4) · [C42432011](https://jlcpcb.com/partdetail/C42432011) | 356 / 356 | Calls for at least 50 × 30 mm ground. |
| [BAT BW915MNX1304](https://datasheet.lcsc.com/datasheet/pdf/594831841439580137fde772d437bce0.pdf?productCode=C49330096#page=5) · [C49330096](https://jlcpcb.com/partdetail/C49330096) | 4,480 / 4,484 | 16 × 40 mm ungrounded reference end. Larger than our board. |
| [Johanson 0915AT43A0026001E](https://www.johansontechnology.com/docs/1141/0915AT43A0026001E_3RQ5K0x.pdf) · [C17443637](https://jlcpcb.com/partdetail/C17443637) | 0 / 0 | 7 × 2 mm package, 902–928 MHz on its fixture. No immediate assembly stock. Legacy C2895677 also zero. |
| [BAT spring C496556](https://jlcpcb.com/partdetail/C496556) | 1,130 / 1,081 | Ø5 × 17 mm, taller than either available board face. Through-hole. See the [extended survey](lora-smd.md). |
| [ZIISOR TXGN-FPC-3308](https://datasheet.lcsc.com/datasheet/pdf/09f34fa4b1af22d31a890dc778b91d29.pdf?productCode=C454906#page=2) · [C454906](https://www.lcsc.com/product-detail/C454906.html) | 490 retail | A 33 × 8 mm flex plus 95 mm lead. Too long to lie flat in the Ø29.6 cavity. Possible external bench comparator. Requires connector, retention and hand assembly. |

## How to decide which works better

1. Compare **separate** actual-size RF test boards with the same stack, battery surrogate, ground, GPS opening, shell, feed reference and receiver. Put the Amphenol and its reference features on one. Use the [printed M7](lora-em.md) as a control only if the quote permits. No dormant second radiator or unterminated branch on either board.
2. Tune each independently. Measure return loss over the selected channels and coupling into a terminated GPS port with low stimulus first. Verify input protection before powering the transmitter. Control common-mode current on the test cable. Repeat beside a lossy surrogate, dry and damp, in several orientations.
3. Compare installed radiation and received packets at equal conducted power. Use the [range protocol](antennas.md#qualification-sequence) and log fresh GPS fixes reaching the Mac before the next five-minute deadline. A good VNA match alone can conceal high losses.
4. Hold the production collar until one variant passes the link, GPS, power and mechanical tests. Neither the [wire model nor the time-domain study](../em/README.md) contains the proprietary ceramic antenna. No head-to-head performance advantage has been established.
