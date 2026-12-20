"""Regenerate the Rev C inert fit case (or Rev D with --revd) in FreeCAD 1.1.
All lengths are in mm. The shell is a dimensional test and has no positive lock.
Run headlessly as described in revc/README.md. No changes to KiCad or the printer.
"""
from pathlib import Path
import sys,os,math,traceback,tempfile,json,csv,hashlib,re,shutil
from itertools import product
scratch=tempfile.TemporaryDirectory(prefix='rogi-revc-')
os.environ['FREECAD_USER_HOME']=scratch.name
import FreeCAD as App, Part, MeshPart
sys.path.append(str(Path(App.__file__).parent/'python3.11'/'site-packages'))
from PySide6 import QtWidgets
import FreeCADGui as Gui, Import
M=Path(__file__).resolve().parent
REV='D' if '--revd' in sys.argv else 'C'
OUT=M/('rev'+REV.lower())
BOARD_STEP=M/('rogi-'+OUT.name+'.step')
TMP=Path(scratch.name)
VERIFY=M.parent/'hardware/collar/verification'
V=App.Vector
R,HEIGHT,SKIN=15.85,7.90,.50
BORE,SEAT,SEAM=14.80,4.70,5.60
BOARD=.80
UPPER=.90
TOP,REAR=1.55,4.05
LANDS=(10,111,-156)
MIC=(-8.358,9.05)
EXIT=(1.75,-12.90)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def cylinder(r,z,h,x=0,y=0):return Part.makeCylinder(r,h,V(x,y,z))
def block(x,y,z,dx,dy,dz):return Part.makeBox(dx,dy,dz,V(x,y,z))
def radial(deg,x,width,z,h,end):
    a=block(x,-width/2,z,end-x,width,h)
    a.rotate(V(),V(0,0,1),deg)
    return a
def cavity(z,depth):
    # Preserve the orientation flat at the GNSS end. Board Y limit is +14.25.
    return cylinder(BORE,z,depth).cut(block(-18,14.50,z-1,36,4,depth+2))
def make_shells():
    base=Part.makeCone(R-.45,R,.45).fuse(cylinder(R,.45,SEAM-.45))
    base=base.fuse(cylinder(15.25,SEAM,.60)).cut(cavity(SKIN,8))
    lid=cylinder(R,SEAM,HEIGHT-SEAM-.45).fuse(Part.makeCone(R,R-.45,.45,V(0,0,HEIGHT-.45)))
    lid=lid.cut(cavity(0,HEIGHT-SKIN)).cut(cylinder(15.40,0,SEAM+.70))
    for angle in LANDS:
        base=base.fuse(radial(angle,13.90,2.4,SKIN-.05,SEAT-SKIN+.05,15.04))
        # Interrupt the tongue to admit the shallow opposing keeper. It has
        # 0.20 mm clearance each side and is built outwards from the cap roof.
        base=base.cut(radial(angle,13.65,2.80,SEAM,1,17))
        lid=lid.fuse(radial(angle,13.90,2.40,5.80,HEIGHT-SKIN-5.80+.05,15.04))
    # Hollow acoustic chimney, with an intentional free gap for an acoustic gasket trial.
    base=base.fuse(cylinder(1.60,.40,4.10,*MIC)).cut(cylinder(.90,-.1,5,*MIC))
    window=block(EXIT[0]-.80,-17,5.48,1.60,4,1.42)
    base=base.cut(window).removeSplitter()
    lid=lid.cut(window).removeSplitter()
    for s in (base,lid):assert s.isValid() and len(s.Solids)==1
    return base,lid
def hull(pts):
    def turn(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    def half(seq):
        out=[]
        for p in seq:
            while len(out)>1 and turn(out[-2],out[-1],p)<=1e-11:out.pop()
            out.append(p)
        return out[:-1]
    pts=sorted(set(pts))
    return half(pts)+half(pts[::-1])
def prism(vertices,z,h):
    pts=[V(x,y,z) for x,y in vertices]
    return Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(0,0,h))
