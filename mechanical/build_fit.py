"""Rogi Rev A envelope study. Run with FreeCAD's Python bindings, see README."""
import os
import json
import math
import traceback
import itertools
from pathlib import Path
import tempfile
scratch=tempfile.TemporaryDirectory(prefix="rogi-fc-")
os.environ["FREECAD_USER_HOME"]=scratch.name
import FreeCAD as App
import sys
sys.path.append(str(Path(App.__file__).parent/'python3.11'/'site-packages'))
from PySide6 import QtWidgets
import FreeCADGui as Gui
import Part
import MeshPart
import Import

OUT = Path(__file__).resolve().parent
V = App.Vector
Z = V(0,0,1)
ORIGIN = V()
R, H, FACE = 15.80, 7.92, .72
INNER, PCB_R = 14.80, 14.55
LOW, HIGH = 3.96, 4.76
CX, CY, BORE = 6.10, 3.55, 6.70
G_ANGLE = 14
P = {}
items = {}
colors = {}
groups = {}
doc = None

def cylinder(r,z,h,x=0,y=0):
    return Part.makeCylinder(r,h,V(x,y,z))

def box(x,y,z,w,d,h,angle=0):
    obj=Part.makeBox(w,d,h,V(x-w/2,y-d/2,z))
    if angle: obj.rotate(ORIGIN,Z,angle)
    return obj

def add(key,title,shape,hexcolor,group,alpha=0):
    if not shape.isValid() or shape.Volume<=0 or len(shape.Solids)!=1:
        raise ValueError((key,shape.Volume,len(shape.Solids)))
    obj=doc.addObject('Part::Feature',key)
    obj.Label=title
    obj.Shape=shape
    rgb=tuple(int(hexcolor[i:i+2],16)/255. for i in (0,2,4))
    obj.ViewObject.ShapeColor=rgb
    obj.ViewObject.LineColor=(.12,.18,.22)
    obj.ViewObject.DisplayMode="Flat Lines"
    obj.ViewObject.LineWidth=1.0
    obj.ViewObject.Transparency=alpha
    if group not in groups:
        groups[group]=doc.addObject('App::DocumentObjectGroup','Group'+str(len(groups)))
        groups[group].Label=group
    groups[group].addObject(obj)
    items[key]=obj
    P[key]=shape
    colors[key]=hexcolor
    return obj

def package(k,name,x,y,w,d,h,side,col,mode='package',angle=0):
    z=HIGH if side=='top' else LOW-h
    shape=box(x,y,z,w,d,h,angle)
    add(k,name,shape,col,'03   Outward face' if side=='top' else '04   Collar face')
    specs[k]=dict(name=name,x=x,y=y,w=w,d=d,height=h,z=z,side=side,angle=angle,kind=mode)

specs={}
def export_stl(shape,stem):
    mesh=MeshPart.meshFromShape(Shape=shape,LinearDeflection=.012,AngularDeflection=.12,Relative=False)
    if not mesh.isSolid(): raise ValueError(stem+' mesh open')
    mesh.write(str(OUT/(stem+'.stl')))
    return mesh.CountFacets

