# Rogi Home · Rev F to G electrical review

[Side-by-side results and plots](review.pdf) · [Switch between F and G on the board](../layout.html) · [Rev G schematic](../schematic.pdf) · [Rev F review](../rev-f/physics/review.pdf) · [KiCad project](../../../hardware/home/rogi-home.kicad_pro)

**Rev G is a routed prototype.** It keeps the 38 × 54 mm outline and all twelve debug points. The new board adds C25 and C26, changes both CC sense resistors and moves eight existing footprints. The [schematic checks](../sheets/review.md) preserve all 335 original physical pin assignments. The [electrical checks](verification.json) show zero shorts on five sheets and no reported ERC, refilled DRC, parity or unconnected findings. KiCad's five ignored DRC categories remain listed in the [report](../drc.json).

| Question | Rev F | Rev G | Evidence |
|---|---:|---:|---|
| How close does SCK pass to the modeled RF socket axis? | 0.200 mm | 3.362 mm | [Route projection](radio.png) |
| How much top SPI crosses between U1 pad rows? | 22.318 mm | 0 mm | [Exported paths](clock-field.csv) |
| How many layer changes are in the main UART paths? | 2 | 0 | [Transition inventory](transitions.csv) |
| How far is the worst UART via from a bypass center? | 12.59 mm | 1.99 mm | [Return paths](returns.png) |
| How long is each main USB leg? | 9.894 mm | 9.608 mm | [Length and gaps](usb.png) |
| What is the minimum unrelated trace clearance at J2? | 0.159 mm | 0.561 mm | [Six contacts](contacts.csv) |
| How many ground vias sit inside the U5 thermal pad? | 0 | 4 | [Power routing](power.png) |
| How far do the C13 and C14 ground pads sit from U6.8 along the top copper? | 6.42 mm each | 3.16 and 3.17 mm | [10 µm grid](power.png) |
| What trace error does the pack shunt model predict at 593 mA? | 4.69–5.95 mA | 0–0.024 mA | [Two contact cases](shunt.json) |

