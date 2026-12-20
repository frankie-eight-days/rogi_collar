# Rogi station · Revision G

[Five-page KiCad PDF](../schematic.pdf) · [Native project](../../../hardware/home/rogi-home.kicad_pro) · [Parts and prices](../assembly.csv) · [Electrical checks](validation.json)

One circuit serves two roles. At home it passes received packets to the always-on Mac mini over USB-C. In the field it listens for the collar, forwards live fixes, and records weather and power history locally. Both modes need custom firmware. **The station is an engineering prototype.** Review [routing](../layout.md) and [mechanical fit](../mechanical.md) separately. This schematic review alone does not qualify a build.

## Follow a signal

| Page | Purpose | What to trace |
|---|---|---|
| [1 · System](rogi-home.png) | Four linked child sheets | USB and solar inputs through the power path, the shared I²C bus and dedicated SPI log |
| [2 · Power](power.png) | Source selection, charging and 3.3 V | U8 selects USB ahead of regulated 5 V solar. U5 manages the single cell and load. U6 powers the radio from either source. Q1–Q3 inhibit charging on reset and USB insertion during solar charging. |
| [3 · Metering](meter.png) | Energy flow and battery state | U7 limits input fault current. R27–R29 sense USB, solar and pack current for U9. U10 estimates state of charge. PB2 reads the pack divider. |
| [4 · Radio](radio.png) | USB-C, UART, E77 and debug | PA10 and PA15 measure the cable's CC voltages. U4 isolates the USB-only serial bridge when unplugged. Program via J2. Green indicates receive and yellow indicates transmit. |
| [5 · Field](field.png) | Weather, local log and expansion | U11 measures air temperature and humidity. U12 measures pressure. U13 stores records. J5 exposes the shared 3.3 V bus and spare GPIO PA9. |

The [power and charging note](../solar.md) specifies mode sequencing, pack protection, fault handling, thermal limits and the collection alert. With a valid supply the power path works independently of the logging code. Firmware must authorize charging after checking the source. On a default-current USB port, restrict operation to reception and leave charging off. Qualify the actual Mac port, cable and battery before deployment.

## Probe guide

The [annotated board](../views/probes.png) shows 12 plated test points on 2.54 mm pitch. Each has a 1.0 mm hole and a 1.8 mm copper pad exposed on both sides. Leave them empty for assembly. Check the silk reference before probing.

| Test points | Signals in reference order | Where to look |
|---|---|---|
| TP1–TP4 | GND · UART_TX · UART_RX · +3V3 | [Radio](radio.png) · USART2 on the 3.3 V side of U4. TX and RX refer to U1. The bridge can drive RX with USB connected. |
| TP5–TP8 | GND · SCL · SDA · +3V3 | [Field](field.png) · Shared I²C bus at PB6 and PB7. R30 and R31 supply the pull-ups. |
| TP9–TP12 | GND · SYS_RAW · PACK · VIN_CHG | [Power](power.png) · TP10 measures the charger output feeding U6. TP12 measures the input selected by U8. [Metering](meter.png) · TP11 reads J4.1 before shunt R29. |

Use high-impedance probes and the ground pad of each group. Do not drive the UART or inject power through the test points. **TP11 connects directly to the output of the protected battery pack.** Keep it clear of loose clips and grounded metal. H1–H4 each have a grounded 6 mm copper pad around a 3 mm plated hole. Metal screws can bond attached hardware to board ground.

## Bring-up map

Use 100 kHz I²C1 on PB6 and PB7 with the single 4.7 kΩ pull-up pair R30 and R31. These are seven-bit addresses. Measure edge times with the actual harness. A 1 µs rise-time budget with 4.7 kΩ gives about 251 pF total bus capacitance using the first-order 30–70% RC model.