def fit():
    global doc
    Gui.showMainWindow()
    for widget in QtWidgets.QApplication.topLevelWidgets():
        widget.hide()
    App.ParamGet("User parameter:BaseApp/Preferences/Document").SetBool("SaveThumbnail",False)
    doc=App.newDocument('RogiFit')
    # All datum heights reference the outside of the collar-facing floor.
    plate=cylinder(PCB_R,LOW,HIGH-LOW)
    plate=plate.cut(box(0,-18.45,0,40,10,9))
    plate=plate.cut(box(0,19.25,0,40,10,9,G_ANGLE))
    plate=plate.cut(cylinder(BORE,0,9,CX,CY))
    # Vent axis is a study datum, not a drill file.
    micx,micy=8.0,-6.7
    plate=plate.cut(cylinder(.45,0,9,micx,micy))
    # Lower cup, two enclosed tunnels for bench testing soft sewn retention.
    cup=cylinder(R,0,H-FACE).cut(cylinder(INNER,FACE,H))
    cup=cup.makeChamfer(.36,[e for e in cup.Edges if e.BoundBox.ZMax<.001 and e.Length>95])
    for sign in [-1,1]:
        spine=box(sign*14.1,0,0,2.2,7.4,2.88).common(cylinder(15.55,0,3))
        cup=cup.fuse(spine)
        x=sign*14.1
        tunnel=box(x,0,1.08,1.0,5.2,.90)
        for y in [-1.95,1.95]:
            tunnel=tunnel.fuse(box(x,y,-.2,1.0,1.3,1.75))
        tunnel=tunnel.fuse(box(x,0,-.05,1.0,5.2,.41))
        cup=cup.cut(tunnel)
    cover=cylinder(R,H-FACE,FACE)
    cover=cover.makeChamfer(.36,[e for e in cover.Edges if e.BoundBox.ZMin>H-.001 and e.Length>95])
    # Three ledges support the PCB. Lid keys stop short of the top surface.
    for a in (180,315,62):
        ledge=box(14.35,0,.65,1.50,2.0,LOW-.65,a)
        cup=cup.fuse(ledge)
        cover=cover.fuse(box(14.06,0,HIGH+.18,1.04,1.70,H-FACE-HIGH-.18+.05,a))
    # Provisional access to a bottom-port mic, and two flush charger lands.
    contacts=[(-10.15,-7.25),(-7.35,-7.25)]
    cover=cover.cut(cylinder(.66,6.95,1.25,micx,micy))
    for x,y in contacts:
        cover=cover.cut(cylinder(.84,6.95,1.25,x,y))
    cup=cup.removeSplitter()
    cover=cover.removeSplitter()
    add("Cup","Sewn cradle | open bench gauge",cup,'9DAEBF','01   Housing coupons',55)
    add("Lid","Lid | loose fit, ports open",cover,'B4CBD5','01   Housing coupons',82)
    add("PCB","0.80 PCB | 2 edge flats and cell opening",plate,'1B766B','02   Core')
    # Install envelope for a future short, tangentially terminated cell.
    # No projecting leads are omitted from an approved pack, as none is approved.
    add("Cell","Battery allowance | Ø13.0 × 4.72",cylinder(6.50,2.32,4.72,CX,CY),'EAAF50','02   Core')
    add("Relief","1.5 axial vent volume | reserved",cylinder(6.50,.82,1.50,CX,CY),'EAC396','05   Empty space to preserve',72)
    package('GNSS','MAX-M10S | package and tab bound',-6.95,1.85,11.30,9.80,2.80,'bottom','9DA9B9')
    package('Radio','STM32WLE5 | 7 mm body',-6.95,1.85,7.0,7.0,1.0,'top','253E4A')
    package('Accel','LIS2DW12 | motion wake',6.45,-5.74,2.00,2.00,.87,'top','6256A4')
    package('Mic','T5848 | body and port allowance',8.0,-6.7,3.6,2.8,1.23,'bottom','718BA4')
    # GNSS body inside its own 5 x 6 reservation. All non-feed copper excluded.
    package('GPSantenna','GNSS ceramic | trial location',0,12.93,3.3,1.7,1.4,'top','EEF3E5','antenna',G_ANGLE)
    package('Power','Regulation and inductor volume',11.10,-4.65,3.25,4.10,1.90,'top','6DA2A2','reserve')
    package('Protect','Cell protection and NTC volume',-2.70,6.22,3.0,1.65,1.15,'top','A083BA','reserve')
    package('Charge','Charger and local passives',-8.25,-4.00,4.9,2.9,1.6,'top','849BA4','reserve')
    package('Clock','Oscillator and bias volume',-11.85,1.40,2.0,3.0,1.3,'top','96A6A3','reserve')
    package('Match','Radio matching and filter volume',-3.15,-2.42,3.65,1.35,1.15,'top','B4A65F','reserve')
    package('RFbias','GNSS preselection volume',-6.55,6.20,3.10,1.44,1.15,'top','B4A65F','reserve')
    package('Gmatch','GNSS matching volume',-7.55,8.82,4.1,2.5,1.10,'top','B4A65F','reserve')
    package('Prog','Probe and recovery pad area',-8.55,-5.98,5.5,2.90,.10,'bottom','CE9442','reserve')
    package('Term','Tab landing trial area',0.0,-2.25,2.0,1.8,1.35,'top','C88C44','reserve')
    # Hypothetical insulated side exits. These are volume reservations only.
    # Trim the start of each path to the cylindrical allowance, not into it.
    theta=math.atan2(-2.25-CY,-CX)
    length=math.hypot(2.25+CY,CX)
    for n,offset in enumerate([-.46,.46],1):
        route=box(length/2,offset,6.11,length,.60,.22)
        route.rotate(ORIGIN,Z,math.degrees(theta))
        route.translate(V(CX,CY,0))
        route=route.cut(P['Cell'])
        add('Exit'+str(n),'Insulated terminal path '+str(n)+' | trial',route,'AF7640','03   Outward face')
    for i,(x,y) in enumerate(contacts):
        add('Contact'+str(i+1),'Flush contact allowance '+str(i+1),cylinder(.68,HIGH,H-HIGH-.12,x,y),'DFA345','03   Outward face')
    # Keepout solids occupy only the two thin PCB surface layers, not other objects.
    keep915=box(0,-8.45,0,10,10,H)
    keepgps=box(0,11.25,0,5,6,H,G_ANGLE)
    for name,window,color in [('SubGHz',keep915,'CE6B4A'),('GPSwindow',keepgps,'55B4B9')]:
        film=window.common(cylinder(PCB_R,HIGH,.03))
        if name=='GPSwindow': film=film.cut(P['GPSantenna'])
        add(name,'915 MHz trial area' if name=='SubGHz' else 'GNSS antenna clearance',film,color,'05   Empty space to preserve',35)
    checks={}
    pairs=[]
    for a,b in itertools.combinations(P,2):
        if not P[a].BoundBox.intersect(P[b].BoundBox): continue
        vol=P[a].common(P[b]).Volume
        if vol>1e-6: pairs.append((a,b,round(vol,6)))
    checks['intersections_mm3']=pairs
    for name,window in [('915',keep915),('gnss',keepgps)]:
        bad={}
        for key,obj in P.items():
            if key in ['Cup','Lid','PCB','GPSwindow','SubGHz'] or (key=='GPSantenna' and name=='gnss'): continue
            v=obj.common(window).Volume
            if v>1e-6:bad[key]=round(v,6)
        checks[name+'_intrusions_mm3']=bad
    checks['board_area_mm2']=round(plate.Volume/(HIGH-LOW),3)
    checks['board_web_mm']=round(PCB_R-BORE-math.hypot(CX,CY),3)
    checks['housing_volume_cm3']=round((cup.Volume+cover.Volume)/1000,4)
    checks['distances_mm']={a+' to '+b:round(P[a].distToShape(P[b])[0],4) for a,b in [
        ('GNSS','Cup'),('GNSS','Cell'),('Cell','PCB'),('Cell','Lid'),('Relief','Cup'),('GPSantenna','Lid'),('Power','Lid'),('Cell','Cup')]}
    checks['board_edge_overhang_mm2']={}
    for name,u in specs.items():
        projection=box(u['x'],u['y'],LOW,u['w'],u['d'],HIGH-LOW,u['angle'])
        outside=projection.cut(plate).Volume/(HIGH-LOW)
        if name=='Mic': outside-=math.pi*.45**2
        if outside>1e-6: checks['board_edge_overhang_mm2'][name]=round(outside,4)
    checks['oversize_mm3']={k:round(s.cut(cylinder(15.95,0,8)).Volume,5) for k,s in P.items() if s.cut(cylinder(15.95,0,8)).Volume>1e-5}
    # Nominal vertical drop-in only. Internal parts travel as one rigid group.
    failures=[]
    for dz in [i*.2 for i in range(1,41)]:
        shell=cup.copy()
        shell.translate(V(0,0,-dz))
        lid=cover.copy()
        lid.translate(V(0,0,dz))
        if lid.BoundBox.intersect(cup.BoundBox) and lid.common(cup).Volume>1e-6:
            failures.append(['Lid','Cup',round(dz,2)])
        for key,part in P.items():
            for label,moving in (('Cup',shell),('Lid',lid)):
                if key in ('Cup','Lid') or not moving.BoundBox.intersect(part.BoundBox): continue
                if moving.common(part).Volume>1e-6: failures.append([label,key,round(dz,2)])
    checks['insertion_steps_per_operation']=40
    checks['insertion_interferences']=failures
    # Validate gauge solids and record all conflicts before declaring geometry clear.
    metadata={'units':'mm','body':[2*R,H],'inside':[2*INNER,FACE,H-FACE],
              'board':[PCB_R,LOW,HIGH],'bore':[CX,CY,BORE],'items':specs,'colors':colors,
              'contacts':contacts,'checks':checks}
    def save_report():
        (OUT/'fit.json').write_text(json.dumps(metadata,indent=2)+'\n')
    save_report()
    if any(checks[k] for k in ('intersections_mm3','915_intrusions_mm3','gnss_intrusions_mm3','board_edge_overhang_mm2','oversize_mm3','insertion_interferences')):
        raise AssertionError(checks)
    doc.recompute()
    gui_doc=Gui.getDocument(doc.Name)
    if gui_doc and gui_doc.activeView():
        gui_doc.activeView().viewAxonometric()
        gui_doc.activeView().fitAll()
    # Rebuild without polluting the study directory with FreeCAD backups.
    native=OUT/'rogi-fit.FCStd'
    temp=OUT/'build-tmp.FCStd'
    doc.saveAs(str(temp))
    temp.replace(native)
    physical=[obj for key,obj in items.items() if key not in ('Relief','GPSwindow','SubGHz')]
    Import.export(physical,str(OUT/'rogi-fit.step'))
    checks['step_solid_count']=len(Part.read(str(OUT/'rogi-fit.step')).Solids)
    assert checks['step_solid_count']==len(physical)
    # Orient each exterior flat on the bed, bridges and support ribs upward.
    flipped=cover.copy()
    flipped.rotate(ORIGIN,V(1,0,0),180)
    flipped.translate(V(0,0,H))
    checks['stl_facets']={'cup':export_stl(cup,'bench-cup'),'lid':export_stl(flipped,'bench-lid')}
    # Dry gauges. A thickened contact or live cell is never required.
    proxy=plate.fuse(P['GNSS']).fuse(P['Mic']).removeSplitter()
    proxy.rotate(ORIGIN,V(1,0,0),180)
    proxy.translate(V(0,0,HIGH))
    checks['stl_facets']['board']=export_stl(proxy,'bench-board')
    checks['stl_facets']['cell']=export_stl(cylinder(6.50,0,6.22),'bench-cell-space')
    # Tessellate the same bodies for an optional exploded view, outside the repo.
    if os.getenv('ROGI_MESH_DIR'):
        target=Path(os.environ['ROGI_MESH_DIR'])
        target.mkdir(exist_ok=True,parents=True)
        for key,shape in P.items():
            mesh=MeshPart.meshFromShape(Shape=shape,LinearDeflection=.004,AngularDeflection=.08,Relative=False)
            mesh.write(str(target/(key+'.stl')))
    App.closeDocument(doc.Name)
    reopened=App.openDocument(str(native))
    assert all(reopened.getObject(k).Shape.isValid() for k in P)
    checks['reopened_native_solids']=len(P)
    App.closeDocument(reopened.Name)
    save_report()
    os.write(1, (json.dumps(checks,indent=2)+'\n').encode())

if __name__=='__main__':
    try: fit()
    except BaseException:
        os.write(2,traceback.format_exc().encode())
        os._exit(1)
    scratch.cleanup()
    os._exit(0)
