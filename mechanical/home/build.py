"""Rogi G gateway and outdoor relay, millimetres. FreeCAD 1.1, offscreen.
Regenerate with the exact KiCad PCBA STEP.
Use --study for a disposable preview before PCB export, --meshes DIR for
individual assembled-space render meshes plus index.json, --save DIR to
publish into a new folder, and --fast for draft mesh export only.
"""
from pathlib import Path
import os, sys, csv, tempfile, json, math, hashlib, shutil, traceback, re, argparse
scratch=tempfile.TemporaryDirectory(prefix='rogi-g-')
T=Path(scratch.name)
os.environ['FREECAD_USER_HOME']=str(T)
os.environ['QT_QPA_PLATFORM']='offscreen'
import FreeCAD as App, Part, MeshPart
D=Path(__file__).resolve().parent
P=json.loads((D/'interfaces.json').read_text())
cmd=argparse.ArgumentParser()
cmd.add_argument('--study',action='store_true')
cmd.add_argument('--fast',action='store_true')
cmd.add_argument('--save',type=Path,default=D)
cmd.add_argument('--meshes',type=Path)
cmd.add_argument('--pcba',type=Path,default=D/'rogi-home-pcba.step')
cmd.add_argument('--placement',type=Path,default=D.parents[1]/'docs'/'home'/'placement.csv')
args=cmd.parse_args()
out=args.save.resolve()
assert not args.study or out!=D or args.fast,'Use --save with a study to protect production CAD'
if args.meshes:args.meshes.mkdir(parents=True,exist_ok=True)
V=App.Vector
O=V(); ZAX=V(0,0,1);YAX=V(0,1,0);XAX=V(1,0,0)
W,H,Z=P['body'];L=Z-P['lid']; wall=P['wall'];R=P['corner_radius'];back=P['back']
X,Y,seat=P['pcb_origin'];pw,ph,pt=P['pcb'];top=seat+pt
def onpcb(pos):return (X+pos[0],H-Y-pos[1])
def at(name):return onpcb(P[name+'_center_pcb'])
clamps=[onpcb(q) for q in P['clamp_centers']]
lamps=[at(k+'_led') for k in ['rx','tx']]
lamps[1]=(lamps[1][0]-.42,lamps[1][1])  # offset TX optic away from E77 shield
posts=P['closure_centers_cad']; magnets=P['magnet_centers_cad']
base=P['deck_bottom'];deck_z=base+P['deck_base_thickness']
ax,az=P['antenna_center_xz'];sx,sz=P['solar_entry_xz']
px,py,pz=P['pack_origin_cad'];bw,bh,bd=P['pack_max']
swelling=base-pz-bd
assert swelling>=2.
def block(x,y,z,w,d,h):return Part.makeBox(w,d,h,V(x,y,z))
def cyl(x,y,z,r,h):return Part.makeCylinder(r,h,V(x,y,z))
def along(y,z,r,d,x=ax):return Part.makeCylinder(r,d,V(x,y,z),YAX)
def rounded(x,y,z,w,d,h,r):
    s=block(x,y,z,w,d,h)
    return s.makeFillet(r,[a for a in s.Edges if a.BoundBox.ZLength>h-.01])
def edge(s,z,r):
    return s.makeFillet(r,[e for e in s.Edges if abs(e.CenterOfMass.z-z)<1e-4 and e.BoundBox.ZLength<.01])
def roundport(x,y,z,w,h,d,r=1.2):
    s=rounded(x-w/2,-z-h/2,y,w,h,d,r)
    s.rotate(O,XAX,-90)
    return s
def poly(pts,z,h):
    p=[V(x,y,z)for x,y in pts]
    return Part.Face(Part.makePolygon(p+[p[0]])).extrude(V(0,0,h))
def tube(path,r):
    p=Part.Wire(path)
    profile=Part.Wire([Part.makeCircle(r,path[0].valueAt(path[0].FirstParameter),path[0].tangentAt(path[0].FirstParameter))])
    return p.makePipeShell([profile],True,False)
def line(a,b):return Part.makeLine(V(*a),V(*b))
def arc(a,b,c):return Part.Arc(V(*a),V(*b),V(*c)).toShape()
def lead(points,r):
    curve=Part.BSplineCurve();curve.interpolate([V(*p)for p in points]);return tube([curve.toShape()],r)
def compound(ss):return Part.makeCompound(list(ss))
def moved(sh,xyz):
    k=sh.copy();k.translate(V(*xyz));return k
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def stl(sh,file,lin=.035,ang=.16):
    m=MeshPart.meshFromShape(Shape=sh,LinearDeflection=lin,AngularDeflection=ang,Relative=False)
    m.write(str(file))
    return m
parts={};idx=[];prints={};checks=[];issues=[];stats={}
def add(group,key,label,sh,color,printpose=None):
    assert key not in parts,key
    parts[key]=sh
    idx.append(dict(name=key,group=group,label=label,color=color,file=key+'.stl'))
    if printpose is not None:prints[key]=printpose
    return sh
def slim(f):
    x,y,z=f.BoundBox.Center
    return (round(x,2),round(y,2),round(z,2))
bounds={}
def clear(a,b):
    ka,kb=a if isinstance(a,tuple) else (a,parts[a]),b if isinstance(b,tuple) else (b,parts[b])
    name=ka[0]+' / '+kb[0];checks.append(name)
    for k,shape in [ka,kb]:
        if k not in bounds:bounds[k]=shape.BoundBox
    if not bounds[ka[0]].intersect(bounds[kb[0]]):return
    overlap=ka[1].common(kb[1]);v=overlap.Volume
    if v>1.e-4:
        issue=[name,round(v,6),slim(overlap)]
        print('INTERSECTION',issue,flush=True);issues.append(issue)
def preview():
    if not args.meshes:return
    for obj in idx:
        if obj['group']=='PCBA':continue
        f=args.meshes/obj['file'];s=parts[obj['name']]
        stl(s,f,.04,.16)
    (args.meshes/'index.json').write_text(json.dumps([i for i in idx if i['group']!='PCBA'],indent=2))
