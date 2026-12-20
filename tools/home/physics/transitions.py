"""Screen L1/L4 transitions using the saved Rogi Home Rev G KiCad plots.

Run from project root with Python 3, NumPy, Pillow, rsvg-convert and C++17.
Usage: python3 transitions.py path/to/board.json result.csv [pixels_per_mm]
The JSON must be the board-local export that generated docs/home/layout.html.

For every via except GND and +3V3, find the closest actual +3V3/GND
capacitor by center distance. Separately minimize summed horizontal copper
path length from the two terminals of ONE such capacitor to the two inner
plane neighborhoods at that via. Each leg follows connected front copper,
crosses one matching round plated barrel at its drill rim, then follows
the appropriate filled inner plane to the annulus 0.42-0.65 mm from the
signal via. Include matching through-hole pads as launches, omit connector
shield slots. The route always uses the same rim pixel on both sides.
An 8-neighbor Dijkstra walk blocks diagonal corner-cutting and takes
unit/diagonal steps of 1 and sqrt(2) respectively, in units of one grid pitch.
This geometric metric omits vertical travel, package paths, distributed
effects, parasitics and current spreading. It is neither a field solution
nor a claim that all return current takes one capacitor path.
"""
from pathlib import Path
from ctypes import CDLL,c_void_p
import tempfile,os
import io,subprocess,json,csv,sys,math
import numpy as np
from PIL import Image
wd=Path(__file__).resolve().parent
b=json.loads(Path(sys.argv[1]).read_text())
text=Path('docs/home/layout.html').read_text()
assert b['sha'][:12] in text
q=int(sys.argv[3]) if len(sys.argv)>3 else 50
assert 25<=q<=120
nx=38*q;ny=54*q
def bits(n):
    s=text.index(f'<g id="{n}">')
    t=text.index('<g id=',s+5)
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 38 54" width="{nx}" height="{ny}">'+text[s:t]+'</svg>'
    png=subprocess.check_output(['rsvg-convert'],input=svg.encode())
    im=np.array(Image.open(io.BytesIO(png)).convert('RGB'))
    k,thr={'FCu':(0,134),'In1Cu':(1,115),'In2Cu':(2,146)}[n]
    return (im[:,:,k]>thr).astype('uint8')
F,G,P=[bits(n) for n in ['FCu','In1Cu','In2Cu']]
print('Coverage %',*[round(100*a.mean(),2) for a in [F,G,P]])
with tempfile.TemporaryDirectory() as temp:
    so=Path(temp)/'walk.so'
    subprocess.run([os.environ.get('CXX','c++'),'-O3','-std=c++17','-fPIC','-shared',
                    str(wd/'walk.cpp'),'-o',str(so)],check=True)
    lib=CDLL(str(so))
    lib.walk.restype=None
def walk(mask,seeds,cost=None,ids=None):
    seeds=np.ascontiguousarray(seeds,np.int32)
    cost=np.zeros(len(seeds),np.float32) if cost is None else np.ascontiguousarray(cost,np.float32)
    ids=np.full(len(seeds),0,np.int32) if ids is None else np.ascontiguousarray(ids,np.int32)
    dist=np.empty(nx*ny,np.float32)
    idx=np.empty(nx*ny,np.int32)
    assert seeds.min()>=0 and seeds.max()<nx*ny and len(cost)==len(seeds)==len(ids)
    ptr=lambda a:c_void_p(a.ctypes.data)
    lib.walk(nx,ny,ptr(mask),ptr(dist),ptr(idx),len(seeds),ptr(seeds),ptr(cost),ptr(ids))
    return dist,idx
def disk(xy,dlo,dhi):
    x,y=np.array(xy)*q
    xx,yy=np.meshgrid(np.arange(int(x-dhi*q),int(x+dhi*q)+1),np.arange(int(y-dhi*q),int(y+dhi*q)+1))
    d=np.hypot(xx+.5-x,yy+.5-y)
    return (yy*nx+xx)[(d>=dlo*q)&(d<=dhi*q)&(xx>=0)&(xx<nx)&(yy>=0)&(yy<ny)]
planes=['GND','+3V3']
caps=[p['ref']for p in b['pads'] if p['ref'].startswith('C') and p['net']=='+3V3']
pads={(p['ref'],p['net']):p for p in b['pads']}
vias=[v for v in b['vias'] if v['net']not in planes]
launches=[]
for v in b['vias']:
    if v['net'] in planes:launches.append((v['net'],v['at'],disk(v['at'],.15,.15+1.6/q)))
for p in b['pads']:
    if p['net'] in planes and p['drill'][0]:
        if p['pin']=='SH':continue
        r=p['drill'][0]/2
        launches.append((p['net'],p['at'],disk(p['at'],r,r+1.6/q)))
def solve(r,n):
    p=pads[r,n]
    x,y=p['at']
    fd,_=walk(F,[int(y*q)*nx+int(x*q)])
    seeds=[];costs=[];ids=[]
    for j,(net,at,nodes) in enumerate(launches):
        if n!=net:continue
        m=np.isfinite(fd[nodes]);nodes=nodes[m]
        seeds.extend(nodes);costs.extend(fd[nodes]);ids.extend([j]*len(nodes))
    assert seeds,p
    pd,s=walk(G if n=='GND' else P,seeds,costs,ids)
    result=[]
    for v in vias:
        points=disk(v['at'],.42,.65)
        i=points[np.argmin(pd[points])]
        assert np.isfinite(pd[i]),(v,r,n)
        j=s[i]
        result.append((round(float(pd[i])/q,4),launches[j][1]))
    return result
sol={r:{n:solve(r,n)for n in planes}for r in caps}
assert len(caps)==10 and len(vias)==63
rows=[]
for i,v in enumerate(vias):
    at=v['at']
    def test(r):
        g,s=sol[r]['GND'][i]
        p,t=sol[r]['+3V3'][i]
        return g+p,r,s,t,g,p
    d,r,s,t,g,p=min(test(r)for r in caps)
    nearest,ref=min((math.dist(at,np.mean([pads[c,n]['at']for n in planes],axis=0)),c)for c in caps)
    dist=lambda n:min(math.dist(at,v['at'])for v in b['vias']if v['net']==n)
    n=v['net']
    layers={t['layer']for t in b['tracks']if t['net']==n and min(math.dist(t[k],at)for k in ['a','b'])<.03}
    assert layers=={'F.Cu','B.Cu'}
    rows.append([n,*at,round(dist('GND'),2),round(dist('+3V3'),2),ref,round(nearest,2),r,*s,*t,round(g,2),round(p,2),round(d,2)])
with Path(sys.argv[2]).open('w')as f:
    cw=csv.writer(f,lineterminator='\n')
    cw.writerow(('net','x_mm','y_mm','nearest_gnd_via_mm','nearest_3v3_via_mm','nearest_cap','distance_to_body_center_mm','shortest_combined_cap','gnd_launch_x','gnd_launch_y','3v3_launch_x','3v3_launch_y','ground_xy_mm','pwr_xy_mm','sum_xy_mm'))
    cw.writerows(sorted(rows,key=lambda r:-r[-1]))
