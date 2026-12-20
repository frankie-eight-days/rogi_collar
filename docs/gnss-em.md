# Can the collar receive GPS?

**December 19, 2026 · Proceed to an instrumented prototype only.** The Pulse ANT3216LL15R1575A fits the proposed edge allocation. The available measurements cannot establish its installed match, sky coverage or isolation from the transmitter. I found no public model of this chip that could reproduce its currents in the project’s solver.

## How far the board departs from the reference

The [Pulse data sheet, pp. 3–4](https://yageogroup.com/content/datasheet/asset/file/DATASHEET_ANT3216LL15R1575A#page=3) shows a 90 × 40 mm fixture, a 5 × 6 mm ground opening and a matching circuit without fitted values. It reports 70.51% efficiency and 2.01 dBi peak gain. Those numbers describe that fixture. Its plotted frequencies begin at 1.50 GHz, well above the 902–928 MHz transmitter.

The [mechanical study](../mechanical/fit.json) has 514.04 mm² of PCB after holes and flats. Removing the two [antenna reservations](antennas.md#what-fits-in-the-model) leaves at most **384.04 mm²** in projection for general ground before routing. This is 10.8% of the fixture’s corresponding 3,570 mm². Area alone gives no efficiency scaling law. At GPS L1 the free-space wavelength is 190.29 mm. The 29.1 mm board spans 0.153 wavelengths. The chip center and LoRa window center are 21.23 mm apart, roughly 0.11 wavelength at L1 and 0.065 at 915 MHz. They share a perforated ground. A free-space link calculation cannot establish isolation.

As an independent scale check, [Su and Lee, Figs. 8–10](https://www.jpier.org/ac_api/download.php?id=16053009#page=5) measured 41–47% efficiency over 1570–1580 MHz for a smartwatch loop with a 31 × 36 mm ground. With a wrist phantom 3 mm away, efficiency fell by 3.9 dB. That larger metal frame and human phantom illustrate sensitivity to loading. Neither the loss nor the gain can be assigned to this ceramic antenna beside a cat.

## Why the graph cannot define a simulated chip

Run `python3 -B tools/gnss_fixture.py` from the repository root. The [calculation](../tools/gnss_fixture.py) constructs two passive one-ports consistent with **all three printed reflection magnitudes**. These are mathematical counterexamples for the entire fixture. They are neither a simulated antenna nor a matching prescription.

| MHz | Pulse and both examples, S11 dB | Series example, Ω | Parallel example, Ω |
| ---: | ---: | ---: | ---: |
| 1551 | −10.0 | 41.11 − j28.89 | 40.71 + j28.61 |
| 1575 | −20.1 | 41.11 − j1.47 | 60.73 + j2.17 |
| 1602 | −10.0 | 41.11 + j28.89 | 40.71 − j28.61 |

The first example is an ideal series RLC. At a 50 Ω reference, the second has impedance 50²/Z₁, so its reflection coefficient is exactly −Γ₁. Even perfect agreement in magnitude leaves opposite phases. At −10 dB, 90% of incident power enters a one-port. A resistor can dissipate it all. None of these samples reveals radiation, polarization, field distribution or coupling to another port. Extrapolating either circuit to 915 MHz would give unsupported results.

## Model and alternative antenna checks

| Candidate | Evidence and limitation |
| --- | --- |
| [Pulse C5561910](https://jlcpcb.com/partdetail/C5561910) | The sheet supplies a pattern and scalar markers. I found no public complex S-parameters, validated equivalent circuit or internal 3D EM geometry for this exact part. |
| [KYOCERA AVX 9002137](https://www.kyocera-avx.com/product/9002137-gnss-glonass-beidou-galileo-chip-antenna/) · [C28347681](https://jlcpcb.com/partdetail/C28347681) | The vendor lists encrypted HFSS and CST models. The 1.0 × 0.55 mm body looks promising, but the [9002137-05 L1 reference, pp. 7–8](https://datasheet.lcsc.com/datasheet/pdf/44c38e8b4b0b802024ce334d06debb88.pdf?productCode=C28347681#page=8) uses an 80 × 40 mm board. Its stepped bottom opening spans −4.25 to +6.25 mm and reaches 3.68 mm depth from the datum. The 10.5 mm width exceeds our 5.88 mm flat. It requires new geometry and tuning. |
| [KYOCERA AVX M830120](https://www.kyocera-avx.com/product/m830120-01/) · [C5118895](https://jlcpcb.com/partdetail/C5118895) | The vendor lists encrypted HFSS/CST models and an [S-parameter archive](https://www.kyocera-avx.com/download/antennas/s-parameters/M830120_s-parameters.zip). The download returned an access error. Frequency span, reference plane and fixture are unverified. The 8 × 3 mm body alone exceeds our flat. |

The [stock screen](../tools/check_stock.py) at 04:30 UTC on December 20 returned JLCPCB screening quantities of 76, 138 and 0 respectively, against LCSC retail quantities of 77, 141 and 2. No stock was allocated. The encrypted models require compatible commercial tools. Even a complex S1P file for a mounted evaluation board would include that board’s currents and match. Inserting it as a chip load on a second board would conflate the fixtures.

## What would resolve the uncertainty

- A 50 Ω terminated pad tests coupling into that particular feed and return. A wire proxy tests its own current path. Either can flag sensitivity to layout changes. Neither bounds the real chip’s coupling, predicts usable fixes or clears the receiver input limit.
- For predictive simulation, obtain a field model of the ceramic and metallization, or a validated radiating equivalent with complex currents and declared frequency coverage. First reproduce the fixture’s feed, ground, stack, match, reflection and measured pattern. Then include actual board copper, cell and tabs, enclosure and lossy body at several gaps. Check mesh convergence and both antenna ports. An L1-only model cannot certify 915 MHz rejection.
- On the assembled board, measure complex reflection at the GNSS feed and transmission from the LoRa output to the receiver input with a calibrated two-port VNA, radio and receiver disconnected. Include the fitted match and preselector once. Suppress feed-cable common-mode current and repeat with the enclosure and a lossy phantom. Apply the [receiver protection thresholds](antennas.md#protect-the-gps-input-before-transmitting) before powered tests. Compare per-satellite carrier-to-noise density, time to fix and fix success against a simultaneous reference through multiple orientations and cold starts. A good match alone cannot pass this test.
