# Station Rev F schematic review

[Probe guide](README.md#probe-guide) · [Schematic](../schematic.pdf) · [Electrical record](validation.json) · [ERC](../erc.json)

**Placed and routed.** See the [physical checks](../layout.md). Rev F adds access to nine existing nets. The charge path, source priority, USB data, radio, SWD, sensors and log circuit retain their Rev E terminals. Production qualification remains open.

## What changed

- TP2 and TP3 monitor the MCU side of the serial translator. Observe only. A second driver on TP3 can contend with U4 when USB is connected.
- TP6 and TP7 share the sensor bus and its existing pull-ups. Check rise time with any harness and probe connected.
- TP12 follows U8 into U5. TP10 follows U5 into U6. TP11 reads the protected pack connector before R29. Neither shunt R29 nor the charger limits a short at TP11. Keep grounded tools clear of that pad.
- H1–H4 use plated 3 mm holes with 6 mm exposed grounded lands. Check that the fasteners and supports do not create an unintended external ground connection. Confirm clearance to the case, cell and antenna cable.

## Evidence and scope

KiCad 10.0.4 exported the saved Rev E and F hierarchies. Every one of the 319 previous terminal assignments was identical. Only the 16 added pins differ. All fitted records, all intentional no-connects and the four sheet interfaces are unchanged. Grounded mounting symbols replace four unconnected hole symbols. The native schematic BOM and the assembly list both resolve to the same 82 fitted references.

The standard Konnect component editor exposed assembly fields but lacked a native BOM flag. A local Konnect build set the typed symbol inclusion flag and verified each saved instance before export. A separate footprint check matched the electrical pad numbers on all 99 board references. Only the JST mechanical hold-downs have extra numbered pads. An initial rendering placed a supply label over SCL and a tap over the PACK label. Both were moved and the five pages were inspected again. The original manufacturer image pixels survived export.

| Checks | Rev F result | Remaining owner and closure |
|---|---|---|
| R01, R03–R05, H05 | Verified for this change through file hashes, integrated plots, XML comparison, annotation, ERC and connection checks. | Repeat after any schematic change. |
| R02, R06, I11 | Probe signals and assembly exclusions agree with the drawing and probe guide. | Firmware owner to verify polarity, sleep states and telemetry on hardware. |
| L01–L03 | Fitted values, package IDs, MPNs, stock codes and quantities preserved. Pin numbers and the two new land patterns checked. | Placement exclusions and board pads checked. Review CAM drill files before ordering. Fitted land drawings were unchanged and were not requalified. |
| L04–L06 | Procurement and enclosure fit outside this schematic change. | Confirm parts availability, process, placement preview, mechanical clearance and fastener isolation before ordering. |
| P01–P10, B01–B06 | Existing power and battery controls unchanged. The new measurement points expose rails directly. | Hardware owner to measure loaded startup, source transitions, thermal behavior and protection with the intended cell, NTC, panel and host. Verify pack polarity and protection before connecting J4. |
| I01–I10 | ST pin assignments and the SWD, UART and I²C paths checked against exported terminals. | Firmware and hardware owners to test programming, bus timing, ADC readings, RF behavior and off-state isolation with real probes and cables. |
| H01–H04 | Probe map and the above mounting constraints handed to layout. | Checked pitch, access, selected return paths and schematic parity after refill. Verify access with real tooling. |
| E01–E04 | Field qualification outside the schematic change. | System owner to verify enclosure, weather exposure, fault recovery and applicable deployment requirements before field use. |
