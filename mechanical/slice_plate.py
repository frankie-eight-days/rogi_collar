"""Slice the original bench plate, --gauges, --home, --revb or --revc locally. No printer/network calls."""
import argparse
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree

ROOT=Path(__file__).resolve().parent
APP=Path('/Applications/Flash Studio.app/Contents')
SLICER=APP/'MacOS/Flash Studio'
BASE=APP/'Resources/profiles/Flashforge'
parser=argparse.ArgumentParser(description=__doc__)
plates=parser.add_mutually_exclusive_group()
plates.add_argument('--gauges',action='store_true')
plates.add_argument('--home',action='store_true')
plates.add_argument('--revc',action='store_true')
plates.add_argument('--revb',action='store_true')
args=parser.parse_args()
gauges=args.gauges
NAME='coin-sizes.3mf' if gauges else 'rogi-bench.3mf'
if args.home:
    ROOT=ROOT/'home'
    NAME='rogi-home-5m-pro.3mf'
if args.revb or args.revc:
    ROOT=ROOT/('revc' if args.revc else 'revb')
    NAME='rogi-fit-5m-pro.3mf'
def get(kind,name):
    values=json.loads((BASE/kind/(name+'.json')).read_text())
    parent=values.pop('inherits',None)
    return {**(get(kind,parent) if parent else {}),**values}

machine=get('machine','Flashforge Adventurer 5M Pro 0.4 Nozzle')
machine['printer_settings_id']=machine['name']
process=get('process','0.12mm Fine @Flashforge AD5M Pro 0.4 Nozzle')
process.update(initial_layer_print_height='0.24',wall_loops='4',enable_support='0',
               curr_bed_type='Textured PEI Plate',brim_type='no_brim',sparse_infill_density='15%')
if gauges or args.revb or args.revc:
    process.update(layer_height='0.10',initial_layer_print_height='0.20',wall_loops='3')
filament=get('filament','Flashforge Generic PLA')
filament.update(instantiation='true',filament_settings_id=[filament['name']],filament_colour=['#408584'],
                textured_plate_temp_initial_layer=['55'],textured_plate_temp=['50'])
with tempfile.TemporaryDirectory() as temp:
    work=Path(temp)
    for name,d in [('machine',machine),('process',process),('filament',filament)]:
        (work/(name+'.json')).write_text(json.dumps(d))
    models=[str(ROOT/('bench-'+part+'.stl')) for part in ('cup','lid','board','cell-space')]
    if args.home:
        models=[str(ROOT/(name+'.stl')) for name in ('tray','cover','deck','pcb-gauge','pack-gauge','keeper')]
        (work/'keeper-2.stl').write_bytes((ROOT/'keeper.stl').read_bytes())
        models.append(str(work/'keeper-2.stl'))
    if gauges:
        models=[str(ROOT/f'size-{size}.stl') for size in ('31.9x8.0','31.6x9.0','31.6x9.5')]
    if args.revb or args.revc:
        models=[str(ROOT/(name+'.stl')) for name in ('cup','cap','board-gauge','rear-gauge','inert-coin')]
    cmd=[str(SLICER),'--debug','2','--orient','0','--arrange','1',
         '--load-settings',f'{work}/machine.json;{work}/process.json',
         '--load-filaments',str(work/'filament.json'),'--outputdir',str(work),
         '--slice','0','--export-3mf',NAME,*models]
    result=subprocess.run(cmd,cwd=work,capture_output=True,text=True,timeout=150)
    if result.returncode:
        raise RuntimeError(result.stdout[-1200:]+result.stderr[-1200:])
    archive=work/NAME
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert len([f for f in z.namelist() if f.endswith('.gcode')])==1
        code=z.read('Metadata/plate_1.gcode').decode()
        config=json.loads(z.read('Metadata/project_settings.config'))
        print({k:config[k] for k in ('printer_settings_id','layer_height','initial_layer_print_height','nozzle_diameter','filament_settings_id','wall_loops','curr_bed_type','enable_support')})
        assert config['printer_model']=='Flashforge Adventurer 5M Pro'
        assert config['nozzle_diameter']==['0.4']
        assert abs(float(config['layer_height'])-(.10 if gauges or args.revb or args.revc else .12))<.0001
        assert config['filament_type'][0]=='PLA'
        plate=ElementTree.fromstring(z.read('Metadata/slice_info.config'))
        assert not plate.findall('.//warning'),str([a.attrib for a in plate.findall('.//warning')])
        assert all(obj.get('skipped')=='false' for obj in plate.findall('.//object'))
        assert plate.find('.//metadata[@key="outside"]').get('value')=='false'
        assert 'M190 S55' in code and 'M140 S50' in code
        root=ElementTree.fromstring(z.read('3D/3dmodel.model'))
        assert len(root.findall('./{*}build/{*}item'))==len(models)
        print(f'Verified {len(models)} objects, in bounds, no slice warnings.')
        for s in code.splitlines():
            if any(word in s.lower() for word in ['estimated printing time','filament used [g]','total layer number']):print(s)
    (ROOT/NAME).write_bytes(archive.read_bytes())