def boss(s,x,y,z0,z1,r=3.15,thread=9):
    return s.fuse(cyl(x,y,z0-.1,r,z1-z0+.1)).cut(cyl(x,y,z1-thread,1.025,thread+1))
# Two isolated side entries. Y is vertical on the pole. Z=0 is the back.
M=P['mount']
rows=M['slot_centers_y']
sw,sh,z0=M['slot_width'],M['slot_height'],M['slot_floor']
er=M['exit_radius']
bw_t,bt=M['band_width'],M['band_thickness']
pr=M['pole_diameter']/2
# Common axis for both saddle faces, steel post, strap tangencies and locks.
gap=M['center_relief']
pole_z=-pr-gap
pocket=M['keeper_pocket_radius'];keeper=M['keeper_radius']
ri,ro=M['saddle_inner'],M['saddle_outer']
mid_y=sum(rows)/2
span=M['saddle_length']
kw,kh=M['saddle_key_width'],M['saddle_key_height']
ks,kd,ke=(M['key_'+k+'_clearance'] for k in ('side','depth','end'))
land=mid_y-span/2
assert 6.25<keeper<pocket and all(x==W/2 for x,y in magnets)
assert min(b[1]-a[1] for a,b in zip(magnets,magnets[1:]))-2*pocket>=1.2
assert 0<ri<ro<pr and land-ke-rows[0]-sw/2>=1.5
assert back-kh-kd>=3.5 and (ri+ro-kw)/2-ks-pocket>=1.5
def saddles(cup):
    # Print twice on the flat end, rotate the second runner 180° in the back
    # plane. Recessed keys locate both parts while bonding. The independent
    # tie paths stay inside the solid tray even if a runner comes loose.
    tool=along(land-1,pole_z,pr,span+2,W/2)
    for i,side in enumerate((-1,1),1):
        x=W/2+side*(ro+ri)/2
        cup=cup.cut(block(x-kw/2-ks,land-ke,-1,kw+2*ks,span+2*ke,1+kh+kd))
        depth=gap+pr-math.sqrt(pr**2-ro**2)+1
        shoe=block(x-(ro-ri)/2,land,-depth,ro-ri,span,depth).cut(tool)
        # Ease the two free longitudinal edges, preserving cylindrical contact.
        shoe=shoe.makeFillet(.5,[e for e in shoe.Edges if e.BoundBox.YLength>span-.01 and e.CenterOfMass.z<-.1])
        key=block(x-kw/2,land,-.1,kw,span,kh+.1)
        shoe=shoe.fuse(key).removeSplitter()
        assert shoe.isValid() and len(shoe.Solids)==1
        add('Print','Saddle'+str(i),'R38.1 keyed pole saddle '+str(i),shoe,'28636B','end')
    return cup
def cut_slots(cup):
    assert sw>bw_t and sh>bt and z0-er>=.8 and back-z0-sh>=1.19
    for y in rows:
        assert y-sw/2>=R and y+sw/2<=H-R
        assert min(abs(y-v)-sw/2-pocket for x,v in magnets)>.8
        # The floor rolls away at the two lips. The roof spans just 6 mm.
        f=y-sw/2
        def p(x,z):return (x,f,z)
        a=z0-er
        k=er/math.sqrt(2)
        rim=[line(p(-1,a),p(0,a)),arc(p(0,a),p(er-k,a+k),p(er,z0)),
             line(p(er,z0),p(W-er,z0)),arc(p(W-er,z0),p(W-er+k,a+k),p(W,a)),
             line(p(W,a),p(W+1,a)),line(p(W+1,a),p(W+1,z0+sh)),
             line(p(W+1,z0+sh),p(-1,z0+sh)),line(p(-1,z0+sh),p(-1,a))]
        cup=cup.cut(Part.Face(Part.Wire(rim)).extrude(V(0,sw,0)))
    return cup

def band_wire(y,t):
    # Offset the common external tangents between the pole and the two
    # radiused slot exits by t. The lower arc passes behind the pole.
    d=W/2-er;z=z0-er
    theta=math.atan2(z-pole_z,d)-math.acos((pr-er)/math.hypot(d,z-pole_z))
    def q(off,r,a,sign=1):
        return (W/2+sign*(off+(r+t)*math.cos(a)),y,
                (z if off else pole_z)+(r+t)*math.sin(a))
    n=math.pi/2
    def e(a,side=1):return q(d,er,a,side)
    def b(a,side=1):return q(0,pr,a,side)
    m=(theta+n)/2
    return Part.Wire([line(e(n,-1),e(n)),arc(e(n),e(m),e(theta)),
        line(e(theta),b(theta)),arc(b(theta),b(-n),b(theta,-1)),
        line(b(theta,-1),e(theta,-1)),arc(e(theta,-1),e(m,-1),e(n,-1))])

def mount():
    # A short pole segment and trimmed cable ties are visualization hardware.
    # The ratchet head is a fit envelope, without internal teeth.
    add('Mount','Pole','Pole, 76.2 mm OD',along(-58,pole_z,pr,380,W/2),'9CA4A7')
    for n,y in enumerate(rows,1):
        inner,outer=(Part.Face(band_wire(y-bw_t/2,t)) for t in [0,bt])
        strap=outer.cut(inner).extrude(V(0,bw_t,0))
        head=block(W/2+pr+.18,y-4.0,pole_z-3.85,5.5,8.,7.7)
        head=head.makeFillet(.72,head.Edges)
        head=head.cut(block(W/2+pr+4.54,y-2.45,pole_z-1.,1.4,4.9,1.6))
        head.rotate(V(W/2,0,pole_z),YAX,18.)
        strap=strap.fuse(head).removeSplitter()
        assert strap.isValid() and len(strap.Solids)==1
        add('Mount','Band'+str(n),'Cable tie '+str(n)+' with lock envelope',strap,'181F24')
    stats.update(pole_od_mm=pr*2,closed_tie_centerline_mm=round(band_wire(0,bt/2).Length,3),
                 slot_clear_width_height_mm=[sw,sh],slot_floor_roof_mm=[z0,round(back-z0-sh,3)],
                 nominal_band_width_thickness_mm=[bw_t,bt],slot_centers_y_mm=rows)

