"""Extract the routed revision from fresh KiCad IPC and schematic netlist exports."""
from pathlib import Path
import json
import hashlib
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

HERE=Path(__file__).resolve().parent
sys.path.append(str(HERE.parent/'ac'))
from extract import extract


def refresh(project):
    with TemporaryDirectory(dir=HERE) as folder:
        b,s = Path(folder)/'b.xml',Path(folder)/'s.xml'
        subprocess.run(['kicad-cli','pcb','export','ipc2581','-o',b,
                        project.with_suffix('.kicad_pcb')],check=True)
        subprocess.run(['kicad-cli','sch','export','netlist','--format','kicadxml','-o',s,
                        project.with_suffix('.kicad_sch')],check=True)
        new, _=extract(b,s)
        xml=ET.parse(s)
        # Verify the exact substitutions before overwriting an archived run.
        refs={'C401':'5p1','C405':'2p7','C412':'3p3','L401':'3n3','L405':'10nH'}
        new['board_sha256']=hashlib.sha256(project.with_suffix('.kicad_pcb').read_bytes()).hexdigest()
        sources={row['code']:row for row in map(json.loads,(HERE/'stock.jsonl').read_text().splitlines())}
        new['changed_parts']={}
        for r,expected in refs.items():
            comp=xml.find(f'components/comp[@ref="{r}"]')
            mpn=comp.findtext('fields/field[@name="MPN"]')
            code=comp.findtext('fields/field[@name="LCSC"]')
            row=sources[code]
            assert row['identity']=='match' and mpn==row['jlcpcb']['mpn']==row['lcsc']['mpn']
            assert row['jlcpcb']['package']=='0402' and row['jlcpcb']['process']=='SMT'
            new['changed_parts'][r]=[mpn,code,comp.findtext('footprint')]
            assert new['parts'][r]==expected, (r,new['parts'][r],expected)
        assert abs(new['stack']['height']-.0994)<1.e-5 and abs(new['stack']['er']-4.1)<.001, new['stack']
        print('Selected stack',new['stack'])
        print('Backed RF widths', sorted({round(seg[4],4) for k in ['COM','ANTA','ANTB','L1IN','L1FEED']
                                           for seg in new['nets'][k]['segments'] if k!='L1FEED' or
                                           max(seg[0],seg[2])<=new['gnss_cut'][0]}))
        for ref in ['C401.2','C410.2','U401.2']:
            print(ref,new['return_pads'][ref])
        (HERE/'layout.json').write_text(json.dumps(new,indent=2)+'\n')


if __name__=='__main__':
    refresh(Path(sys.argv[1]) if sys.argv[1:] else HERE.parents[1]/'hardware/collar/rogi-collar')
