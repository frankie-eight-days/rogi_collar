"""Show a vertical budget and measure the contact surfaces of the sliced STL inputs."""
import json,struct
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Polygon
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
D=Path(__file__).resolve().parent/'revb'
p=json.loads((D/'fit.json').read_text())
ink='#102e42';blue='#2c67a2';teal='#08736f';grey='#526976';amber='#b85725';pale='#e9f2f3'
def slices(filename):
    b=(D/filename).read_bytes()
    dt=np.dtype([('normal','<f4',(3,)),('points','<f4',(3,3)),('att','<u2')])
    n=struct.unpack('<I',b[80:84])[0]
    assert len(b)==84+50*n
    tris=np.frombuffer(b,dtype=dt,count=n,offset=84)['points'].astype(float)
    if filename=='cap.stl':
        tris[:,:,2]=p['outside_mm'][5]-tris[:,:,2]
        tris[:,:,1]*=-1
    # Section crosses both sidewalls at a small, nonzero Y to avoid coincident vertices.
    segs=[]
    for tri in tris:
        cuts=[]
        for u,v in zip(tri,np.roll(tri,-1,axis=0)):
            if (u[1]-.01)*(v[1]-.01)<0:
                cuts.append((u+(.01-u[1])/(v[1]-u[1])*(v-u))[[0,2]])
        if len(cuts)==2:segs.append(cuts)
    return segs
def main():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':ink})
    fig=plt.figure(figsize=(12,6.0),facecolor='white')
    fig.text(.05,.921,'ROGI    /    REV B        •        MECHANICAL FIT',weight='bold',size=10,color=teal)
    fig.text(.05,.830,'The loaded stack leaves 0.40 mm inside the shell',weight='bold',size=20)
    fig.text(.05,.776,'Uncompressed dimensional check   /   all dimensions in mm   /   no seal, permanent closure or strap mount',size=10,color=grey)
    ax=fig.add_axes([.038,.254,.606,.464]);ax.set_aspect('equal')
    ax.set(xlim=(-18.1,18.1),ylim=(-1.65,10.6));ax.axis('off')
    seat=p['seat_z'];plate=p['max_pcb_mm'];low=seat-p['rear_mounted_limit_mm'];high=plate+seat+p['front_mounted_limit_mm']
    for name,col in [('cap.stl',blue),('cup.stl',teal)]:
        ax.add_collection(LineCollection(slices(name),colors=col,linewidths=1.45,capstyle='round'))
    def rect(x,y,w,h,c):ax.add_patch(Rectangle((x,y),w,h,facecolor=c,lw=0))
    rect(-14.55,seat,29.1,plate,ink)
    rect(-12.25,low,24.5,seat-low,'#f8e5cf')
    rect(-13.72,seat+plate,27.44,high-seat-plate,'#cbe3f2')
    ax.text(0,2.62,'Cell + installed retainer allowance',ha='center',va='center',size=10,color='#803d17',weight='bold')
    ax.text(0,seat+plate+.76,'Mounted device limit',ha='center',va='center',size=9,color=ink)
    ax.text(0,seat+.435,'PCB',color='white',size=8,ha='center',va='center')
    for y,h,x in [(low-.15,.15,12.25),(high,.25,13.72)]:rect(-x,y,2*x,h,'#f0b15e')
    def dim(a,b,label,ly,rotate=0):
        ax.annotate('',b,a,arrowprops=dict(arrowstyle='<->',color=grey,lw=1,shrinkA=0,shrinkB=0))
        ax.text(*ly,label,rotation=rotate,va='center',ha='center',weight='bold',size=10,bbox=dict(fc='white',ec='none',pad=1.2))
    dim((-15.85,9.37),(15.85,9.37),'Ø31.70',(0,9.37))
    dim((-17,0),(-17,7.9),'7.90',(-17,3.95),90)
    for x in [-15.85,15.85]:ax.plot([x,x],[7.55,9.85],color=grey,lw=.65)
    ax.text(0,-1.10,'Cup and cap profiles from the STL files   /   shaded regions show height limits',ha='center',size=8.4,color=grey)
    for i,(label,val,col) in enumerate([('Cap face',.5,blue),('Top clearance',p['front_gap_mm'],amber),('Devices + solder',p['front_mounted_limit_mm'],ink),('PCB upper allowance',plate,ink),('Cell + clip + mounting',p['rear_mounted_limit_mm'],ink),('Rear clearance',p['rear_gap_mm'],amber),('Cup face',p['face_mm'],teal),('Closed height',7.9,ink)]):
        y=.672-i*.054
        if i==7:fig.add_artist(Line2D([.673,.95],[y+.035,y+.035],color='#b6c9cc',lw=1,transform=fig.transFigure))
        fig.text(.675,y,label,weight='bold' if i in (1,5,7) else 'normal',size=10,color=col)
        fig.text(.95,y,f'{val:.2f}',ha='right',weight='bold',color=col,size=10)
    fig.add_artist(Rectangle((.05,.07),.90,.125,facecolor=pale,edgecolor='none',transform=fig.transFigure,zorder=0))
    fig.text(.065,.14,'Only 0.10 mm remains outside the case to the 8.00 mm limit.',size=11,weight='bold')
    fig.text(.065,.095,'Use the printed gauges first. Print variation, spring height and closure hardware can consume this margin.',size=9.7,color=grey)
    fig.savefig(D/'height.png',dpi=180)
if __name__=='__main__':main()
