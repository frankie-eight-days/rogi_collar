# Collar battery qualification

**December 19, 2026 · Open for sourcing and fit. No pack approved.** No currently supported cell from an approved source was verified to fit the Ø13 mm allowance with terminals and deliver the modeled peaks. The VARTA reference SKUs have an end-of-life notice. The most promising high-current pouch lead, VCELL VP301020, requires a different mechanical arrangement and source qualification. Do not release the enclosure or charger against these references.

## Pack current and capacity

The [power model](../tools/power_budget.py) screens battery-terminal loads at 3.0 V under load and 80% conversion efficiency. The table assumes **3.0 V GNSS and the low-power PA matched for +14 dBm**. These are calculated scenarios. The GNSS startup duration, peak waveform, cell impedance under load and cold performance need measurement.

| Load | Battery draw | DTP301120SH, 40 mA continuous | CP1240 A4X, 98 mA continuous |
| --- | ---: | --- | --- |
| GNSS acquisition | 24.3 mA | Within rating | Within rating |
| LoRa report | 39.4 mA | Only 0.6 mA margin | Within rating |
| Find tracking and transmit | 54.2 mA | Exceeds documented rating | Within rating |
| GNSS startup | 132.1 mA | Exceeds documented rating | Requires pulse qualification |
| Startup and transmit together | 164.4 mA | Exceeds documented rating | Exceeds 147 mA pulse screen |

