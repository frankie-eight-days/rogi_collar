"""Rogi Home Rev F, PACK terminal only. Supply a board.json KiCad geometry export
and an output directory. Python 3 with shapely>=2, numpy, scipy and matplotlib.
The candidate traces are a local numerical comparison. No circuit edits.
"""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
import shapely as sp
from shapely import geometry as g
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

board=json.loads(Path(sys.argv[1]).read_text())
assert board['sha']=='0d63db9fc84fb347d6b674f1c648d92f8b8706156b500c6cef395bb4ea9f5eef'
out=Path(sys.argv[2])
out.mkdir(exist_ok=True,parents=True)
by_pin={p['ref']+'.'+p['pin']:p for p in board['pads'] if p['pin']}
def pad(key,rad):
    p=by_pin[key]
    x,y=p['at']
    w,h=p['size']
    if p['angle']%180: w,h=h,w
    # Rounded corner radii approximate the installed footprint class.
    return g.box(x-w/2+rad,y-h/2+rad,x+w/2-rad,y+h/2-rad).buffer(rad)
def copper(width):
    return sp.union_all([g.LineString([t['a'],t['b']]).buffer(width/2) for t in board['tracks']
        if t['net']=='/Metering/PACK' and t['layer']=='F.Cu' and t['width']==width])
def stroke(seq,w): return g.LineString(seq).buffer(w/2)
def actual():
    return (copper(.50),copper(.16)&g.box(9.9,34.5,14,39))
def alternate():
    return (stroke([(12.75,35.565),(12.75,36.35),(13.5375,37.1375),(13.5375,38.24)],.50),
            stroke([(10.35,38.4),(10.35,36.4),(10.90,35.85),(11.55,35.85),(12.6,36.90),
                 (12.60,37.5),(13.05,37.95),(13.5375,37.95),(13.5375,38.24)],.16))
j4=pad('J4.1',.15)
u9=pad('U9.2',.07)
r29=pad('R29.1',.25)
def solve(f,s,h,contact):
    # Nearest-neighbor sheet conductance, insulating perimeters, potential
    # fixed at source and drain. The sense lead draws no monitor current.
    copper=sp.union_all([f,s,r29,j4,u9])
    x,y=np.meshgrid(np.arange(10.+h/2,14.25,h),np.arange(34.5+h/2,39.2,h))
    domain=sp.contains_xy(copper,x,y)
    supply=sp.contains_xy(j4,x,y)
    sense=sp.contains_xy(u9,x,y)
    drain=sp.contains_xy(contact,x,y)
    unknown=domain&~supply&~drain
    num=np.full_like(x,-1,dtype=int)
    num[unknown]=np.arange(np.sum(unknown))
    src=np.zeros(num.max()+1)
    a=[];b=[];v=[]
    for ax in (0,1):
        for k in (-1,1):
            adj=np.roll(domain,k,ax)
            hot=np.roll(supply,k,ax)
            other=np.roll(num,k,ax)
            idx0=num[unknown&adj]
            a.append(idx0);b.append(idx0);v.append(np.ones_like(idx0))
            live=unknown&(other>=0)
            a.append(num[live]);b.append(other[live]);v.append(-np.ones_like(num[live]))
            src[num[unknown&hot]]+=1
    mat=coo_matrix((np.concatenate(v),(np.concatenate(a),np.concatenate(b))),
                   shape=(len(src),len(src))).tocsr()
    z=spsolve(mat,src)
    amps=(1-z)@src
    sheet_mOhms=.01724/.035
    arr=np.zeros_like(x);arr[unknown]=z;arr[supply]=1;arr[~domain]=np.nan
    arr*=sheet_mOhms/amps
    return arr[sp.contains_xy(u9,x,y)].mean(),arr

