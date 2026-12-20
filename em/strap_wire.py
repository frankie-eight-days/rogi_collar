"""Wire concept only. No feed cable, antenna tuning, PCB routing or insulation model."""
import json, math
from pathlib import Path
import solve
from math import sin, cos, hypot

FEED=(-3.5,-12.45)
def permitted(x,y):
    u,v=solve.local(x,y)
    return (hypot(x,y)<=14.35 and y>=-13.25 and v<=14.05
            and hypot(x-6.1,y-3.55)>=6.90 and hypot(x-8,y+6.7)>.65
            and (v<=8.25 or abs(u)>=2.5))

def geometry(length=82.,radius=0.,pitch=1.8,step=2.,wire_r=.125):
    # Preserve the existing can and GPS surrogate but restore return area.
    orig=solve.model()
    edges=[(1,1,(*FEED,-.8),(*FEED,0),.090),orig[1]]
    edges.extend(e for e in orig if e[0] in (4,6))
    origin=(*FEED,-.8)
    grid=[]
    assert abs(19.8/pitch-round(19.8/pitch))<1e-7
    for i in range(-18,19):
        for j in range(-3,26):
            x,y=FEED[0]+i*pitch,FEED[1]+j*pitch
            for dx,dy in ((0,pitch),(pitch,0)):
                if not all(permitted(x+a*dx,y+a*dy) for a in (0,.25,.5,.75,1)):continue
                a,b=(round(x,6),round(y,6),-.8),(round(x+dx,6),round(y+dy,6),-.8)
                grid.append((a,b))
    connected={origin}
    while True:
        prev=len(connected)
        for a,b in grid:
            if a in connected or b in connected:connected.update([a,b])
        if len(connected)==prev:break
    assert (-3.5,7.35,-.8) in connected
    edges.extend((5,1,a,b,pitch/(4*math.pi)) for a,b in grid if a in connected)
    # First 4 mm leave the flat. Then follow a tangent or an illustrative strap arc.
    def point(t):
        if not radius or t<=4:return (FEED[0],FEED[1]-t,0.)
        angle=(t-4)/radius
        return FEED[0],FEED[1]-4-radius*sin(angle),radius*(cos(angle)-1)
    n=round(length/step)
    edges.extend((3,1,point(length*i/n),point(length*(i+1)/n),wire_r) for i in range(n))
    return edges

def run():
    rows=[]
    for name,opts,sep in [('straight',{},None),('curve45',{'radius':45},None),
                          ('plane2',{},2.),('plane8',{},8.),('finer',{'pitch':1.32,'step':1.5},None)]:
        for length in (65,75,82,90,95,100,105,110,115,120):
            edges=geometry(length,**opts)
            for f in ([902,915,928] if length in (82,100,105) else [915]):
                s=solve.record(solve.solve(edges,f,sep))
                rows.append(dict(case=name,wire_mm=length,MHz=f,**s))
                if f==915: print(name, length,*(round(v,2) for v in s['z_ohm'][0]),
                        round(s['s11_db'],2),round(s['max_singular_value'],5),flush=True)
    Path(__file__).with_name('strap_wire.json').write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__':run()
