"""Audit KiCad 10's populated STEP against the PCB and review BOM.

Run under PythonOCC with KICAD_PYTHON pointing to KiCad's Python interpreter.
Tests the *exported* shapes and placements, including KiCad's seating offset.
"""
from pathlib import Path
import csv, hashlib, itertools, json, math, os, re, subprocess, sys

ROOT=Path(__file__).resolve().parents[2]
PCB=ROOT/'hardware/collar/rogi-collar.kicad_pcb'
ASM=ROOT/'mechanical/rogi-revb.step'
DEST=PCB.parent/'verification'

def board_data():
    import pcbnew as k
    site={}
    board=k.LoadBoard(str(PCB))
    for f in board.GetFootprints():
        models=list(f.Models())
        if not models:continue
        m=models[0]
        assert len(models)==1 and m.m_Show
        assert m.m_Filename.startswith('${KIPRJMOD}/Rogi.3dshapes/')
        path=PCB.parent/'Rogi.3dshapes'/Path(m.m_Filename).name
        assert path.is_file()
        for v,ideal in [(m.m_Scale,1),(m.m_Rotation,0)]:
            assert (v.x,v.y,v.z)==(ideal,)*3
        assert (m.m_Offset.x,m.m_Offset.y)==(0,0)
        pos=f.GetPosition()
        site[f.GetReference()]=[path.name,k.ToMM(pos.x)-100,100-k.ToMM(pos.y),
                                f.GetOrientationDegrees(),f.IsFlipped(),m.m_Offset.z]
    print(json.dumps(site))

if __name__=='__main__' and '--placements' in sys.argv:
    board_data()
    raise SystemExit

from OCC.Core.Bnd import Bnd_Box
from OCC.Core.BRepBndLib import brepbndlib
from OCC.Core.BRepCheck import BRepCheck_Analyzer
from OCC.Core.BRepAlgoAPI import BRepAlgoAPI_Common
from OCC.Core.GProp import GProp_GProps
from OCC.Core.BRepGProp import brepgprop
from OCC.Core.TopoDS import TopoDS_Iterator
from OCC.Core.STEPControl import STEPControl_Reader
from OCC.Core.TopExp import TopExp_Explorer
from OCC.Core.TopAbs import TopAbs_SOLID
from OCC.Core.IFSelect import IFSelect_RetDone
from OCC.Core.gp import gp_Trsf
from OCC.Core.BRepBuilderAPI import BRepBuilderAPI_Transform

def load(path):
    reader=STEPControl_Reader()
    assert reader.ReadFile(str(path))==IFSelect_RetDone and reader.TransferRoots()
    shape=reader.OneShape()
    assert not shape.IsNull() and BRepCheck_Analyzer(shape).IsValid(),path
    return shape

def box(sh):
    b=Bnd_Box()
    brepbndlib.AddOptimal(sh,b,False,False)
    return [round(v,6) for v in b.Get()]

def contents(sh):
    it=TopoDS_Iterator(sh)
    while it.More():
        yield it.Value()
        it.Next()

def count(sh):
    it=TopExp_Explorer(sh,TopAbs_SOLID)
    n=0
    while it.More():
        n+=1
        it.Next()
    return n

def audit():
    sites=json.loads(subprocess.check_output([os.environ['KICAD_PYTHON'],'-B',__file__,'--placements']))
    with open(ROOT/'docs/collar-bom.csv') as stream:
        parts={r:line for line in csv.DictReader(stream) if line['review_status'] in ['HOLD','CANDIDATE']
               for r in line['references'].split()}
    # KiCad 10 emits reference designators in root usage order. Verify by
    # independently transforming each original STEP to the board position.
    refs=re.findall(r"NEXT_ASSEMBLY_USAGE_OCCURRENCE\('\d+','([A-Z]+\d+)'",ASM.read_text(errors='replace'))
    assert len(refs)==len(sites)==74 and set(parts)==set(sites)==set(refs)
    assembly=load(ASM)
    children=list(contents(assembly))
    assert len(children)==len(refs)+1
    pcb_box=box(children[-1])
    assert abs(pcb_box[3]-pcb_box[0]-29.1)<.001 and abs(pcb_box[4]-pcb_box[1]-28.8)<.001
    shapes=dict(zip(refs,children))
    cache={}
    table=[]
    bounds={ref:box(shape) for ref,shape in shapes.items()}
    for ref in sorted(sites):
        filename,x,y,theta,back,dz=sites[ref]
        if filename not in cache:cache[filename]=load(PCB.parent/'Rogi.3dshapes'/filename)
        source=cache[filename]
        assert count(shapes[ref])==count(source)>0,ref
        a=math.radians(theta)
        c,s,sign=math.cos(a),math.sin(a),(-1 if back else 1)
        t=gp_Trsf()
        # KiCad's default export seats models 0.085 mm above the core on each side.
        z=(pcb_box[2] if back else pcb_box[5])+sign*(.085+dz)
        t.SetValues(c,-sign*s,0,x,s,sign*c,0,y,0,0,sign,z)
        expected=box(BRepBuilderAPI_Transform(source,t,False).Shape())
        actual=bounds[ref]
        assert max(abs(i-j) for i,j in zip(expected,actual))<.001,(ref,expected,actual)
        assert ('B' if back else 'F')==parts[ref]['side']
        table.append([ref,filename,parts[ref]['proposed_mpn'],parts[ref]['side'],round(x,5),round(y,5),
                      round(theta,4),dz,*actual,count(source)])
    checks=[]
    for a,b in itertools.combinations(sorted(shapes),2):
        aa,bb=bounds[a],bounds[b]
        if any(min(aa[k+3],bb[k+3])<=max(aa[k],bb[k])+1e-6 for k in range(3)):continue
        common=BRepAlgoAPI_Common(shapes[a],shapes[b])
        assert common.IsDone(),(a,b)
        props=GProp_GProps()
        brepgprop.VolumeProperties(common.Shape(),props)
        checks.append([a,b,round(props.Mass(),8)])
        assert abs(props.Mass())<1e-6,(a,b,props.Mass())
    assert len(cache)==19
    report=dict(pcb_sha256=hashlib.sha256(PCB.read_bytes()).hexdigest(),
                assembly_sha256=hashlib.sha256(ASM.read_bytes()).hexdigest(),
                assembly_bounds_mm=box(assembly),substrate_bounds_mm=pcb_box,
                assembly_solids=count(assembly),placements=len(sites),step_types=len(cache),
                pairs=math.comb(len(shapes),2),intersecting_boxes_and_common_mm3=checks,
                excluded='Removable cell, strap wire, enclosure, potting, solder fillets, tolerances and spring deflection')
    with open(DEST/'models.csv','w') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow('reference step mpn side x_mm y_mm angle_deg offset_z_mm xmin ymin zmin xmax ymax zmax solids'.split())
        w.writerows(table)
    (DEST/'models.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)
if __name__=='__main__':audit()
