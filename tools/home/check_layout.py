"""Inspect the saved station board in read-only mode with KiCad 10's bundled Python.

Run after check_home.py. Produces a review placement CSV (top-left origin,
Y down) and quantitative trace, USB, via and mechanical handoff evidence.
The CSV is a coordinate reference, not a JLC machine program.
"""
from pathlib import Path
from collections import defaultdict
from hashlib import sha256
import csv
import sys
import gc
import json
import math
import os
import subprocess
import tempfile
import pcbnew as pcb

gc.disable()  # keep the SWIG owners live while iterating their children
repo = Path(os.environ.get('ROGI_LAYOUT_ROOT', Path(__file__).resolve().parents[2])).resolve()
out = repo / 'docs/home'
mech = repo / 'mechanical/home'
path = repo / 'hardware/home/rogi-home.kicad_pcb'
board = pcb.LoadBoard(str(path))
assert board.GetCopperLayerCount() == 4
assert board.GetTitleBlock().GetRevision() == 'G'
parts = {f.GetReference(): f for f in board.GetFootprints()}
physical = json.loads((out / 'sheets/validation.json').read_text())['fitted']
pose = json.loads((mech / 'interfaces.json').read_text())
assert set(parts) - set(physical) == {'H1','H2','H3','H4','J2', *pose['debug_pcb']}
assert len(physical) == 84 and len(parts) == 101 and set(physical) <= set(parts)
for ref,net in [('C25','/VBUS'),('C26','+3V3')]:
    assert {p.GetNumber():p.GetNetname() for p in parts[ref].Pads()}=={'1':net,'2':'GND'},ref
    assert parts[ref].GetValue()==physical[ref]['value']=='100n'
for ref in ['R12','R13']:
    assert parts[ref].GetValue()==physical[ref]['value']=='27k'
    assert physical[ref]['LCSC']==physical['R20']['LCSC']
assert tuple(pose['pcb']) == (38, 54, 1.6)
assert math.isclose(pcb.ToMM(board.GetDesignSettings().GetBoardThickness()), 1.6)

def pt(q):
    return tuple(round(x - 100, 5) for x in pcb.ToMM(q))

def loc(ref):
    return pt(parts[ref].GetPosition())

def check(x, y):
    assert math.dist(x,y) < .0001, (x,y)

for i, xy in enumerate(pose['clamp_centers'], 1):
    check(loc('H'+str(i)), xy)
check(loc('J1'), pose['usb_center_pcb'])
check(loc('U1'), pose['module_center_pcb'])
for key, ref in [('swd_center_pcb','J2'), ('rx_led_center_pcb','D1'), ('tx_led_center_pcb','D3'),
                 ('j3_solar_center_pcb','J3'), ('j4_battery_center_pcb','J4')]:
    check(loc(ref), pose[key])
for key, ref in [('j5_exp_center_pcb','J5'),
                 ('sht40_center_pcb','U11'), ('lps22_center_pcb','U12')]:
    check(loc(ref), pose[key])
assert abs(parts['U1'].GetOrientationDegrees()) == 90
assert parts['J2'].GetOrientationDegrees()==pose['swd_rotation_deg']
pins=['GND','UART_TX','UART_RX','+3V3','GND','SCL','SDA','+3V3','GND','SYS_RAW','PACK','VIN_CHG']
for ref in set(parts)-set(physical):
    assert parts[ref].IsExcludedFromBOM() and parts[ref].IsExcludedFromPosFiles(),ref
    if ref=='J2':continue
    pad,=parts[ref].Pads()
    assert pad.GetAttribute()==pcb.PAD_ATTRIB_PTH and all(pad.IsOnLayer(l) for l in (pcb.F_Mask,pcb.B_Mask))
    if ref.startswith('TP'):
        i=int(ref[2:])
        check(loc(ref),pose['debug_pcb'][ref])
        if (i-1)%4:assert abs(math.dist(loc(ref),loc('TP'+str(i-1)))-2.54)<.0001
        assert pad.GetNetname().split('/')[-1]==pins[i-1]
        assert pcb.ToMM(pad.GetDrillSize().x)==1 and pcb.ToMM(pad.GetSize().x)==1.8
    else:
        assert pad.GetNetname()=='GND'
        assert pcb.ToMM(pad.GetDrillSize().x)==3 and pcb.ToMM(pad.GetSize().x)==6
with tempfile.TemporaryDirectory() as tmp:
    pos = Path(tmp)/'assembly.csv'
    subprocess.run(['kicad-cli','pcb','export','pos','--format','csv','--units','mm',
                    '--side','front','--exclude-dnp','-o',str(pos),str(path)], check=True)
    rows = list(csv.DictReader(pos.open()))
    assert len(rows) == len(physical) and {r['Ref'] for r in rows} == set(physical)
    for r in rows:
        check(loc(r['Ref']), [float(r['PosX'])-100, -float(r['PosY'])-100])
        assert r['Side'] == 'top'
        assert abs((float(r['Rot'])-parts[r['Ref']].GetOrientationDegrees()+180)%360-180)<.0001
