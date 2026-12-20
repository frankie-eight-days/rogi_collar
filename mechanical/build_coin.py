"""Rebuild the removable cell dimensional studies after tools/coin_fit.py.
Mounted-height and XY envelopes only. These are not enclosure print files."""
import os,sys,json,itertools,tempfile,traceback,math
from pathlib import Path
scratch=tempfile.TemporaryDirectory(prefix="rogi-coin-fc-")
os.environ['FREECAD_USER_HOME']=scratch.name
import FreeCAD as A, Part, MeshPart
sys.path.append(str(Path(A.__file__).parent/'python3.11'/'site-packages'))
from PySide6 import QtWidgets
import FreeCADGui as G, Import
out=Path(__file__).resolve().parent
spec=json.loads((out.parent/'docs/coin-fit.json').read_text())
V=A.Vector
def box(x,y,z,w,d,h):
    return Part.makeBox(w,d,h,V(x-w/2,y-d/2,z))
def cyl(r,z,h,x=0,y=0):
    return Part.makeCylinder(r,h,V(x,y,z))
def make(key,H,skin=.72,board=.90,below=.15):
    data=spec[key.split('_')[0]]; y0=spec['rear_clip_y']; low=skin+below+4.05; hi=low+board
    doc=A.newDocument('Coin'+key)
    groups={}; objects={}; solids={}; export=[]
    colors={'gnss':'507C98','sensor':'C16C35','radio':'12695C','power':'715A92','clock':'9F9476',
            'wire':'CD9638','rf':'BA7A46','antenna':'99CAD9','debug':'D9BC70'}
    def add(gr,k,s,color,label=None,hide=False):
        assert s.isValid() and len(s.Solids)==1 and s.Volume>0,k
        if gr not in groups:
            g=doc.addObject('App::DocumentObjectGroup','Group');g.Label=gr;groups[gr]=g
        ob=doc.addObject('Part::Feature','Part');ob.Label=label or k;ob.Shape=s
        ob.ViewObject.ShapeColor=tuple(int(color[i:i+2],16)/255. for i in (0,2,4))
        ob.ViewObject.LineWidth=1.;ob.ViewObject.LineColor=(.10,.18,.18)
        groups[gr].addObject(ob);objects[k]=ob;solids[k]=s
        if hide:ob.ViewObject.Visibility=False
        else:export.append(ob)
    pcb=cyl(spec['pcb_radius'],low,board).cut(box(0,19.25,low-.1,40,10,1.2))
    for x,y,r in data['holes']:pcb=pcb.cut(cyl(r,low-.1,1.1,x,y))
    add('01   Substrate','PCB',pcb,'2A574B',f'PCB   /   {board:.2f} upper thickness')
    # Six contacts included as thin visible relief inside the reserved free space.
    for i in range(6):
        add('02   Programming','SWD'+str(i+1),cyl(.3937,hi,.015,6.28+(i//2-1)*1.27,8.35+(.635 if i%2 else -.635)),'E5B860')
    for k in data['info']:
        if not k['height']:continue
        b=box(k['x'],k['y'],hi,k['w'],k['d'],k['height'])
        if k['ref']=='T5848':
            x,y,r=data['holes'][0];b=b.cut(cyl(.1875,hi-.02,.08,x,y))
        gr='03   Components' if k['basis'] not in ['reserve','0402'] else '04   Space reservations'
        add(gr,k['ref'],b,colors[k['group']],k['ref']+'   /   '+k['basis'])
    add('05   Power','Cell',cyl(10,low-3.40,3.4,0,y0),'ADBBC4','LIR2032H   /   maximum size')
    # An outer shape allowance for formed metal. The sheet and returns bound
    # a free cavity. No assumption about the true spring contact force.
    v=[V(x,y+y0,low-4.05) for x,y in spec['clip_outline']]
    cap=Part.Face(Part.makePolygon(v+[v[0]])).extrude(V(0,0,.25))
    for side in (-1,1):
        cap=cap.fuse(box(side*10.49,y0,low-3.89,.25,8.70,3.75))
        cap=cap.fuse(box(side*11.205,y0,low-.25,1.69,5.1,.25))
    add('05   Power','Clip',cap.removeSplitter(),'DBAD58','MY-2032-12   /   installed space trial')
    # Keep the envelope hidden on open and outside the electronics STEP.
    add('06   Shell limits','Lid',cyl(15.8,H-skin,skin),'D0D8D5',hide=True)
    add('06   Shell limits','Base',cyl(15.8,0,skin),'D0D8D5',hide=True)
    add('06   Shell limits','Wall',cyl(15.8,skin,H-2*skin).cut(cyl(14.80,skin,H-2*skin)),'B0C6BE',hide=True)
    doc.recompute()
    # Pairwise broad phase, then exact OCC intersections for overlapping boxes.
    tested=0;booleans=0; bad=[]
    for (n,a),(m,b) in itertools.combinations(solids.items(),2):
        tested+=1
        if not a.BoundBox.intersect(b.BoundBox):continue
        booleans+=1
        vol=a.common(b).Volume
        if vol>1e-6:bad.append([n,m,vol])
    assert not bad,bad
    zmax=max(k['height'] for k in data['info'])+hi
    top=H-skin-zmax
    assert top>=below-.0001 and abs(low-4.05-skin-below)<1e-8
    stem=out/('coin-'+key.lower())
    if G.activeDocument() and G.activeDocument().activeView():
        G.activeDocument().activeView().viewAxonometric()
        G.activeDocument().activeView().fitAll()
    native=str(stem.with_suffix('.FCStd'));step=str(stem.with_suffix('.step'))
    doc.saveAs(native);Import.export(export,step)
    st=Part.read(step)
    assert st.isValid() and len(st.Solids)==len(export)
    count=len(export)
    A.closeDocument(doc.Name)
    re=A.openDocument(native)
    objs=[z for z in re.Objects if z.TypeId=='Part::Feature']
    assert len(objs)==len(solids) and all(x.Shape.isValid() for x in objs)
    A.closeDocument(re.Name)
    return dict(outer_height=H,cavity_diameter=29.60,pcb_z=[round(low,3),round(hi,3)],
        face=skin,free_below=below,free_above=round(top,3),native_solids=len(objs),step_solids=count,
        pairs=tested,exact_tests=booleans,overlaps=bad)
if __name__=='__main__':
    try:
        G.showMainWindow()
        for w in QtWidgets.QApplication.topLevelWidgets():w.hide()
        A.ParamGet("User parameter:BaseApp/Preferences/Document").SetBool("SaveThumbnail",False)
        checks={k:make(k,h) for k,h in [('MAX',9.5),('ZOE',8.1)]}
        checks['MAX_thin']=make('MAX_thin',9.0,.60,.70,.12)
        # Dimension dummies only. Two 45-degree edge breaks print flat.
        for d,h in [(31.9,8.),(31.6,9.),(31.6,9.5)]:
            a=d/2
            body=Part.makeCone(a-1,a,1).fuse(cyl(a,1,h-2)).fuse(Part.makeCone(a,a-1,1,V(0,0,h-1)))
            mesh=MeshPart.meshFromShape(Shape=body,LinearDeflection=.005,AngularDeflection=.08,Relative=False)
            assert mesh.isSolid() and abs(mesh.BoundBox.ZLength-h)<.001 and abs(mesh.BoundBox.XLength-d)<.01
            mesh.write(str(out/f'size-{d:.1f}x{h:.1f}.stl'))
        text=json.dumps(checks,indent=2)+'\n'
        (out/'coin-checks.json').write_text(text)
        os.write(1,text.encode())
    except BaseException:
        os.write(2,traceback.format_exc().encode())
        os._exit(1)
    scratch.cleanup();os._exit(0)
