# 915 MHz spring and surface-mount antenna screen

**December 19, 2026, Pacific time.** None of these additional parts has all three of the desired properties together — usable JLCPCB inventory, a suitable mounted envelope and documented 902–928 MHz performance on ground comparable to the collar's perforated Ø29.1 mm board. See the [antenna selection study](antenna-choice.md) for the Amphenol ST0643-00-N02-A and the leading chip candidates.

## Parts and availability

[The stock checker](../tools/check_stock.py) matched each MPN at both vendors except where marked unknown. The JLC columns show the displayed count and the lower of that count and the presale limit. These are snapshots. A final BOM quote must confirm allocation and fees. All matched records here were Extended parts listed for Economic and Standard assembly.

| MPN and LCSC page | JLCPCB page | LCSC | JLC displayed | JLC usable screen | Assembly |
| --- | --- | ---: | ---: | ---: | --- |
| [BAT BW915SNX17-5W2](https://www.lcsc.com/product-detail/C496556.html) | [C496556](https://jlcpcb.com/partdetail/C496556) | 1,130 | 1,131 | 1,081 | Through-hole manual, review flag, 2 placements minimum |
| [Vollgo VG915SNX17-5W2](https://www.lcsc.com/product-detail/C718842.html) | [C718842](https://jlcpcb.com/partdetail/C718842) | 780 | 790 | 787 | Through-hole manual, 2 placements minimum |
| [AntennaHome AH1G.302](https://www.lcsc.com/product-detail/C42395531.html) | [C42395531](https://jlcpcb.com/partdetail/C42395531) | 165 | Unknown | Unknown | LCSC lists through-hole, no matching JLC record returned |
| [Proant PRO-OB-471](https://www.lcsc.com/product-detail/C3284038.html) | [C3284038](https://jlcpcb.com/partdetail/C3284038) | 1 | 1 | 1 | SMT |
| [Molex 2081420001](https://www.lcsc.com/product-detail/C3285233.html) | [C3285233](https://jlcpcb.com/partdetail/C3285233) | 0 | 0 | 0 | SMT |
| [Linx ANT-915-USP410](https://www.lcsc.com/product-detail/C6860686.html) | [C6860686](https://jlcpcb.com/partdetail/C6860686) | 0 | 0 | 0 | SMT |
| [Ignion RUN NN02-224](https://www.lcsc.com/product-detail/C5702652.html) | [C5702652](https://jlcpcb.com/partdetail/C5702652) | 0 | 0 | 0 | SMT |
| [Ignion NANO NN02-101](https://www.lcsc.com/product-detail/C5702650.html) | [C5702650](https://jlcpcb.com/partdetail/C5702650) | 0 | 0 | 0 | SMT |
| [Ignion NN02-201](https://www.lcsc.com/product-detail/C5126724.html) | [C5126724](https://jlcpcb.com/partdetail/C5126724) | 0 | 0 | 0 | SMT |
| [Ignion NN01-110](https://www.lcsc.com/product-detail/C7321102.html) | [C7321102](https://jlcpcb.com/partdetail/C7321102) | 0 | 0 | 0 | SMT |
| [Pulse ANT1204LL05R0915A](https://www.lcsc.com/product-detail/C3285088.html) | [C3285088](https://jlcpcb.com/partdetail/C3285088) | 0 | 0 | 0 | SMT |

## What the drawings change

- **The BAT spring has a 5 mm coil diameter.** The [BAT drawing, revision A01, p. 6](https://datasheet.lcsc.com/datasheet/pdf/bb891bfcf2a6e7434fde3995b61f1155.pdf?productCode=C496556#page=6) identifies the 2 mm dimension as the bent terminal and the 17 mm dimension as overall length. [The current model](../mechanical/build_fit.py) leaves 2.44 mm above the top PCB face and 3.24 mm below the bottom face before tolerances. A horizontal coil on either face fails. A board cutout would require a new mechanical and RF study. The efficiency table samples 910, 915 and 920 MHz only. The Vollgo model also requires manual insertion. Its full drawing and clearance remain unverified. The AntennaHome listing specifies Ø5 × 24 mm.
- **The Linx chip depends on a large ground plane.** [Linx, p. 8, Figure 9](https://xonstorage.z8.web.core.windows.net/pdf/linxtechnologies_ant915usp410_apr22_xonlink.pdf#page=8) recommends at least 38 × 84 mm of ground, with the antenna over a cleared area along the upper board edge. The collar cannot reproduce this geometry.
- **The small ceramic and booster bodies do not establish small-board performance.** [Molex's application specification, pp. 13–15](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/applicationspecificationspdf/208/208142/2081420001-AS.pdf#page=13) describes a 90 × 90 mm ground experiment. [Ignion's Wi-SUN study, pp. 7–11](https://ignion.io/files/AN_Wireless-Smart-Ubiquitous-Network-Wi-SUN-for-Smart-Meter.pdf#page=7) includes 915 MHz measurements on three boards. Its smallest sample is 76 × 20 mm. These are reference setups. The other zero-stock Ignion entries are sourcing leads only, with band and matching suitability still open.
- **The Proant radiator exceeds the board diameter.** The [PRO-OB-471 specification, p. 1](https://datasheet.lcsc.com/datasheet/pdf/7f4fc9a916470b2b42a2855a97c8032c.pdf?productCode=C3284038#page=1) gives 34.00 × 11.53 × 4.93 mm. The body alone is too long and too tall.

For a stocked chip trial, retain access to the feed and an adjustable matching network. Sweep the assembled unit at both band edges and the center, then check packet delivery with the actual enclosure, battery and a representative body load. A deep return-loss minimum alone cannot establish radiated efficiency.
