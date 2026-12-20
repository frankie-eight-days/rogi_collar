"""Run from repo root with board.json, destination PNG and optional layout.html.
Rasterize KiCad's final top copper and trace the shortest copper-only route
between pad centers. This constrains the geometry, not current distribution.
"""
import io, json, sys, subprocess
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Circle, Rectangle

data=json.loads(Path(sys.argv[1]).read_text())
dest=sys.argv[2]
s=Path(sys.argv[3] if len(sys.argv)>3 else 'docs/home/layout.html').read_text()
assert data['sha'][:12] in s
plot=s[s.index('<g id="FCu">'):s.index('<g id="BCu">')]
svg='<svg xmlns="http://www.w3.org/2000/svg" width="3800" height="5400" viewBox="0 0 38 54">'+plot+'</svg>'
png=subprocess.run(['rsvg-convert'],input=svg.encode(),capture_output=True,check=True).stdout
cu=np.array(Image.open(io.BytesIO(png)).getchannel('R'))>128
scale=100
pads={r['ref']+'.'+r['pin']:r['at'] for r in data['pads']}
def pt(a):
    return np.floor(np.array(a[::-1])*scale).astype(int)
def loc(a):
    return tuple(pt(a))
# Eight-neighbour raster graph with orthogonal and diagonal edge weights.
def paths(mask,o,start,ends):
    y,x=np.where(mask)
    ids=np.full(mask.shape,-1,dtype=int)
    rows=np.arange(len(x))
    ids[y,x]=rows
    edge=[]
    for dr,dc in [(1,0),(0,1),(1,1),(-1,1)]:
        ok=(y+dr>=0)&(y+dr<mask.shape[0])&(x+dc<mask.shape[1])
        v=ids[y[ok]+dr,x[ok]+dc]
        edge.append((rows[ok][v>=0],v[v>=0],np.full((v>=0).sum(),np.hypot(dr,dc)/scale)))
    u,v,w=(np.concatenate(a)for a in zip(*edge))
    graph=coo_matrix((w,(u,v)),shape=(len(x),len(x))).tocsr()
    def node(ref):
        i=ids[tuple(pt(pads[ref])-o)]
        assert i>=0
        return i
    D,parent=dijkstra(graph,directed=False,indices=node(start),return_predecessors=True)
    for ref in ends:
        j=node(ref)
        assert np.isfinite(D[j])
        route=[]
        print(start,ref,round(D[j],3),'mm')
        while j!=-9999:
            route.append(((x[j]+o[1]+.5)/scale,(y[j]+o[0]+.5)/scale))
            j=parent[j]
        yield np.asarray(route)
teal='#007774';ink='#132F3B';gray='#485F67';gold='#DE7C17';red='#BE421C'
fig=plt.figure(figsize=(14.4,8.6),facecolor='#F8F8F4')
def note(x,y,s,size=13,color=gray,w='normal'):
    fig.text(x,y,s,size=size,color=color,weight=w)
note(.048,.941,'ROGI    /    HOME REV G                                  POWER    /    COMPONENT SIDE',10,teal,'bold')
note(.048,.874,'Charger heat spreading and converter returns',24,ink,'bold')
note(.048,.82,'Teal marks top copper connected to the exposed pad. Outlined circles show drilled vias.',14)
for side,x0,x1,y0,y1,tag,title in [
    (.048,11,20,21,30,'U5.17','U5    /    Charger exposed pad'),
    (.525,24,33,20,29,'U6.8','U6    /    Capacitor return paths')]:
    note(side,.756,title,15,ink,'bold')
    ax=fig.add_axes([side,.223,.399,.49])
    mask=cu[y0*scale:y1*scale,x0*scale:x1*scale]
    o=pt([x0,y0])
    labels=ndimage.label(mask)[0]
    label=labels[tuple(pt(pads[tag])-o)]
    assert label
    g=labels==label
    ax.imshow(mask.astype(int)+g,extent=(x0,x1,y1,y0),interpolation='nearest',cmap=ListedColormap(['white','#BFCFD3',teal]))
    for v in data['vias']:
        x,y=v['at']
        if x0<x<x1 and y0<y<y1:
            ax.add_patch(Circle((x,y),.15,facecolor='white',edgecolor=ink,lw=.6))
    ax.tick_params(labelsize=9,colors=gray)
    for spine in ax.spines.values():spine.set_color('#C6D4D8')
    def labelat(x,y,n,c=ink,fc='white',fontsize=10):
        ax.text(x,y,n,ha='center',va='center',weight='bold',size=fontsize,color=c,bbox=dict(facecolor=fc,pad=1,edgecolor='none'))
    if tag=='U5.17':
        x,y=pads[tag]
        ax.add_patch(Rectangle((x-.85,y-.85),1.7,1.7,fill=False,edgecolor='#F6BC43',lw=2.2))
        labelat(x,y,'EP','white',teal,12)
        ep=[v['at'] for v in data['vias'] if v['net']=='GND' and max(abs(v['at'][0]-x),abs(v['at'][1]-y))<.85]
        assert len(ep)==4
        for a,b in ep:ax.add_patch(Circle((a,b),.22,fill=False,edgecolor='#F6BC43',lw=1.6))
        labelat(12.25,25.38,'IN')
        labelat(15.45,22.84,'SYS')
        labelat(15.5,29.36,'BAT')
        note(side,.148,'Four ground vias sit inside the charger thermal pad.',12,red,'bold')
        note(side,.108,'Specify a filled, planarized and copper-capped process.',12)
    else:
        routes=list(paths(g,o,tag,['C13.2','C14.2']))
        for route in routes:
            ax.plot(*route.T,color='#FFC452',lw=2.5)
        for k,n in [('L1.1','LX1'),('L1.2','LX2'),('C13.1','IN'),('C14.1','OUT')]:
            labelat(*pads[k],n,fontsize=8)
        labelat(27.85,24.52,'EP','white',teal)
        for k,n in [('C13.2','C13'),('C14.2','C14')]:
            x,y=pads[k]
            ax.add_patch(Circle((x,y),.09,color='#FFC452'))
            labelat(x+.49,y,n,'white',teal,9)
        dist=[np.linalg.norm(np.diff(path,axis=0),axis=1).sum() for path in routes]
        note(side,.148,f'Ground walks on top measure {dist[0]:.2f} and {dist[1]:.2f} mm.',12,teal,'bold')
        note(side,.108,'Ground on layer 2 provides parallel paths through vias.',12)
note(.048,.041,'KiCad F.Cu    /    Board coordinates in mm    /    Shortest paths on a 10 µm grid    /    Geometry only, current division unknown    /    PCB '+data['sha'][:12],10)
fig.savefig(dest,dpi=156)