def check_mount():
    test_start=len(checks)
    for k in ('Pole','Band1','Band2'):
        for o in idx:
            if o['group'] not in ('Mount','Solar'):clear(k,o['name'])
    for n,y in enumerate(rows,1):
        clear('Pole','Band'+str(n))
        # Larger than the specified band, including width and print allowance.
        gauge=block(-12,y-2.7,z0+.18,W+24,5.4,1.8)
        for k in ['Tray','Saddle1','Saddle2',*[f'Disc{i}' for i in range(1,5)],*[f'Keeper{i}' for i in range(1,5)]]:
            clear(('Tie feed '+str(n),gauge),k)
        assert parts['Tray'].distToShape(parts['Band'+str(n)])[0]<.001
        assert parts['Pole'].distToShape(parts['Band'+str(n)])[0]<.001
    clear('Band1','Band2')
    post=parts['Pole']
    assert abs(parts['Tray'].distToShape(post)[0]-gap)<.001
    contacts=[]
    for n in (1,2):
        shoe=parts[f'Saddle{n}']
        assert shoe.distToShape(post)[0]<.001
        assert shoe.distToShape(parts['Tray'])[0]<.001
        faces=[f for f in shoe.Faces if isinstance(f.Surface,Part.Cylinder) and abs(f.Surface.Radius-pr)<1e-5]
        assert len(faces)==1 and faces[0].Area>span*12
        contacts.append(round(faces[0].Area,2))
        assert min(shoe.distToShape(parts[f'Band{i}'])[0] for i in (1,2))>2.5
    assert abs(contacts[0]-contacts[1])<.01
    gaps=[round(parts[f'Disc{i}'].distToShape(post)[0],3) for i in range(1,5)]
    assert max(abs(g-.8-gap) for g in gaps)<.001
    extra=-min(parts[f'Saddle{i}'].BoundBox.ZMin for i in (1,2))
    stats.update(saddle_projection_mm=round(extra,3),saddle_nominal_face_mm2=contacts,
        pole_to_magnets_mm=gaps,center_relief_mm=gap,magnet_centers_mm=magnets,
        key_floor_thickness_mm=round(back-kh-kd,3),
        min_slot_to_key_web_mm=round(land-ke-rows[0]-sw/2,3),
        keeper_web_mm=round(min(b[1]-a[1] for a,b in zip(magnets,magnets[1:]))-2*pocket,3),
        outer_with_saddles_mm=P['outer_with_lip_and_tether'][:2]+[round(P['outer_with_lip_and_tether'][2]+extra,3)])
    stats.update(mount_checks=len(checks)-test_start,feed_gauge_mm=[5.4,1.8])

def tray_lid():
    cup=edge(rounded(0,0,0,W,H,L,R),0,.8)
    cup=cup.cut(rounded(wall,wall,back,W-2*wall,H-2*wall,L,R-wall))
    for x,y in P['tether_holes_cad']:
        cup=cup.fuse(rounded(x-4.3,y-7,0,8.6,10.8,3.5,3.8)).cut(cyl(x,y,-1,2,6))
    for x,y in magnets:
        cup=cup.cut(cyl(x,y,.8,6.25,6)).cut(cyl(x,y,4.,pocket,3))
    cup=saddles(cut_slots(cup))
    # Deck rests on two insulating rails. Top-left notch passes the battery loom.
    for x in [8,49.2]:
        cup=cup.fuse(rounded(x,4,back-.1,8.8,79,base-back+.1,1.5))
    for x,y,a,b in [(18,4.1,30,2.3),(24,85.5,24,2.5)]:
        cup=cup.fuse(edge(rounded(x,y,back-.12,a,b,5.12,1.0),back+5,.6))
    deck=rounded(7.3,2.8,base,51.5,75,deck_z-base,3.1)
    deck=deck.cut(rounded(16.4,69.7,base-1,9.2,11,6,2.15))
    for x in (5.5,W-5.5):deck=deck.cut(cyl(x,6,base-1,3.78,5))
    tx,ty=at('swd')
    deck=deck.cut(rounded(tx-4.55,ty-2.65,base-1,9.1,5.3,5.,1.1))
    for x,y in clamps:deck=boss(deck,x,y,deck_z,seat,3.1,seat-base-.7)
    for x,y in deck_screws:
        cup=cup.cut(cyl(x,y,base-7,1.025,8))
        deck=deck.cut(cyl(x,y,base-1,1.5,5))
    # Narrow drop skirt with a flat printable front. Top edge extends over seam.
    over=1.7;gap=P['lap_clearance'];drop=P['lap_drop']
    lid=edge(rounded(-over,-over,L,W+2*over,H+over+3.6,Z-L,R+over),Z,1.05)
    lip=rounded(-over,-over,L-drop,W+2*over,H+2*over,drop+.08,R+over)
    lip=lip.cut(rounded(-gap,-gap,L-drop-.08,W+2*gap,H+2*gap,drop+.21,R+gap))
    lid=lid.fuse(lip)
    for x,y in posts:
        cup=boss(cup,x,y,back,L,3.25)
        lid=lid.cut(cyl(x,y,L-1,1.5,8)).cut(cyl(x,y,Z-1.28,2.85,3))
    # Bottom entry USB-C and 5 V solar. Flare accessible overmould clearance.
    uw,uh=P['usb_opening'];uz=P['usb_center_z'];ux=at('usb')[0]
    cup=cup.cut(roundport(ux,-1,uz,uw,uh,5,1.8))
    cup=cup.cut(along(-1,sz,P['solar_entry_dia']/2,5,sx))
    cup=cup.cut(along(H-4,az,P['antenna_hole_dia']/2,6))
    # Clear rods over separate LED wells, dash count identifies each.
    for k,(x,y) in enumerate(lamps):
        lid=lid.fuse(cyl(x,y,top+3.5,2.35,L-top-3.42))
        lid=lid.cut(cyl(x,y,top,P['light_bore_dia']/2,22))
        for j in range(k+1):lid=lid.cut(rounded(x-.60,y-6.9-2.4*j,Z-.5,1.2,1.8,1,.58))
    # Drill both bores after the two wells have been joined.
    for x,y in lamps:lid=lid.cut(cyl(x,y,top,P['light_bore_dia']/2,22))
    # Shaded barometer/humidity port and hollow lightwell.
    lid=lid.fuse(rounded(12.46,41.18,32.25,7.4,9.75,L-32.18,1.4))
    lid=lid.cut(rounded(13.52,42.18,32.15,5.25,7.64,Z-32.05,1.0))
    hood=edge(rounded(8.92,40.84,Z,14.4,15.3,6.4,3.2),Z+6.4,1.35)
    hood=hood.cut(rounded(10.86,37.3,Z-.1,10.52,16.73,4.5,1.7))
    # Integral, recessed logo and three arcs with broad lands between them.
    cx,cy=40.,23.
    def cutout(v):return poly([(cx+x,cy+y)for x,y in v],Z-.48,.98)
    cat=cutout([(-11,-2),(-11.4,9),(-5.5,5.8),(0,6.6),(5.5,5.8),(11.4,9),(11,-2),(8.2,-6),(4.7,-8),(0,-8.7),(-4.7,-8),(-8.2,-6)])
    for x in (-4.6,4.6):cat=cat.cut(cyl(cx+x,cy-.4,Z-1,1.4,2))
    lid=lid.cut(cat.cut(rounded(cx-1.55,cy-4.1,Z-1,3.1,1.45,2,.68)))
    for r in (11.9,16.,20.1):
        band=cyl(cx,cy+2.5,Z-.48,r,1).cut(cyl(cx,cy+2.5,Z-1,r-1.52,2))
        lid=lid.cut(band.common(cutout([(0,2.5),(-26,29),(26,29)])))
    for key,label,s,col,pose in [
       ('Tray','Back shell with drip lip',cup,'124B51','flat'),
       ('Cover','Lapped face and light wells',lid,'EDEBE2','invert'),
       ('Deck','Battery isolation bridge',deck,'28636B','flat'),
       ('Hood','Down-facing weather hood',hood,'285D64','invert')]:
        s=s.removeSplitter()
        assert s.isValid() and len(s.Solids)==1,key
        add('Print',key,label,s,col,pose)
