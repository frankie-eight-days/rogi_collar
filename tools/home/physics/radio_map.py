"""Draw a plan projection from the KiCad board and plane JSON exports.

Run from the repo root, passing the evidence folder and an optional PNG path.
Requires Matplotlib and Shapely 2.
"""
from pathlib import Path
import json
import sys
from hashlib import sha256

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as Patch, Circle, Rectangle
from shapely.geometry import LineString, Point, box, Polygon
from shapely.ops import unary_union
from shapely.affinity import rotate

folder=Path(sys.argv[1])
dest=Path(sys.argv[2]) if len(sys.argv)>2 else folder/'radio-overlay.png'
def read(path):
    return json.loads(path.read_text())
data=read(folder/'board.json')
assert data['sha']==sha256(Path('hardware/home/rogi-home.kicad_pcb').read_bytes()).hexdigest()
iface=read(Path('mechanical/home/interfaces.json'))
x,y=iface['module_center_pcb']
w,h,_=iface['module_size']
body=box(x-w/2,y-h/2,x+w/2,y+h/2)
ipx=Point(iface['ipx_center_pcb'])
def pshape(p):
    x,y=p['at']
    w,h=p['size']
    return rotate(box(x-w/2,y-h/2,x+w/2,y+h/2),p['angle'])
up={int(p['pin']):pshape(p) for p in data['pads'] if p['ref']=='U1'}
frame=box(body.bounds[0],up[16].bounds[3],body.bounds[2],up[1].bounds[1])
def line(t):return LineString([t['a'],t['b']])
def lines(n,l):
    return unary_union([line(t) for t in data['tracks'] if t['net']==n and t['layer']==l])
def plane(layer):
    return unary_union([Polygon(r['outline'],r['holes']).buffer(0) for r in read(folder/(layer+'.Cu.json'))])
clock='/Field/LOG_SCK'
force='/Power/SYS_RAW'
fcols={clock:'#D34B32','/Field/LOG_CS_N':'#773EA7','/Field/LOG_MOSI':'#0068AD','/Field/LOG_MISO':'#418281'}
gnd='#007774';ink='#132F3B';gray='#485F67';gold='#B66B19'
sck=lines(clock,'F.Cu')
syswire=lines(force,'B.Cu').intersection(body)
a=sck.distance(ipx)
distances=[lines(net,'F.Cu').intersection(frame).length for net in fcols]
g=plane('In1')
v=plane('In2')
assert all(lines(n,'F.Cu').difference(g).length<.001 for n in fcols)
assert syswire.difference(g).length<.001 and syswire.difference(v).length<.001
print('Top SPI mm inside the pad rows',distances,'total',sum(distances))
print('SCK to projected IPEX axis mm',a,'SYS_RAW mm beneath U1',syswire.length)
fig=plt.figure(figsize=(14.4,8.6),facecolor='#F8F8F4')
fig.text(.048,.941,'ROGI    /    HOME REV G                                        RADIO    /    COMPONENT SIDE',color=gnd,size=10,weight='bold')
fig.text(.048,.874,'Perimeter routing clears the radio connector',color=ink,size=24,weight='bold')
fig.text(.048,.82,'All four SPI lines stay on L1 over L2 ground. No clock or data trace crosses between the pad rows.',size=14,color=gray)
ax=fig.add_axes([.054,.148,.587,.625])
ax.set_aspect('equal');ax.set_xlim(6.8,35.4);ax.set_ylim(22.3,3.6)
ax.set_facecolor('#FFFFFF')
for spine in ax.spines.values():spine.set_color('#C6D4D8')
ax.set_xticks(list(range(8,36,4)))
ax.set_yticks(list(range(4,23,2)))
ax.tick_params(length=0,pad=6,labelsize=9,colors=gray)
ax.set_xlabel('Board coordinates in mm from the upper left',fontsize=10,color=gray,labelpad=8)
def paint(p,c,z,**kw):
    ax.add_patch(Patch(list(p.exterior.coords),edgecolor='none',facecolor=c,zorder=z,**kw))
