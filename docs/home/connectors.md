# Rogi Home F · Cables and pin order

**USB gateway.** Use a data-capable USB-C cable and the [915 MHz antenna with its coax lead](antenna.md). The white sockets and the [three 2.54 mm debug rows](layout.md#probe-access) can stay empty. The six gold SWD pads accept the reusable TC2030-CTX-NL programmer lead. The programming cable and debugger are separate tools.

**Field relay.** Use J4 for the protected pack. Add J3 only for solar. J5 can stay empty. The [JLC assembly list](assembly.csv) covers the three vertical headers soldered to the board. It does not include the mating cables. There is no 1.25 mm GH connector in Rev F.

![Where to connect the three JST SH plugs](views/connectors.png)

## One kit for prototyping

The [elechawk pre-crimped SH 1.0 to DP 2.54 kit on Amazon US](https://www.amazon.com/dp/B0D2MQ85LK) lists 30 two-way, 30 three-way and 20 five-way SH housings, plus 20 cm leads terminated at both ends. You can insert the contacts into the housings by hand. The opposite ends are 2.54 mm jumper contacts. They suit a bench adapter. They do not plug directly into a battery or panel. Check the selected variant and wire gauge. Price, stock, contact resistance and current capability of the kit are unconfirmed.

For field power, prefer keyed, prewired **28 AWG** leads with specified contacts and a strain-relieved termination. [JST's SH drawing, pp. 1–3](https://www.jst-mfg.com/product/pdf/eng/eSH.pdf) gives 1 A with 28 AWG conductors for the genuine system. This rating does not transfer automatically to a compatible kit. A crimp tool is unnecessary with preterminated leads.

| Header on station | Mating 1.0 mm SH housing | Circuit order, starting at pin 1 | Pin 1 as pictured |
|---|---|---|---|
| J3 · BM02B-SRSS-TB | SHR-02V-S-B | Regulated 5 V, ground | Right |
| J4 · BM03B-SRSS-TB | SHR-03V-S-B | Protected pack positive, bonded 10 kΩ NTC, pack negative | Left |
| J5 · BM05B-SRSS-TB | SHR-05V-S-B | 3.3 V, ground, SCL, SDA, PA9 | Right |

These directions are for the **top of the PCB with USB-C down**. Looking into a cable plug reverses the view. The five-way connector carries the station's own pinout. Keep PA9 high impedance at reset and do not feed 5 V into J5.

## Battery adapter

The [GlobTek reference pack, pp. 4–5](https://www.globtek.com/pdf/manual-datasheets/BL3000F9031781S1PCNC.pdf#page=4) has three wires in the right functional order and a **Molex 51021-0300 equivalent** plug at 1.25 mm pitch. It cannot plug into J4. Choose a qualified pack supplied with the exact J4 termination, or have a short insulated adapter made with the following specification.

- Battery-facing end uses the [Molex PicoBlade 51047-0300 three-way plug](https://www.molex.com/en-us/products/part-detail/0510470300) with compatible male contacts. The [Molex mating specification](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/productspecificationpdf/510/51021/510211009-PS-000.pdf) identifies the 50125 family for 26–28 AWG.
- Board-facing end uses JST SHR-03V-S-B with 28 AWG leads. Connect positive to J4.1, NTC to J4.2 and negative to J4.3. The body and slack of an inline adapter still need to be physically checked. The CAD shows a direct SH lead.
- Check the loose, unpowered adapter for continuity and isolation before mating it to the pack. Verify polarity at the finished plug with a meter, using insulated probes. Wire colors alone are insufficient. Never short a cell or substitute a two-wire pack. Confirm independent cell protection and [thermal cutoff](solar.md#pack-heat-and-voltage-margins) before charging.

## Panel connection

The model reserves a 4 mm jacket through a downward-facing entry. Terminate the panel at J3 only after verifying a regulated, current-limited 5 V output and polarity. A bare nominal 6 V panel can exceed the input rating. Provide a drip loop, grommet and strain relief. Cap the entry if unused.