with (out/'placement.csv').open('w', newline='') as fh:
    wr=csv.writer(fh,lineterminator='\n')
    wr.writerow(['reference','value','x_mm_from_left','y_mm_from_top','angle_deg','fitted','footprint'])
    for ref, f in sorted(parts.items(), key=lambda t:(t[0].rstrip('0123456789'),int(t[0].lstrip('ABCDEFGHIJKLMNOPQRSTUVWXYZ')))):
        if ref in physical:
            assert len(f.Models()) > 0
            assert f.GetFPID().GetLibItemName() == physical[ref]['footprint'].split(':')[-1]
        wr.writerow([ref,f.GetValue(),*loc(ref),f.GetOrientationDegrees(),int(ref in physical),f.GetFPID().GetLibItemName()])
pads=[]
for ref,f in parts.items():
    for p in f.Pads():
        if not p.GetNumber() or not p.IsOnLayer(pcb.F_Cu) or p.IsOnLayer(pcb.B_Cu):
            continue
        x,y=pt(p.GetPosition())
        dx,dy=pcb.ToMM(p.GetSize())
        if round(p.GetOrientationDegrees())%180:
            dx,dy=dy,dx
        pads.append((x,y,dx/2,dy/2,ref+'.'+p.GetNumber()))
traces=defaultdict(list)
vias=[]
for tr in board.GetTracks():
    name=tr.GetNetname()
    if tr.GetClass()=='PCB_VIA':
        assert pcb.ToMM(tr.GetDrill()) == .3 and pcb.ToMM(tr.GetWidth(pcb.F_Cu)) == .6
        vias.append((name,*pt(tr.GetPosition())))
    else:
        a,b=pt(tr.GetStart()),pt(tr.GetEnd())
        traces[name].append((tr.GetLayer(),a,b,pcb.ToMM(tr.GetWidth()),tr.IsLocked()))
assert all(seg[0] in (pcb.F_Cu,pcb.B_Cu) for ls in traces.values() for seg in ls)
assert all(z.IsFilled() for z in board.Zones() if not z.GetIsRuleArea())
# Check the four intentional filled/capped ground bores by position, size, pad and net.
# No other drill may be inside any SMD pad envelope. Include the four in all
# other pad clearances, including their distances to the QFN perimeter lands.
ep,=[p for p in parts['U5'].Pads() if p.GetNumber()=='17']
assert ep.GetNetname()=='GND'
check(pt(ep.GetPosition()), (15.45,26.13))
check(pcb.ToMM(ep.GetSize()),(1.70,1.70))
thermal={(round(15.45+i,5),round(26.13+j,5)) for i in (-.50,.50) for j in (-.50,.50)}
in_pad=[(x,y) for n,x,y in vias if n=='GND' and (x,y) in thermal]
assert len(in_pad)==4 and set(in_pad)==thermal,in_pad
gap,near=min((math.hypot(max(0,abs(x-u)-w),max(0,abs(y-v)-h))-.15,ref)
             for n,x,y in vias for u,v,w,h,ref in pads
             if not (ref=='U5.17' and n=='GND' and (x,y) in thermal))
assert gap>=.20-1.e-5, (gap,near)
usb={}
usb_ties={}
for name in ['/Radio/USB_DM','/Radio/USB_DP']:
    main=[seg for seg in traces[name] if max(seg[1][1],seg[2][1])<=47.205]
    assert main and all(l==pcb.F_Cu and lock and w==.16 for l,a,b,w,lock in main),main
    usb[name]=round(sum(math.dist(a,b) for _,a,b,_,_ in main),5)
    usb_ties[name]=dict(planar_mm=round(sum(math.dist(a,b) for _,a,b,_,_ in traces[name]
                                           if max(a[1],b[1])>47.205),5),
                        via_barrels=sum(n==name for n,x,y in vias))
assert len(set(usb.values()))==1
def wire_length(n):
    return round(sum(math.dist(a,b) for _,a,b,_,_ in traces[n]),4)
def return_via(n,x,y):
    return min(math.hypot(x-u,y-v) for net,u,v in vias if net=='GND')
