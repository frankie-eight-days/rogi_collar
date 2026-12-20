"""Physical review plates generated from board-local Rev F geometry, no edits to the design."""
from pathlib import Path
from collections import defaultdict
import sys,json,csv,math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,Rectangle,FancyBboxPatch
from shapely.geometry import LineString,Point,box
from shapely.ops import unary_union
from plane import d,plane,inp,out
ink='#102e38';gray='#425963';teal='#00716e';red='#c9381d';blue='#135eae';gold='#b3640d';purple='#713a9c'
def short(t):return t['net'].split('/')[-1]
P=d['pads'];T=d['tracks'];V=d['vias']
def get(r):return next(p for p in P if p['ref']+'.'+p['pin']==r)
def line(t):return LineString([t['a'],t['b']])
def wh(p):return p['size'] if p['angle']%180==0 else p['size'][::-1]
def bounds(p):
    x,y=p['at'];w,h=wh(p)
    return box(x-w/2,y-h/2,x+w/2,y+h/2)
def plate(k,title,desc):
    f=plt.figure(figsize=(13,7.85),facecolor='#fbfbf9')
    def tx(x,y,s,sz=11,c=ink,b=False,**kw):
        return f.text(x,y,s,size=sz,color=c,fontweight='bold' if b else 'normal',**kw)
    tx(.045,.934,'ROGI HOME     /     REV F                                     '+k,10,teal,True)
    tx(.045,.859,title,22,ink,True)
    tx(.045,.805,desc,13,gray)
    return f,tx
def axes(f,rect,b,xt,yt):
    a=f.add_axes(rect)
    a.set_aspect('equal')
    x,y,u,v=b
    a.set_xticks(xt);a.set_yticks(yt);a.set_xlim(x,u);a.set_ylim(v,y)
    a.tick_params(colors=gray,labelsize=9,length=3)
    for s in a.spines.values():s.set_color('#bcd0d2')
    a.set_facecolor('#eff5f3')
    return a
def pad(a,p,c):
    x,y=p['at'];w,h=wh(p)
    rad=min(w,h)*(.5 if p['shape']==0 else .2)
    a.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle=f'round,pad=0,rounding_size={rad}',facecolor=c,edgecolor='none',zorder=3))
def track(a,t,c,z=2):
    a.fill(*line(t).buffer(t['width']/2).exterior.xy,color=c,zorder=z,lw=0)
def via(a,v,c):
    a.add_patch(Circle(v['at'],v['width']/2,fc=c,ec='none',zorder=5))
    a.add_patch(Circle(v['at'],v['drill']/2,fc='white',ec='none',zorder=6))
def footer(tx,n):
    tx(.045,.038,n+'     /     Coordinates in mm from upper left     /     PCB '+d['sha'][:12],9,gray)
# USB. Classify parallel run lengths on either conductor after clipping off pads.
f,tx=plate('USB    /    DATA PATH','Equal length, variable coupling','The two 9.894 mm main traces sit above ground. The plug reversal adds a separate branch to each line.')
a=axes(f,[.05,.149,.278,.601],(20.45,36.82,27.55,50.05),[21,22,23,24,25,26,27],[38,40,42,44,46,48,50])
colors={'USB_DP':teal,'USB_DM':blue}
for t in T:
    if t['layer']=='F.Cu' and not short(t) in colors:track(a,t,'#d4e1df')
for t in T:
    if short(t) in colors:track(a,t,colors[short(t)] if t['layer']=='F.Cu' else red)
for p in P:
    if p['ref'] in ('U2','J1','D2'):pad(a,p,colors.get(short(p),'#a0b7b8'))
for v in V:via(a,v,red if short(v)=='USB_DM' else '#aec6c7')
for y,label in [(38,'U2'),(43.1,'D2'),(47.2,'J1')]:
    a.text(20.7,y,label,va='center',color=ink,size=10,weight='bold',bbox=dict(fc='white',ec='none',pad=2))
a.text(21.5,48.82,'L4',size=10,color=red,weight='bold')
tx(.067,.087,'D+   L1',10,teal,True);tx(.147,.087,'D−   L1',10,blue,True);tx(.230,.087,'D−   L4',10,red,True)
spans={}
for n in colors:
    mains=[t for t in T if short(t)==n and max(t['a'][1],t['b'][1])<47.2051]
    pads=unary_union([bounds(p)for p in P if short(p)==n])
    groups=defaultdict(float)
    for t in mains:
        assert t['width']==.16 and t['layer']=='F.Cu'
        length=line(t).difference(pads).length
        x=t['a'][0]
        gap=round(2*abs(24-x)-.16,3) if abs(x-t['b'][0])<.00001 else 'fan'
        groups[gap]+=length
    spans[n]={k:round(v,6) for k,v in groups.items()}
    assert abs(sum(groups.values())-5.5442)<.0001