def board_shape():
    s=rounded(X,H-Y-ph,seat,pw,ph,pt,P['pcb_corner_radius'])
    for x,y in clamps:s=s.cut(cyl(x,y,seat-.2,1.50,2.2))
    return s
deck_screws=[(13,74),(53,74)]
def rf():
    ix,iy=at('ipx')
    kcol='D6A24B';gcol='D7AB5E';black='20292D';rubber='283137';base=top+.84
    # The actual E77 model already carries the socket, centered on (7.7, -4.7) locally.
    plug=cyl(ix,iy,base+.68,1.45,az+.55-base-.68).cut(cyl(ix,iy,base+.56,1.21,1.05))
    plug=plug.fuse(block(ix-3.25,iy-.79,az-.63,2.76,1.58,1.26))
    add('RF','UFL','Right-angle MHF1 snap plug',plug,kcol)
    add('RF','UFLCap','Plug crown',cyl(ix,iy,az+.55,1.12,.12),'C88631')
    # Tangential arcs, single plane. Solve for the first U-turn X coordinate.
    start=ix-3.25;end=H-10.4;a=30.;r=7.;R0=9.
    width=ax-r-a-2*r
    k=(start+math.pi*R0+a+1.5*math.pi*r+width+end-iy-2*R0+r-P['coax_length'])/2
    assert R0+4 < k < min(a,start), (k,a,start)
    def p(x,y):return (x,iy+y,az)
    d=r/math.sqrt(2)
    A=p(start,0);B=p(k,0);C=p(k,2*R0);D0=p(a,2*R0);E=p(a+r,2*R0-r);F=p(a+2*r,2*R0-2*r);G=p(ax-r,2*R0-2*r);I=p(ax,2*R0-r);J=(ax,end,az)
    path=[line(A,B),arc(B,p(k-R0,R0),C),line(C,D0),arc(D0,p(a+d,2*R0-r+d),E),
        arc(E,p(a+2*r-d,2*R0-r-d),F),line(F,G),arc(G,p(ax-r+d,2*R0-r-d),I),line(I,J)]
    stats['coax_centerline_mm']=round(sum(e.Length for e in path),3)
    stats['minimum_coax_radius_mm']=min(R0,r)
    assert abs(stats['coax_centerline_mm']-P['coax_length'])<.01
    add('RF','Coax','100 mm microcoax, 1.13 mm OD',tube(path,.565),'22292F')
    def sleeve(y,od,h,id=0):
        sh=along(y,az,od/2,h)
        return sh.cut(along(y-.05,az,id/2,h+.1)) if id else sh
    def hexring(y,af,h,id):
        r=af/math.sqrt(3)
        s=poly([(ax+math.cos(i*math.pi/3)*r,-az+math.sin(i*math.pi/3)*r)for i in range(6)],y,h)
        s.rotate(O,XAX,-90)
        return s.cut(along(y-.1,az,id/2,h+.2))
    add('RF','Crimp','Back ferrule',sleeve(end,3.1,4.9),kcol)
    add('RF','Shoulder','Inside flats',hexring(H-5.5,9.,3.1,2.45),gcol)
    add('RF','Bulkhead','Standard polarity SMA female, 36 TPI',sleeve(H-wall,5.89,11.,4.31),gcol)
    add('RF','Thread','SMA thread crests, visual rings',compound([sleeve(H-wall+.16+i*25.4/36,6.35,.30,5.89)for i in range(15)]),kcol)
    add('RF','Insulator','PTFE dielectric',sleeve(H-wall,4.31,10.8,1.34),'F4EFDF')
    add('RF','Socket','SMA female center socket',sleeve(H-wall,1.34,10.46,.99),kcol)
    add('RF','Gasket','Compressed elastomer seal',sleeve(H,9.4,.60,6.55),black)
    add('RF','Washer','9.5 mm washer',sleeve(H+.60,9.5,.50,6.47),'CBAD62')
    add('RF','Nut','SMA 8 mm AF panel nut',hexring(H+1.1,8.,2.,6.46),kcol)
    starty=H+3.50
    add('RF','AntennaNut','Whip coupling nut',hexring(starty,9.5,8.1,6.5),gcol)
    add('RF','CenterPin','SMA male pin',sleeve(H+5.1,.91,6.5),kcol)
    add('RF','WhipBase','Moulded SMA grip',sleeve(starty+8.1,14.,11.9),black)
    add('RF','Grip','Four grip ridges',compound([sleeve(starty+8.9+i*2.8,14.45,1.,14.)for i in range(4)]),rubber)
    cone=Part.makeCone(7.,4.,14.,V(ax,starty+20.,az),YAX)
    tip=Part.makeCone(4.,2.8,133.24,V(ax,starty+34.,az),YAX)
    ball=Part.makeSphere(2.8,V(ax,starty+167.2,az))
    add('RF','Whip','170 mm 915 MHz flexible antenna',cone.fuse(tip).fuse(ball),rubber)
