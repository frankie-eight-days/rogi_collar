"""Slice the compact Rev G fit plate locally for the AD5M Pro. Never sends to printer.
One job includes all printed parts and two inert gauges.
Pass a directory containing the generated STLs, or use this script's directory.
"""
import json, tempfile, zipfile, subprocess, sys, shutil
from pathlib import Path
from xml.etree import ElementTree as ET
root=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).parent).resolve()
app=Path('/Applications/Flash Studio.app/Contents')
slicer=app/'MacOS/Flash Studio'
profiles=app/'Resources/profiles/Flashforge'
def get(kind,name):
    item=json.loads((profiles/kind/(name+'.json')).read_text())
    base=item.pop('inherits',None)
    return {**(get(kind,base) if base else {}),**item}
machine=get('machine','Flashforge Adventurer 5M Pro 0.4 Nozzle')
machine['printer_settings_id']=machine['name']
proc=get('process','0.20mm Standard @Flashforge AD5M Pro 0.4 Nozzle')
proc.update(initial_layer_print_height='0.24',wall_loops='4',enable_support='0',
            curr_bed_type='Textured PEI Plate',brim_type='no_brim',sparse_infill_density='15%')
fil=get('filament','Flashforge Generic PLA')
fil.update(instantiation='true',filament_settings_id=[fil['name']],filament_colour=['#408584'],
           textured_plate_temp_initial_layer=['55'],textured_plate_temp=['50'])
sets=[('rogi-home-5m-pro',['tray','cover','deck','hood','pcb-gauge','pack-gauge']+4*['keeper']+2*['saddle'])]
results=[]
for name,parts in sets:
    with tempfile.TemporaryDirectory()as temp:
        folder=Path(temp)
        for key,obj in [('m',machine),('p',proc),('f',fil)]:
            (folder/(key+'.json')).write_text(json.dumps(obj))
        stls=[]
        for i,item in enumerate(parts):
            p=folder/(str(i+1)+'-'+item+'.stl')
            shutil.copyfile(root/(item+'.stl'),p);stls.append(str(p))
        cmd=[str(slicer),'--debug','2','--orient','0','--arrange','1',
             '--load-settings',f'{folder}/m.json;{folder}/p.json',
             '--load-filaments',str(folder/'f.json'),'--outputdir',str(folder),
             '--slice','0','--export-3mf',name+'.3mf',*stls]
        r=subprocess.run(cmd,cwd=folder,capture_output=True,text=True,timeout=360)
        if r.returncode:raise RuntimeError(r.stdout[-1200:]+r.stderr[-1200:])
        archive=folder/(name+'.3mf')
        with zipfile.ZipFile(archive)as z:
            assert z.testzip()is None and len([p for p in z.namelist()if p.endswith('.gcode')])==1
            code=z.read('Metadata/plate_1.gcode').decode()
            cfg=json.loads(z.read('Metadata/project_settings.config'))
            assert cfg['printer_model']=='Flashforge Adventurer 5M Pro'
            assert cfg['nozzle_diameter']==['0.4'] and abs(float(cfg['layer_height'])-.2)<1e-4
            assert cfg['filament_type'][0]=='PLA'
            info=ET.fromstring(z.read('Metadata/slice_info.config'))
            warnings=[r.attrib for r in info.findall('.//warning')]
            assert all(obj.get('skipped')=='false'for obj in info.findall('.//object'))
            assert info.find('.//metadata[@key="outside"]').get('value')=='false'
            assert 'M190 S55'in code and'M140 S50'in code
            entries=ET.fromstring(z.read('3D/3dmodel.model')).findall('./{*}build/{*}item')
            assert len(entries)==len(stls)
            stats=[line.strip('; ')for line in code.splitlines()if any(w in line.lower()for w in
                ['estimated printing time','filament used [g]','total layer number'])]
            result=dict(plate=name,parts=parts,warnings=warnings,estimates=stats)
            print(result,flush=True);results.append(result)
        shutil.copyfile(archive,root/archive.name)
(root/'plates.json').write_text(json.dumps(results,indent=2)+'\n')