assert all(abs(val-spans['USB_DM'][k])<.0001 for k,val in spans['USB_DP'].items())
(out/'usb-sections.json').write_text(json.dumps(spans,indent=2)+'\n')
tx(.37,.715,'Between pads on each main line',15,ink,True)
table=list(csv.DictReader((out/'modes.csv').open()))
for x,t in zip([.37,.512,.65,.815],['Edge gap','Length','Differential Z','Coupling k']):tx(x,.652,t,11,gray,True)
for i,g in enumerate([.28,.34,1.11,1.74,'fan']):
    rows=[r for r in table if float(r['gap_mm'])==g and int(r['extent_h'])==64]
    def rng(key,k,unit):
        return ('–'.join(f'{float(r[key]):.{k}f}'for r in rows)+unit) if rows else 'Varies'
    for x,s in zip([.37,.512,.65,.815],[f'{g:.2f} mm' if rows else 'Bends',f"{spans['USB_DP'][g]:.3f} mm",rng('Zdiff_ohm',1,' Ω'),rng('kZ_pct',2,'%')]):
        tx(x,.59-.056*i,s,11.4,teal if i==3 else ink,i==3)
tx(.37,.292,'The widest section couples weakly to its partner.',13,ink,True)
tx(.37,.24,'L2 sits only 0.0994 mm below the traces. The narrowest gap lasts',11.3,gray)
tx(.37,.203,'just 0.030 mm. Adding meanders would lengthen the path.',11.3,gray)
tx(.37,.137,'2-D field model with 0.16 mm side ground or open sides. Coupling k is',10,gray)
tx(.37,.101,'the modal impedance difference divided by the sum. Pads and vias excluded.',10,gray)
footer(tx,'Selected geometry and ideal straight cross sections')
f.savefig(out/'usb.png',dpi=162);plt.close(f)
# Show where L4 changes its reference at each via. No inferred current vectors.
f,tx=plate('RETURN PATHS    /    L1 TO L4','A ground via only reaches one reference','L1 faces L2 ground. L4 faces L3 power. A nearby bypass capacitor helps return current cross between planes.')
a=axes(f,[.02,.127,.341,.618],(-.6,-.6,38.6,54.6),[0,10,20,30,38],[0,10,20,30,40,50])
a.set_facecolor('#fbfbf9')
a.add_patch(FancyBboxPatch((0,0),38,54,boxstyle='round,pad=0,rounding_size=2.5',fc='#e1eeed',ec='#99b0b1',lw=.8))
for p in P:
    if p['ref'].startswith('H'):a.add_patch(Circle(p['at'],1.5,fc='white',ec='#afc8c8'))
for t in T:
    if t['layer']=='B.Cu':track(a,t,'#a6bcbc')
clrs={'EXT_IO':purple,'SWO':teal,'UART_RX':red,'USB_DM':blue}
for t in T:
    if t['layer']=='B.Cu' and short(t) in clrs:a.plot(*line(t).xy,c=clrs[short(t)],lw=1.7,zorder=3)
for p in P:
    if p['ref'][0]=='C' and p['net']=='+3V3':
        xy=np.mean([q['at']for q in P if q['ref']==p['ref']],axis=0)
        a.plot(*xy,'s',ms=5.5,mec='white',mew=.65,mfc=gold,zorder=6)
r=list(csv.DictReader((out/'transitions.csv').open()))
assert len(r)==64
for v in r:
    a.plot(float(v['x_mm']),float(v['y_mm']),'o',ms=5.5 if short(v) in clrs else 3.8,mew=.6,mfc=clrs.get(short(v),'#799595'),mec='white',zorder=5)
tx(.045,.078,'●   Layer change',10,gray,True);tx(.19,.078,'■   3.3 V bypass',10,gold,True)
tx(.391,.697,'64 vias change layers outside GND and +3V3',14,ink,True)
tx(.391,.635,'Selected net',10,gray,True);tx(.581,.635,'L4 length',10,gray,True);tx(.73,.635,'Farthest via to bypass¹',10,gray,True)
for i,n in enumerate(['UART_RX','EXT_IO','SWO','USB_DM']):
    y=.576-i*.057
    t=sum(line(k).length for k in T if k['layer']=='B.Cu' and short(k)==n)
    m=max((q for q in r if short(q)==n),key=lambda q:float(q['distance_to_body_center_mm']))
    tx(.391,y,n.replace('USB_DM','USB D−'),11.5,clrs[n],True)
    tx(.581,y,f'{t:.2f} mm',11.5,ink)
    tx(.73,y,m['distance_to_body_center_mm']+' mm   /   '+m['nearest_cap'],11.5,ink)
tx(.391,.319,'Start with the UART receive path',13,ink,True)
tx(.391,.269,'The main L4 run is 11.46 mm. TP3 adds 9.97 mm on L4.',11.3,gray)
tx(.391,.23,'Compare the waveform at U1 with the tap open and probed.',11.3,gray)
tx(.391,.155,'¹ Largest straight-line distance to the nearest bypass center.',10,gray)
tx(.391,.114,'This ranks transitions. It cannot predict loop inductance or current.',10,gray)
footer(tx,'All bottom traces shown from the component side')
f.savefig(out/'returns.png',dpi=162);plt.close(f)
