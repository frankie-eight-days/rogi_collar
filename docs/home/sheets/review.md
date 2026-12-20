# Station Rev G schematic review

[Probe guide](README.md#probe-guide) · [Schematic](../schematic.pdf) · [Electrical record](validation.json) · [ERC](../erc.json)

**Schematic checks passed.** Rev G changes two resistors and adds two capacitors on the [radio sheet](radio.png). The [PCB checks](../layout.md) and hardware tests determine whether the physical implementation meets its objectives.

## USB current detection

| Connector | Termination | Sense path | MCU input |
|---|---|---|---|
| J1.A5 · CC1 | R2, 5.1 kΩ to ground | R12, 27 kΩ | U1.21 · PA10 · ADC_IN6 |
| J1.B5 · CC2 | R1, 5.1 kΩ to ground | R13, 27 kΩ | U1.25 · PA15 · ADC_IN11 |

At 35 MHz with 12-bit conversion and 160.5 sampling cycles (4.586 µs), [ST DS13105 Rev 12, Table 79, pp. 117–118](https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=117) gives a 50 kΩ maximum external source resistance. The Rev F series resistor alone was 100 kΩ. With the local Rd intact and a nonnegative source resistance in parallel with it, the upper bound for Rev G is **(27 + 5.1) × 1.01 = 32.421 kΩ** at the initial 1% resistor tolerances. Use the long acquisition setting on both channels. Follow ST's analog switch booster setting for the actual VDDA.

This bound covers the resistor network in normal powered operation. Check ADC leakage, reference calibration, temperature and a channel change after a full-scale step. Measure the CC pins during reset and unpowered attachment too. A smaller resistor allows more current into an unpowered input clamp. Exercise both plug orientations with a current-limited source and a battery simulator. Follow the [charging policy](../solar.md) and leave charging and TX disabled on default or uncertain USB current.

## USB clamp and UART return

- **C25** joins D2.5 on VBUS to ground as shown in [ST DS4260 Rev 7, Figure 17, p. 11](https://www.st.com/resource/en/datasheet/usblc6-2.pdf#page=11). Keep the clamp and capacitor loop short at the connector. The additional ideal capacitor charge at 5 V is 0.50 µC. Measure total attach inrush, including other loads, before testing on the Mac. Verify hot plug, data integrity and ESD behavior separately.
- **C26** joins the U1.28 supply rail to ground near the UART reference change. A short path through this capacitor can carry high-frequency return current between the 3.3 V and ground planes. See [TI SLLA414A, Figures 3-7 and 3-10, pp. 8–10](https://www.ti.com/lit/an/slla414a/slla414a.pdf#page=8). The 100 nF value reuses the existing bypass part. Check the actual pad and via loop, plane continuity and waveform at both ends. TP2 and TP3 are for observation only. U4 drives RX while USB is present.

## Evidence and limits

KiCad 10.0.4 exported both saved hierarchies. All 99 original component IDs and 335 physical terminal assignments match. C25.1 joined `/VBUS`, C26.1 joined `+3V3` and both pin 2 terminals joined `GND`. The 58 wired groups, 21 intentional no-connects and four sheet interfaces were preserved. The native KiCad BOM and assembly list agree on 84 fitted references. The [electrical record](validation.json) includes the source hashes and exact differences from Rev F.

Konnect's file tools wrote all five sheets. The separate live PCB save command had no connected editor in the isolated copy. KiCad reopened the saved files directly for XML, ERC and PDF exports. After clearing the ground labels around C25 and C26, all five pages were reviewed again. The embedded manufacturer crops match their original RGB pixels.

| Checks | Rev G evidence | Remaining work |
|---|---|---|
| R01, R03–R05, H05 | File hashes, integrated plots, XML comparison, annotation, ERC and connection checks passed. The [verification notes](README.md#verification) list ignored rules. | Repeat after any schematic change. |
| R02, R06, I11 | The probe guide, pin map and source policy reflect the electrical changes. | Firmware owner to confirm defaults, ADC timing, telemetry and recovery. |
| L01–L03 | All 29 footprint types resolved. R12 and R13 use R20's part. C25 and C26 use C18's part. The 17 PCB-only references remain excluded. | Layout owner to check board parity, placements and CAM output. Existing land patterns were reused without a new drawing audit. |
| L04–L06 | Quantities updated using the dated component screen. | Confirm stock, price, process, orientations and enclosure fit before ordering. |
| P01–P10, B01–B06 | The charge controls and source priority are unchanged. VBUS gained 100 nF at the entry. | Hardware owner to test startup, switchover, inrush, protection, temperature and CC loading. Verify pack polarity and NTC before connecting J4. TP11 reaches the protected pack before R29. Keep grounded tools clear. |
| I01–I10 | Exported terminals agree with 23 ST pin functions and the SWD, UART, ADC and I²C map. | Test SWD recovery, serial waveforms, bus timing, ADC error, RF performance and off-state isolation. Connect the antenna before RF transmission. |
| H01–H04 | D2 bypass, UART reference change, all probes and grounded fasteners identified for layout review. | Layout owner to confirm actual return paths, refilled DRC, parity and probe access. Metal hardware at H1–H4 can bond to ground. |
| E01–E04 | Field performance depends on the installed station. | System owner to test weather exposure, cable routing, fault recovery and deployment requirements. |