**Before assembly**, confirm the four-layer [filled and copper-capped via process](https://jlcpcb.com/help/article/pcb-via-covering), especially at U5.17, stencil coverage and cost. JLCPCB [charges for this four-layer option](https://jlcpcb.com/blog/via-in-pad-pcb). Review the [local copper imbalance](../layout.md#copper-and-signal-paths) with the fabricator. The D+ link remains longer than 3.5 mm between pad centers. Document the connector decision and verify both orientations on the prototype. Keep charging and high-current TX disabled until the source is qualified. Use current-limited supplies and a battery simulator for bring-up.

## Flash clock and radio

![Magnetic field from the two actual clock routes on the same scale](clock-field.png)

The SPI lines now go around the perimeter on L1 above continuous L2 ground. The clock grew from 10.59 to 12.29 mm to avoid the antenna connector. L4 SYS_RAW crosses 8.11 mm beneath the module, down from 11.46 mm. Both inner planes intervene. Preserve the two ground connections next to the isolated ANT pad. Confirm the module's IPEX selection and the [coax assembly](../antenna.md). See [Ebyte E77 §4.1](https://www.cdebyte.com/Uploadfiles/Files/2022-6-28/20226281011337736.pdf#page=8).

The [magnetic calculation](clock-field.csv) integrates the actual clock segments as a 1 mA filament with a reversed image in ideal L2 ground and closed ends. It compares spatial RMS field magnitude over a 1 mm radius around the [CAD socket center](../../../mechanical/home/interfaces.json). At 1 mm above the top copper the estimate falls from **31.26 to 5.72 nT/mA**, down 81.7%. At 0.5 and 2 mm the reductions are 92.9% and 50.8%. This quasi-static model omits module shielding, packages, launches, apertures and actual drive current. It cannot establish receiver sensitivity. Check weak-signal packet loss with flash writes, USB and the charger independently active.

## Return paths and programming

![Layer changes and nearby bypasses](returns.png)

L1 faces L2 ground. L4 faces L3 at +3V3. A ground via alone cannot bridge those two references. The [copper walk](transitions.csv) follows the saved KiCad plots on a 20 µm grid. It considers all ten +3V3 bypass capacitors and all 63 non-plane vias. For each via it minimizes the summed planar distances through copper from both terminals of one capacitor to the two reference planes near that via. The model excludes vertical distance, current division, via inductance and capacitor parasitics. See [TI SLLA414A, p. 8](https://www.ti.com/lit/an/slla414a/slla414a.pdf#page=8).

- **UART**. U1 to U4 is on L1 for both directions. Only the TP2 and TP3 taps use the back. The slow CE_N control uses a 1.34 mm L4 crossing. C26 gives a nearby reference bridge. The longest UART copper walk fell from 30.19 to 5.76 mm. The TX test branch grew to 17.60 mm on L4. Scope both paths with and without the probes.
- **Coverage**. The [fill check](reference.csv) intersects 625 non-plane segments totaling 1,102.18 mm against actual adjacent-plane fills. The full D+ crossover has ground beneath it. D− uses two short via launches. The 1.18 mm L4 bridge has 1.001 mm over its own antipads. The largest remaining centerline misses outside nominal launch disks are about 0.012 mm on CC1 and CC2 at adjacent antipads. Edge overlap and launch effects remain in the CSV. Neither centerline sampling nor a short walk establishes return impedance.
- **Debug and expansion**. SWCLK and SWDIO stay on top, running parallel for 2.65 mm at a 0.19 mm gap. The [parallel inventory](parallel.csv) also covers the long L4 SWO and EXT_IO paths. Disable SWO when unused and use slow edges on PA9. Start I²C at 100 kHz and measure rise time with the actual cable.
- **Programming**. Moving J2 and the deck slot 0.14 mm inward let SWCLK turn outside the SWDIO contact margin. [All six contacts](contacts.png) clear the 0.508 mm minimum from [Tag-Connect Rev B, note 2](https://www.tag-connect.com/wp-content/uploads/bsk-pdf-manager/2019/12/TC2030-IDC-NL-Datasheet-Rev-B.pdf#page=1). The central keepout remains clear. [CAD](../mechanical.md) leaves 0.856 mm between the modeled plug and C6. Check the physical plug and guide pins.

## USB-C data and ESD

![USB geometry and modal calculation](usb.png)

Both main routes run from J1's A contacts through D2 to U2 with equal centerline length and zero signal vias. The [gap inventory](usb-sections.json) excludes pad envelopes. The main pair spends 0.670 mm at a 0.34 mm edge gap and 2.715 mm at gaps of 1.74–1.88 mm. Coupling to ground dominates for those wider sections. The trace width is 0.16 mm.

| USB geometry | Rev F | Rev G |
|---|---:|---:|
| D+ duplicate tie, planar center to center | 5.035 mm | 4.270 mm |
| D− duplicate tie, planar center to center | 4.030 mm | 3.465 mm |
| D+ and D− planar length outside lands | 3.585 / 2.580 mm | 2.820 / 2.015 mm |
| Clamp D2.5 to closest VBUS capacitor | 21.29 mm and two barrels | 1.98 mm on top |
| Clamp D2.2 to ground via | 1.28 mm | 1.04 mm |

D− still includes two through-barrels in addition to its planar length. The 3.5 mm recommendation in [USB Type-C release 2.5, Table 3-5 note 2](https://www.usb.org/document-library/usb-type-cr-cable-and-connector-specification-release-25) warrants a connector-level review. **D+ exceeds it by 0.77 mm using the conservative planar pad-center measure.** Widening the D− via spacing to 1.18 mm preserved the ground strip under D+. The short outside-land lengths alone do not establish compliance. Compare both plug orientations with the CH340C operating at full speed. C25 is a new 100 nF clamp bypass following [ST USBLC6-2, Fig. 17](https://www.st.com/resource/en/datasheet/usblc6-2.pdf#page=11). Check attach inrush and ESD performance.

The [odd and even mode finite-element solution](modes.csv) uses an assumed JLC04161H-3313 cross section with 0.0994 mm dielectric, 0.04064 mm etched outer copper, substrate Dk 4.1 and mask Dk 3.8. Each gap is solved with 0.16 mm side-ground spacing and open sides. Rev G uniform sections span **92.7–98.8 Ω differential**. At 0.34 mm the impedance coupling index (Zeven − Zodd)/(Zeven + Zodd) is 4.06–4.55%. At 1.88 mm it falls to 0.20–0.26%. These are cross-section estimates. Pads, protection, launches, plugs, local copper changes and the PHY are outside this calculation. Confirm the actual [fabrication stack](https://jlcpcb.com/impedance). No eye or TDR measurement has been made.

## Power and temperature

![Local thermal conduction from the exposed pad for the two boards](spreading.png)

Four 0.30 mm drills with 0.60 mm lands connect U5.17 directly to ground inside the exposed pad. **Require epoxy fill, planarization and copper cap plating.** Open holes under paste can drain solder. Verify cost, cap quality and stencil geometry for this four-layer board. See [TI BQ24074, pp. 40–42 and 53](https://www.ti.com/lit/ds/symlink/bq24074.pdf#page=42).

The [local conduction solution](spreading.csv) uses an 8 × 8 mm window of top ground copper, actual via and L2 fill geometry, isothermal pad and plane, insulated window edges and direct vertical conduction across 0.0994 mm dielectric. Assumptions are 35 µm top copper, copper conductivity 385 W/(m·K), dielectric conductivity 0.30 W/(m·K) and 20 µm barrel plating. At 12.5 µm resolution the pad-to-ideal-plane resistance falls from **60.09 to 3.07 K/W**. Varying plating from 15 to 25 µm changes the G estimate from 4.10 to 2.44 K/W on the 20 µm grid. This calculation omits the package, solder, three-dimensional substrate spreading, plane heating, airflow and enclosure. **Do not use it as junction-to-ambient resistance.** The charger can still dissipate about 1.13 W at 5 V input, 3.1 V battery and 593 mA. Test charge reduction, pack temperature and case temperature with the lid installed.

The [converter](power.png) keeps both LX paths at 2.157 mm. C13 and C14 power connections each shortened from 1.80 to 1.39 mm. The gold lines show the shortest paths on top ground copper. L2 carries parallel current. Check ripple and load steps against [TI TPS63900, p. 31](https://www.ti.com/lit/ds/symlink/tps63900.pdf#page=31).

R12 and R13 changed from 100 to 27 kΩ, keeping the 5.1 kΩ terminations. The [powered source bound](../sheets/review.md#usb-current-detection) is 32.421 kΩ with initial 1% tolerances, below 50 kΩ at 35 MHz with 160.5 acquisition cycles per [ST DS13105, Table 79](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=117). Check unpowered pin loading, leakage, thresholds, downgrade and detach before enabling charging or TX. Follow the [power sequence](../solar.md).

## Battery current

![DC voltage distribution along the actual pack shunt routes](shunt.png)

The separate sense trace now meets the force path at R29.1. The [DC sheet solver](shunt.json) uses 35 µm copper at 20 °C, a high-impedance input and full-land or central solder contact. On the 7.5 µm grid, added resistance drops from 0.790–1.003 mΩ to 0–0.0041 mΩ. The two cases describe contact assumptions. Actual errors also include the shunt, solder and monitor. Compare charging and discharging against a calibrated meter. See [TI INA3221 layout](https://www.ti.com/lit/ds/symlink/ina3221.pdf#page=39).

## Reproduction

The local Rev F checkpoint is `f0019762077c63e3f25a7bdbcbf4c6c913c74eef`. Its [archived results](../rev-f/physics/) were checked against fresh runs. The [verification record](verification.json) identifies both PCB digests. Run the [comparison script](../../../tools/home/physics/compare.sh) from the repository root after regenerating the [board plots](../layout.md#verification-and-handoff). It exports both saved boards through KiCad's read-only API and reruns the geometry, field, heat and DC calculations. It requires KiCad 10's Python, NumPy, SciPy, Matplotlib, Shapely 2, Pillow, ReportLab, librsvg and a C++17 compiler. Adjust the interpreter paths for your installation.

```sh
KP=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
NUMERIC_PYTHON=python3 REPORT_PYTHON=python3 bash tools/home/physics/compare.sh
```