def screws():
    for key,centers,z,t,edge0 in [('Lid',posts,Z-1.28,8,L),('PCB',clamps,top,6,seat),('Deck',deck_screws,deck_z,8,base)]:
        for i,(x,y) in enumerate(centers):
            s=cyl(x,y,z-t,1.025,edge0-z+t+.01).fuse(cyl(x,y,edge0,1.25,z-edge0+.01))
            s=s.fuse(edge(cyl(x,y,z,2.53,1.72),z+1.72,.52))
            s=s.cut(block(x-1.7,y-.39,z+.97,3.4,.78,1.2)).cut(block(x-.39,y-1.7,z+.97,.78,3.4,1.2))
            add('Screws',key+'Screw'+str(i+1),key+' M2.5 x '+str(t)+' mm',s,'A6B0B5')
    for i,(x,y) in enumerate(magnets):
        add('Magnet','Disc'+str(i+1),'Encapsulated disc 12 x 3',cyl(x,y,.8,6,3),'A5AEB5')
        add('Print','Keeper'+str(i+1),'Keeper, bond after magnet',cyl(x,y,4.,keeper,1.05),'126268','flat')
    for (k,c),(x,y) in zip([('RX','71D38A'),('TX','FFB348')],lamps):
        add('Optics',k,k+' clear PMMA rod',cyl(x,y,Z-P['light_rod_length'],P['light_rod_dia']/2,P['light_rod_length']),c)
def energy():
    # Upper-bound gauge encloses the smaller, nominal wrapped body.
    add('Cell','Pouch','3 Ah single cell, NTC pack envelope',edge(rounded(px,py,pz,bw,bh-5.,8.8,2.25),pz+8.8,1.7),'B3B9BE')
    add('Cell','PCM','Wrapped protection end',rounded(px,py+bh-5.,pz+.25,bw,5.,8.3,1.32),'DDA54D')
    add('Cell','Label','Pack label',rounded(px+3,py+16,pz+8.8,bw-6,44,.11,1),'E6E8E2')
    add('Cell','Thermistor','Pack thermistor, illustrative position',rounded(px+2,py+bh-3.9,pz+8.55,4.6,2.7,.4,.86),'30373C')
    x,y=at('j4_battery')
    add('Harness','PackPlug','J4 three-position SH adapter',rounded(x-2.1,y-1.5,top+4.45,4.2,3.,3.,.3),'EBEAE5')
    for i,c in enumerate(['C34339','F5F1E7','2B333B']):
        d=i-1
        ps=[(20.9+d,85,10.2),(20.9+d,87.1,12.8),(20.8+d,82.8,19.3),(20.8+d,76,27),
            (22.8+d,69.7,34.1),(24+d,56,37.6),(x+d,37,37.2),(x+d,y,top+7.45)]
        add('Harness','CellWire'+str(i+1),'Protected pack '+['positive','10k NTC','negative'][i],lead(ps,.43),c)
    x,y=at('j3_solar')
    add('Harness','SolarPlug','J3 two-position SH adapter',rounded(x-1.65,y-1.5,top+4.45,3.3,3,3.,.3),'E6E7E2')
    for i,c in enumerate(['E1683C','252F38']):
        d=.5-i
        ps=[(sx+d,6.8,sz),(sx+d,9.,34.),(x+d,13.,36.9),(x+d,y,top+7.45)]
        add('Harness','PanelWire'+str(i+1),'Solar '+['positive','negative'][i],lead(ps,.425),c)
    add('Harness','SolarTail','Four millimetre solar cord',along(-3,sz,2.,9.8,sx),'25353C')
    add('Seals','SolarSeal','Flexible solar-entry seal',along(-1.55,sz,3.9,1.55,sx).cut(along(-2.,sz,2.01,3.,sx)),'26343B')
    # The separately mounted panel has its own frame, regulated junction box
    # and cord. No raw PV is permitted on J3. No fixed aiming angle implied.
    add('Solar','Panel','Remote PV frame 160 x 120',edge(rounded(161.,-4,3,160,120,8,5),11,1.5),'E4E7E3')
    add('Solar','PanelGlass','Laminated face',rounded(165.,0.,11.,152.,112.,.35,3),'212F40')
    add('Solar','SolarTiles','Monocrystalline cells',compound([rounded(167.+j*18.6,2.+k*18.,11.35,17.6,17,.2,.75)for j in range(8)for k in range(6)]),'273D5B')
    add('Solar','CellLinks','Conductive ribbons',compound([block(175.4+j*18.6,2.,11.56,.47,107.,.07)for j in range(8)]),'8393A1')
    add('Solar','Regulator','Regulated 5 V output box, envelope',rounded(182.,3,-6.,40.,23.,9.,3.0),'24313B')
    add('Solar','SolarCable','Separate external lead with drip loop',lead([(sx,-3,sz),(sx,-15,sz),(24,-29.,28),(64,-33.,19.),(138.,-28.,7.),(189.,-22.,-1.5),(200.,-10.,-1.5),(200.,3.,-1.5)],2.),'26353A')
