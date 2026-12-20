"""Two top-side placement trials with a MY-2032-12 on the back. Millimetres,
+Y toward the satellite antenna. No fabrication outputs. See docs/coin-fit.md.
"""
import math, csv, json, itertools
from pathlib import Path
from shapely import Polygon, box, union_all, Point, LineString
from shapely.affinity import translate, scale
import pcb_feasibility as p

ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'docs'
rect,disc=p.rect,p.disk
R=14.55
F=R-.30
outline=disc(0,0,R) & box(-20,-20,20,F)
gps=rect(0,F-3,5,6)
# The drawing gives the lands, width and depth. Approximate the bent/chamfered
# corners conservatively by retaining stock outside the stamped contour.
lip=[(-7.85,7.61),(7.85,7.61),(10.65,4.95),(10.65,-4.95),
     (8.20,-7.61),(-8.20,-7.61),(-10.65,-4.95),(-10.65,4.95)]
def underside(by):
    rim=translate(Polygon(lip),0,by)
    feet=[rect(x,by,2.4,6.1) for x in (-11.35,11.35)]
    neg=rect(0,by,4,4)
    cell=disc(0,by,10)
    return rim,feet,neg,cell
BY=-2.70
rim,feet,neg,cell=underside(BY)
tabs=union_all(feet)
metal=union_all([rim.buffer(.20),tabs,cell.buffer(.50)])
# Rear-only test. Preserve a 0.25 gap to the GPS aperture after +/-0.50
# cell float, .20 tab copper setback, .20 clip outline tolerance. A half
# circle, corner radius, or rotation of the PCB cannot shorten a pad diagonal.
def bottom_scan():
    rows=[]
    for i in range(200,301):
        rad=i/20
        opt=None
        for j in range(0,501):
            off=j/100
            m={'clip':rad-.2-max(math.hypot(x,y-off) for x,y in lip),
               'lands':rad-.20-math.hypot(12.55,3.05+off),
               'cell':rad-10.5-off,'gps':rad-6.3-(10.5-off)-.25}
            best=min(m.values())
            if not opt or best>opt[0]:opt=best,round(-off,2),min(m,key=m.get)
        rows.append(dict(diameter=round(2*rad,2),best_gap=round(opt[0],4),y=opt[1],limit=opt[2]))
    return rows

