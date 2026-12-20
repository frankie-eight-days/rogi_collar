# Rogi Home Rev F · Electrical layout review

[Seven-page illustrated review](review.pdf) · [Interactive board](../layout.html) · [Project](../../../hardware/home/rogi-home.kicad_pro) · [Schematic](../schematic.pdf)

**Recommendation — keep the 38 × 54 mm floorplan and make a focused revision before ordering.** The charger heat path, USB current sensing and programming clearance come first. Protect radio reception and correct the current-sense tap while rerouting. No hardware changes were applied during this review.

This review covers the saved four-layer station PCB with SHA-256 `0d63db9fc84fb347d6b674f1c648d92f8b8706156b500c6cef395bb4ea9f5eef`. All locations are in mm from its top left, viewed from the component side with USB down. The [saved review checks](verification.json) show zero shorts across five files. KiCad [ERC](../erc.json), [refilled DRC and parity](../drc.json) returned zero violations and no unrouted connections on repeat checks. The existing ignored rule categories remain in the reports. KiCad cannot catch every vendor constraint. This is a layout review with 2-D calculations. Hardware testing and manufacturing signoff remain open.

## Before ordering

| Priority | Evidence on Rev F | Recommended change and acceptance check |
|---|---|---|
| High · U5 | Zero vias in the 1.7 mm square thermal pad. Two nearby ground vias share the route through pin 8. The nearest is 2.53 mm from the center. | Put multiple vias into the heat spreader following [TI BQ24074, pp. 40–42 and 53](https://www.ti.com/lit/ds/symlink/bq24074.pdf#page=42). Preserve pin 8 ground. Review via filling, capping and stencil with the assembler. Avoid open drill holes under paste. |
| High · R12/R13 | Each USB CC input has 100 kΩ series resistance ahead of the ADC. [ST DS13105 Rev 12, Table 78](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=116) specifies 50 kΩ maximum external source impedance. The CC1 and CC2 ADC runs span 51.18 and 49.82 mm. | Reduce source impedance or buffer the ADC, account for CC source resistance, then verify leakage, unpowered loading, filtering, acquisition and detach response. Retain the 5.1 kΩ CC terminations. Keep charge and TX off on unqualified USB. Long sampling alone does not bring 100 kΩ within the specified limit. |
| High · J2 | SWCLK passes 0.159 mm from the SWDIO contact. [Tag-Connect Rev B, note 2](https://www.tag-connect.com/wp-content/uploads/bsk-pdf-manager/2019/12/TC2030-IDC-NL-Datasheet-Rev-B.pdf#page=1) requires 0.508 mm. The other five contacts and the central keepout pass the [local screen](contacts.csv). | Move J2 toward the interior and route pin 4 outward before turning. Even a straight 0.16 mm trace at the 0.50 mm edge limit leaves only 0.471 mm at pin 2. Check U1, guide holes, deck slot, cable and DRC again. Enforce contact clearance separately from the center keepout. |
| Medium · U1/U13 | SPI crosses underneath the radio on its own side of the board. | Prefer a slightly longer perimeter route for the clock, select and MOSI. Retain the uninterrupted L2 reference. |
| Medium · J1/D2 | Long duplicate-pin ties and a remote VBUS bypass. | Tighten the connector links and put a local 100 nF ceramic at the clamp. See the USB analysis below. |
| Medium · U9/R29 | The pack-side sense lead picks up load current drop. | Separate the sense and force paths all the way to R29.1. Confirm signed readings against a current meter. |

## Reference planes and transitions

![Bottom traces, vias and bypass capacitors](returns.png)

Rev F has 118 ground vias, 18 on +3V3 and **64 other vias**. All 64 connect L1 and L4. The [plane check](reference.csv) intersected 594 non-plane track centerlines, totaling 1,102.70 mm, with the actual saved KiCad fill polygons. No centerline left its reference away from its own launches. We masked a 0.50 mm radius around same-net vias and the same-net through-pad envelopes plus 0.20 mm. The final CSV column before the segment count measures length where some of the trace width can extend over a void after those masks. This amounts to 8.75 mm on L1 and 8.18 mm on L4. A passing centerline alone does not establish low impedance. The main USB pair has about 0.249 mm from the nominal trace edge to the nearest L2 void, while SPI select comes within about 0.001 mm in projection. These are inner-plane projections, not same-layer DRC clearance.

L1 references ground. L4 first sees +3V3. A ground via connects ground copper, while a local bypass provides the AC path between ground and +3V3. Avoid adding stitches indiscriminately. Compare [TI SLLA414A, pp. 6–11](https://www.ti.com/lit/an/slla414a/slla414a.pdf#page=8) with the [64-transition inventory](transitions.csv). The inventory distinguishes distance to a ground via, distance to a capacitor center and summed travel through connected copper to one of nine actual bypass capacitors. The last measurement uses an eight-direction grid walk at 20 µm per pixel. It excludes vertical distance, distributed capacitance, spreading and component parasitics. The actual current can divide across many paths.

- **UART_RX** changes layers at (20.80, 18.05) about 1.94 mm from a ground via but 12.59 mm from the nearest relevant bypass center. Its main L4 leg is 11.46 mm. TP3 adds 9.97 mm on L4. Favor an L1 path from U4.8 to U1.10 if local space permits. Probe U1 with TP3 bare and loaded. The tap crosses the inductor in projection with both internal planes intact. Check converter bursts before assuming coupling.
- **EXT_IO and SWO** run for 27.68 and 21.31 mm on L4. Keep PA9 slow and disable SWO when unused. SWCLK and SWDIO already stay on L1. The [parallel trace inventory](parallel.csv) shows SWCLK adjacent to SWDIO for 2.65 mm at a 0.19 mm gap. Verify with the real debug cable.
- **SCL** has one ground via distance of 3.71 mm, but the nearest bypass at that transition is only 2.97 mm away. Start I²C at 100 kHz. The 4.7 kΩ pull-ups allow approximately 251 pF for 1 µs rise or 75 pF for 300 ns, using [TI’s 30–70% rise-time equation](https://www.ti.com/lit/an/slva689a/slva689a.pdf#page=3). Measure at J5 with the cable attached.

## USB-C data and ESD

![USB spacing, coupling and connector rollover](usb.png)

The A contacts through D2 to U2 measure 9.894 mm each. Of 5.544 mm of track per leg outside the pad envelopes, just 0.030 mm runs straight at the tightest 0.28 mm gap. The wider 1.74 mm gap accounts for 2.170 mm. The [length breakdown](usb-sections.json) excludes pad copper, treating fan-in and fan-out separately. The pair couples mainly to ground on the wider sections.

[Odd and even electrostatic FEM](modes.csv) uses the project's **assumed** JLC04161H-3313 cross section, 0.0994 mm dielectric, 0.04064 mm etched copper, 0.16 mm nominal trace width, dielectric constant 4.1 and mask 3.8. The model compares a 0.16 mm side-ground gap to open sides. It gives 91.2–92.9 Ω differential at the tightest gap and 96.5–98.7 Ω at 1.74 mm. These represent uniform cross sections. The coupling index is (Zeven − Zodd)/(Zeven + Zodd), not a crosstalk amplitude. Refining the mesh from 6 to 3 µm changed the computed differential impedance by at most 0.28 Ω. Doubling the outer extent at 3 µm changed it by less than 0.014 Ω. The test cases do not model the pads, D2, launches, tangential copper changes, plug, package or PHY. Confirm the production stack with [JLC](https://jlcpcb.com/impedance). No connector-level eye or TDR result is claimed.

**The reversible connection matters more than fine length tuning.** J1 A6–B6 spans 5.035 mm of planar centerline and A7–B7 spans 4.030 mm plus two barrels. Excluding 0.725 mm within each contact, these become 3.585 and 2.580 mm of planar track. Compare with the 3.5 mm recommendation in [USB Type-C Release 2.5, Table 3-5, note 2, p. 77](https://www.usb.org/document-library/usb-type-cr-cable-and-connector-specification-release-25). The two D− vias sit just 1.17 mm apart. Their own antipads account for 0.941 mm of that length on L3. Do not interpret remote capacitor distance as a measured return loop. Shorten both ties if possible or use an internally joined receptacle. Avoid adding meanders. Test both orientations at [CH340C full speed](https://media.soselectronic.com/KatList/WCH/CH340DS1.PDF), including traffic and hot plug.

D2.2 has a 1.28 mm path to ground via (24.00, 45.52). D2.5 reaches the existing C18 via about 21.29 mm of routing and two barrels. Retain C18 near U7 and add a local VBUS bypass with a direct return following [ST USBLC6-2, Fig. 17](https://www.st.com/resource/en/datasheet/usblc6-2.pdf#page=11). Include it in the attach and inrush budget.

## Radio, power and measurement

![Projected SPI routing beneath the E77](radio.png)

The [E77 hardware guidance, §4.1](https://www.cdebyte.com/Uploadfiles/Files/2022-6-28/20226281011337736.pdf#page=8) advises keeping high-frequency and power traces away from the module underside. The projected connector center is from [mechanical CAD](../../../mechanical/home/interfaces.json). L2 supplies the SPI return below the traces, while U1 is above them. The clock crosses within 0.20 mm horizontally of the modeled RF socket axis. Start with the clock and preserve the grounds on pins 13 and 15. The L4 SYS_RAW feed also crosses under the module, with both inner planes between. Keep the alternate ANT pad isolated and confirm the IPEX selector. Compare weak-signal packet loss with flash idle and busy, USB connected, and charging enabled only after power qualification. This review establishes exposure, not receiver sensitivity loss.

![Thermal pad and converter ground paths](power.png)

For U5, (5.0 − 3.1) V × 0.593 A gives **1.13 W** before system load. At 50 °C inside the enclosure a 125 °C regulation threshold implies a thermal resistance budget of about 67 °C/W. A reference-board value cannot establish the installed temperature. Start with current-limited bench supplies and a battery simulator. Check current reduction, pack thermistor response and component temperatures with the lid installed. See the [power budget](../solar.md).

U6 has two 2.157 mm LX traces. The power connections to C13 and C14 are each 1.80 mm on top. The top-only shortest copper walks from the ground pads to U6.8 are 6.42 mm each, passing through a narrow strip between the inductor lands. L2 provides parallel paths. Turn the ground ends toward U6 and bring ground vias inward if the local reroute clears the surrounding nets. Preserve the short switch paths. Check ripple and load steps against [TPS63900 layout guidance, p. 31](https://www.ti.com/lit/ds/symlink/tps63900.pdf#page=31).

![DC sheet solution of R29 with a separate sense route as a comparison](shunt.png)

U9.2 joins the PACK force trace at (12.75, 37.05), before R29.1. The other five shunt sense leads approach their respective pads independently. The [DC sheet calculation](shunt.json) uses 35 µm copper at 20 °C, a high-impedance tap, two assumed land contact areas and grid steps down to 7.5 µm. Added sensed resistance is **0.79–1.00 mΩ** against 100 mΩ nominal, equivalent to 4.7–5.9 mA at 593 mA. A separate [Kelvin tap](https://www.ti.com/lit/ds/symlink/ina3221.pdf#page=39) reduces that modeled contribution to 0–0.004 mΩ. This is a comparison of contact assumptions, not a tolerance bound. The proposed copper has not been applied or checked by KiCad DRC.

## Reproduce

Use the [review scripts](../../../tools/home/physics/) from the repository root. The first step uses KiCad 10's bundled Python API in read-only mode. Other steps require NumPy, SciPy, Matplotlib, Shapely 2, Pillow, ReportLab, librsvg and a C++17 compiler. The board export, filled-zone plots embedded in [the viewer](../layout.html) and [layout digest](../layout.json) must match. Recheck any report assumptions before using the scripts on another revision.

```sh
set -e
s=tools/home/physics
o=docs/home/physics
q=$(mktemp -d)
export MPLBACKEND=Agg
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 -B "$s/export.py" "$q"
python3 -B "$s/plane.py" "$q"
python3 -B "$s/parallel.py" "$q"
python3 -B "$s/transitions.py" "$q/board.json" "$o/transitions.csv" 50
python3 -B "$s/modes.py"
python3 -B "$s/figures.py" "$q"
python3 -B "$s/radio_map.py" "$q" "$o/radio.png"
python3 -B "$s/power.py" "$q/board.json" "$o/power.png"
python3 -B "$s/shunt.py" "$q/board.json" "$o"
python3 -B "$s/debug.py" "$q" "$o"
python3 -B "$s/review.py"
```