def register_board(refs,comps):
    # Verify the actual STEP children and drill faces before moving them onto
    # the deck. KiCad placement coordinates grow down, STEP Y grows up.
    with args.placement.open(newline='') as stream:
        rows={r['reference']:r for r in csv.DictReader(stream)}
    assert len(set(refs))==len(refs)
    assert set(refs)=={r for r,row in rows.items() if int(row['fitted'])}, 'STEP component inventory'
    def pos(ref):
        return tuple(float(rows[ref][k]) for k in ['x_mm_from_left','y_mm_from_top'])
    err={}
    for ref,solid in zip(refs,comps):
        x,y=pos(ref)
        if ref=='J1':y-=.3  # Shell center is offset from its footprint datum.
        c=solid.BoundBox.Center
        err[ref]=math.hypot(c.x-x,c.y+y)
        assert err[ref]<.02, (ref,'STEP registration',err[ref])
    datums=dict(J1='usb',J2='swd',J3='j3_solar',J4='j4_battery',J5='j5_exp',
                U1='module',U11='sht40',U12='lps22',D1='rx_led',D3='tx_led')
    for ref,key in datums.items():
        assert math.dist(pos(ref),P[key+'_center_pcb'])<.001,(ref,pos(ref))
    assert float(rows['J2']['angle_deg'])==P['swd_rotation_deg']==0
    holes=[]
    for face in comps[-1].Faces:
        surf=face.Surface
        if isinstance(surf,Part.Cylinder) and face.BoundBox.ZLength>1.4:
            holes.append((surf.Center.x,-surf.Center.y,surf.Radius))
    x,y=pos('J2')
    expected=[(x+dx,y+dy,.4953) for dx,dy in [(-2.54,0),(2.54,-1.016),(2.54,1.016)]]
    for ref,loc in [(f'H{i}',p) for i,p in enumerate(P['clamp_centers'],1)]+list(P['debug_pcb'].items()):
        assert math.dist(pos(ref),loc)<.001,ref
        expected.append((*loc,1.5 if ref.startswith('H') else .5))
    for hole in expected:
        assert any(math.dist(hole,h)<.001 for h in holes), ('STEP bore missing',hole)
    stats.update(placement_sha256=sha(args.placement),registered_centers=len(err),
                 max_center_error_mm=round(max(err.values()),5),registered_bores=len(expected),
                 swd_center_pcb_mm=[x,y])
def board():
    if args.study:
        add('PCBA','PCB','Gauge only',board_shape(),'247366')
        return
    f=args.pcba
    comps=Part.read(str(f)).childShapes()
    refs=re.findall(r"NEXT_ASSEMBLY_USAGE_OCCURRENCE\('\d+','([A-Z]+\d+)'",f.read_text(errors='ignore'))
    print('STEP children',len(comps),'references',len(refs),flush=True)
    assert len(comps)==len(refs)+1 and {'U1','J1','J3','J4','J5','U11','U12'}<=set(refs)
    register_board(refs,comps)
    boardbox=comps[-1].BoundBox
    assert abs(boardbox.XLength-pw)<.005 and abs(boardbox.YLength-ph)<.005,boardbox
    offset=V(X-boardbox.XMin,H-Y-boardbox.YMax,seat-boardbox.ZMin+(pt-boardbox.ZLength)/2)
    stats.update(pcba_sha256=sha(f),components=len(refs),seat_offset=[round(k,5)for k in offset])
    for ref,s in zip(refs+['PCB'],comps):
        s.translate(offset)
        if not s.isValid():raise RuntimeError('Invalid STEP solid '+ref)
        if ref in ['J1','J3','J4','J5','D1','U1','U11','U12','PCB']:print(ref,s.BoundBox,flush=True)
        c={'D1':'81CE83','D3':'F8B65F','U1':'A5ACAF','J1':'B8C1C5','PCB':'216A5A'}.get(ref,'EAEADD' if ref.startswith('J') else '333C42')
        add('PCBA',ref,ref,s,c)
def nearest_pair(pairs):
    # AABB separation is a lower bound. Evaluate exact STEP shape distance
    # only for pairs that can improve the current minimum.
    best=math.inf
    boxes={name:shape.BoundBox for name,shape in parts.items()}
    def lower(shape,other):
        return math.hypot(*[max(getattr(shape,k+'Min')-getattr(other,k+'Max'),
                        getattr(other,k+'Min')-getattr(shape,k+'Max'),0.) for k in 'XYZ'])
    queue=[]
    for name,k in pairs:
        if isinstance(name,tuple):
            label,sh=name
            boxes[label]=sh.BoundBox
        else:
            label,sh=name,parts[name]
        queue.append((lower(boxes[label],boxes[k]),label,k,sh))
    for gap,label,k,shape in sorted(queue,key=lambda item:item[0]):
        if gap>=best and gap>0:break
        exact=shape.distToShape(parts[k])[0]
        if exact<=1.e-6:clear((label,shape),k)
        if exact<best:best,first,second=exact,label,k
    return round(best,4),first,second