def layout(compact=False,debug=False):
    geom={}; lands={}; hard={}; values={}; info=[]; holes=[]; extras={}
    def add(k,group,x,y,w,d,h,kind='reserve',pins=(),area=None,body=None):
        assert k not in geom
        a=rect(x,y,w,d) if body is None else body
        geom[k]=a if area is None else area
        hard[k]=a; lands[k]=list(pins)
        info.append(dict(ref=k,group=group,x=x,y=y,w=w,d=d,height=h,basis=kind))
    # Bottom-to-top reflection of the rear-face module in pcb_feasibility.
    if not compact:
        x,y=-5.85,.59
        def front(obj):return translate(scale(obj,-1,1,origin=(0,0)),x,y)
        cu=[front(v) for v in p.LAND.values()]
        extras['stencil']=[front(v) for v in p.PASTE.values()]
        b=rect(x,y,11.30,9.80)
        add('MAX-M10S','gnss',x,y,11.30,9.80,2.80,'lands + paste',cu,
            union_all([b,front(p.KEEP),*cu,*extras['stencil']]))
    else:
        x,y=-3.5,4.12
        rows=['123456789','19','1345679','13469','1379','134679','1345679','19','123456789']
        cu=[disc(x+(int(s)-5)*.5,y+2-i*.5,.135) for i,row in enumerate(rows) for s in row]
        assert len(cu)==51
        add('ZOE-M8Q','gnss',x,y,4.6,4.6,1.27,'51 lands',cu)
        add('RTC','gnss',-3.1,.18,2.6,1.65,.95)
        add('LZ','gnss',-7.45,3.20,2.3,2.0,1.4)
    qx,qy=5.20,-.90
    qfn=[translate(v,qx-p.QX,qy-p.QY) for v in [*p.QFN.values(),p.EP]]
    add('STM32WLE5','radio',qx,qy,7.1,7.1,1.1,'48 lands + EP',qfn,
        union_all([rect(qx,qy,7.1,7.1),*qfn]))
    mx,my=-7.45,8.80
    # Mirror TDK underside drawing horizontally, mark at top right.
    ax=mx-.708
    mic=[rect(mx+1.364,my+t,.522,.60) for t in (-.90,0,.90)]
    mic+=[rect(mx+.544,my+t,.522,.60) for t in (-.90,.90)]
    mic+=[rect(ax-.765,my+t,.30,.30) for t in (-1.05,1.05)]
    mic+=[disc(ax,my,.8125)-disc(ax,my,.5125)]
    holes.append((ax,my,.30))
    add('T5848','sensor',mx,my,3.65,2.80,1.23,'8 lands + port',mic)
    # KiCad generic LGA-12 layout for area only, pending ST TN0018 review.
    x,y=-4.06,9.10
    acc=[rect(x+sx,y+u,.375,.35) for sx in (-.7625,.7625) for u in (-.75,-.25,.25,.75)]
    acc+=[rect(x+u,y+sy,.35,.375) for sy in (-.7625,.7625) for u in (-.25,.25)]
    add('LIS2DW12','sensor',x,y,2.1,2.1,.88,'generic LGA trial',acc)
    add('L1','antenna',0,F-1.35,3.30,1.70,1.40,'body + all-layer window',area=gps)
    # Unrotated TC2030 in this trial. Rear guide pins must clear the clip.
    tx,ty=6.28,8.35
    contacts=[disc(tx+u,ty+v,.3937) for u in (-1.27,0,1.27) for v in (-.635,.635)]
    holes.extend([(tx-2.54,ty,.4953),(tx+2.54,ty-1.016,.4953),(tx+2.54,ty+1.016,.4953)])
    plug=rect(tx,ty,9.906,6.096)
    add('TC2030','debug',tx,ty,7,4,0,'6 lands + 3 drills',contacts)
    # Scaled support-package reservations. Heights include a mount allowance.
    for k,g,x,y,w,d,h in [
      ('HSE','clock',11.25,-2.55,2.8,2.10,1.0),
      ('LSE','clock',11.17,2.72,2.65,1.75,1.05),
      ('RF SW','rf',5.4,-8.35,2.1,2.1,1.0),
      ('Feed','wire',5.16,-11.38,3.0,2.6,1.30),
      ('Buck A','power',-5.45,-8.2,2.50,2.50,1.10),
      ('Buck B','power',-1.10,-8.2,2.50,2.50,1.10),
      ('LA','power',-5.45,-11.05,2.20,1.95,1.35),
      ('LB','power',-1.10,-11.05,2.20,1.95,1.35),
      ('Protect','power',-9.10,-7.98,2.85,2.15,1.10),
      ('FET','power',-8.15,-10.17,1.95,1.70,.95),
      ('I/O','power',-12.55,.10,1.45,2.85,1.05),
      ('LDO','power',11.02,4.46,2.15,1.05,1.0),
      ('L PA','rf',8.03,-8.30,1.98,1.70,1.25)]:
        pads=[rect(x,y-.35,1.25,1.25)] if k=='Feed' else []
        add(k,g,x,y,w,d,h,pins=pads)
    # Distinct 0402 footprints. No electrical values inferred.
    def smd(group,x,y,vert=False):
        k=group.upper()+str(1+sum(q['group']==group and q['basis']=='0402' for q in info))
        w,d=(.64,1.52) if vert else (1.52,.64)
        pads=[rect(x if vert else x+t,y+t if vert else y,.62 if vert else .56,.56 if vert else .62) for t in (-.48,.48)]
        add(k,group,x,y,w,d,.65,'0402',pads)
    for x in (2.1,3.95,5.80,7.65,9.5):
        for y in (-5.70,-6.57):smd('rf',x,y)
    for x in (1.90,3.02):
        for y in (-7.91,-9.75):smd('rf',x,y,True)
    for x in (2.1,3.95,5.80,7.65):
        for y in (3.87,4.73):smd('radio',x,y)
    for y in (-2.75,-.80,1.15,3.10):smd('radio',.36,y,True)
    for x in (10.44,12.29):smd('clock',x,-.75)
    for x in (10.44,12.29):smd('clock',x,.53)
    for x in (-1.80,.08):smd('gnss',x,7.48)
    for x in (-12.42,-13.36):smd('gnss',x,3.46,True)
    for x in (-9.8,-7.95,-6.1,-4.25,-2.4,-.55):smd('gnss',x,-6.23)
    for x in (-5.30,-3.55):smd('sensor',x,10.89)
    for y in (-7.55,-9.5,-11.45):smd('power',-3.25,y,True)
    for y in (-11.05,-11.95,-12.95):smd('power',1.32,y)
    if compact:
        for x in (-9.4,-7.5,-5.6):
            for y in (-.15,-1.25):smd('gnss',x,y)
    drills=[disc(*x) for x in holes]
    actual=outline-union_all(drills)
    # The front antenna window includes bare board to the edge.
    gaps={k:geom[k].distance(outline.boundary) if outline.covers(geom[k]) else -1 for k in geom if k!='L1'}
    pairs={(a,b):geom[a].distance(geom[b]) for a,b in itertools.combinations(geom,2)}
    pg={k:plug.distance(obj) for k,obj in hard.items() if k!='TC2030'}
    cap={k:ob.distance(outline.boundary) for k,ob in [('pad',tabs),('cell',cell.buffer(.5)),('rim',rim.buffer(.2))]}
    if debug:
        print('edge',[(k,round(v,3)) for k,v in gaps.items() if v<.2])
        print('collisions',[(k,round(v,3)) for k,v in pairs.items() if v<.19])
        print('plug',[(k,round(v,3)) for k,v in pg.items() if v<.25],cap)
        print('holder contained',outline.covers(metal),'holder to gps',metal.distance(gps))
        return
    assert outline.covers(gps) and outline.covers(metal) and gps.covers(hard['L1'])
    assert min(gaps.values())>=.20 and min(pairs.values())>=.19
    assert min(pg.values())>=.25 and min(cap.values())>=.20
    assert metal.distance(gps)>=.25
    assert all(all(a.buffer(.00001).covers(v) for v in lands[k]) for k,a in geom.items())
    assert all(geom['TC2030'].covers(h) for h in drills[1:])
    assert min(a.distance(metal) for a in drills)>.30
    assert all(a.distance(b)>=.19 for a in drills for pads in lands.values() for b in pads)
    # Direct, single-row via experiment. Back side excludes full cell sweep
    # during insertion from -Y, all feet and clip metal. No via-in-pad credit.
    sweep=cell.buffer(.5) | rect(0,BY-10,21,20)
    front=union_all([g for k,g in geom.items() if k!='STM32WLE5'])
    back=metal|sweep
    blocked=neg|tabs
    insulated=[]; independent=[]
    candidates=[]; tally={}
    for n,h in p.VIA.items():
        v=translate(h,qx-p.QX,qy-p.QY)
        via=disc(v.x,v.y,.225)
        why=('cut' if not actual.buffer(-.2).covers(via) else
             'front' if via.distance(front)<.15 or via.distance(geom['STM32WLE5'])<.15 else
             'back' if via.distance(back)<.15 else 'free')
        tally[why]=tally.get(why,0)+1
        possible=(why in ('free','back') and via.distance(blocked)>=.15)
        if possible:
            insulated.append(n)
            # A subset that clears previous rings at >=0.15. Include
            # the short straight 0.10 trial exits, not a route to any load.
            tr=LineString([qfn[n-1].centroid,v]).buffer(.05)
            assert tr.distance(front)>=.10
            assert min(tr.distance(z) for j,z in enumerate(qfn,1) if j!=n)>=.10
            if all(via.distance(other)>=.15 and tr.distance(other)>=.10
                   and via.distance(stub)>=.10 for _,other,stub in independent):
                independent.append((n,via,tr))
        candidates.append([n,round(v.x,3),round(v.y,3),why,possible])
    values={'count':len(info),'passives':sum(b['basis']=='0402' for b in info),
            'front_gap':min(pairs.values()),'closest_pair':list(min(pairs,key=pairs.get)),
            'front_to_edge':min(gaps.values()),'plug_to_front':min(pg.values()),
            'guide_to_rear':min(a.distance(metal) for a in drills[1:]),
            'port_to_rear':drills[0].distance(metal),'metal_to_gps':metal.distance(gps),
            'rear_to_edge':cap,'via_trial':tally,'conditional_vias':insulated,
            'spaced_subset':[v[0] for v in independent],'total_mm2':actual.area,
            'occupied_mm2':union_all(list(geom.values())).area,'max_height':max(k['height'] for k in info)}
    return dict(info=info,geom=geom,land=lands,physical=hard,holes=holes,plug=plug,values=values,
                actual=actual,extra=extras,vias=candidates)