returns=sorted((round(return_via(n,x,y),3),n,x,y) for n,x,y in vias if n!='GND')
# Copper resistance at 20 C, 35 um. Only count the force legs to the input cap.
feed=[(a,b,w) for l,a,b,w,_ in traces['/Power/VIN_CHG'] if w>=.3]
length=sum(math.dist(a,b) for a,b,w in feed)
r=.01724/.035*sum(math.dist(a,b)/w for a,b,w in feed)/1000
report=dict(revision='G',board_sha256=sha256(path.read_bytes()).hexdigest(),fitted=len(physical),
            positions=len(parts),copper_layers=board.GetCopperLayerCount(),tracks=sum(map(len,traces.values())),
            vias=len(vias),ground_vias=sum(n=='GND' for n,x,y in vias),via_drill_mm=.30,via_land_mm=.60,
            filled_capped_vias_required={'U5.17':sorted(in_pad)},
            closest_drill_to_smd_pad_bounds_mm=round(gap,4),closest_pad=near,
            clearance_excludes='Only the four U5.17 GND vias against their own exposed pad',
            usb_connector_ties=usb_ties,
            main_usb_length_mm=usb,switched_nets_mm={n:wire_length(n) for n in ['/Power/LX1','/Power/LX2','/Field/LOG_SCK']},
            non_ground_vias=len(returns),gnd_via_within_2mm=sum(r[0]<=2 for r in returns),
            most_distant_gnd_via_mm=returns[-1],mux_to_charger_trace_mm=round(length,3),
            mux_to_charger_trace_mohms_20C=round(1000*r,3),drop_mV_at_869mA=round(869*r,3))
# Sample actual filled L2 copper underneath each critical top trace. Exclude
# the connector rollover and the via launches from the main USB check.
ground,=[z for z in board.Zones() if not z.GetIsRuleArea() and z.GetLayer()==pcb.In1_Cu]
assert ground.GetNetname()=='GND'
# KiCad can fracture a polygon by walking a zero-width bridge to and from a
# hole. Count only unpaired boundary segments when estimating the margin.
def boundaries(zone):
    polys=zone.GetFilledPolysList(pcb.In1_Cu)
    edges=set()
    for i in range(polys.OutlineCount()):
        rings=[polys.COutline(i),*[polys.CHole(i,j) for j in range(polys.HoleCount(i))]]
        for ring in rings:
            verts=[pt(ring.CPoint(j)) for j in range(ring.PointCount())]
            for a,b in zip(verts,verts[1:]+verts[:1]):
                if a!=b:
                    key=(a,b) if a<b else (b,a)
                    if key in edges:edges.remove(key)
                    else:edges.add(key)
    return sorted(edges)
def projected_distance(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]
    t=max(0.,min(1.,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy)))
    return math.hypot(p[0]-(a[0]+t*dx),p[1]-(a[1]+t*dy))
def line_gap(a,b,edges):
    # Distance from centerline to fill perimeter. A crossing gives zero.
    x1,x2=sorted((a[0],b[0]));y1,y2=sorted((a[1],b[1]))
    gap=math.inf
    def side(p,q,r):
        return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    for c,d in edges:
        if c[0]>=x2+gap or d[0]<=x1-gap or min(c[1],d[1])>=y2+gap or max(c[1],d[1])<=y1-gap:continue
        if side(a,b,c)*side(a,b,d)<0 and side(c,d,a)*side(c,d,b)<0:return 0.
        gap=min(gap,projected_distance(a,c,d),projected_distance(b,c,d),
                projected_distance(c,a,b),projected_distance(d,a,b))
        if gap==0:return gap
    return gap
edges=boundaries(ground)
assert edges
report['L2_reference']={}
for n in [*usb,'/Power/LX1','/Power/LX2','/Radio/SWDIO','/Radio/SWCLK',
          *[f'/Field/LOG_{k}' for k in ('CS_N','SCK','MOSI','MISO')]]:
    misses=[]
    margin=math.inf
    count=0
    for layer,a,b,w,locked in traces[n]:
        if n in usb and max(a[1],b[1])>47.205:continue
        assert layer==pcb.F_Cu and locked,(n,layer,a,b,locked)
        margin=min(margin,line_gap(a,b,edges)-w/2)
        steps=math.ceil(math.dist(a,b)/.025)
        for i in range(steps+1):
            q=pcb.VECTOR2I(*[pcb.FromMM(100+x+(y-x)*i/steps) for x,y in zip(a,b)])
            count+=1
            if not ground.HitTestFilledArea(pcb.In1_Cu,q):misses.append(pt(q))
    report['L2_reference'][n]=dict(centerline_samples=count,off_ground_fill=len(misses),
                                  trace_edge_to_fill_boundary_mm=round(margin,5))
    if misses or margin<0:
        print(n,'edge margin',round(margin,5),'mm, missed XY',misses,file=sys.stderr)
assert all(d['centerline_samples'] and not d['off_ground_fill'] for d in report['L2_reference'].values()),report['L2_reference']
(out/'layout.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
