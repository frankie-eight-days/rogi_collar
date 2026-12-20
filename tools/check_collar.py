"""Re-export Rev D and cross-check the package nets and a frozen physical connectivity baseline."""
import argparse, csv, json, subprocess, tempfile
from pathlib import Path
from xml.etree import ElementTree as ET
from check_stm32 import HW, run, check

def verify(args):
    run(args)
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / 'rogi.xml'
        subprocess.run(['kicad-cli','sch','export','netlist','--format','kicadxml','-o',str(target),
                        str(HW/'rogi-collar.kicad_sch')],check=True)
        root = ET.parse(target)
    refs = {c.get('ref'):c for c in root.findall('components/comp')}
    by_pin, names, physical = {}, {}, {}
    for net in root.findall('nets/net'):
        name = net.get('name')
        pins = sorted(n.get('ref')+'.'+n.get('pin') for n in net.findall('node'))
        physical[name] = pins
        for pin in pins:
            check(pin not in by_pin, f'Duplicate node {pin}')
            by_pin[pin] = name
        if name.startswith('/') or name=='GND':
            suffix = name.split('/')[-1]
            check(suffix not in names, f'Unexpected second net named {suffix}')
            names[suffix] = name
    def same(first,*others):
        for item in others:
            check(by_pin[first] == by_pin[item], f'{first} separated from {item}')
    def named(name,pin):
        check(by_pin[pin]==names[name], f'Expected {pin} on {name}')
    for n,net in enumerate(['V_SYS','SWDIO','NRST','SWCLK','GND','SWO'],1):
        named(net,'J801.'+str(n))
    for group in ('11 28 37 41 44 46','25 29 45','48 49'):
        same(*['U301.'+n for n in group.split()])
    named('V_SYS','U301.11')
    named('GND','U301.49')
    named('V_RF15','U301.45')
    for s in ('BT201.2 U201.2 U201.3 U201.7 C201.2','BT201.1 U202.1 U202.10 C202.1 U203.1',
              'U201.4 U201.5 U201.6 J801.5','U202.6 C203.1 C603.1 J801.1 U204.1 U701.1',
              'U202.2 U202.3 U202.8 U202.11 R205.2 R206.2 C202.2 C203.2 J801.5',
              'U202.4 R205.1','U202.5 R206.1','U202.7 L201.2','U202.9 L201.1',
              'U204.6 U501.J1 U501.J2','U501.H9 R202.2','U501.H1 L501.2','U501.G1 C504.1 L501.1',
              'U501.A4 R501.2 C503.1','R501.1 AE501.1 C502.1','U501.J7 Y501.1','U501.J8 Y501.2',
              'U301.24 C409.1 C410.1 L406.1','U301.22 L401.1','L406.2 L401.2 C401.1 C402.1 L402.1',
              'C402.2 L402.2 C403.1 C404.1','C404.2 L403.1','U401.1 C405.1 L403.2',
              'U301.20 C411.1 L405.1','U301.21 C412.1 L405.2','C411.2 U401.3 C413.1',
              'U401.5 C406.1','C406.2 R402.1 C407.1','R402.2 TP401.1 C408.1',
              'U401.4 R403.2 C414.1','U401.6 R404.1 R401.1',
              'U601.6 U601.7 U601.8 J801.5','U601.2 U601.3 U601.9 U601.10 J801.1',
              'U601.1 U301.4','U601.4 U301.5','U601.12 U301.3','MK701.2 MK701.3 J801.5',
              'U701.5 MK701.7 U702.11 U703.1','U702.1 U702.12 U703.6 J801.1',
              'MK701.1 U702.9','MK701.6 U702.10','MK701.5 U702.8','MK701.8 U702.7 R701.1',
              'MK701.4 U703.3','U703.4 U301.34','U702.5 U301.33','U702.3 U301.17',
              'U702.2 U301.16','U702.4 U301.35','U301.26 Y301.1','U301.27 Y301.3'):
        same(*s.split())
    with (HW.parents[1]/'docs/zoe-leads.csv').open() as f:
        for lead in csv.DictReader(f):
            pin = 'U501.'+lead['pin']
            if lead['net'] in names:
                named(lead['net'],pin)
            elif not lead['net']:
                check(by_pin[pin].startswith('unconnected-'),f'{pin} should be open')
    check(len(root.findall('design/sheet'))==8 and len(refs)==85, 'Rev D sheet or reference count changed')
    check(len(by_pin)==329, 'Electrical lead count changed')
    check({r for r,c in refs.items() if c.findtext('value')=='DNP'} == {'C407','C408','C413','C502','C503'}, 'DNP list changed')
    baseline=HW/'verification'/'connectivity.json'
    if args.write_baseline:
        with baseline.open('x') as f:
            json.dump(physical,f,indent=2,sort_keys=True)
            f.write('\n')
    check(physical==json.loads(baseline.read_text()), 'Physical net membership changed. Review the ECO.')
    print(f'Checked {len(refs)} references, {len(by_pin)} electrical pins and {len(physical)} net sets including NCs.')
    with (HW.parents[1]/'docs/collar-bom.csv').open() as f:
        bom = {}
        for row in csv.DictReader(f):
            batch = row['references'].split()
            check(len(batch)==int(row['qty_sites']), 'BOM quantity disagreement')
            for ref in batch:
                check(ref not in bom, f'Duplicate BOM site {ref}')
                bom[ref]=row
                if ref in {'Y301','U201','U202','L201','C202','C203','R205','R206','R201','R203','R204','C401','C405','C412','L401','L405'}:
                    for field,column in [('MPN','proposed_mpn'),('LCSC','lcsc_code')]:
                        assigned = refs[ref].findtext(f'fields/field[@name="{field}"]')
                        check(assigned and assigned==row[column], f'Wrong {field} for {ref}')
                check(row['value']==refs[ref].findtext('value'),f'Wrong value for {ref}')
                check(row['kicad_footprint']==refs[ref].findtext('footprint'),f'Wrong footprint for {ref}')
    check(set(bom)==set(refs),'BOM and schematic references disagree')
    expected={ref for ref,row in bom.items() if row['review_status'] in {'CANDIDATE','HOLD'}}
    check(len(expected)==77, 'Review fitted site count')
    with tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)/'positions.csv'
        subprocess.run(['kicad-cli','pcb','export','pos','--format','csv','--side','both',
                        '--units','mm','-o',str(target),str(HW/'rogi-collar.kicad_pcb')],check=True)
        with target.open() as f:
            positions=list(csv.DictReader(f))
    check(len(positions)==len(expected) and {r['Ref'] for r in positions}==expected,'Review placements vs BOM')
    for pos in positions:
        ref=pos['Ref']
        row=bom[ref]
        check(pos['Side']=={'F':'top','B':'bottom'}[row['side']],f'Wrong side on {ref}')
        check(pos['Val']==row['value'] and pos['Package']==row['kicad_footprint'].split(':')[-1],
              f'Board package or value differs on {ref}')
    print('Placement export agrees with the BOM on all 77 intended sites, including sourcing holds.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache',type=Path,default=Path.home()/'.cache/rogi-st')
    parser.add_argument('--write-baseline',action='store_true',help='Create only if no baseline exists')
    parser.set_defaults(mux_only=False)
    verify(parser.parse_args())