**High-power path.** With the [915 MHz matching network for +22 dBm](power.md#what-changes-with-the-rf-matching-network), a +14 dBm report requires 133.59 mA and Find tracking plus TX requires 148.34 mA. The second estimate already exceeds the VARTA pulse screen. At +22 dBm the corresponding loads are 172.09 and 186.84 mA. Startup overlapping TX draws 258.59 mA at HP +14 or 297.09 mA at HP +22. Both exceed even the VP301020 vendor's peak claim.

**Lower GNSS supply sensitivity.** Holding the assumed 100 mA inrush constant and reducing just its supply from 3.0 V to 1.8 V saves (3.0 − 1.8) × 100 / (3.0 × 0.8) = 50 mA at the pack. That would give 82.09 mA startup and 114.40 mA during accidental LP transmit overlap. This makes the GRP1240G1 worth verifying for sequential LP operation. The threshold depends on actual regulator performance, receiver current and interface loads. Report-only TX remains unchanged.

Avoid simultaneous startup and transmission, including after resets. Verify actual peak and pulse repetition at the cell, including the protection circuit, cable and startup of downstream regulators. The model's illustrative 16-hour typical case with 3.0 V GNSS and LP TX needs about 25 mAh nominal at 70% usable energy. Its poor-reception case needs about 66 mAh. Either reference could run short under trees even if its peak-current problem were solved.

## Current mechanical allowance

The [fit study](../mechanical/build_fit.py) uses a 7.92 mm shell with two 0.72 mm faces, giving **6.48 mm** inside. This supersedes the initial 6.40 mm thickness example. A Ø13.00 × 4.72 mm cylinder occupies a Ø13.40 mm through-opening in the PCB, giving 0.20 mm nominal radial clearance. The axial stack from the lower inside face is 0.10 mm gap + 1.50 mm reserved relief + 4.72 mm cell allowance + 0.16 mm upper gap = 6.48 mm. The assumed cell must have short tangential terminations and insulation compatible with this space. These gaps are a geometric allowance only. They have not been qualified for production variation, ordinary cell growth, restraint, protected lead routing or venting.

## Rechargeable button cell

**VARTA CoinPower CP1240 A4X, type 63124.** [VARTA's application data](https://www.varta-ag.com/en/industry/smart-patch) list 50 mAh nominal and 98 mA continuous or 147 mA for two seconds. The [preliminary cell sheet, March 2022, p. 1](https://catalogue.texim-europe.com/getfile.ashx?id=134493) lists higher limits of 106 and 156 mA for bare SKU 63124201512. Use the lower numbers for screening. Require an orderable variant's limits for pulse duration, repetition, temperature and state of charge. The initial impedance spec at 1 kHz cannot predict startup voltage sag by itself.

- The historical sheet rates 49 mAh at 0.2C, room temperature, from 4.3 to 3.0 V. The nominal value is 50 mAh at 3.7 V average, or 185 mWh. It specifies 4.30 ± 0.05 V CC/CV, 25 mA standard initial current and 1.1 mA termination by current. Temperature derating applies. A 4.2 V charge cannot be credited with that full capacity without data. These values apply only to the cited cell.
- **Bare cell** measures up to Ø12.2 × 4.1 mm without tags. [VARTA drawing 805403, p. 1](https://catalogue.texim-europe.com/getfile.ashx?id=134494) shows a factory-tagged, insulated assembly 63124201034. Its body thickness reaches 4.72 mm and the specified transverse span reaches 13.0 mm. Tag projections require separate space. The positive leg height of 6.60 mm and negative projection of 2.50 mm above the body are reference dimensions. At 4.42 mm nominal body thickness the latter implies about 6.92 mm overall, exceeding the current 6.48 mm cavity even without a board.
- **Venting and growth are separate checks.** The [CoinPower handbook, pp. 35 and 38](https://www.varta-ag.com/fileadmin/varta/industry/downloads/products/lithium-ion-cells/VARTA_CoinPower_tec_handbook_en_geschuetzt.pdf#page=35) describes up to 1.5 mm of axial travel for safe venting across the family. A conservative study reserving that travel above the 4.72 mm body uses 6.22 mm before walls, board and projecting tags. The [July 2024 handling guide, §§3 and 6.12–6.13](https://www.varta-ag.com/fileadmin/varta/industry/downloads/products/lithium-ion-cells/CoinPower_Handling_Precautions_and_Prohibitions.pdf#page=7) identifies 0.5 mm as the A4X vent-opening point. Neither figure establishes ordinary axial or radial growth over life. Obtain those limits and preserve the circumferential vent path and housing pressure relief, including when sealed against rain.
- The A4X lacks an internal current interrupt device. VARTA requires external protection against excessive charge, discharge and current, plus charge shutdown on vent activation. Keep the protection electronics isolated from potential leakage. Use an approved termination. Never reflow the cell or solder directly to its can. A factory-wired, keyed pack would allow final connection after JLC assembly.
- **Sourcing hold.** [VARTA's May 2024 notice, pp. 1–2](https://www.anglia.com/registration/pcn_ptn/docs/ptn/PTNVAR20240326.pdf) lists bare SKU 63124201512 and assemblies 63124201034, 63124201036, 63124201033 and P-26-00989 with final delivery in January 2025. A family listing does not establish continued availability of those SKUs. A supported replacement, current drawing and volume-one quote remain open.

## Alternatives with active vendor listings

**Closest electrical lead.** [VCELL Power VP301020, 50 mAh version](https://www.vcellpower-battery.com/3.7v/301020-3-7v-50mah-rechargeable-lithium-polymer-battery.html) lists 3.7 V nominal, 4.2 V charge cutoff, 2.75 V discharge cutoff, built-in protection and a 22.5 × 10.5 × 3.2 mm maximum body. The stated 1.5C continuous and 5C for less than 3 s translate to 75 and 250 mA. This clears the individual modeled peaks on paper. It cannot use the circular cutout. The rectangular diagonal is 24.83 mm, and the space below the board is only 3.96 − 0.72 = 3.24 mm before components, leaving 0.04 mm even over blank board. An offset pocket or board revision would be necessary. The vendor leaves the wire and connector undecided. Obtain a controlled drawing that includes protection, wiring and expansion, supported pulse repetition, terminal sag over temperature, MOQ and an approved-source listing before considering a substitution.

| Candidate | Published specification and decision |
| --- | --- |
| [EEMB LIR1240, ZJQM-RD-SPC-H2394 p. 3](https://eemb.oss-accelerate.aliyuncs.com/uploads/20230323/c7cc5e3f7d06280d829e23a38b65c52f.pdf#page=3) | Ø12.1 × 4.3 mm maximum, 50 mAh nominal. The 1C maximum discharge gives 50 mA. No higher pulse rating established. |
| [Grepow GRP1240G1](https://www.grepow.com/button-cell-battery/grp1240.html) | Ø12 × 4.1 mm, 55 mAh, 3.85 V nominal and 4.4 V full. The table labels 2C without specifying direction. If it applies to discharge, 110 mA would cover the 1.8 V sequential LP startup case only among the startup scenarios above. Obtain a factory-insulated tangential assembly drawing, a discharge rating and a compatible charge/protection spec. The page's generic 10C customization claim does not qualify this SKU. |
| [Grepow GRP1625ET](https://www.grepow.com/button-cell-battery/grp1625.html) | Ø16 × 2.5 mm, 43 mAh, explicitly listed for 10C discharge. Too wide even before tabs. Its 4.45 V full-charge specification differs from the other references. Grepow is an engineering lead for a smaller high-rate derivative only. |
| [Panasonic CG-420B, pin cell, p. 9](https://energy.panasonic.com/dam/master/pdf/jp/material/lithium-ion/Introduction_of_pin_type_lithium_ion_batteries_JP_240701.pdf#page=9) | Ø4.7 × 20 mm maximum, 27 mAh rated, 54 mA continuous. Too long for the opening. No qualifying pulse allowance established. |

The manufacturer listings establish engineering leads only. No exact approved-retailer match with protected dimensions, short terminations, safe charging data and adequate pulse rating was verified. A similar size code on a replacement earbud pack cannot establish identity.

## Protected pouch reference

[SparkFun PRT-25270](https://www.sparkfun.com/polymer-lithium-ion-battery-40mah-jst-sh.html) showed $7.39 each before freight and tax. It would require a **sourcing exception**. [Data Power DTP301120SH, E-SPE-0328-01 v1.0, pp. 4 and 7–9](https://cdn.sparkfun.com/assets/4/f/c/6/3/SPE-DTP301120SH-3.7V-40mah-En-1.0V.pdf#page=4) gives these bounds.

- Use the assembled maximum **22 × 11.5 × 3.5 mm** from p. 9. The 20 × 11 × 3 mm dimensions on p. 4 describe only the cell. Allow for the 21.5 ± 3 mm lead assembly, JST SHR-02V-S-B plug, mating connector, cable bend and strain relief. Verify the exact connector and pin polarity on receipt. The product page's pitch description conflicts with the SH designation. The 24.8 mm body diagonal fits the outer circle in isolation. The 3.5 mm thickness already exceeds the illustrative 3.1 mm stack allowance under the GNSS module. Offset placement and manufacturer-specified expansion clearance remain open.
- Rated 40 mAh at 3.7 V nominal, standard discharge 8 mA to 2.4 V. Budget less energy at a 3.0 V system floor. Maximum continuous discharge is 40 mA. No higher pulse rating was established. The PCM's fault threshold cannot serve as a permissible load current.
- The pack specifies 4.20 V CC/CV, 8 mA standard, 20 mA maximum continuous charge and 0.4 mA termination. Charging range is 0–45 °C and discharge range is −20–60 °C. Check cell temperature independently. The two-wire harness has no dedicated thermistor lead.

## Approved-source search

The [Amazon US AKZYTUE 301020](https://www.amazon.com/dp/B07TWHGHW4) listing describes a protected 40 mAh pack, 3 × 10 × 22 mm, 50 mm wire and 1–3 mm tolerance. It gives charge current in capacity units and omits a usable discharge limit. Reject it for this build without a controlled pack specification. The [McMaster coin-cell catalog](https://www.mcmaster.com/products/coin-cell-batteries/) and [LCSC battery catalog](https://www.lcsc.com/category/4.html) did not yield a verified small rechargeable protected equivalent in this search.

Before committing to a pack, confirm an exact source, price and minimum quantity, maximum finished dimensions with end-of-life expansion, protected pulse capability and loaded voltage, charging limits and fault recovery. Confirm battery retention and insulation with a fit model, then bench-test the electrical and thermal limits off the animal.