paint(body,'#D8E6E6',0)
x0,y0,x1,y1=body.bounds
ax.add_patch(Rectangle((x0,y0),w,h,fill=False,edgecolor='#497272',linewidth=1.4,zorder=2))
for t in data['tracks']:
    if t['layer']=='F.Cu' and t['net'] not in fcols:
        n=t['net']
        paint(line(t).buffer(t['width']/2),gnd if n=='GND' else '#B4C7CA',1)
for seg in syswire.geoms:
    ax.plot(*seg.xy,color=gold,alpha=.90,linewidth=2.6,linestyle=(0,(3,1)),zorder=2)
for p in data['pads']:
    if p['ref'] not in ('U1','U13'):continue
    c=fcols.get(p['net'],gnd if p['net']=='GND' else '#A2B8BC')
    if p['ref']=='U1' and p['pin']=='14':c=gold
    paint(pshape(p),c,3)
for t in data['tracks']:
    if t['layer']=='F.Cu' and t['net'] in fcols:paint(line(t).buffer(t['width']/2),fcols[t['net']],4)
for via in data['vias']:
    c=gnd if via['net']=='GND' else '#ACBBBB'
    ax.add_patch(Circle(via['at'],via['width']/2,facecolor=c,edgecolor='none',zorder=3))
    ax.add_patch(Circle(via['at'],via['drill']/2,facecolor='white',edgecolor='none',zorder=3))
ax.text(8.9,7.55,'U1   E77',fontsize=13,color=ink,weight='bold',bbox=dict(facecolor='#D8E6E6',pad=1,edgecolor='none'),zorder=6)
ax.text(32.65,12.40,'U13',ha='center',color=ink,fontsize=11,weight='bold')
ax.text(32.65,13.22,'Flash',ha='center',color=gray,fontsize=10)
for n in [11,12,13,14,15]:
    pt=up[n].centroid
    ax.text(pt.x,pt.y,str(n),ha='center',va='center',color='white',weight='bold',size=8,zorder=7)
ax.scatter([ipx.x],[ipx.y],s=255,linewidths=1.5,edgecolors=ink,facecolors='none',zorder=8)
ax.scatter([ipx.x],[ipx.y],s=20,linewidths=.55,edgecolors='white',facecolors=ink,zorder=8)
ax.annotate('IPEX center',xy=(ipx.x,ipx.y-.42),xytext=(24.85,13.8),ha='center',weight='bold',fontsize=10,color=ink,bbox=dict(boxstyle='round,pad=.24',fc='white',ec='none'),arrowprops=dict(arrowstyle='-',color=ink,linewidth=1.2),zorder=7)
ax.text(8.9,17.76,'L4   SYS_RAW',color=gold,fontsize=10,weight='bold',bbox=dict(facecolor='#D8E6E6',pad=1,edgecolor='none'))
ax.plot([12.7,17.1],[17.57,17.57],color=gold,lw=1.2)
ax.text(25.72,20.53,'ANT',color=gold,size=8,ha='center',weight='bold')
right=.677
def txt(y,s,sz=11,c=gray,weight='normal',x=right,**kw):
    fig.text(x,y,s,size=sz,color=c,weight=weight,**kw)
txt(.74,'Top traces between pad rows',15,ink,'bold')
for j,((n,c),d) in enumerate(zip(fcols.items(),distances)):
    top=.687-j*.045
    txt(top,n.split('LOG_')[1],12,c,'bold')
    txt(top,f'{d:.2f} mm',12,ink,'bold',.944,ha='right')
txt(.471,f'{a:.2f} mm in plan',17,ink,'bold')
txt(.432,'Clock centerline to modeled IPEX axis.',11.4)
txt(.399,'Actual vertical separation and RF coupling',11.4)
txt(.366,'depend on the module construction.',11.4)
txt(.294,'Ground and power',15,ink,'bold')
txt(.252,'Pins 13 and 15 connect to ground vias.',11.4)
txt(.219,'Pin 14 has no carrier trace. The L4 supply',11.4)
txt(.186,'crosses below it with both inner planes',11.4)
txt(.153,'in between.',11.4)
fig.text(.048,.041,'Selected copper only    /    IPEX position from enclosure CAD    /    Centerline lengths exclude pad rows    /    PCB '+data['sha'][:12],size=10,color=gray)
fig.savefig(dest,dpi=158)
