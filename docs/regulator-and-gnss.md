# More usable charge and a cleaner GNSS signal

**Rev C implements the [3.0 V buck-boost](power-c/README.md) and retains the internal GNSS amplifier.** The power comparison below describes Rev B. For actual Rev C resistor values and wiring use the [new power sheet](collar-hierarchy.pdf#page=2). SEL and CFG1 are grounded, CFG2 is 511 Ω and CFG3 is 13.3 kΩ.

## Where would a buck-boost help?

The [Rev B power sheet](https://github.com/frankie-eight-days/rogi_collar/blob/b36f775/docs/collar-hierarchy.pdf#page=2) has two separate jobs. U201 isolates the negative terminal during certain faults. U202 turns the protected battery voltage into a quiet 3.0 V system rail. The TPS7A20 can regulate while its input has enough headroom. Once it drops out, the voltage falls with the cell. The ZOE-M8Q needs at least 2.70 V at its switched supply. A buck-boost could hold 3.0 V through that drop and waste less energy at high battery voltage. It still needs independent cell protection.

![Charge and pulse demand at different loaded cell voltages](regulator-options.png)

The [calculation](../tools/regulator_options.py) reuses the [16-hour duty cycle](power-rev-b.md#voltage-monitor-and-operating-time) and assumes a constant 90% conversion efficiency in this example. A 72 mA load at 3.0 V takes 216 mW. Divide by efficiency and **loaded** terminal voltage to get the converter input current. The input-side protector and sense circuit stay on the battery. The full [sweep](regulator-options.csv) also includes 85% and 95%.

| Fixed terminal voltage | Current for 216 mW | Illustrative 16 h charge | Relative to the 33.61 mAh LDO budget |
| ---: | ---: | ---: | ---: |
| 4.20 V | 57.1 mA | 26.60 mAh | 20.9% less |
| 3.70 V | 64.9 mA | 30.19 mAh | 10.2% less |
| 3.20 V | 75.0 mA | 34.90 mAh | 3.8% more |
| 3.00 V | 80.0 mA | 37.23 mAh | 10.8% more |
| 2.75 V | 87.3 mA | 40.61 mAh | 20.8% more |

These are constant-voltage comparisons. A real cell spends different amounts of time at each voltage, and the LDO may have lost regulation at the lower points. The nominal break-even input is 3.33 V. Below that point a converter needs more input current for the same regulated load. Additional sag can trigger shutdown sooner. Efficiency at sleep, startup, protection drop, temperature and the discharge curve all affect **successful fixes per charge**.

### Earlier converter option, superseded by Rev C

![Texas Instruments TPS63900 application circuit from the manufacturer datasheet](buck-boost-reference.png)

Original circuit excerpt from [Texas Instruments TPS63900, SLVSET3D, page 1](https://www.ti.com/lit/ds/symlink/tps63900.pdf#page=1). This shows the converter topology. Reconfigure it for Rogi using Tables 7-2 and 7-3.

- Keep U201. Replace U202 with [TPS63900DSKR, JLC C1518762](https://jlcpcb.com/partdetail/C1518762). Add a 2.2 µH inductor between LX1 and LX2, local 10 µF input and 22 µF output as initial reference values. Recheck **all** effective capacitance, inductor saturation and inrush on this board.
- For a 3.0 V experiment, CFG1 at 20.5 kΩ and CFG2 at 511 Ω select 3.0 V at SEL high and the 100 mA average input option. CFG3 at 13.3 kΩ also gives 3.0 V at SEL low. Follow TI's reference for pin bias and resistor accuracy. The 50 mA option cannot sustain this example. The 100 mA option exceeds the cell's published 70 mA test point and does not impose a 70 mA pulse ceiling.
- Use a separate test board first. Keep the two switching loops compact and away from the GNSS antenna. Repeat the same simulated cell impedance and startup sequence with each supply. Log input current, charge, rail minimum, ripple at U501, fix rate and receiver C/N₀. The extra area and switching noise are worthwhile only if useful fixes increase within qualified cell limits.

## Does the GPS antenna need an amplifier?

U501 already contains a SAW filter followed by a low-noise amplifier. The [u-blox integration manual, §2.5.1, pp. 12–13](https://content.u-blox.com/sites/default/files/ZOE-M8_HIM_UBX-16030136.pdf#page=12) supports a passive antenna and discusses the trade between additional gain and interference. Rev B has a short feed to the Pulse chip. An amplifier after a badly detuned antenna cannot restore the signal-to-noise ratio already lost there.

1. Tune the installed antenna on the assembled pod. The [field solver](../em/revc/README.md) stops at the open feed and omits the ceramic resonator. It cannot predict fix rate or decide this question.
2. In matched sky conditions and orientations, log satellite C/N₀, cold-start time, failures and current. Compare a quiet receiver, nearby electronics on, and scheduled LoRa transmissions. A drop during TX suggests interference. Try separating acquisition and transmit and evaluating filtering before adding gain.
3. If sensitivity still limits acquisition, compare a second RF coupon with a switched LNA directly beside the antenna. [BGA824N6, JLC C534176](https://jlcpcb.com/partdetail/C534176) is a candidate. Check its input network, blocking, bias, shutdown and ESD protection, plus any prefilter loss. Test the existing and amplified paths against the same sky or calibrated source.

The [JLC and LCSC screen](options-stock.jsonl) on 20 December 2026 found 10,098 assembly units for TPS63900DSKR and 40 for BGA824N6. The [BGA524N6 example](https://jlcpcb.com/partdetail/C534158) from the integration manual had zero. Quantities can change. Nothing is reserved.
