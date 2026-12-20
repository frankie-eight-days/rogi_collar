"""Check QFN48 mux selection using pinned ST package and IP data, then the KiCad export."""
import argparse, csv, hashlib, subprocess, tempfile, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HW = Path(__file__).resolve().parents[1] / 'hardware/collar'
REV = '45c04599e2e0a788c5ed9b6218dc5a28a36041f7'
DB = f'https://raw.githubusercontent.com/STMicroelectronics/STM32_open_pin_data/{REV}/mcu/'
SOURCES = [
    ('STM32WLE5CCUx.xml', '6d78af4cb71454f273731458d746559af2ca24a9b52c1ec330fc2e23f7d2ba51'),
    ('IP/GPIO-STM32WL_gpio_v1_0_Modes.xml', 'b4fa8aef437235562812706cb3e030f7c0b641e77b9d642ce1899b41a7c2c3c9')
]

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def read(cache, name, digest):
    path = cache / Path(name).name
    data = path.read_bytes() if path.exists() else urllib.request.urlopen(DB + name, timeout=25).read()
    check(hashlib.sha256(data).hexdigest() == digest, f'Unexpected ST source {name}')
    if not path.exists():
        path.write_bytes(data)
    return ET.fromstring(data)

def run(args):
    args.cache.mkdir(exist_ok=True, parents=True)
    mcu, gpio = (read(args.cache, *src) for src in SOURCES)
    check((mcu.get('Package'), mcu.get('RefName')) == ('UFQFPN48', 'STM32WLE5CCUx'), 'Wrong device')
    pads = {p.get('Position'):p for p in mcu.findall('{*}Pin')}
    modes = {(p.get('Name'), s.get('Name')):v.text for p in gpio.findall('{*}GPIO_Pin')
             for s in p.findall('{*}PinSignal') for v in s.findall('.//{*}PossibleValue')}
    check(len(pads)==48 and mcu.find("{*}IP[@Name='GPIO']").get('Version') == gpio.get('Version'), 'Bad IP version or package')
    nets, lines = {}, set()
    with (HW / 'verification/stm32.csv').open() as f:
        for lead, pin, sig, mode, net in list(csv.reader(f))[1:]:
            check(lead not in nets and net not in nets.values(), f'Duplicate {lead} or {net}')
            check(pads[lead].get('Name') == pin, f'{lead} is not {pin}')
            signals = {s.get('Name'):s for s in pads[lead].findall('{*}Signal')}
            if mode == 'Dedicated':
                check(pin == net and sig == '-', f'Wrong fixed pin {pin}')
            else:
                check(sig in signals, f'{sig} unavailable on {pin}')
                if sig == 'GPIO':
                    check(mode in signals[sig].get('IOModes').split(','), f'Invalid GPIO mode {pin}')
                    if mode == 'EXTI':
                        check(pin[2:] not in lines, f'EXTI conflict {pin}')
                        lines.add(pin[2:])
                elif mode == 'Analog':
                    check(sig.startswith('ADC_IN'), f'Invalid ADC {pin}')
                else:
                    check(modes.get((pin, sig)) == mode, f'{pin} needs {modes.get((pin, sig))} for {sig}')
            nets[lead] = net
    print(f"ST {REV[:10]} · {len(nets)} assignments · EXTI {sorted(lines)} · package and mux OK")
    if args.mux_only:
        return
    with tempfile.TemporaryDirectory() as tmp:
        xml = Path(tmp) / 'net.xml'
        subprocess.run(['kicad-cli','sch','export','netlist','--format','kicadxml','-o',str(xml),str(HW/'rogi-collar.kicad_sch')], check=True)
        root = ET.parse(xml)
    check(root.findtext("components/comp[@ref='U301']/value") == 'STM32WLE5CCU6', 'MCU mismatch')
    nodes = [(node, net.get('name')) for net in root.findall('nets/net')
             for node in net.findall("node[@ref='U301']")]
    got = {node.get('pin'): name.split('/')[-1] for node, name in nodes}
    check(len(nodes)==49 and set(got) == set(pads) | {'49'}, 'Expected 48 unique leads and one EP')
    # ST lists alternate pad roles. KiCad abbreviates these names and appends
    # the lead number in pinfunction. Compare every position, including NCs.
    aliases = {'PH3-BOOT0':'BOOT0', 'PB0-VDD_TCXO':'PB0', 'PC14-OSC32_IN':'PC14',
               'PC15-OSC32_OUT':'PC15', 'VDDRF1V55':'VDDRF1V5', 'VLXSMPS':'VLX'}
    for node, name in nodes:
        lead = node.get('pin')
        raw = 'VSS' if lead=='49' else pads[lead].get('Name')
        expected = aliases.get(raw,raw)
        label = node.get('pinfunction','')
        check(label in {expected,expected+'_'+lead},f'U301.{lead} shows {label}, expected {raw}')
        if lead=='49':
            check(name=='GND','Exposed pad must be grounded')
    print('All 48 symbol leads agree with ST by position. Grounded EP checked separately.')
    for lead, net in nets.items():
        check(got.get(lead) == net, f'U301.{lead} must be {net}, found {got.get(lead)}')
    print('All assigned MCU nets agree with the KiCad schematic.')
if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path, default=Path.home()/'.cache/rogi-st')
    parser.add_argument('--mux-only', action='store_true')
    run(parser.parse_args())