def verify():
    # Intended contact interfaces are checked separately from the interference
    # sweep. Rubber, screws and RF mating contacts have nominal compression.
    def names(gs):return [o['name']for o in idx if o['group']in gs.split()]
    for j,k in enumerate(prints):
        for n in list(prints)[j+1:]:clear(k,n)
        for n in names('RF Harness Magnet Cell Solar Screws Seals Optics'):clear(k,n)
    # Check the insertion sweep before the battery is installed.
    for i,(x,y) in enumerate(magnets):
        clear(('Magnet approach '+str(i+1),cyl(x,y,.8,6.,L+2)), 'Tray')
        clear(('Keeper approach '+str(i+1),cyl(x,y,4.,keeper,L+2)), 'Tray')
    growth=block(px,py,pz,bw,bh,bd+2.5)
    for n in [*prints,*names('RF Magnet Screws Optics')]:clear(n,('ExpandedPack',growth))
    for n in names('PCBA'):
        for k in [*prints,*names('RF Harness Magnet Seals Optics Screws'),('ExpandedPack',growth)]:
            clear(n,k)
    for n in names('Harness'):
        for k in names('Optics RF Screws'):clear(n,k)
    for n in names('RF'):
        for k in names('Optics Screws'):clear(n,k)
    # USB overmould and connector service corridor, each with cover removed.
    gx,gy=at('usb')
    gauges=[('USB access',roundport(gx,-14,P['usb_center_z'],15.,8.,16.05,1.4))]
    tx,ty=at('swd')
    # Tag-Connect TC2030-IDC-NL Rev B p. 2. The nose projects 6 mm
    # beyond the wider body. Use 5 mm, reserving 1 mm of axial margin.
    gauges.append(('TagConnect access',compound([
        block(tx-3.6195,ty-1.9055,top+.1,7.239,3.811,4.90),
        block(tx-4.953,ty-3.048,top+5.,9.906,6.096,25.)])))
    gauges.append(('Rear guide exits',block(tx-4.,ty-2.1,top-7.2,8.,4.2,seat-top+7.2)))
    # The rear exit gauge is wider than the three guide pins combined.
    # Check its true distance to the filleted slot and the expanded cell.
    rear=gauges[-1][1]
    clear(('Rear guide exits',rear),('ExpandedPack',growth))
    stats.update(swd_slot_clearance_mm=round(rear.distToShape(parts['Deck'])[0],4),
                 swd_to_expanded_pack_mm=round(rear.distToShape(growth)[0],4))
    if not args.study:
        members=[ref for ref in names('PCBA') if ref!='PCB']
        dist,_,closest=nearest_pair((gauges[-2],ref) for ref in members)
        pairs=[(ref,other)for i,ref in enumerate(members)for other in members[i+1:]]
        minimum,first,second=nearest_pair(pairs)
        stats.update(swd_body_clearance_mm=dist,swd_nearest_part=closest,
                     component_pairs=len(pairs),nearest_parts=sorted([first,second]),
                     minimum_component_gap_mm=minimum)
    # Top-entry plug approach with the lid and the selected cable removed.
    for ref,name,width in [('J3','j3_solar',4.5),('J4','j4_battery',5.5),('J5','j5_exp',7.5)]:
        x,y=at(name)
        envelope=block(x-width/2,y-1.9,top+4.42,width,3.8,22)
        for k in names('RF PCBA Screws Print'):
            if k in (ref,'Cover','Hood') or k.startswith('LidScrew'):continue
            clear((ref+' plug approach',envelope),k)
    for tag,s in gauges:
        for n in [*prints,*names('PSU RF Screws Harness PCBA')]:
            if tag.startswith('Rear')and n=='PCB':continue
            if tag.startswith('Tag') and (n in ['Cover','Hood','Coax','UFL']or n.startswith('CellWire')):continue
            if tag.startswith('USB') and n=='J1':continue
            clear((tag,s),n)
    # 1.6 mm probe with lid removed. Pack/solar leads may be unplugged.
    for name,loc in P['debug_pcb'].items():
        x,y=onpcb(loc)
        gauge=cyl(x,y,top+.02,.80,19)
        for other in names('PCBA RF Screws'):
            clear((name+' probe',gauge),other)
        tail=cyl(x,y,seat-2.5,.55,2.48)
        for other in ['Deck',*names('Screws')]:clear((name+' stub',tail),other)
    check_mount()
    print('Tests',len(checks),'potential intersections',len(issues),stats,flush=True)
