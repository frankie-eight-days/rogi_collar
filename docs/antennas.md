# Collar antenna fit and range

**Update.** The [placement check](pcb-feasibility.md) found solder lands inside both clearances. See the [stocked chip comparison](antenna-choice.md) and [EM results](../em/README.md) before using these original estimates.

**December 19, 2026 · Fit study only.** The pair worth testing is the Pulse ANT3216LL15R1575A GPS chip and a printed 915 MHz inverted-L antenna (ILA) based on Silicon Labs WES0118. Their reference areas fit the proposed board in plan view. Two issues remain decisive for Rev A. The collar must radiate efficiently enough beside a body, and LoRa transmissions must stay below the GPS receiver's RF input limit. Neither has been demonstrated.

## What fits in the model

All dimensions are in mm, viewed from the outward component face. The origin is the center of the proposed 0.8 mm thick, radius 14.55 PCB inside the Ø31.9 × 8.0 enclosure. The two antenna areas refer to **copper clearances on intact substrate**, with short flats on the outside profile. Do not mill out the antenna areas.

| Area | Position | Reference and project assumptions |
| --- | --- | --- |
| LoRa | x from −5 to +5, y from −13.45 to −3.45. Flat at y = −13.45. | Reserve a 10 × 10 square for the printed element and its feed. Place the matching parts on grounded board outside it. |
| GPS | Rotate the coordinate axes counterclockwise by 14° about the board center. In this local frame use x′ from −2.5 to +2.5 and y′ from 8.25 to 14.25. Flat at y′ = 14.25. | Pulse's 5 × 6 edge region includes its special feed, ground terminal and pads. Place the matching parts outside it toward negative x′. |
| Battery aperture | Center (6.10, 3.55), radius 6.70 | Check the metal can, terminals, leads, protection and retainers separately against the [battery study](battery.md). |
| MAX-M10S allocation | Center (−6.95, 1.85), 11.3 × 9.8 | This rectangle is a mechanical allowance. Verify the actual land pattern and RF input escape. |

For the GPS area, x = x′ cos 14° − y′ sin 14° and y = x′ sin 14° + y′ cos 14°. Flat lengths from 2√(14.55² − offset²) are 11.10 and 5.88 respectively. The nearest gaps from the 915 MHz square to the aperture and receiver allocation are 0.386 and 0.400. For the GPS window they are 0.899 and 0.650. These are nominal gaps to the named shapes only. The calculation omits assembly tolerances, ground stitching, RF parts, other circuitry and enclosure hardware.

**Project exclusion for both windows.** Keep unrelated traces, vias, ground and power pours out on every layer. Preserve the antenna-specific copper described below. Keep other components and conductive enclosure items out of each window's projection through the complete assembly, including the battery tabs, wiring, fasteners, magnets, charging coil and any metalized film. This is a conservative first model. Neither source specifies a safe 3D metal standoff for a collar. Check nearby objects beyond each window during tuning. Place both radiators outward and test after rotation around the neck. Neither the enclosure nor a layer of plastic isolates them from the body.

## GPS reference geometry

