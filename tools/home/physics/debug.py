"""Review J2 top copper against TC2030-IDC-NL Rev B, p. 1, notes 1–2.
Run from repository root with the export folder as argument. An optional second
argument names the output folder. Requires Shapely and Matplotlib.
"""
import hashlib, sys, csv, json, math
from pathlib import Path
from shapely.geometry import LineString, Point, box
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
folder=Path(sys.argv[1])
out=Path(sys.argv[2]) if len(sys.argv)>2 else folder
data=json.loads((folder/'board.json').read_text())
assert data['sha']==hashlib.sha256(Path('hardware/home/rogi-home.kicad_pcb').read_bytes()).hexdigest()
ts=[t for t in data['tracks'] if t['layer']=='F.Cu']
ps=[p for p in data['pads'] if p['ref']=='J2']
vs=data['vias']
pads={int(p['pin']):p for p in ps if p['pin']}
assert len(pads)==6 and all(p['shape']==0 for p in pads.values())
left,top=pads[2]['at']
right,bottom=pads[5]['at']
rect=box(left,top,right,bottom)
def line(t):return LineString([t['a'],t['b']])
def name(t):return t['net'].split('/')[-1]
def radius(p):return p['size'][0]/2
assert not any(line(t).distance(rect)<t['width']/2 for t in ts)
assert not any(Point(v['at']).distance(rect)<v['width']/2 for v in vs)
limit=.508
dists={}
with (out/'contacts.csv').open('w') as f:
 writer=csv.writer(f,lineterminator='\n')
 writer.writerow('contact,net,nearest_other_F_track,gap_mm,nearest_other_via,via_gap_mm,requirement_mm,pass'.split(','))
 for i,p in sorted(pads.items()):
  a=Point(p['at'])
  d,n=min((line(t).distance(a)-radius(p)-t['width']/2,name(t)) for t in ts if t['net']!=p['net'])
  vd,vn=min((Point(v['at']).distance(a)-radius(p)-v['width']/2,name(v)) for v in vs if v['net']!=p['net'])
  writer.writerow([i,name(p),n,round(d,6),vn,round(vd,6),limit,min(d,vd)>=limit])
  dists[i]=min(d,vd)
assert [i for i in dists if dists[i]<limit]==[2]
p=pads[2]
t=min((t for t in ts if t['net']!=p['net']),key=lambda t:line(t).distance(Point(p['at']))-t['width']/2)
assert name(t)=='SWCLK'
q=line(t).interpolate(line(t).project(Point(p['at'])))
dx,dy=q.x-left,q.y-top
scale=(radius(p)+dists[2]/2)/math.hypot(dx,dy)
hot=(left+dx*scale,top+dy*scale)
ink='#132F3B';gnd='#007774';gray='#485F67';red='#C94124';blue='#0068AD';gold='#EAB64F'
fig=plt.figure(figsize=(14.4,8.6),facecolor='#F8F8F4')
fig.text(.048,.941,'ROGI    /    HOME REV F                                        PROGRAMMING    /    COMPONENT SIDE',color=gnd,size=10,weight='bold')
fig.text(.048,.874,'The clock trace clips the SWDIO clearance at J2',color=ink,size=24,weight='bold')
fig.text(.048,.819,'The central keepout is clear. The separate clearance around contact 2 needs a local change.',size=14,color=gray)
ax=fig.add_axes([.055,.15,.59,.62])
ax.set_aspect('equal');ax.set_xlim(14.0,21.6);ax.set_ylim(4.55,-.2)
ax.set_facecolor('#FFFFFF')
for spine in ax.spines.values():spine.set_color('#C6D4D8')
ax.tick_params(colors=gray)
ax.set_xlabel('x from left edge (mm)',color=gray);ax.set_ylabel('y from top edge (mm)',color=gray)
ax.axhline(0,color=ink,lw=1.1)
ax.text(14.18,.24,'Board edge',fontsize=10,color=gray)
ax.add_patch(Rectangle((left,top),right-left,bottom-top,color='#DAE9E7'))
ax.add_patch(Circle((left,top),radius(p)+limit,facecolor='#FFECDB',edgecolor=red,linestyle='--',linewidth=1.2))
for tr in ts:
 g=line(tr).buffer(tr['width']/2)
 if g.intersects(box(14,0,21.6,4.55)):
  ax.fill(*g.exterior.xy,fc={'SWCLK':red,'SWDIO':blue}.get(name(tr),'#98AAB0'),ec='none')
for v in vs:
 if 13<v['at'][0]<22 and v['at'][1]<5:
  for r,col in [(v['width']/2,'#98AAB0'),(v['drill']/2,'#FFF')]:ax.add_patch(Circle(v['at'],r,fc=col))
for pad in ps:
 x,y=pad['at'];i=pad['pin']
 ax.add_patch(Circle((x,y),radius(pad),fc=gold if i else '#EFF3F4',ec=ink if i else '#ACBDC0'))
 if i:ax.text(x,y,i,ha='center',va='center',fontsize=13,weight='bold',color=ink)
ax.text(17.99,2.16,'No tracks or vias',ha='center',va='center',color=ink,weight='bold',fontsize=11)
ax.text(14.14,.50,'SWCLK',weight='bold',color=red,fontsize=12)
ax.text(14.14,1.04,'SWDIO',weight='bold',color=blue,fontsize=12)
ax.annotate(f'{dists[2]:.3f} mm',xy=hot,xytext=(17.90,.43),fontsize=12,color=red,fontweight='bold',arrowprops=dict(arrowstyle='->',color=ink,lw=1.4,shrinkB=0))
for y,title,lines in [
 (.70,'Measure from the pad edge',['Contact 2 has a 0.7874 mm diameter.','The dashed circle adds the required','0.508 mm clearance to other tracks.']),
 (.49,'Where the gap closes',['The nearest point on the clock trace','centerline is at (16.9775, 1.0775) mm.',f'The copper gap falls short by {limit-dists[2]:.3f} mm.']),
 (.28,'How to clear the pad',['Shift J2 inward and fan the clock out','toward the edge before turning left.','Recheck guide holes, vias and fit.'])]:
 fig.text(.675,y,title,size=15,color=ink,weight='bold')
 for j,l in enumerate(lines):fig.text(.675,y-.045-.036*j,l,size=12.2,color=gray)
fig.text(.048,.048,'Tag-Connect TC2030-IDC-NL Rev B, sheet 1, notes 1 and 2.   •   Front traces, J2 and vias only. Copper pours hidden.',size=11,color=gray)
fig.savefig(out/'contacts.png',dpi=145)
