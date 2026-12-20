# Low-profile GPS for the removable coin cell

**December 19, 2026 · Prototype option only.** Use the u-blox **ZOE-M8Q-0** for a top-side fit study over a bottom LIR2032 holder. Its integrated TCXO, SAW filter and LNA reduce the number of external parts. The receiver fits a provisional **4.60 × 4.60 × 1.27 mm** envelope before adjacent parts. The battery current and installed antenna performance remain open.

## Stock and lifecycle

The [project checker](../tools/check_stock.py) matched exact part numbers at 21:05 Pacific. JLC screen quantity is the lower of displayed stock and the assembly presale limit. Both entries are Extended SMT, X-ray flagged, with a minimum of one. Prices come from the linked JLC detail records. Recheck attrition, assembly eligibility and actual BOM allocation before ordering.

| Receiver | LCSC retail | JLC displayed / screen | Tier | 1–9 each |
| --- | ---: | ---: | --- | ---: |
| [ZOE-M8Q-0](https://jlcpcb.com/partdetail/C7398634) | [C7398634](https://www.lcsc.com/product-detail/C7398634.html) · 10 | 10 / **9** | Standard | [$12.3832](https://cart.jlcpcb.com/shoppingCart/smtGood/getComponentDetail?componentCode=C7398634) |
| [ZOE-M8B-0](https://jlcpcb.com/partdetail/C7169936) | [C7169936](https://www.lcsc.com/product-detail/C7169936.html) · 3 | 3 / **3** | Economic or Standard | [$52.8345](https://cart.jlcpcb.com/shoppingCart/smtGood/getComponentDetail?componentCode=C7169936) |

[u-blox ended shipments](https://content.u-blox.com/sites/default/files/documents/ZOE-M8Q-B-G_EOL_%28UBXDOC-304424225-18301%29.pdf) of ZOE-M8Q-0-10 and ZOE-M8B-0-11 on July 30, 2026. Confirm the full type label and storage condition of residual stock. The successor [MIA-M10Q-00B](https://jlcpcb.com/partdetail/C6990279) screened at zero at both suppliers. It has [53 pads, 1 mm maximum profile and up to 100 mA inrush](https://content.u-blox.com/sites/default/files/documents/MIA-M10Q_DataSheet_UBX-22015849.pdf#page=14). It needs its own footprint. [Quectel LS550G](https://www.quectel.com/product/gnss-ls550g-00/) measures 5 × 5 × 1.05 mm, with no confirmed JLC code in this search. The stocked [LC76G](https://www.quectel.com/product/gnss-lc76g-series/) and [SIM65M](https://www.simcom.com/product/SIM65M.html) exceed 2 mm height.

## Placement and escape

[ZOE-M8 datasheet R10, pp. 18–19 and 24](https://content.u-blox.com/sites/default/files/ZOE-M8_DataSheet_UBX-16008094.pdf#page=24) and [integration manual R10, Figs. 1 and 13](https://content.u-blox.com/sites/default/files/ZOE-M8_HIM_UBX-16030136.pdf#page=20) define the following geometry.

- The body is 4.5 ± 0.1 mm square. The study conservatively sums 1.10 mm maximum body, 0.065 maximum land projection and 0.10 provisional solder allowance, rounded up to 1.27. Verify the mounted height and lid tolerance with the assembler. This is a body allowance only.
- Use 51 circular Ø0.27 mm lands with equal paste openings, 0.50 pitch and a recommended 80 µm stencil. In PCB top view A1 is upper left. The rows A B C D E F G H J run from Y = +2 to −2 mm. X = (column − 5) × 0.5 mm. Occupied columns by row are `123456789 / 19 / 1345679 / 13469 / 1379 / 134679 / 1345679 / 19 / 123456789`. Reconcile the bottom-view drawing with pin names before library release.
- Point RF_IN A4 at (−0.5, +2.0) toward the GPS feed. Grounds A3 and A5 flank it. Keep continuous ground under the short 50 Ω line and module. J4/J5 carry RX/TX. The 0.23 mm pad gap cannot carry a 0.10 mm track with 0.10 clearance each side. At the center of four occupied sites a Ø0.45 via ring leaves 0.354 − 0.135 − 0.225 = **−0.006 mm** clearance. Escape through missing sites or outside the array. Screen each ground and strap once the holder's opposing copper is known.
- Reserve J7/J8 for a 32.768 kHz crystal or qualify a time source, H9 for backup, and J1/J2 for VCC. The Q version's low-current mode requires a local 1.0–2.2 µH inductor between H1 and G1, a 4.7 µF capacitor and correct enable straps or programming. See [manual pp. 6–7, 19, 29–30](https://content.u-blox.com/sites/default/files/ZOE-M8_HIM_UBX-16030136.pdf#page=6). The B version uses H1 and G1 as VCC and needs compatible 1.8 V I/O. Do not exchange the two on an unmodified board.

## Energy and startup

The [M8Q datasheet, pp. 6, 21–22](https://content.u-blox.com/sites/default/files/ZOE-M8_DataSheet_UBX-16008094.pdf#page=21) specifies 2.7–3.6 V VCC, 50 mV peak-to-peak ripple maximum and 1.4–3.6 V backup. Keep the 4.2 V charged cell off both pins. With GPS and GLONASS, nominal cold/hot fixes take 26/1 s under the stated signal conditions. Both versions quote 15 µA hardware backup with a 3 V backup rail and RTC crystal. The [M8B datasheet R07, pp. 22–23](https://content.u-blox.com/sites/default/files/ZOE-M8B_DataSheet_UBX-17035164.pdf#page=22) requires 1.71–1.89 V VCC.

| GPS + GLONASS case | Typical acquisition / continuous tracking | Supply sizing at 1 Hz bandwidth | Estimated battery current at sizing load | 16 h good / typical / poor, mWh |
| --- | ---: | ---: | ---: | ---: |
| M8Q, 3 V, internal DC/DC enabled | 28 / 25 mA | 67 mA | 90.84 mA | 38.12 / 117.19 / 320.32 |
| M8Q, 3 V, DC/DC disabled | 45 / 40 mA | 67 mA | 90.84 mA | 55.94 / 182.18 / 501.38 |
| M8B, 1.8 V | 45 / 40 mA | 70 mA | 59.59 mA | 37.01 / 113.31 / 309.59 |

These are [power model](power.md) sensitivities. Substitute the first two current columns for acquisition, tracking and the assumed 10 ms startup allowance in [the script](../tools/power_budget.py). Hold all other assumptions fixed, including the conservative MAX backup allowance, +14 dBm low-power path, 3 V loaded cell and 80% conversion for peaks. **The 1 Hz measurement cannot bound fast startup transients.** Measure inrush, pulse width, backup switchover, holder resistance and brownout margin. Against the [EEMB cell](coin-retail.md)'s 168.35 mWh planning budget, M8Q with DC/DC leaves 51.16 mWh in the middle case and exceeds the highest documented 70 mA discharge test during the supply-sizing case. Its nominal energy margin does not qualify the cell.
