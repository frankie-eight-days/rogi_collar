"""Inspect the saved station board in read-only mode with KiCad 10's bundled Python.

Run after check_home.py. Produces a review placement CSV (top-left origin,
Y down) and quantitative trace, USB, via and mechanical handoff evidence.
The CSV is a coordinate reference, not a JLC machine program.
"""
from pathlib import Path
from collections import defaultdict
from hashlib import sha256
import csv
import gc
import json
import math
import subprocess
import tempfile
import pcbnew as pcb

gc.disable()  # keep the SWIG owners live while iterating their children
repo = Path(__file__).resolve().parents[2]
out = repo / 'docs/home'
mech = repo / 'mechanical/home'
path = repo / 'hardware/home/rogi-home.kicad_pcb'
board = pcb.LoadBoard(str(path))
assert board.GetCopperLayerCount() == 4
assert board.GetTitleBlock().GetRevision() == 'F'
parts = {f.GetReference(): f for f in board.GetFootprints()}
physical = json.loads((out / 'sheets/validation.json').read_text())['fitted']
pose = json.loads((mech / 'interfaces.json').read_text())
assert set(parts) - set(physical) == {'H1','H2','H3','H4','J2', *pose['debug_pcb']}
assert len(physical) == 82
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
# Bounding rectangles are conservative at rounded pad corners. Use the bore radius.
gap,near=min((math.hypot(max(0,abs(x-u)-w),max(0,abs(y-v)-h))-.15,ref)
             for _,x,y in vias for u,v,w,h,ref in pads)
assert gap>.1, (gap,near)
usb={}
for name in ['/Radio/USB_DM','/Radio/USB_DP']:
    legs=[(a,b) for layer,a,b,w,lock in traces[name]
          if layer==pcb.F_Cu and max(a[1],b[1])<=47.205 and lock and w==.16]
    assert len(legs)==9
    usb[name]=round(sum(math.dist(a,b) for a,b in legs),5)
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
report=dict(revision='F',board_sha256=sha256(path.read_bytes()).hexdigest(),fitted=len(physical),
            positions=len(parts),copper_layers=board.GetCopperLayerCount(),tracks=sum(map(len,traces.values())),
            vias=len(vias),ground_vias=sum(n=='GND' for n,x,y in vias),via_drill_mm=.30,via_land_mm=.60,
            closest_drill_to_smd_pad_bounds_mm=round(gap,4),closest_pad=near,
            main_usb_length_mm=usb,switched_nets_mm={n:wire_length(n) for n in ['/Power/LX1','/Power/LX2','/Field/LOG_SCK']},
            non_ground_vias=len(returns),gnd_via_within_2mm=sum(r[0]<=2 for r in returns),
            most_distant_gnd_via_mm=returns[-1],mux_to_charger_trace_mm=round(length,3),
            mux_to_charger_trace_mohms_20C=round(1000*r,3),drop_mV_at_869mA=round(869*r,3))
# Sample actual filled L2 copper underneath each critical top trace. Exclude
# the connector rollover and the via launches from the main USB check.
ground,=[z for z in board.Zones() if not z.GetIsRuleArea() and z.GetLayer()==pcb.In1_Cu]
assert ground.GetNetname()=='GND'
report['L2_reference']={}
for n in [*usb,'/Power/LX1','/Power/LX2',*[f'/Field/LOG_{k}' for k in ('CS_N','SCK','MOSI','MISO')]]:
    misses=0
    count=0
    for layer,a,b,w,locked in traces[n]:
        if n in usb and max(a[1],b[1])>47.205:continue
        assert layer==pcb.F_Cu and locked
        steps=math.ceil(math.dist(a,b)/.025)
        for i in range(steps+1):
            q=pcb.VECTOR2I(*[pcb.FromMM(100+x+(y-x)*i/steps) for x,y in zip(a,b)])
            count+=1
            misses+=int(not ground.HitTestFilledArea(pcb.In1_Cu,q))
    report['L2_reference'][n]=dict(centerline_samples=count,off_ground_fill=misses)
    assert count and not misses, (n, count, misses)
(out/'layout.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