| Device | Address | First check |
|---|---|---|
| [U9 · INA3221](https://www.ti.com/lit/ds/symlink/ina3221.pdf#page=24) | `0x40` | A0 is low. Read channel pairs 01/02, 03/04 and 05/06. Positive channel 3 current is discharge. Test one source at a time. |
| [U10 · MAX17048](https://www.analog.com/media/en/technical-documentation/data-sheets/max17048-max17049.pdf#page=6) | `0x36` | Read cell voltage and SOC with a pack installed. Compare against an independent meter and the filtered PB2 reading. Ignore a missing or stale gauge. |
| [U11 · SHT40](https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf) | `0x44` | Read serial number with `0x89`, then issue `0xFD` and verify the CRC on both returned words. Leave the heater off during ambient measurements. |
| [U12 · LPS22HH](https://www.st.com/resource/en/datasheet/lps22hh.pdf#page=37) | `0x5C` | CS is high and SA0 low. Expect `0xB3` from WHO_AM_I at `0x0F`. Read pressure at `0x28–0x2A` with coherent multi-byte updates. |

### Wiring the optional headers

All three are vertical **JST SH, 1.0 mm pitch**. The assembled PCB includes the headers. Harnesses are separate. Look for prewired plugs with 28 AWG leads for the two power connections. [JST’s SH drawing, pp. 1–3](https://www.jst-mfg.com/product/pdf/eng/eSH.pdf) specifies 1 A with 28 AWG wire and lists the mating housings and headers. Check the housing orientation and continuity end-to-end before applying power. Wire colors alone do not establish pin order.

| Header | Mating plug | Pins in order |
|---|---|---|
| J3 · solar | SHR-02V-S-B | 1 regulated 5 V, 2 ground |
| J4 · battery | SHR-03V-S-B | 1 protected pack positive, 2 cell NTC, 3 pack negative |
| J5 · expansion | SHR-05V-S-B | 1 3.3 V, 2 ground, 3 SCL, 4 SDA, 5 PA9 |

J3 and J4 can stay empty for desktop reception. Use a protected 4.2 V single-cell pack with a compatible bonded 10 kΩ thermistor. Confirm the pack lead matches the J4 pin order. Never bypass the temperature input. Leave J5 empty if no accessory is installed. Keep any accessory lead short and avoid adding pull-ups or driving the station while it is off.

### Changes from revision F

[Page 4](radio.png) shows all four electrical changes. The [review](review.md) includes the source impedance calculation, layout guidance and bench checks.

| Reference | Rev G | Purpose |
|---|---|---|
| R12, R13 | 27 kΩ each, 0402WGF2702TCE, C25771 | Lower the source resistance seen by the CC1 and CC2 ADC inputs. R1 and R2 remain 5.1 kΩ at the connector. |
| C25 | 100 nF, CL05B104KO5NNNC, C1525 | Bypass the VBUS pin of D2 directly to ground at the USB entry. |
| C26 | 100 nF, CL05B104KO5NNNC, C1525 | Provide a local AC return between 3.3 V and ground near the UART layer transitions at U1. |

All 335 previous terminals retain their original nets. The two new capacitors add four terminals to three existing nets. J2 remains a bare programming pattern. The KiCad BOM excludes J2, the twelve test points and all four mounting holes.

U1 pad 18 (PA9) is again available on J5 pin 5. Keep it high impedance at startup. Pad 26 (PC13) remains the charger's active-low PGOOD_N input, respecting the [ST DS13105 Rev 12, p. 58, note 1](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=58) restriction on sourcing current from PC13. Keep USART2 assigned to the Mac link.

[U13 and the logging budget](../logging.md) use SPI1 on PA5, PA11 and PA12, with PA4 as chip select. Confirm the flash ID and test interrupted writes while continuing to forward live fixes. Send state-of-charge summaries and urgent faults even when detailed weather data is stored locally.

## Assembly and placement handoff

- **Radio and USB.** Keep the [Ebyte module](https://datasheet.lcsc.com/datasheet/pdf/7bbcad7506ab0c3fe9d5c6ca821e3409.pdf?productCode=C5124422#page=9) configured for its IPEX connector, a 50 Ω coax pigtail and a 915 MHz SMA antenna. Verify the RF selector on supplied modules. Leave pad 14 isolated and PB0 free for the TCXO variant. PA6 and PA7 control the internal RF switch. PA0 controls charging, so program the intended application over SWD before testing a pack. Keep SWD cable access clear.
- **Input and battery.** J3 accepts a regulated 5 V panel supply. J4 pins 1–3 are protected pack positive, bonded NTC and pack negative. Route the three sense pairs as Kelvin connections. Keep power-switch, capacitor and inductor loops tight. Plan a copper heat path at U5. Verify both USB-C orientations and charge transitions with a battery simulator.
- **Weather.** Provide a shaded, ventilated sensor corner with a downward-facing drip shield. Isolate it thermally from U5, the radio and sun-heated surfaces. Keep the pressure port open and protect it from flux, adhesive and coatings. Compare stations side by side before mapping local differences. See [ST's integration guide](https://www.st.com/resource/en/application_note/dm00538294-lps22hh-digital-pressure-sensor-hardware-guidelines-for-system-integration-stmicroelectronics.pdf) and [Sensirion's design guide](https://sensirion.com/resource/user_guide/sht/design_in/).

### Thermal pads and stencil

Both QFN footprints use a grounded pad 17 with four separate paste apertures. Check the exact supplied package against these drawings at release. The KiCad 3D models are generic package references.

| Footprint | Perimeter lands | Square thermal pad | Four square paste openings |
|---|---|---|---|
| [U5 · BQ24074 RGT, drawing 4208050-3/M](https://datasheet.lcsc.com/datasheet/pdf/e5a19d47a6734993951051890f7e65b7.pdf?productCode=C54313#page=46) | 0.28 × 0.85 mm | 1.70 mm | 0.70 mm each |
| [U9 · INA3221 RGV0016A, drawing 4219037/A](https://www.ti.com/lit/ds/symlink/ina3221.pdf#page=48) | 0.305 × 0.75 mm | 2.16 mm | 0.96 mm each |

## Verification

Run these commands at the repository root with KiCad CLI, Pillow and Poppler installed. Use `--cache <directory>` with the first command to read the two pinned [ST pin database files](../../../tools/check_stm32.py) offline.

```sh
python3 -B docs/home/sheets/check_home.py
python3 -B tools/check_excerpts.py docs/home/schematic.pdf
```

[KiCad ERC](../erc.json) reports zero violations across five sheets. The project retains its ignored rules for single-use global labels, four-way junctions, SPICE models and footprint filters. The [verification record](validation.json) identifies the source hashes and all 339 terminals across 58 wired groups and 21 intentional no-connects. The script checks the physical probe connections, 23 MCU functions, 84 fitted components and the native KiCad BOM. All 29 footprint types resolved. The MP pads on J3–J5 are mechanical hold-downs.

Konnect wrote the saved schematic files. Its separate live PCB save command had no editor attached to the isolated staging copy. Fresh XML, ERC and PDF exports came directly from that copy. The annotation, wire, pin, sheet interface, short, orphan and symbol overlap checks returned no findings. All five plots were inspected at page scale and the edited areas at higher magnification. Each embedded manufacturer image matched its original RGB pixels.

The [schematic review](review.md) covers the changes and lists the separate layout and bench checks.

## Assembly budget

The [component screen](../stock.jsonl) separates JLC assembly quantities from retail LCSC availability. The December 20, 2026 price snapshot gives **$35.36 per station** for the 84 fitted components across 40 codes. For five stations, the estimated components total **$180.34** using the largest of five-board demand plus fixed loss, order minimum and placement minimum for each line. This estimate excludes any additional percentage loss, vendor rounding rules or new price breaks. Fourteen lines show placement minimums above the demand for five boards. The snapshot records historical stock. Confirm current stock and quantities in the order preview.

JLC Standard assembly is needed for U1 and U12. U12 is flagged for review. The estimate excludes bare boards, assembly, setup for the 21 Extended part codes, inspection, freight, tax and external hardware. JLC showed stock for every line, including the E77 and SHT40 whose separate LCSC retail records could not be verified. C1525 showed zero at LCSC retail. Confirm the actual allocation, stencil, orientations and full quote before ordering.
