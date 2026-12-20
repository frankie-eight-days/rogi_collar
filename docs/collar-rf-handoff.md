# Rev C collar RF handoff

**Archived Rev C instructions.** The [Rev D verification](../em/revd/README.md) records the SD reroute and measured 0.440 mm gap. AE501 artwork is unchanged pending clarification. The original instructions below describe the Rev C baseline.

**Next task — increase the clearance between MK701 data and C503, then verify the AE501 land pattern.** The RF investigation is complete. The proposed layout changes are still open. No KiCad files, part values or assembly choices changed during the study. Keep the [Rev C order hold](collar-review.md) in place.

Start with the [collar project](../hardware/collar/rogi-collar.kicad_pro), [annotated copper](../em/coupling-c/layout.png) and [simulation report](../em/coupling-c/README.md). The study used checkout `58ca0fc` and saved PCB commit `a224740`. Compare the board hash with [layout.json](../em/coupling-c/layout.json) before relying on the coordinates below. All coordinates are KiCad millimeters, viewed from the component side, with Y increasing downward.

## 1. Try the microphone reroute first

- [ ] In Konnect, verify the active project, saved state and available PCB tools. Work on a separate candidate. Keep the schematic connections and RF tuning options intact.
- [ ] At **X 94.32, Y 91.42**, measure the edge-to-edge gap from `Net-(MK701-SD)` to the C503.1 land on `Net-(U501-RF_IN)`. Rev C has **0.110 mm**. The pad is connected even with C503 unpopulated.
- [ ] Aim for **0.310 mm**. Try moving the SD elbow toward decreasing X first. Check V_MIC, SCK, WS and ground nearby. Keep the microphone aligned with its acoustic vent. If the target is infeasible, report the best legal gap and limiting feature. Retain C503 and its return.

The [local field calculation](../em/coupling-c/fringe.csv) moved the entire microphone-side copper group by 0.20 mm. Mutual capacitance fell from 7.73 to 2.52 fF. A trace-only reroute needs its own calculation. The target is provisional and no improvement in actual GPS reception has been measured.

## 2. Resolve the antenna drawing before moving AE501

- [ ] Compare Pulse ANT3216LL15R1575A against [drawing YNH0049_1, pp. 2–3](https://yageogroup.com/content/datasheet/asset/file/DATASHEET_ANT3216LL15R1575A#page=3). The land setback is **0.55 mm** on Rev C and **0.30 mm** on the drawing. Check the measurement datum, S1 split lands and 0.14 mm connecting trace, S2 ground tongue, marking and orientation. Record the evidence and any unresolved vendor question.
- [ ] If a correction is warranted, evaluate it separately from the SD reroute. Check edge clearance, mask, paste, assembly tolerances and enclosure fit. Leave the existing footprint intact if the drawing remains ambiguous.

## Preserve these features

| Feature | Check after refill |
|---|---|
| Ground under the feeds | Keep In1 continuous under the 915 MHz paths and the GNSS receiver feed to U501.A4. Keep the A3, A5 and S2 returns. A test slot increased simulated L1 pickup by 9.2 dB. |
| GNSS opening | Keep the substrate at X 97.50–102.50, Y 85.75–91.75. Only the intended S1 feed and S2 return belong on F.Cu there. Keep In1, In2 and B.Cu clear of copper. Exclude vias and backing metal. A 0.5 mm In1 intrusion raised modeled feed capacitance by 18%. |
| Matching and strap | Keep R402 and R501 at 0 Ω and C407, C408, C502 and C503 unpopulated. TP401 feeds an insulated, open-ended strap wire. Use 92 mm as a bench starting length. Preserve breakaway operation. |

## Return with evidence

1. Provide the candidate hash, before/after copper plots at the same scale, measured gaps, window copper by layer and return paths. Refill, run DRC with schematic parity, verify zero unrouted connections and document exclusions. Recheck the acoustic vent, battery and finished Ø31.9 × 8.0 mm envelope if placement changes.
2. Preserve the [baseline records](../em/coupling-c/records/). The [reproduction scripts](../em/coupling-c/METHODS.md) check the original hash, geometry and 0.110 mm gap. For a candidate, generate fresh exports and revision-specific checks in a separate directory. Compare actual rerouted copper at 5 and 10 µm pitch. If the antenna, reference or returns change, repeat the two-frequency field comparison.
3. Carry the [bench checks](../em/coupling-c/README.md#bench-gates) forward. Measure the fitted antenna pair and enclosed strap, verify receiver protection before powered tests, then compare GNSS reception with audio quiet and active and LoRa idle and transmitting. The simulated test bridge omitted the ceramic antenna. Same-frequency coupling cannot predict transmitter emissions at GPS L1.