records=[]
for name,contact in [('full',r29),('central',g.box(13.25,37.54,13.825,38.94))]:
    for label,(f,s) in [('Rev F',actual()),('Candidate',alternate())]:
        for h in [.02,.01,.0075]:
            R,image=solve(f,s,h,contact)
            records.append(dict(case=label,contact=name,grid_um=round(h*1000,1),
                R_added_mOhm=round(float(R),6),pre_pad_overlap_mm2=round(((f&s)-r29).area,5),
                error_mA_at_593mA=round(float(593*R/100),4)))
            if h==.01 and name=='central':
                if label=='Rev F': image_a=image
                else: image_b=image
(out/'shunt.json').write_text(json.dumps(dict(board_sha256=board['sha'],
    copper_um=35,temperature_degC=20,results=records),indent=2)+'\n')
fig=plt.figure(figsize=(12,7.1),facecolor='#f6f6f0')
fig.text(.04,.947,'ROGI HOME   /   REV F      •      CHANNEL 3      /      PACK',fontsize=10,weight='bold',color='#006d69')
fig.text(.04,.878,'The battery sense trace joins the current path too early',weight='bold',fontsize=20,color='#122d36')
ink='#122d36'
cmap=LinearSegmentedColormap.from_list('pack',['#064347','#02827b','#52b7a3','#ffe2a0','#ee8f38','#b34225'])
for i,arr in enumerate((image_a,image_b)):
    ax=fig.add_axes([.048+.42*i,.168,.375,.596])
    ax.set_facecolor('#e8eeeb')
    im=ax.imshow(arr,cmap=cmap,vmin=0,vmax=1.45,extent=(10,14.25,39.2,34.5),interpolation='nearest')
    ax.set_xticks([10,11,12,13,14]);ax.set_yticks([35,36,37,38,39]);ax.tick_params(colors='#456871',labelsize=9)
    for spine in ax.spines.values():spine.set_color('#b9cdca')
    ax.set_title(('Saved layout    /    +1.00 mΩ','Local reroute study    /    +0.004 mΩ')[i],loc='left',pad=10,color=ink,fontsize=12,fontweight='bold')
    for pad_obj in [j4,r29,u9]:
        ax.plot(*pad_obj.exterior.xy,color=ink,lw=.8)
    ax.text(11.97,35.41,'J4.1\nPack +',ha='right',va='center',size=10,weight='bold',color=ink)
    ax.text(10.68,38.38,'U9.2\nSense',ha='left',va='center',size=10,weight='bold',color=ink)
    ax.text(13.54,38.44,'R29.1',ha='center',va='center',size=10,weight='bold',color='white')
    if not i:
        focal=12.75,37.05
        ax.add_patch(plt.Circle(focal,.20,fill=False,color='#952c16',lw=1.8))
        ax.annotate('Shared copper',xy=(12.52,37.05),xytext=(11.49,37.25),ha='center',color='#952c16',
                    arrowprops=dict(arrowstyle='->',color='#952c16',lw=1.25),size=10,fontweight='bold')
    else:
        ax.annotate('Separate tap',xy=(12.6,37.42),xytext=(11.52,37.22),ha='center',color='#006d69',
                    arrowprops=dict(arrowstyle='->',color='#006d69',lw=1.25),size=10,fontweight='bold')
cb=fig.colorbar(im,cax=fig.add_axes([.889,.18,.016,.575]))
cb.set_label('Voltage relative to shunt contact (mV at 1 A)',color=ink,fontsize=10)
cb.ax.tick_params(labelsize=9,colors=ink)
fig.text(.04,.078,'2-D DC sheet model   /   35 µm copper at 20 °C   /   10 µm plot grid   /   Axes in mm from the PCB top left.',fontsize=10,color=ink)
fig.text(.04,.042,'Values use the 7.5 µm solve with a centered contact. Full-land contact gives +0.79 mΩ and 0 mΩ. Other errors are excluded.',fontsize=10,color=ink)
fig.savefig(out/'shunt.png',dpi=165)
