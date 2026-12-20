# Rogi Home G · Five assembled base stations

**20 December 2026 · USD · Saved in the [JLCPCB cart](https://cart.jlcpcb.com/shopcart/cart).** The selected build plan is five stations and five [individual D1 collars](../../panel/five-quote-2026-12-20.md). Both jobs are saved and unchecked. No order, payment or factory approval has been submitted. The separate two-station comparison is outside the cart.

[Pin-one guide](pin-one.svg) · [Gerbers and drills](Rogi-Home-G-Gerbers.zip) · [BOM](Rogi-Home-G-BOM.csv) · **[Cart CPL r2](Rogi-Home-G-CPL-r2.csv)** · [JLC placement readback](preview-top.csv) · [CAM layers](layers.png) · [File checksums](cart.sha256)

## Joint cost

| Item | Five stations | Five collars | Combined |
|---|---:|---:|---:|
| Bare PCB fabrication | $46.77 | $84.29 | $131.06 |
| Standard assembly, including components | $281.44 | $334.53 | $615.97 |
| Merchandise in cart | $328.21 | $418.82 | $747.03 |
| Estimated rail removal, additional | $3.31 | $3.31 | $6.62 |
| Before freight | $331.52 | $422.13 | $753.65 |
| Estimated shipping to the U.S. | $31.20 | $39.16 | $39.16 |
| Estimated prepaid import fee on merchandise at 35% | $114.87 | $146.59 | $261.46 |
| **Estimate with shipping, rails and import fees before sales tax** | **$477.59** | **$607.88** | **$1,054.27** |

The first two columns use separate shipping. The U.S. cart showed $786.19 for both jobs together including $39.16 UPS Express Saver (DDP) freight. Shared shipping saves an estimated $31.20. The cart subtotal excludes the provisional $6.62 rail charges and showed no import fee or sales tax line. The U.S. estimate supersedes the earlier country default.

[JLCPCB's U.S. tariff table, section 2.1](https://jlcpcb.com/help/article/us-tariff-policy-faq) lists 35% advance collection for both PCB and SMT. The separate stencil rate applies to a standalone product. This estimate applies 35% to $747.03 of merchandise. Verify the actual taxable amount and prepaid fee before paying. [DDP](https://jlcpcb.com/shipping) means the seller collects the import fee at checkout. Do not add it twice. The [under-$800 exemption is suspended](https://www.help.cbp.gov/s/article/Article-1919?language=en_US).

For planning, a [10.75% combined sales tax rate](https://cdtfa.ca.gov/taxes-and-fees/rates.aspx) adds $80.31 on merchandise alone or $113.33 if the entire $1,054.27 is taxable. Budget roughly **$1,135–$1,170** before additional engineering charges. The [vendor's checkout estimate](https://jlcpcb.com/help/article/about-us-state-sales-and-use-taxes) and [tax treatment of import duties](https://cdtfa.ca.gov/taxes-and-fees/use-tax/foreign-purchases.htm) govern the final calculation. These are illustrative totals. The purchase would exceed the $400 stretch budget. Batteries, antennas, cables, enclosures and other off-board hardware are outside this quote. No coupon, rush service or independent stencil order is assumed.

The combined selection showed 2.43 kg even though separate estimates showed 0.59 and 2.35 kg. Recheck freight at checkout. JLC estimated shipment on December 27, 2026 with both jobs ready. The estimate can move with factory questions and proof review.

## Station quantity comparison

JLC required five bare boards. The minimum assembly option populates two. The two jobs used the same fabrication process, BOM, CPL r2 and top-only assembly settings. Five assembled boards cost $101.81 more including rail removal, about $33.94 per additional assembly.

| Charge | Two assembled | Five assembled |
|---|---:|---:|
| Five boards, including via treatment | $46.77 | $46.77 |
| Setup | $25.75 | $25.75 |
| Assembly stencil | $8.27 | $8.27 |
| Parts including attrition and minimums | [$80.86](parts-2.csv) | [$180.34](parts-5.csv) |
| Feeder loading | $62.00 | $62.00 |
| SMT assembly | $2.39 | $3.73 |
| Placement confirmation | $0.45 | $0.45 |
| Packaging | $0.50 | $0.50 |
| Special components | $0.40 | $0.40 |
| **JLC total** | **$227.39** | **$328.21** |
| Additional rail removal | $2.32 | $3.31 |
| **Before shipping and review fees** | **$229.71** | **$331.52** |
| Per assembled station | $114.86 | $66.30 |

PCB pricing includes $8 base, $17.15 for via covering, $17.20 ENIG, $3.37 via plating and $1.05 production-file confirmation. No X-ray or hand soldering charge appeared separately. Assembly remarks are priced after review. U12 is flagged for review and J5 shows special handling. Standard timing was three PCB days, three to four assembly days and an additional day for advanced options.

Five stations require 420 fitted components. The quote billed 696 pieces across 19 Basic and 21 Extended codes. Two stations require 168 fitted and billed 504. The excess reflects purchasing rules and process allowances. Do not count on receiving loose spares. See [part numbers, sourcing, stock screen, minimums and price breaks](../assembly.csv). JLC accepted all 40 exact codes at both quantities. Stock is subject to change.

**If reuploading**, the matcher repeatedly picked CH340C C7464026 with a shortage and left J5 and U12 at quantity zero. Use [WCH C84681](https://jlcpcb.com/partdetail/WCH_Jiangsu_Qin_Heng-CH340C/C84681) for U2 and explicitly select J5 C160391 and U12 C2827824. Confirm the correct quantities and a priced line for each. The saved cart had 40 selected codes and an empty unselected list. Do not rely on the headline match count.

## Review before production

The [guide](pin-one.svg) uses physical Gerber pin coordinates and JLCPCB's readback. It is a local reference for checking the engineer-prepared files. JLC's [placement confirmation](https://jlcpcb.com/help/article/how-to-check-and-confirm-parts-placement-before-assembly) is still pending. Both confirmation switches were saved as Yes. “Do not confirm automatically” was checked in both dialogs. Recheck these choices after any edits and review both proofs promptly.

![Top view with physical pin-one and cathode lands, JLC rotations and connector directions](pin-one.svg)

1. **USB-C J1**. The handoff CPL centered the metal shell. JLC's initial C165948 preview placed its tails entirely below the pad row. The [r2 policy](placement-policy-r2.json) keeps all 15 angle corrections and translates J1 only, from Y −151.250 to −149.840 mm. X stays 124.000, rotation 0°. Slot centers predict a catalog origin of −149.826 mm, the pegs −149.856 mm. The revised preview showed the contact row on the lands and the mouth beyond the edge. Check both pegs, all four slots and the tails on the final proof. The two front slots measure 0.60 × 1.20 mm against 0.60 × 1.40 mm on the [HRO drawing, Rev A p. 1](https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948). Contact pad lengths and edge setback also differ. The exact model fits nominally with about 0.90 mm lip overhang. Require factory acceptance of these tolerances. Do not apply the shift a second time.
2. **U12 mask and paste**. The closest rounded copper edges are 0.1291 mm apart, including SCL pin 2 to grounded pin 3. Centers projected onto the rounded corners leave 0.300 and 0.050 mm along the two axes. Subtracting two 0.0875 mm radii from that diagonal gives 0.1291 mm. The plotted mask grows by 0.05 mm per side and leaves only 0.0291 mm. These are below the [published 0.15 mm different-net SMD gap and 0.10 mm green mask bridge](https://jlcpcb.com/capabilities/pcb-capabilities). Require explicit copper acceptance and a viable mask proposal with separate paste deposits. A 1:1 mask alone cannot enlarge the copper gap. Keep both sensing ports clear, with [no board wash](https://sensirion.com/media/documents/6D95AA80/6840311F/HT_Handling_Instructions_SHTxx.pdf#page=5).
3. **U5 thermal pad**. Require [epoxy fill, planarization and copper capping](https://jlcpcb.com/help/article/pcb-via-covering) for the 201 × 0.30 mm vias. Each of the four under U5.17 lies within a paste opening. Confirm four 0.70 mm square windows covering about 68% of the 1.70 mm square center and review the perimeter stencil. Keep 12 probe holes, four mounting holes, four USB shell slots and five nonplated guide holes open. Check [TI's RGT0016B drawing p. 46](https://datasheet.lcsc.com/datasheet/pdf/e5a19d47a6734993951051890f7e65b7.pdf?productCode=C54313#page=46) for the supplied package.
4. **Radio and stack**. Verify U1 C5124422 uses the [IPEX RF path](../antenna.md), including the physical link on the module. The jack appears at lower right. The preview cannot establish its electrical selection. Confirm a separated 38 × 54 mm board from the 70 × 70 mm process frame. Cart settings are Standard, top only, green FR-4, white legend, 1.6 mm four-layer JLC04161H-3313, 1 oz outer, 0.5 oz inner and ENIG. The selected stack has 0.0994 mm outer prepreg. No impedance adjustment or test coupon was requested. Ask CAM to review local copper balance. Test both USB plug orientations under sustained traffic per the [electrical review](../physics/README.md). D+ ties measure 4.27 mm between centers and 2.82 mm beyond the lands.
5. **Collar job**. Retain its distinct 0.8 mm process, double-sided assembly and [AE501 orientation and U401 mask checks](../../panel/placement-review/README.md). The station settings apply only to Home G.

## Instructions read back from the station cart

**PCB remark**

> Epoxy fill & copper cap 0.30 mm vias only incl 4 in U5 pad 17. Leave PTH open. Check copper balance and U12 0.129 mm pad gap, 0.029 mm mask web. Confirm 1:1 mask or send CAM proposal for approval.

**Assembly remark**

> Rev G, USB down. Verify pin 1. U1 lower left, confirm RF path to IPEX lower right. U2/D2/U5 lower left. U3/U10 lower right. U4/U6/U7/U8 upper left. U9/U11/U12/U13 upper right. D1/D3 cathodes right. Q1-3 drains left. J3/J5 pin 1 right, J4 left. Confirm J1 C165948 against 4 slots (front 1.20 vs 1.40 mm), pegs and tails. Verify U5 pad 17 filled/capped, 4 paste windows. Keep U11/U12 ports clear of flux, coating and glue. No wash or substitutions. Send placement and stencil for approval.

## Evidence and limitations

The saved board and all three original files matched [the incoming hashes](../handoff-checks.json). Only the placement export changed. The original CPL remains the baseline. Use r2 in this JLCPCB job. The PCB, schematic, BOM, Gerber archive, footprint origins and mechanical model are unchanged. The [verification script](../../../tools/home/check_jlcpcb.py) runs from the repository root with `python3 -B tools/home/check_jlcpcb.py`. It checks the saved evidence offline. Recheck availability and price after any cart change.

KiCad 10.0.4 reported zero ERC, refilled DRC, parity and unconnected findings. Konnect manufacturing preflight returned READY. Its separate per-sheet review returned NOT READY with three decoupling errors and 13 warnings. The flattened schematic and IPC data show C18/C25 on VBUS, C14/C15 and local bypasses on 3V3, and R30/R31 on the shared I²C bus. There is no 10 µF bulk part directly on USB VBUS. NRST relies on the [STM32WLE5 internal pull-up, DS13105 Table 76](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=115). Verify reset and supply transients on hardware. The 339 schematic pin/net pairs matched the board after normalizing the slash in the U1.24 name. The three extra board pairs are mechanical JST anchors. J2, TP1–12 and H1–4 remain bare.

Six independent checks covered the radio and flash, USB and translators, power, sensors, connectors, and LEDs with MOSFETs and passives. The review compared the schematic, IPC lands, manufacturer orientation, catalog codes and the live model. The 84 label centers and angles were read from the simplified top view relative to U1 and U13. This checks relative geometry and rotations. The overlaid contacts and Gerbers provide the alignment check. A model cannot establish final machine registration or fitted-device polarity.

Key references include [Ebyte p. 9](https://datasheet.lcsc.com/datasheet/pdf/7bbcad7506ab0c3fe9d5c6ca821e3409.pdf?productCode=C5124422#page=9), [Winbond p. 6](https://datasheet.lcsc.com/datasheet/pdf/d009d960f1daec6149edaa35b7dae856.pdf?productCode=C97521#page=6), [JST SH pp. 1–3](https://www.jst.com/wp-content/uploads/2025/06/eSH.pdf), [MAX17048 Rev 7 p. 6](https://www.analog.com/media/en/technical-documentation/data-sheets/max17048-max17049.pdf#page=6), [SHT4x v7.3 p. 17](https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf#page=17) and [LPS22HH Rev 2 pp. 55–56](https://www.st.com/resource/en/datasheet/lps22hh.pdf#page=55). The [green](https://datasheet.lcsc.com/datasheet/pdf/de342fde3322df0797012cd7a04e2194.pdf?productCode=C2297#page=2) and [yellow](https://datasheet.lcsc.com/datasheet/pdf/3f6a14f9ea2fc39f6e05d2ab0fa53e2b.pdf?productCode=C2296#page=2) Kento drawings call the cathode pin 2. KiCad labels it pad 1. The physical cathodes belong on the right.
