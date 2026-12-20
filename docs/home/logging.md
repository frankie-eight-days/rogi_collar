# Station storage and offline history

Revision E includes the **Winbond W25Q128JVSIQ** for 16 MiB of external SPI NOR. Keep the latest collar position and urgent power faults moving over LoRa. A relay can save detailed sensor readings locally, radio a small health summary every 15 minutes, and upload the full log over USB when retrieved. A collected relay still needs a USB connection or a requested radio backfill for the Mac to see those details.

The [E77-900M22S manual, rev 1.2, p. 4](https://datasheet.lcsc.com/datasheet/pdf/7bbcad7506ab0c3fe9d5c6ca821e3409.pdf?productCode=C5124422#page=6) specifies an [STM32WLE5CCU6](https://www.st.com/en/microcontrollers-microprocessors/stm32wle5cc.html) with **256 KiB flash and 64 KiB SRAM**. Firmware, configuration and any bootloader share the internal flash. The linker map will determine how much remains. Even dedicating all 256 KiB to 64-byte samples at one per minute would hold only 2.84 days before overhead.

## Wiring

Use single-lane SPI1, mode 0, with a software-controlled chip select. These E77 pads were free in the revision B netlist. The [module pinout, pp. 7–8](https://datasheet.lcsc.com/datasheet/pdf/7bbcad7506ab0c3fe9d5c6ca821e3409.pdf?productCode=C5124422#page=9), ST's pinned [UFQFPN48 package file](https://github.com/STMicroelectronics/STM32_open_pin_data/blob/45c04599e2e0a788c5ed9b6218dc5a28a36041f7/mcu/STM32WLE5CCUx.xml) and [alternate-function table](https://github.com/STMicroelectronics/STM32_open_pin_data/blob/45c04599e2e0a788c5ed9b6218dc5a28a36041f7/mcu/IP/GPIO-STM32WL_gpio_v1_0_Modes.xml) agree. The factory LoRaWAN firmware needs replacement for this application.

| E77 pad | STM32 pin | Function | Flash pin |
|---|---|---|---|
| 11 | PA4 | GPIO output, active low | 1, /CS |
| 12 | PA5 | AF5 SPI1_SCK | 6, CLK |
| 19 | PA12 | AF5 SPI1_MOSI | 5, DI |
| 20 | PA11 | AF5 SPI1_MISO | 2, DO |

Keep PA6 and PA7 for the internal RF switch. PB6 and PB7 carry I²C1 for the power monitors, weather sensors and optional expansion header. Use separate 10 kΩ pull-ups on flash pins 1, 3 and 7. The IQ suffix enables quad mode at the factory, so pins 3 and 7 are IO2 and IO3. Do not rely on hardware write protection or hold. Pin 4 is ground. Bypass pin 8 to ground with 100 nF at the package. Use 3.3 V, within the 2.7–3.6 V operating range.

The [Winbond W25Q128JV datasheet, rev J, pp. 5, 16, 67 and 75](https://datasheet.lcsc.com/datasheet/pdf/d009d960f1daec6149edaa35b7dae856.pdf?productCode=C97521#page=6) specifies an 8-pin 208-mil SOIC with a 5.28 mm nominal square body, 1.27 mm pitch and up to 8.10 mm across the leads. Check the wide `Package_SO:SOIC-8_5.3x5.3mm_P1.27mm` footprint at placement. Pin 1 is upper left in the datasheet's top view. Allow up to 2.16 mm mounted package height before mechanical margin.

## Logging budget

These are firmware design assumptions. The flash has 4,096 sectors of 4 KiB. Reserve 256 sectors (1 MiB) for rotating metadata, erase-ahead space and replacements. Each of the remaining 3,840 sectors gets a 256-byte header page and 15 data pages. Programming each data page once gives **57,600 records** with room for timestamps, source, sequence, flags and integrity checks. A power and weather sample shares one record. Use one additional record per unique collar fix or exceptional event.


| Workload | Records per day | Time before overwrite |
|---|---:|---:|
| One station sample per minute | 1,440 | 40 days |
| Plus one collar report every five minutes | 1,728 | 33.3 days |
| Plus 96 extra events per day | 1,824 | 31.6 days |
| One station sample every ten seconds, no other traffic | 8,640 | 6.7 days |

A 14-day deployment at 1,824 records per day uses 25,536 records. If longer retention matters, four 64-byte records per page would yield 126.3 days at this rate. Validate interrupted partial writes or define how to handle buffered samples first. Deduplicate relayed packets before writing. Never let a full history buffer stall a fresh position report.

## Firmware and bench checks

- On power-up, keep /CS high and wait at least 5 ms after the rail reaches its operating range before writing. Release power-down with `ABh`, wait at least 3 µs with /CS high, then verify JEDEC ID `EF 40 18` with `9Fh`. Continue live forwarding and flag a storage fault if the flash fails.
- Append records with a monotonically increasing sequence, time validity, sample time and checksum. Verify the write before acknowledging durable storage. Rotate sectors and checkpoints. On reset, rebuild the head from generation numbers and skip torn records. If a full ring overwrites unread data, report the lost sequence range. Do not persist private GPS history in plaintext on retrievable outdoor hardware.
- Issue write enable before each program or erase. Poll BUSY with a timeout, keep the radio serviceable and erase ahead while power is stable. Page programs can take 3 ms and 4 KiB erases 400 ms. Both draw up to 25 mA. Test a simultaneous radio burst and flash write at minimum supply. Exercise battery removal during program, erase and rollover.
- Issue `B9h` only after BUSY clears and allow 3 µs for power-down. Budget 1 µA typical and 20 µA maximum in that state. At 1,824 records per day, the ring averages about 12 erases per data sector per year, versus a specified 100,000 minimum program/erase cycles per sector. Checkpoint wear and fault retries need separate testing.

See Winbond rev J [pp. 4, 21–22, 36 and 44–45](https://datasheet.lcsc.com/datasheet/pdf/d009d960f1daec6149edaa35b7dae856.pdf?productCode=C97521#page=5) for organization, commands and IDs, and [pp. 61–65](https://datasheet.lcsc.com/datasheet/pdf/d009d960f1daec6149edaa35b7dae856.pdf?productCode=C97521#page=62) for current and timing.

## Sourcing

On December 20, 2026, [JLCPCB C97521](https://jlcpcb.com/partdetail/C97521) listed W25Q128JVSIQ as Basic SMT for Economic and Standard assembly. The project checker found 109,777 displayed and an 89,219 presale limit. [LCSC retail](https://www.lcsc.com/product-detail/C97521.html) separately reported 30,034. JLC showed $2.0938 each for 1–9 and $1.8202 for 10–29, a one-piece minimum, zero fixed loss, a 0.2% large-quantity loss field, and no X-ray or review flag. These are component-only figures. Confirm allocation, attrition and total assembly cost in the upload preview before ordering.