def as_bounds(shape):
    b=shape.optimalBoundingBox()
    return [round(x,5) for x in (b.XMin,b.YMin,b.ZMin,b.XMax,b.YMax,b.ZMax)]
def read_board():
    step=BOARD_STEP
    report=json.loads((VERIFY/'models.json').read_text())
    assert sha(step)==report['assembly_sha256']
    assert sha(VERIFY.parent/'rogi-collar.kicad_pcb')==report['pcb_sha256']
    parts=Part.read(str(step)).childShapes()
    refs=re.findall(r"NEXT_ASSEMBLY_USAGE_OCCURRENCE\('\d+','([A-Z]+\d+)'",step.read_text(errors='replace'))
    models={m['reference']:m for m in csv.DictReader((VERIFY/'models.csv').open())}
    assert len(parts)==78 and len(refs)==77 and set(refs)==set(models)
    placed=dict(zip(refs+['Board'],parts))
    for ref in refs:
        exp=[float(models[ref][i]) for i in ('xmin','ymin','zmin','xmax','ymax','zmax')]
        assert max(abs(i-j) for i,j in zip(exp,as_bounds(placed[ref])))<.001,ref
    # Align KiCad's exported dielectric centrally in the nominal finished PCB.
    lift=SEAT+(BOARD-placed['Board'].BoundBox.ZLength)/2
    for p in placed.values():p.translate(V(0,0,lift))
    assert len(Part.makeCompound(list(placed.values())).Solids)==359
    return placed,models
def gauges(placed,models):
    clip=placed['BT201']
    # A convex projection of the actual formed clip padded by 0.20 per axis,
    # plus the full coin with 0.50 float. This is an occupancy volume, not
    # invented deflected spring CAD. 4.05 includes the mounted allowance.
    pts=[(round(q.x,5)+dx,round(q.y,5)+dy) for q in clip.tessellate(.015)[0]
         for dx,dy in product([-.20,.20],repeat=2)]
    pts+=[(10.51*math.cos(i*math.pi/64),-2.7+10.51*math.sin(i*math.pi/64)) for i in range(128)]
    outline=hull(pts)
    back=prism(outline,SEAT-REAR,REAR)
    # Test each top part against a 1.55 high bounding box with edge allowance.
    # Use the actual XY extremes of each part, including rotated packages.
    boxes={}
    for ref,m in models.items():
        if m['side']!='F':continue
        x,y,_,X,Y,_=as_bounds(placed[ref])
        boxes[ref]=block(x-.15,y-.15,SEAT+UPPER,X-x+.30,Y-y+.30,TOP)
    return back,boxes,outline
def wire_stub():
    # Check an insulated 0.60 OD wire envelope at the specified launch.
    # Two tangent segments and a quarter-round elbow, ending at the pod wall.
    x,y=EXIT
    z=SEAT+BOARD
    path=Part.Wire([Part.makeLine(V(x,y,z),V(x,y,z+.15)),
        Part.Arc(V(x,y,z+.15),V(x,y-.45+.45/math.sqrt(2),z+.15+.45/math.sqrt(2)),V(x,y-.45,z+.60)).toShape(),
        Part.makeLine(V(x,y-.45,z+.60),V(x,-15.72,z+.60))])
    return path.makePipeShell([Part.Wire([Part.makeCircle(.30,V(x,y,z),V(0,0,1))])],True,True)