The [Pulse drawing, pp. 2–3](https://yageogroup.com/content/datasheet/asset/file/DATASHEET_ANT3216LL15R1575A#page=2) gives a 3.2 × 1.6 × 1.2 chip, each dimension ±0.1. [C5561910](https://jlcpcb.com/partdetail/C5561910) screened at 76 for JLC assembly and 77 retail, Extended SMT. See the [dated sourcing notes](parts.md) for the method.

- The drawing places the long axis along a straight board edge. With the flat at the top as in the drawing, the incoming feed is on the left. S1 is feed and S2 ground. Check the asymmetric top marking against the bottom-view terminal drawing before approving rotation.
- Keep the 5 × 6 opening in reference ground. Preserve the top pad and feed geometry, including the 0.3 setback, 1.8 land depth, 0.75 feed feature and the ground connection on the right in the local frame. The patterned copper and ground terminal are essential. Do not replace the pattern with two generic 1206 pads. Confirm the pad detail against the original drawing when creating the footprint.
- Reserve a shunt–series–shunt tuning network beside the window with short ground returns and a 50 Ω feed to the module. Pulse does not specify fitted matching values on p. 3. Size the grounded transmission line for the actual stackup. Do not cross a void with a referenced line except for the intentional antenna launch.
- The [mechanical model](../mechanical/build_fit.py) reserves 4.1 × 2.5 at (−7.55, 8.82) for matching and 3.10 × 1.44 at (−6.55, 6.20) for preselection. A representative feed point outside the window at (−4.5, 9.8) in local coordinates lands inside the matching allocation at about (−6.74, 8.42). This is a corridor check only. Verify component land patterns, return vias and the layer transition to the receiver on the opposite face.
- [u-blox integration manual R04, p. 71](https://content.u-blox.com/sites/default/files/MAX-M10S_IntegrationManual_UBX-20053088.pdf#page=71) recommends 5 mm separation when keeping digital electronics away from RF components. The radio MCU and MAX-M10S overlap in projection on opposite faces. Resolve this in the electrical placement review using the actual RF pin locations, uninterrupted shielding ground and current paths. Test for lost sensitivity with the CPU, clock, converter and microphone active.
- The linear antenna's 1.575 GHz specifications and 51 MHz typical bandwidth apply to the 90 × 40 evaluation board. Check the actual constellation frequencies in use, acquisition and received signal quality in the enclosure. A fix obtained upright in open sky does not establish useful reception under a hedge with the module facing the ground.

## LoRa reference geometry

[Silicon Labs AN848 Rev. 1.0, pp. 1–2 and 103–105, Figs. 107–111](https://www.silabs.com/documents/public/application-notes/AN848.pdf#page=103) describes WES0118-01-APL915S-01 on **1.55 mm FR4**. Its dedicated area is 10 × 10 with 1.5 clearance from the outer trace edge to the PCB cut. The printed radiator is PCB copper. Only the supporting RF parts need assembly codes.

- Carry 1.5 clearance to routed edges into this study. At the bottom flat this limits antenna copper to y ≥ −11.95. At the battery hole, all points must satisfy (x − 6.10)² + (y − 3.55)² ≥ 8.20². At y = −3.45 this removes the portion to the right of x ≈ 1.83. Check the outer arc as well. The 10 × 10 window alone does not prove that the final trace or matching network fits.
- Silicon Labs used a vacant antenna-side shunt, a series 33 nH inductor and a 2.7 pF radio-side shunt. These are reference values only. Recover or independently synthesize the conductor geometry, check inductor Q and self-resonance, then tune from measurements. The application note's area and photograph are insufficient to reconstruct a validated conductor path.
- The reference has extra ground through a test assembly and was tuned with a hand on the motherboard. The proposed 0.8 mm board, curved edge, cell aperture and small ground all change the electrical loading. [AN853, pp. 35–36 and Fig. 86 on p. 101](https://www.silabs.com/documents/public/application-notes/AN853.pdf#page=35) shows how board size and even the measurement cable affect results. Keep a continuous grounded region behind the feed, control cable common-mode current and verify over the air.
- The ILA matching network is separate from the radio's balun, switch, harmonic filtering and PA match. [ST AN6322, Table 1](https://www.st.com/resource/en/application_note/an6322-guidelines-to-select-the-right-ipd-balfhblbwl0xd3-for-stm32wl5xex-reference-design-stmicroelectronics.pdf) identifies BALFHB-WL-02D3 as a four-layer QFN **high-power** 915 MHz reference. The [power calculation](power.md) explores +14 dBm on the low-power PA. Verify a 915 MHz low-power circuit and its current, or update the calculation for the actual high-power path. Do not combine the two assumptions as though validated together.

### Why the stocked chip alternatives are on hold

| Alternative | Evidence and decision |
| --- | --- |
| [Abracon ACAG1204-915-T, pp. 1–2](https://abracon.com/datasheets/ACAG1204-915-T.pdf) · C3284804 | 461 screened. A 12 × 4 × 1.6 part needs a corner clearance of 15 × 15 by the drawing's dimension chains (0.5 + 1.15 + 10.3 + 1.15 + 1.9, and 0.8 + 4.2 + 10). It overlaps the current interior. Pin 1 feeds, pin 2 floats. The 90 × 50 board uses 4.7 nH series and 3.9 pF shunt. The sheet lists only 15 MHz typical bandwidth despite the broader [catalog band](https://abracon.com/parametric/antennas/ACAG1204-915-T). |
| [MEGSINE MAN915C103, pp. 2–4](https://datasheet.lcsc.com/datasheet/pdf/a0ea430ffa7e79c38ebbf04ae3fa1b17.pdf?productCode=C42432011) · C42432011 | 356 screened. The 10 × 3.2 × 0.6 body fits by itself. The drawing shows a 12.8 × 10 edge opening on a 90 × 45 board and calls for at least **50 × 30 ground**. This rules out its published layout. |
| [BAT BW915MNX1304, pp. 5–6](https://datasheet.lcsc.com/datasheet/pdf/594831841439580137fde772d437bce0.pdf?productCode=C49330096) · C49330096 | 4,484 screened. A 13 × 4.2 × 1.6 antenna, 16 × 40 ungrounded end on a 96 × 40 test PCB and a 10 MHz [listed bandwidth](https://www.lcsc.com/product-detail/C49330096.html). No demonstrated fit or full-band response. |

The [TI DN038 PCB helix](https://www.ti.com/lit/an/swra416/swra416.pdf) takes 19 × 11. An untuned quarter-wave wire in free space at 915 MHz is about 82 mm. Bending it around the rim moves it close to the cell and GPS antenna, requires retention and introduces an additional assembly operation. Neither substitutes directly into the proposed window.

## Protect the GPS input before transmitting

The [MAX-M10S data sheet R08, p. 11, Table 12](https://content.u-blox.com/sites/default/files/MAX-M10S_DataSheet_UBX-20035208.pdf#page=11) gives **0 dBm absolute maximum at RF_IN** under 50 Ω continuous-wave test conditions. The [integration manual, p. 70](https://content.u-blox.com/sites/default/files/MAX-M10S_IntegrationManual_UBX-20053088.pdf#page=70) warns that small devices can have only 6–10 dB antenna isolation. At +14 dBm, 10 dB coupling loss alone would put +4 dBm at a matched input. The actual 915 MHz response of this complete antenna pair is unknown.

Use a provisional **−6 dBm maximum** at the module pin, allowing 6 dB engineering margin under the absolute limit. Require total path rejection of at least 20 dB for +14 dBm or 28 dB for +22 dBm, plus any positive TX tolerance and measurement uncertainty. Include coupling, the GPS antenna's off-band response and any external preselection **once** at defined reference planes. Do not credit the internal filter against the pin limit. Reserve room for a low-loss external GNSS filter if needed and measure the acquisition penalty. Peak power, transients and leakage with GPS unpowered need checking. Scheduling fixes and transmissions apart helps reception but cannot establish input protection.

Protecting the input still leaves a reception question. The [integration manual, pp. 69–70, Fig. 26 and Table 31](https://content.u-blox.com/sites/default/files/MAX-M10S_IntegrationManual_UBX-20053088.pdf#page=69) gives typical immunity of −17 dBm at 915 MHz in default low-gain mode with a 10 MHz 64-QAM interferer. Reaching that test level from +14 dBm requires 31 dB rejection before margin. Use this as a coexistence comparison only. Measure the actual LoRa waveform, receiver gain mode and firmware timing.

## What 500 m requires

At 915 MHz and 0.5 km, [free-space loss](https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.525-5-202411-I%21%21PDF-E.pdf#page=5) is about 85.7 dB. [ST DS13105 Rev. 12, pp. 71–73, Tables 29–31](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=73) lists typical boosted, split-path SF7 sensitivities of −125 dBm at 125 kHz and −118 dBm at 500 kHz, excluding switch loss. These are two distinct test modes. The narrower mode's sensitivity does not apply to the wider mode or automatically to low-power receive windows.

Assume +14 dBm configured TX, 2 dB total TX implementation loss, 0 dBi base antenna and 2 dB base path loss. Predicted input in dBm = 14 − 2 + installed collar gain − 85.7 − excess loss + 0 − 2. Installed gain includes mismatch, body loading and direction. Excess loss includes obstructions, multipath and polarization mismatch. Values below are stress cases, not a neighborhood propagation model.

| Installed gain | Excess loss | Input | Margin at SF7/125 | Margin at SF7/500 |
| ---: | ---: | ---: | ---: | ---: |
| −6 dBi | 15 dB | −96.7 dBm | +28.3 dB | +21.3 dB |
| −12 dBi | 30 dB | −117.7 dBm | +7.3 dB | +0.3 dB |
| −20 dBi | 45 dB | −140.7 dBm | −15.7 dB | −22.7 dB |

For a preliminary 10 dB fade reserve and −12 dBi installed gain, the 125 kHz case tolerates about 27.3 dB excess loss, the 500 kHz case about 20.3 dB. Measure real receiver sensitivity and local interference. Test the return link independently with the collar's receive settings.

These are conducted test assumptions. Before radiating, resolve the US operating basis, occupied bandwidth, channel plan, power, unwanted emissions and exposure requirements. Under [47 CFR §15.247(a)](https://www.law.cornell.edu/cfr/text/47/15.247), the digital modulation route requires at least 500 kHz measured 6 dB bandwidth. A nominal modem setting alone cannot establish this. The frequency hopping route has channel and occupancy requirements. In particular, a single 452.608 ms SF10 packet in the energy study exceeds the 0.4 s single-frequency occupancy allowance for the cited US sub-GHz hopping cases. Recalculate energy for the selected compliant mode.

## Qualification sequence

1. **Passive fixture first.** Define RF test access and de-embed to the antenna match and GPS input. With the receiver disconnected and safely terminated, measure S11 at both bands and S21 from TX to GPS using low stimulus. Sweep the intended channels, harmonics and GPS band. Repeat with cell, tabs, closed lid, strap, dry and wet surfaces, and an off-animal body surrogate at multiple angles. Vary cable routing and add common-mode suppression. Stop if the protection margin is unresolved.
2. **Conducted and shielded tests.** Confirm peak input safety, actual PA power, harmonics, current and packet sensitivity at the chosen settings. Compare GPS acquisition time, fix rate and carrier-to-noise with radio silent, sending and recovering. Check the worst case during reset and loss of either supply. A good impedance match can still dissipate most of the energy in the body.
3. **Controlled range trial.** After the radio operating basis is settled, walk the enclosed tracker at collar height with the real base attached to the Mac Mini. Test open yards, trees and houses at roughly 50, 100, 250 and 500 m in several directions. Log first-attempt delivery, repeats, RSSI, SNR, location age, fresh-fix rate and gaps separately. Compare orientation and base placement. Keep actual tracks private.
4. **Report the live result.** For a proposed field screen, gather at least 100 scheduled opportunities across representative 500 m routes. Report the fraction of transmitted reports received before the next five-minute slot and the fraction of all slots that deliver a fresh fix. Show the longest gap and each route separately. Treat 95% timely radio delivery as an initial engineering target for discussion. Confirm outage backfill separately and repeat the energy calculation with observed retry and acquisition distributions.
