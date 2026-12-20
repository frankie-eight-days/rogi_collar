"""Run with KiCad's bundled Python. Audit Rev C switch loops and potential via-in-pad.
Screens actual via drills against component copper bounding rectangles. Conservative at round corners.
"""
import pcbnew as k
from pathlib import Path
import json, hashlib, math
from collections import defaultdict
root=Path(__file__).resolve().parents[1]
pcb=root/'hardware/collar/rogi-collar.kicad_pcb'
b=k.LoadBoard(str(pcb))
def xy(q):return [round(k.ToMM(v)-100,6) for v in [q.x,q.y]]
pads={}
for f in b.GetFootprints():
    for a in f.Pads():
        if a.GetNumber() and (a.IsOnLayer(k.F_Cu) or a.IsOnLayer(k.B_Cu)):
            pads.setdefault(f.GetReference()+'.'+a.GetNumber(),[]).append(a)
vias=[]; hits=[]; tr=defaultdict(list)
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        x,y=xy(t.GetPosition())
        drill=k.ToMM(t.GetDrillValue())
        vias.append((x,y,t.GetNetname()))
        for name,items in pads.items():
            for a in items:
                z=a.GetBoundingBox()
                dx=max(k.ToMM(z.GetLeft())-100-x,x+100-k.ToMM(z.GetRight()),0.)
                dy=max(k.ToMM(z.GetTop())-100-y,y+100-k.ToMM(z.GetBottom()),0.)
                if math.hypot(dx,dy)<drill/2-1e-6:
                    hits.append([name,x,y,drill,t.GetNetname()])
    else:
        tr[t.GetNetname()].append([*xy(t.GetStart()),*xy(t.GetEnd()),k.ToMM(t.GetWidth()),t.GetLayer(),t.IsLocked()])
routes={}
for name in ['LX1','LX2','CFG2','CFG3']:
    net='Net-(U202-'+name+')'
    segments=tr[net]
    assert segments and all(s[-1] and s[-2]==k.F_Cu for s in segments)
    assert not any(v[-1]==net for v in vias)
    routes[name]=dict(mm=round(sum(math.dist(s[:2],s[2:4]) for s in segments),4),tracks=segments)
d=dict(pcb_sha256=hashlib.sha256(pcb.read_bytes()).hexdigest(),segments=sum(map(len,tr.values())),via_count=len(vias),
       hole_land_screen=sorted(hits),switch_and_strap_routes=routes)
(pcb.parent/'verification/power-layout.json').write_text(json.dumps(d,indent=2)+'\n')
print(d['segments'],len(vias),len(hits),sorted(i[0] for i in hits),{k:a['mm'] for k,a in routes.items()})