def run():
    Gui.showMainWindow()
    for w in QtWidgets.QApplication.topLevelWidgets():w.hide()
    App.ParamGet("User parameter:BaseApp/Preferences/Document").SetBool("SaveThumbnail",False)
    doc=App.newDocument('RogiRev'+REV)
    doc.Label=f'Rogi Rev {REV}   |   inert fit check   |   31.70 × 7.90 mm'
    placed,models=read_board()
    base,lid=make_shells()
    print('Printed bodies',as_bounds(base),as_bounds(lid),flush=True)
    rear,front,poly=gauges(placed,models)
    wire=wire_stub()
    assert wire.isValid() and len(wire.Solids)==1
    cell=Part.read(str(M/'LIR2032H.step'))
    cell.rotate(V(),V(1,0,0),180)
    cell.translate(V(0,-2.7,SEAT-.0496))
    # A maximum coin blank is an inert dimensional trial, not a cell model.
    blank=cylinder(10,0,3.40)
    substrate=cylinder(14.55,SEAT,.90).cut(block(-18,14.25,SEAT-1,36,5,3))
    checks={};hits=[]
    def test(k,a,b):
        if not a.BoundBox.intersect(b.BoundBox):return
        v=abs(a.common(b).Volume)
        checks[k]=round(v,7)
        if v>1e-6:
            hits.append([k,v]);print('interference',k,v,flush=True)
    test('joint',base,lid)
    for name,s in [('base',base),('cap',lid)]:
        for ref,shape in placed.items():test(name+'_'+ref,s,shape)
        for ref,g in front.items():test(name+'_upper_'+ref,s,g)
        for ref,shape in [('rear_limit',rear),('cell',cell),('wire',wire),('board_limit',substrate)]:test(name+'_'+ref,s,shape)
    for ref,shape in placed.items():
        if ref!='Board':test('wire_'+ref,wire,shape)
    clip_cell=abs(placed['BT201'].common(cell).Volume)
    assert 9<clip_cell<12,clip_cell
    assert not hits,hits
    print('OCC clearance checks',len(checks),clip_cell,flush=True)
    groups={};export=[]
    def add(group,key,title,shape,col,hidden=False,transparent=0,send=True):
        if group not in groups:
            g=doc.addObject('App::DocumentObjectGroup','Set')
            g.Label=group;groups[group]=g
        obj=doc.addObject('Part::Feature',key);obj.Shape=shape;obj.Label=title
        groups[group].addObject(obj)
        view=obj.ViewObject
        view.ShapeColor=tuple(int(col[j:j+2],16)/255 for j in [0,2,4])
        view.LineColor=(.12,.18,.23);view.LineWidth=1.;view.DisplayMode='Shaded'
        view.Transparency=transparent;view.Visibility=not hidden
        if send:export.append(obj)
        return obj
    shell=add('01   Print pair','Cup','Cup   /   rear vent and PCB ledges',base,'197873')
    cap=add('01   Print pair','Lid','Cap   /   wire exit and upper stops',lid,'89CFC9',False,77)
    for k,n in [('OutsideDiameter',R*2),('HeightClosed',HEIGHT),('FaceSkin',SKIN),('BoardSeat',SEAT),('JointPlane',SEAM)]:
        shell.addProperty('App::PropertyLength',k,'Generated dimensions')
        setattr(shell,k,n);shell.setEditorMode(k,1)
    add('02   KiCad assembly','PCB','PCB    /   0.80 finished nominal',placed['Board'],'11624E')
    for ref in sorted(models):
        group='03   Placed components' if ref!='BT201' else '04   Rear hardware'
        tint={'C':'B9A484','R':'364850','U':'293A45','L':'BF7F45','Y':'BABEC1','B':'A8B4BC','A':'72B3D4','M':'C8CCCF'}[ref[0]]
        add(group,ref,ref+'   /   '+models[ref]['mpn'],placed[ref],tint)
    add('05   Antenna exit','Wire','0.60 OD   /   internal clearance only',wire,'F4A655')
    add('06   Mutually exclusive checks','Coin','Cell only   /   hide BT201 first',cell,'ABBAC4',True,0,False)
    add('06   Mutually exclusive checks','LoadedLimit','Rear occupied limit   /   4.05 mounted',rear,'E7AF67',True,60,False)
    add('06   Mutually exclusive checks','TopLimit','76 package limits   /   1.55 mounted',Part.makeCompound(list(front.values())),'8F7FBB',True,60,False)
    add('06   Mutually exclusive checks','BoardLimit','Board   /   0.90 upper thickness',substrate,'4DA790',True,70,False)
    doc.recompute()
    gui=Gui.activeDocument()
    if gui and gui.activeView():
        gui.activeView().viewAxonometric();gui.activeView().fitAll()
    native=str(TMP/'rogi-case.FCStd');step=str(TMP/'rogi-case.step')
    doc.saveAs(native);Import.export(export,step)
    App.closeDocument(doc.Name)
    check=App.openDocument(native)
    assert len([o for o in check.Objects if o.TypeId=='Part::Feature'])==85
    for k in ('Cup','Lid','PCB','LoadedLimit','Wire'):
        assert check.getObject(k).Shape.isValid()
    assert not check.Coin.ViewObject.Visibility and check.BT201.ViewObject.Visibility
    App.closeDocument(check.Name)
    st=Part.read(step)
    assert len(st.Solids)==362 and st.isValid(),len(st.Solids)
    assert max(abs(a-b) for a,b in zip(as_bounds(st),[-R,-R,0,R,R,HEIGHT]))<.0002,as_bounds(st)
    print('Round-trip',len(st.Solids),as_bounds(st),flush=True)
    upside=lid.copy();upside.rotate(V(),V(1,0,0),180);upside.translate(V(0,0,HEIGHT))
    printed={}
    for k,s in [('cup',base),('cap',upside),('inert-coin',blank)]:
        mesh=MeshPart.meshFromShape(Shape=s,LinearDeflection=.006,AngularDeflection=.075,Relative=False)
        assert mesh.isSolid() and abs(mesh.BoundBox.ZMin)<.001
        assert abs(mesh.Volume-s.Volume)<.01*s.Volume
        mesh.write(str(TMP/(k+'.stl')))
        printed[k]=dict(bounds=as_bounds(s),volume_mm3=round(s.Volume,3),triangles=mesh.CountFacets)
    report=dict(source_sha256=sha(BOARD_STEP),kicad_solids=359,step_solids=len(st.Solids),
        outside_mm=as_bounds(st),limits=[31.90,8.00],seat_z=SEAT,nominal_pcb_thickness=BOARD,wall=round(R-BORE,3),
        face_mm=SKIN,rear_mounted_limit_mm=REAR,front_mounted_limit_mm=TOP,max_pcb_mm=UPPER,
        nominal_antenna_to_cap_mm=round(HEIGHT-SKIN-placed['AE501'].BoundBox.ZMax,5),
        rear_gap_mm=round(SEAT-SKIN-REAR,4),front_gap_mm=round(HEIGHT-SKIN-SEAT-UPPER-TOP,4),
        fit_tests=len(checks),positive_intersections_mm3=hits,free_spring_vs_coin_mm3=round(clip_cell,4),
        vent_xy=MIC,vent_bore_mm=1.8,port_gap_mm=.2,wire_exit_xy=EXIT,wire_slot_mm=[1.6,1.42],
        ledge_angles=LANDS,loaded_footprint_xy=poly,print_meshes=printed)
    (TMP/'fit.json').write_text(json.dumps(report,indent=1)+'\n')
    OUT.mkdir(exist_ok=True)
    for name in ['fit.json','rogi-case.FCStd','rogi-case.step','cup.stl','cap.stl','inert-coin.stl']:
        shutil.copyfile(TMP/name,OUT/name)
    print('Saved validated assembly and print meshes',flush=True)
if __name__=='__main__':
    try:run()
    except BaseException:
        traceback.print_exc();sys.stderr.flush();os._exit(1)
    scratch.cleanup();os._exit(0)
