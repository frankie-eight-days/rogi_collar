# The station antenna

[Amazon US candidate kit](https://www.amazon.com/dp/B0DPSB5F8R) · [Kit photo and listed dimensions](https://www.tiendamia.cr/p/amz/b0dpsb5f8r/meshtastic-915mhz-lora-whip-antenna-10dbi-gain-17cm-long-range) · [Ebyte module manual, §2–3](https://datasheet.lcsc.com/datasheet/pdf/7bbcad7506ab0c3fe9d5c6ca821e3409.pdf?productCode=C5124422#page=6)

The [Slinkdsco B0DPSB5F8R listing on Amazon US](https://www.amazon.com/dp/B0DPSB5F8R) specifies **two 170 mm straight 915 MHz SMA male whips and two 100 mm U.FL to SMA female leads**. One kit would serve two stations. The listing shows a 50 Ω system. The packing list and nominal dimensions were checked on December 20, 2026 against the indexed Amazon page. Live stock, price, the supplied fastening hardware and exact barrel dimensions remain unconfirmed. The advertised gain has not been verified. Confirm the lead has a threaded panel mount with a long enough barrel before buying.

[Open the annotated assembly guide](views/antenna-guide.png) · [See the cable installed](views/cable.jpg) · [All station views](views/README.md)

## The cable inside

![Illustration of the 100 mm lead with the small snap plug turned over on the left and the gold female socket on the right](views/pigtail.jpg)

The **small silver plug at left** snaps vertically onto the E77. Its mating face is turned up in this illustration. The **gold fitting at right** passes through the roof. The standard SMA female has exposed threads around a recessed center socket. The antenna has a coupling nut with internal threads and a center pin. A reverse-polarity SMA fitting can thread together and still fail to make the correct electrical contact.

Ask how the seller measures the nominal 100 mm. The installed CAD uses 100 mm of free cable between terminations. If the seller measures end to end, the available slack will be shorter. Dry-fit the lead without pulling on either plug.

The two close-ups are Blender reconstructions for identifying the parts and understanding the assembly. Use the linked listing for the seller's photographs. The kit listing specifies the lengths. The cable diameter, finishes, grip, mounting stack and seal are modeling choices. [Ebyte's similar RF1.13 assembly](https://www.ebyte.com/product/2040.html) gives an 11 mm threaded length and a first-generation IPEX plug. [Taoglas CAB.616 p. 6](https://www.taoglas.com/datasheets/CAB.616.pdf#page=6) shows the ¼-36 UNS jack and a profiled panel hole for a comparable cable. Neither drawing guarantees the kit dimensions.

## At the roof

![Cutaway of cable, fixed shoulder, teal roof, gray sealing washer, brass washer, retaining nut and detached whip with its center pin visible](views/bulkhead.jpg)

The illustrated roof section is cut away so the hardware is visible. From left to right the assembly uses the crimped lead, inside flats, printed wall, a thin sealing washer, flat washer, panel nut and removable whip. The nut carries the load. The elastomer seals the flat face.

| Draft dimension | Value |
|---|---:|
| Round printed opening | Ø6.6 mm |
| Wall through the gland | 2.4 mm |
| Compressed gasket | 0.6 mm |
| Brass washer | 0.5 mm |
| Retaining nut | 2.0 mm thick, 8 mm across flats |
| Thread remaining beyond nut | 11 − 2.4 − 0.6 − 0.5 − 2.0 = **5.5 mm** |

Measure the actual shoulder-to-end length, any anti-rotation flat and the nut before printing a batch. Confirm the antenna mates fully before its skirt contacts the nut. Do a hand-fit on a scrap wall coupon first. A circular bore allows the jack to spin if the nut loosens. Hold the rear flats while tightening the nut or servicing the whip. A D-flat can be added once the real barrel is measured.

## Assembly and checks

1. Verify the fitted RF path goes to the module's IPEX jack. The external ANT pad is deliberately isolated on the carrier. Ebyte specifies IPEX and a 50 Ω stamp-hole alternative. A [distributor identifies IPEX-1 / U.FL](https://www.olelectronics.com/product/ebyte-e77-900m22s-lorawan-node-module-w-uart-at-commands/). The simplified E77 CAD socket has a 1.80 mm shell, smaller than the [2.00 ± 0.05 mm MHF I drawing](https://www.i-pex.com/sites/default/files/downloads/pdf/2D_MHF_I_RECEPTACLE_20279C32.pdf#page=2). Confirm the as-supplied C5124422 variant before pressing a plug onto it. Never force a mismatched plug.
2. Install the jack from inside. Keep threads, center contact and both mating faces clean. A separate thin gasket or a small bead of electronics-safe neutral-cure RTV around the fixed shoulder can accommodate print texture. Keep sealant off the plug and strain relief. A permanent epoxy joint makes the cable harder to replace. Hot glue can soften outdoors and is unsuitable as the only seal.
3. Screw on the whip, then route the coax with a broad service loop above the board. Hold it clear of the lid, service pads and sensors. Align and press the snap plug straight down only after the bulkhead is secure. Unplug by the metal cap with a suitable extraction tool.
4. Check for gasket squeeze and adequate thread engagement, then test with simulated drips on the unpowered case. The enclosure is ventilated and carries no ingress rating. Verify the installed antenna and cable by sweeping return loss across 902–928 MHz with the enclosure and mounting pole present. Keep the transmitter disabled until a suitable antenna or dummy load is fitted.

[Model sources and placement checks](views/models.md) · [Render recipe](../../tools/render/home_e.sh)