if __name__=='__main__':
    import sys
    if '--debug' in sys.argv:
        for c in (False,True):layout(c,True)
        sys.exit()
    def clean(v):
        if isinstance(v,float):return round(v,5)
        if isinstance(v,dict):return {k:clean(n) for k,n in v.items()}
        if isinstance(v,(list,tuple)):return list(map(clean,v))
        return v
    scan=bottom_scan()
    output={'units':'mm','pcb_radius':R,'flat_y':F,'rear_clip_y':BY,'clip_outline':lip,
            'first_rear_only':next(q for q in scan if q['best_gap']>=0),'scan':scan}
    with (D/'coin-placement.csv').open('w') as f:
        writer=csv.writer(f)
        writer.writerow(['trial','face','feature','group','x_mm','y_mm','width_mm','depth_mm','height_mm','basis'])
        for name in ['MAX','ZOE']:
            a=layout(name=='ZOE')
            print(name,clean(a['values']))
            output[name]={k:a[k] for k in ('values','info','holes','vias')}
            for idx in a['info']:writer.writerow([name,'front',*idx.values()])
            writer.writerows([[name,'back','MY-2032-12','retainer',0,BY,24.1,15.22,3.6,'unloaded nominal'],
                              [name,'back','LIR2032H','cell',0,BY,20,20,3.4,'max size, seat assumed']])
    print(output['first_rear_only'])
    (D/'coin-fit.json').write_text(json.dumps(clean(output),indent=2)+'\n')
