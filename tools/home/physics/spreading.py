"""Compare U5-to-L2 conduction using the saved top copper, via locations and L2 fill.

Run with the F checkout root and the F and G board.json exports. The local coupon
holds L2 at a fixed temperature. This tests the effect of the vias in isolation.
It does not predict package, solder, enclosure, airflow or junction temperature.
"""
from pathlib import Path
from io import BytesIO
import json, csv, subprocess, sys
import numpy as np
from PIL import Image
from scipy.ndimage import label
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from matplotlib import pyplot as plt
from matplotlib.patches import Circle, Rectangle

out=Path('docs/home/physics')
cx,cy=15.45,26.13
width=8.
def copper(text,layer,q):
    a=text.index(f'<g id="{layer}">')
    b=text.index('<g id=',a+6)
    n=int(q*width)
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{n}" height="{n}" viewBox="{cx-width/2} {cy-width/2} {width} {width}">'+text[a:b]+'</svg>'
    raw=subprocess.check_output(['rsvg-convert'],input=svg.encode())
    k,thr={'FCu':(0,134),'In1Cu':(1,115)}[layer]
    return np.asarray(Image.open(BytesIO(raw)).convert('RGB'))[:,:,k]>thr

def solve(board,text,q,plating):
    h=.0994e-3
    kcu=385.
    top=copper(text,'FCu',q)
    plane=copper(text,'In1Cu',q)
    n=len(top)
    Y,X=np.indices(top.shape)
    x=(X+.5)/q-width/2
    y=(Y+.5)/q-width/2
    holes=[]
    for v in board['vias']:
        a,b=np.subtract(v['at'],[cx,cy])
        if max(abs(a),abs(b))>width/2+.30:continue
        d=np.hypot(x-a,y-b)
        top[d<.15]=False
        if v['net']=='GND':holes.append((a,b,d))
    ids=label(top)[0]
    tag=ids[n//2,n//2]
    assert tag
    area=ids==tag
    ep=(abs(x)<.85)&(abs(y)<.85)&area
    # Sheet conductance for square cells. Interface to an ideal L2 through
    # dielectric where it exists, plus discrete plated barrels reaching L2.
    g=385.*35e-6
    sink=.30*(.001/q)**2/h*(plane & area)
    through=0
    for a,b,d in holes:
        ring=(d>=.15)&(d<.225)&area
        if not ring.any():continue
        assert not np.any((d>=.15)&(d<.225)&top&~area)
        # 0.30 mm finished bore, assumed plating outside the bore.
        barrel=kcu*np.pi*((.15e-3+plating*1e-6)**2-(.15e-3)**2)/h
        sink[ring]+=barrel/ring.sum()
        through+=1
    ind=np.full_like(ids,-1)
    ind[area]=np.arange(area.sum())
    a,b=[],[]
    for axis in [0,1]:
        lo=ind.take(range(n-1),axis=axis)
        hi=ind.take(range(1,n),axis=axis)
        ok=(lo>=0)&(hi>=0)
        a.extend([lo[ok],hi[ok]])
        b.extend([hi[ok],lo[ok]])
    a,b=map(np.concatenate,(a,b))
    nodes=ind[area]
    mat=coo_matrix((np.r_[-g*np.ones(len(a)),np.bincount(a,minlength=len(nodes))*g+sink[area]],(np.r_[a,nodes],np.r_[b,nodes]))).tocsr()
    # Isothermal heat source on exposed copper. Normalize to 1 W deposited.
    temp=ep[area].astype(float)
    free=~ep[area]
    temp[free]=spsolve(mat[free,:][:,free],-(mat@temp)[free])
    watts=sum((mat@temp)[~free])
    assert np.max(abs((mat@temp)[free]))<1e-9
    assert abs(watts-temp@sink[area])<1e-8
    z=np.full_like(x,np.nan)
    z[area]=temp/watts
    return z,through,[(a,b) for a,b,_ in holes],1/watts

records=[];plots=[]
for rev,root,src in [('F',Path(sys.argv[1]),sys.argv[2]),('G',Path('.'),sys.argv[3])]:
    data=json.loads(Path(src).read_text())
    text=(root/'docs/home/layout.html').read_text()
    assert data['sha']==json.loads((root/'docs/home/layout.json').read_text())['board_sha256']
    assert data['sha'][:12] in text
    pad,=[p for p in data['pads'] if p['ref']=='U5' and p['pin']=='17']
    assert pad['at']==[cx,cy] and pad['size']==[1.7,1.7]
    for q,um in [(25,20),(50,15),(50,25),(50,20),(80,20)]:
        z,count,holes,r=solve(data,text,q,um)
        records.append([rev,data['sha'],1000/q,um,count,round(r,5)])
        print(rev,1000/q,um,count,round(r,3),flush=True)
        if q==80:plots.append((rev,z,holes,r))
with (out/'spreading.csv').open('w') as f:
    c=csv.writer(f,lineterminator='\n')
    c.writerow(['rev','pcb_sha256','grid_um','barrel_plating_um','connected_barrels_in_crop','local_K_per_W'])
    c.writerows(records)
ink='#112f3b';gray='#425963';teal='#00716e'
fig=plt.figure(figsize=(13,7.85),facecolor='#fbfbf9')
fig.text(.045,.934,'ROGI HOME     /     REV F + G                           U5    /    LOCAL HEAT FLOW',size=10,color=teal,weight='bold')
fig.text(.045,.859,'Thermal vias shorten the path from the charger to L2',size=22,color=ink,weight='bold')
fig.text(.045,.805,'One watt enters the exposed pad. The ground plane stays at a fixed temperature in both simulations.',size=13,color=gray)
for j,(rev,z,holes,r) in enumerate(plots):
    ax=fig.add_axes([.045+j*.411,.147,.389,.566],facecolor='#e3ecea')
    im=ax.imshow(z,cmap='inferno',vmin=0,vmax=plots[0][-1],extent=[-4,4,4,-4],interpolation='nearest')
    ax.add_patch(Rectangle((-.85,-.85),1.7,1.7,edgecolor='white',facecolor='none',lw=1.5))
    for a,b in holes:ax.add_patch(Circle((a,b),.15,facecolor='white',edgecolor='#56747a',lw=.65))
    ax.set_title(f'Rev {rev}     /     {r:.2f} K/W to the ideal plane',fontsize=13,loc='left',color=ink,fontweight='bold',pad=11)
    ax.tick_params(colors=gray,labelsize=9)
    for edge in ax.spines.values():edge.set_color('#a7b9bd')
    ax.set_xlabel('Offset from pad center (mm)',color=gray,fontsize=10)
cb=fig.colorbar(im,cax=fig.add_axes([.881,.168,.014,.527]))
cb.set_label('Copper temperature rise above L2 (K)',color=ink,fontsize=11)
fig.text(.045,.034,'Top ground copper only     /     12.5 µm grid     /     20 µm assumed barrel plating     /     Package and enclosure heating excluded',size=10,color=gray)
fig.savefig(out/'spreading.png',dpi=165)