def publish():
    assert not issues, ('Resolve conflicts before CAD export',issues)
    out.mkdir(exist_ok=True,parents=True)
    printlist={}
    for k,pose in list(prints.items())+[('PCB-Gauge','flat'),('Pack-Gauge','flat')]:
        if (k.startswith('Keeper') and k!='Keeper1') or k=='Saddle2':continue
        s=board_shape() if k=='PCB-Gauge' else rounded(px,py,pz,bw,bh,bd,1.5)if k=='Pack-Gauge'else parts[k].copy()
        name='keeper' if k=='Keeper1' else 'saddle' if k=='Saddle1' else k.lower()
        assert s.isValid()and len(s.Solids)==1,name
        if pose=='invert':s.rotate(O,XAX,180)
        if pose=='end':s.rotate(O,XAX,90)
        b=s.BoundBox
        s.translate(V(-b.XMin,-b.YMin,-b.ZMin))
        f=T/(name+'.stl')
        m=stl(s,f,.026,.12)
        assert m.isSolid(),name
        printlist[name]=dict(dimensions_mm=[round(c,3)for c in (b.XLength,b.YLength,b.ZLength)],
            qty=4 if name=='keeper' else 2 if name=='saddle' else 1,bed=pose,triangles=m.CountFacets,sha256=sha(f))
    print('STL valid',printlist.keys(),flush=True)
    # The native file stores colors via FreeCAD's offscreen view provider.
    # It never connects to the desktop window server or to a running CAD session.
    sys.path.append(str(Path(App.__file__).parent/'python3.11'/'site-packages'))
    from PySide6 import QtWidgets
    import FreeCADGui as Gui, Import
    Gui.showMainWindow()
    for w in QtWidgets.QApplication.topLevelWidgets():w.hide()
    App.ParamGet('User parameter:BaseApp/Preferences/Document').SetBool('SaveThumbnail',False)
    doc=App.newDocument('RogiStation'+P['revision'])
    doc.Label='Rogi '+P['revision']+'    /    915 MHz home and field station'
    helptext={'Print':'Printed shell and chassis','RF':'Whip, SMA stack and coax','Cell':'Protected cell','PCBA':'Populated KiCad board',
              'Optics':'Light pipes','Seals':'Gaskets and pads','Harness':'Wiring looms','Solar':'External solar study',
              'Screws':'M2.5 fasteners','Magnet':'Mounting magnets','Front':'Removable front cover and optics','Mount':'Pole and two cable ties'}
    groups={};items=[];nf=0
    for o in idx:
        k=o['name'];gname=o['group'];sh=parts[k];c=o['color']
        if not sh.isValid():raise ValueError('Invalid CAD object '+k)
        if k in ['Cover','Hood','RX','TX']or k.startswith('LidScrew'):gname='Front'
        if gname not in groups:
            g=doc.addObject('App::DocumentObjectGroup','Group'+gname)
            g.Label=f'{len(groups)+1:02d}   /   '+helptext[gname];groups[gname]=g
        obj=doc.addObject('Part::Feature',k)
        obj.Label=o['label'];obj.Shape=sh
        groups[gname].addObject(obj)
        obj.ViewObject.ShapeColor=tuple(int(c[i:i+2],16)/255 for i in (0,2,4))
        obj.ViewObject.DisplayMode='Shaded'
        if gname!='Mount':
            items.append(obj)
            nf+=len(sh.Solids)
    doc.recompute()
    native=T/'rogi-home.FCStd';step=T/'rogi-home.step'
    print('Write STEP',len(items),'objects',nf,'solids',flush=True)
    Import.export(items,str(step))
    groups['Solar'].Visibility=False
    for o in groups['Solar'].Group:o.Visibility=False
    # STEP export can leave no active GUI document. A round-trip gives
    # FreeCAD an independent hidden view before framing the deliverables.
    seed=T/'assembly.FCStd'
    doc.saveAs(str(seed))
    App.closeDocument(doc.Name)
    doc=App.openDocument(str(seed))
    # A headless viewport can be zero pixels wide. Give both documents
    # explicit, reproducible orthographic framing in model coordinates.
    def save_view(file,show_mount):
        doc.GroupMount.Visibility=show_mount
        for ob in doc.GroupMount.Group:ob.Visibility=show_mount
        for key in ('SolarTail','SolarSeal','SolarPlug','PanelWire1','PanelWire2'):
            doc.getObject(key).Visibility=not show_mount
        if show_mount:
            rot=App.Rotation(YAX,49).multiply(App.Rotation(XAX,-8))
            target=V(33,130,-13)
        else:
            rot=App.Rotation(XAX,-12).multiply(App.Rotation(YAX,18))
            target=V(33,131,21)
        axis=rot.Axis
        pos=target+rot.multVec(V(0,0,600))
        Gui.getDocument(doc.Name).activeView().setCamera(f"""#Inventor V2.1 ascii
OrthographicCamera {{
 viewportMapping ADJUST_CAMERA
 position {pos.x} {pos.y} {pos.z}
 orientation {axis.x} {axis.y} {axis.z} {rot.Angle}
 nearDistance 300
 farDistance 920
 focalDistance 600
 height 315
}}""")
        doc.saveAs(str(file))
    mounted=T/'rogi-home-mounted.FCStd'
    save_view(mounted,True)
    save_view(native,False)
    App.closeDocument(doc.Name)
    print('Opening saved CAD for integrity checks',flush=True)
    for file,show in [(mounted,True),(native,False)]:
        checkdoc=App.openDocument(str(file))
        assert all(o.Shape.isValid() and o.Visibility==show for o in checkdoc.GroupMount.Group)
        assert checkdoc.SolarTail.Visibility!=show
        from zipfile import ZipFile
        with ZipFile(file) as archive:
            assert b'height 315' in archive.read('GuiDocument.xml')
        assert len(checkdoc.GroupMount.Group)==3 and len(checkdoc.GroupMagnet.Group)==4
        App.closeDocument(checkdoc.Name)
    checkdoc=App.openDocument(str(native))
    assert checkdoc.Saddle1.Shape.isValid() and checkdoc.Saddle2.Shape.isValid()
    assert checkdoc.Tray.Shape.isValid()and checkdoc.Cover.Shape.isValid()and checkdoc.Deck.Shape.isValid()
    assert len([o for o in checkdoc.Objects if o.TypeId=='Part::Feature'])==len(idx)
    App.closeDocument(checkdoc.Name)
    whole=Part.read(str(step))
    if not whole.isValid():
        bad=[j for j,s in enumerate(whole.Solids)if not s.isValid()]
        raise RuntimeError('Invalid STEP '+str(bad))
    assert nf==len(whole.Solids),(nf,len(whole.Solids))
    stats.update(step_solids=nf,doc_components=len(idx),fcstd_sha256=sha(native),mounted_fcstd_sha256=sha(mounted),assembled_step_sha256=sha(step))
    result=dict(revision=P['revision'],mechanical_status='Draft. Nominal fits only. No sample assembly, spray, printed tolerance or loading tests.',
        body_mm=[W,H,Z],outer_mm=P['outer_with_lip_and_tether'],tests=len(checks),max_pack_mm=P['pack_max'],
        above_pack_mm=round(swelling,3),tested_pack_growth_mm=2.5,interferences=issues,
        prints=printlist,**stats)
    result['check_manifest']='fit-pairs.txt'
    (T/'fit.json').write_text(json.dumps(result,indent=2)+'\n')
    (T/'fit-pairs.txt').write_text('\n'.join(checks)+'\n')
    for p in [native,mounted,step,T/'fit.json',T/'fit-pairs.txt',*T.glob('*.stl')]:shutil.copy2(p,out/p.name)
    print('Saved',result['tests'],'tests and',nf,'STEP solids in',out,flush=True)

def run():
    tray_lid();print('Case ready',flush=True);rf();screws();energy();mount();preview()
    print('Meshes ready',flush=True);board();verify()
    if args.fast:return
    publish()
if __name__=='__main__':
    try:run()
    except BaseException:traceback.print_exc();sys.stderr.flush();os._exit(1)
    scratch.cleanup();os._exit(0)
