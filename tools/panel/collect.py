"""Re-export both saved projects for accept.py and package.py, with no editor writes."""
import hashlib
import itertools
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
import prepare as m
from geometry import BOARD, PANEL, SHA, DOCS

layers = 'F.Cu In1.Cu In2.Cu B.Cu F.Mask B.Mask F.Paste B.Paste F.Silkscreen B.Silkscreen Edge.Cuts'.split()

def cli(*args):
    subprocess.run(['kicad-cli', *map(str,args)],check=True)

def capture(folder):
    assert not any(folder.iterdir()) and folder.is_absolute()
    assert hashlib.sha256(BOARD.read_bytes()).hexdigest()==SHA
    for b in (BOARD,PANEL):
        assert not list(b.parent.glob('*.lck')) and not list(b.parent.glob('*auto*save*'))
    m.ids=itertools.count(1)
    with subprocess.Popen([os.environ.get('KONNECT',str(Path.home()/'tools/konnect/konnect'))],
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as server:
        m.m=server
        m.rpc('initialize',dict(protocolVersion='2024-11-05',capabilities={},
              clientInfo=dict(name='Rogi D1 assembly review',version='1')))
        m.rpc('notifications/initialized',notice=True)
        m.call('get_active_toolsets')
        m.call('list_toolboxes')
        assert not m.call('load_toolset',name=['project','pcb_board','pcb_export','manufacturing','verification','sch_export']).get('errors')
        for job,b in [('single',BOARD),('panel',PANEL)]:
            dest=folder/job
            dest.mkdir()
            print(m.call('get_project_info',path=str(b.with_suffix('.kicad_pro'))))
            print(m.call('get_board_info',board=str(b)))
            data=m.call('validate_for_manufacturing',board=str(b),fab_house='jlcpcb')
            (dest/'validate_for_manufacturing.json').write_text(json.dumps(data,indent=2))
            assert data['drc']['errors']==data['drc']['unconnected_items']==0
            if job=='single':
                assert data['verdict']=='READY'
            else:
                assert len(data['issues'])==1 and 'schematic parity' in data['issues'][0]['issue']
            m.call('export_gerber',board=str(b),output_dir=str(dest/'art'),layers=layers,drill_file=False)
            m.call('export_position_file',board=str(b),format='csv',side='both',units='mm',output=str(dest/'pos.csv'))
            cfg=dict(board=str(b),output_dir=str(folder/('konnect-'+job)),fab_house='jlcpcb',position_side='both',
                     position_units='mm',include_assembly=True,gerber_layers=layers)
            if job=='single':
                sch=str(BOARD.with_suffix('.kicad_sch'))
                m.call('export_bom',schematic=sch,output=str(dest/'raw.csv'),format='csv',exclude_dnp=True)
                cfg.update(schematic=sch,bom_fields='Value,Reference,Footprint,LCSC',
                           bom_labels='Comment,Designator,Footprint,LCSC Part #',bom_group_by='Value,Footprint,LCSC')
            response=m.rpc('tools/call',dict(name='export_manufacturing_package',arguments=cfg))
            package=json.loads(response['content'][0]['text'])
            (dest/'package.json').write_text(json.dumps(package,indent=2))
            orientation=package['placement_orientation']
            assert not orientation['applied_corrections'] and orientation['status']=='PREVIEW_REQUIRED'
            assert len(orientation['unmatched_footprints'])==(77 if job=='single' else 462)
            print(package['warnings'])
        server.stdin.close()
    cli('sch','erc','--severity-all','--exit-code-violations','-o',folder/'source-erc.rpt',sch)
    cli('pcb','drc','--refill-zones','--all-track-errors','--schematic-parity','--severity-all',
        '--exit-code-violations','--format','json','-o',folder/'source-drc.json',BOARD)
    for job,pcb in [('single',BOARD),('panel',PANEL)]:
        cli('pcb','export','ipc2581','--precision','6','-o',folder/(job+'.xml'),pcb)
    for subdir,pcb,flags in [('source-x2',BOARD,['--generate-tenting']),
                             ('panel-x2',PANEL,['--generate-tenting']),('noflag',PANEL,[])]:
        cli('pcb','export','drill','--format','gerber','--gerber-precision','6',*flags,
            '-o',str(folder/subdir)+'/',pcb)
    cli('pcb','export','drill','--excellon-separate-th','--excellon-units','mm',
        '-o',str(folder/'single/art')+'/',BOARD)
    shutil.copyfile(DOCS/'stock.jsonl',folder/'stock.jsonl')
    subprocess.run(['sh','tools/panel/review.sh',folder/'run'],check=True)
    subprocess.run([os.environ['KICAD_PYTHON'],'-B','tools/panel/audit.py',folder/'run'],check=True)

if __name__=='__main__':
    capture(Path(sys.argv[1]))
