"""Recheck Rogi base-station connectivity, STM32 mux and PDF crops.

Run with Python 3.9+, KiCad CLI, Poppler pdfimages and Pillow. An optional
--cache directory supplies ST's pinned XML files for an offline check.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

SHEETS = Path(__file__).resolve().parent
REPO = SHEETS.parents[2]
sys.path.insert(0, str(REPO / 'tools'))
from check_excerpts import fingerprint
from check_stm32 import check, read, REV, SOURCES

# Ebyte section 3.2 maps module pads to the enclosed STM32. The last
# column is a second physical terminal, independent of KiCad path names.
RADIO = [
    ('1', 'PB3', 'DEBUG_JTDO-SWO', 'GPIO_AF0_SYS', 'J2.6'),
    ('2', 'PB4', 'GPIO', 'Output', 'R3.1'),
    ('3', 'PB5', 'GPIO', 'Output', 'R4.1'),
    ('4', 'PB6', 'I2C1_SCL', 'GPIO_AF4_I2C1', 'U9.6'),
    ('5', 'PB7', 'I2C1_SDA', 'GPIO_AF4_I2C1', 'U9.7'),
    ('6', 'PB8', 'GPIO', 'Input', 'U5.9'),
    ('7', 'PA0', 'GPIO', 'Output', 'R23.1'),
    ('8', 'PA1', 'GPIO', 'Output', 'U5.6'),
    ('9', 'PA2', 'USART2_TX', 'GPIO_AF7_USART2', 'U4.1'),
    ('10', 'PA3', 'USART2_RX', 'GPIO_AF7_USART2', 'U4.8'),
    ('11', 'PA4', 'GPIO', 'Output', 'U13.1'),
    ('12', 'PA5', 'SPI1_SCK', 'GPIO_AF5_SPI1', 'U13.6'),
    ('16', 'PA8', 'GPIO', 'Output', 'U5.5'),
    ('18', 'PA9', 'GPIO', 'Input', 'J5.5'),
    ('19', 'PA12', 'SPI1_MOSI', 'GPIO_AF5_SPI1', 'U13.5'),
    ('20', 'PA11', 'SPI1_MISO', 'GPIO_AF5_SPI1', 'U13.2'),
    ('21', 'PA10', 'ADC_IN6', 'Analog', 'R12.2'),
    ('22', 'PB12', 'GPIO', 'Input', 'U8.8'),
    ('23', 'PB2', 'ADC_IN4', 'Analog', 'R6.2'),
    ('25', 'PA15', 'ADC_IN11', 'Analog', 'R13.2'),
    ('26', 'PC13', 'GPIO', 'Input', 'U5.7'),
    ('29', 'PA13', 'DEBUG_JTMS-SWDIO', 'GPIO_AF0_SYS', 'J2.2'),
    ('30', 'PA14', 'DEBUG_JTCK-SWCLK', 'GPIO_AF0_SYS', 'J2.4'),
]


def verify_mux(cache, nets):
    cache.mkdir(parents=True, exist_ok=True)
    mcu, gpio = [read(cache, *pair) for pair in SOURCES]
    modes = {(p.get('Name'), sig.get('Name')): alt.text
             for p in gpio.findall('{*}GPIO_Pin')
             for sig in p.findall('{*}PinSignal')
             for alt in sig.findall('.//{*}PossibleValue')}
    check(mcu.find("{*}IP[@Name='GPIO']").get('Version') == gpio.get('Version'),
          'ST GPIO database version mismatch')
    check(len({row[1] for row in RADIO}) == len(RADIO), 'Duplicate GPIO')
    check(len({row[0] for row in RADIO}) == len(RADIO), 'Duplicate E77 pad')
    check(mcu.get('Package') == 'UFQFPN48' and mcu.get('RefName') == 'STM32WLE5CCUx',
          'Unexpected STM32 package')
    for pad, pin, signal, mode, endpoint in RADIO:
        gpio_pin = mcu.find(f"{{*}}Pin[@Name='{pin}']")
        check(gpio_pin is not None, f'Missing pin {pin}')
        signals = {i.get('Name'): i for i in gpio_pin.findall('{*}Signal')}
        check(signal in signals, f'{signal} unavailable on {pin}')
        if mode in ('Analog', 'Output', 'Input'):
            check(mode in signals['GPIO'].get('IOModes').split(','), f'Invalid {pin} mode')
        else:
            check(modes.get((pin, signal)) == mode, f'Wrong mux for {pin}')
        check(sum('U1.' + pad in group and endpoint in group for group in nets.values()) == 1,
              f'Expected U1.{pad} to connect to {endpoint}')
    for pad in ('14', '24'):
        check(['U1.' + pad] in nets.values(), f'Expected isolated U1.{pad}')
    print(f'ST open pin data {REV[:10]} matches all {len(RADIO)} selected functions')


def verify_connectors(nets):
    # Verify terminals independently of root and child sheet net names.
    pin_group = {pin: frozenset(group) for group in nets.values() for pin in group}
    for group in ('U1.18 J5.5', 'U1.26 U5.7 R15.2', 'J4.2 U5.1',
                  'J3.1 U9.15 R28.1'):
        pins = group.split()
        check(pin_group.get(pins[0]) == set(pins), f'Expected isolated group {group}')
    for group in ('U1.28 J5.1', 'U1.4 J5.3 R30.2', 'U1.5 J5.4 R31.2',
                  'J1.A1 J3.2 J4.3 J5.2', 'J4.1 R29.1 U10.2 U10.3'):
        pins = group.split()
        check(set(pins) <= pin_group.get(pins[0], set()), f'Missing shared pins {group}')
    print('Solar, pack, expansion and power-good pin assignments match')


def verify_service(nets, actual):
    # Probe numbering follows the labels on the PCB. Use endpoints as an
    # independent check in case a net name is accidentally re-used.
    endpoints = (
        ('GND', 'J2.5'), ('/Radio/UART_TX', 'U1.9'), ('/Radio/UART_RX', 'U1.10'),
        ('+3V3', 'U1.28'), ('GND', 'J5.2'), ('/SCL', 'U1.4'), ('/SDA', 'U1.5'),
        ('+3V3', 'J5.1'), ('GND', 'J4.3'), ('/Power/SYS_RAW', 'U5.10'),
        ('/Metering/PACK', 'J4.1'), ('/Power/VIN_CHG', 'U5.13'),
    )
    for index, (net, endpoint) in enumerate(endpoints, 1):
        ref = f'TP{index}'
        check({f'{ref}.1', endpoint} <= set(nets[net]), f'{ref} must probe {net}')
        check(actual[ref].findtext('footprint') == 'RogiHome:TP_1p8_D1', f'{ref} probe pad')
    for index in range(1, 5):
        ref = f'H{index}'
        check(f'{ref}.1' in nets['GND'], f'{ref} must be grounded')
        check(actual[ref].findtext('footprint') == 'MountingHole:MountingHole_3mm_Pad',
              f'{ref} plated mounting hole')
    print('Verified 12 probe terminals and four grounded mounting holes')


def verify_bom(export, evidence, nets, root, tmp):
    parts = evidence['fitted']
    actual = {c.get('ref'): c for c in export.findall('components/comp')}
    pcb_only = {'J2', 'H1', 'H2', 'H3', 'H4'} | {f'TP{i}' for i in range(1, 13)}
    check(len(parts) == 84 and set(actual) == set(parts) | pcb_only,
          'Unexpected fitted or PCB-only references')
    check({ref for ref, c in actual.items()
           if c.findtext("fields/field[@name='Assembly']") == "PCB only"} == pcb_only,
          'Assembly exclusions must be exactly J2, H1–H4 and TP1–TP12')
    check({ref for ref, c in actual.items()
           if c.find("property[@name='exclude_from_bom']") is not None} == pcb_only,
          'KiCad exclusion flags differ from the PCB-only references')
    verify_service(nets, actual)
    for ref, endpoint, name in [('C25', 'D2.5', '/VBUS'), ('C26', 'U1.28', '+3V3')]:
        check({f'{ref}.1', endpoint} <= set(nets[name]) and f'{ref}.2' in nets['GND'],
              f'{ref} bypass must connect {name} and GND')
        check(parts[ref] == parts['C18'], f'{ref} must match C18')
    for ref in ['R12', 'R13']:
        check(parts[ref] == parts['R20'] and parts[ref]['value'] == '27k',
              f'{ref} CC ADC resistor must match R20')
    for cc, rd, r in [('CC1', 'R2', 'R12'), ('CC2', 'R1', 'R13')]:
        check({f'{rd}.1', f'{r}.1'} <= set(nets[f'/Radio/{cc}']) and
              f'{rd}.2' in nets['GND'] and parts[rd]['value'] == '5k1',
              f'{rd} must terminate {cc} with 5k1')
    print('Verified CC resistances, D2 clamp bypass and U1 UART return bypass')
    saved_bom = tmp / 'kicad.csv'
    subprocess.run(['kicad-cli', 'sch', 'export', 'bom', '--fields', 'Reference',
                    '--labels', 'Reference', '-o', str(saved_bom), str(root)], check=True)
    with saved_bom.open(newline='', encoding='utf-8-sig') as src:
        refs = [row['Reference'] for row in csv.DictReader(src)]
    check(len(refs) == 84 and set(refs) == set(parts), 'KiCad assembly BOM exclusions')
    placed = set()
    with (SHEETS.parent / 'assembly.csv').open(newline='') as src:
        for row in csv.DictReader(src):
            refs = row['references'].split()
            check(len(refs) == int(row['quantity_per_station']), 'Wrong quantity in BOM')
            for ref in refs:
                check(ref in parts and ref not in placed, f'Unknown or duplicate BOM part {ref}')
                comp = actual[ref]
                check(comp.findtext('footprint') == parts[ref]['footprint']
                      and comp.findtext('value') == parts[ref]['value'], f'Package or value at {ref}')
                for prop, key in [('LCSC', 'code'), ('MPN', 'mpn')]:
                    check(comp.findtext(f"fields/field[@name='{prop}']")
                          == parts[ref][prop] == row[key], f'{prop} mismatch at {ref}')
                placed.add(ref)
    check(placed == set(parts), 'Missing fitted references in assembly CSV')
    print(f'Matched {len(placed)} fitted components with their part and package records')


def run(cache, tmp):
    evidence = json.loads((SHEETS / 'validation.json').read_text())
    for name, digest in evidence['source_sha256'].items():
        check(hashlib.sha256((REPO / name).read_bytes()).hexdigest() == digest,
              f'Reviewed file changed: {name}')
    root = REPO / 'hardware/home/rogi-home.kicad_sch'
    netfile = tmp / 'home.xml'
    subprocess.run(['kicad-cli', 'sch', 'erc', '--severity-all', '--exit-code-violations',
                    '-o', str(tmp / 'home.erc'), str(root)], check=True)
    subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '--format', 'kicadxml',
                    '-o', str(netfile), str(root)], check=True)
    export = ET.parse(netfile)
    nets = {n.get('name'): sorted(i.get('ref') + '.' + i.get('pin') for i in n)
            for n in export.findall('nets/net')}
    expected = dict(evidence['wired_nets'])
    expected.update({k: [v] for k, v in evidence['no_connects'].items()})
    changed = sorted(k for k in set(nets) | set(expected) if nets.get(k) != expected.get(k))
    check(not changed, f'Changed physical pin assignments: {changed}')
    print(f'{len(nets)} nets including intentional NCs, {sum(map(len,nets.values()))} terminals')
    verify_mux(cache or tmp, nets)
    verify_connectors(nets)
    verify_bom(export, evidence, nets, root, tmp)

    pdf = SHEETS.parent / 'schematic.pdf'
    info = subprocess.check_output(['pdfimages', '-list', str(pdf)], text=True)
    pages = [int(s.split()[0]) for s in info.splitlines()[2:] if s.strip()]
    check(pages == [image['page'] for image in evidence['images']]
          and pages == list(range(1, 6)), 'Expected a manufacturer crop on all five sheets')
    subprocess.run(['pdfimages', '-png', str(pdf), str(tmp / 'crop')], check=True)
    for idx, image in enumerate(evidence['images']):
        name = image['source']
        original = fingerprint(SHEETS / name)
        check(fingerprint(tmp / f'crop-{idx:03d}.png') == original, f'Crop mismatch: {name}')
        print(f'Page {pages[idx]}: original RGB pixels verified, {original[0]}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path)
    with tempfile.TemporaryDirectory() as temp:
        run(parser.parse_args().cache, Path(temp))
