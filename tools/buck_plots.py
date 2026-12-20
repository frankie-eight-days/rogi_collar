"""Redraw Rev C power figures from ngspice CSV and native KiCad copper plots."""
from pathlib import Path
import numpy as np, csv, json, hashlib
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]; D=ROOT/'docs/power-c'
teal='#06776e'; blue='#2358a7'; ink='#142e45'; grey='#486174'; red='#bc4926'; grid='#d8e1e8'
plt.rcParams.update({'font.size':10,'text.color':ink,'axes.labelcolor':grey,'xtick.color':grey,
                     'ytick.color':grey,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.edgecolor':grid,'axes.axisbelow':True,'lines.linewidth':2.4})
def title(fig,sub,h):
    fig.text(.055,.935,'ROGI    /    REV C        •        '+sub,size=10,color=teal,weight='bold')
    fig.text(.055,.844,h,size=21,weight='bold')
def chart():
    rows=[{k:float(v) for k,v in r.items()} for r in csv.DictReader((D/'wake.csv').open())]
    assert len(rows)==360
    fig=plt.figure(figsize=(13.4,6.65))
    title(fig,'GPS WAKE      /      72 mA AT 3.0 V','The rail can hold while the battery sags')
    fig.text(.055,.784,'Radio off   /   90% assumed efficiency   /   10 µs response example   /   13.60 µF on the system rail',color=grey,size=11)
    a,b=[fig.add_axes([x,.213,.394,.438]) for x in [.075,.57]]
    for ax,h in [(a,'01    At the GPS load step'),(b,'02    Cell voltage after settling')]:
        ax.set_title(h,loc='left',size=13,weight='bold',pad=20);ax.grid(axis='y',color=grid)
    v=np.array([[float(t[k]) for k in ('t_ms','cell_V','sys_V','gnss_V')] for t in csv.DictReader((D/'traces.csv').open()) if t['case']=='3V_4ohm_0mA_TX'])
    for i,label,col in [(2,'System',blue),(3,'GPS',teal),(1,'Cell',red)]:
        a.plot((v[:,0]-2.05)*1000,v[:,i],color=col,label=label)
    a.axhline(2.70,lw=1,color=grey,ls='--')
    a.text(-17,2.706,'GPS minimum   2.70 V',size=9,color=grey)
    a.set(xlabel='Time relative to 67 mA step (µs)',ylabel='Voltage (V)',ylim=(2.58,3.05),xlim=(-22,221))
    a.legend(loc='center right',ncol=3,frameon=False,fontsize=9,columnspacing=1.1,handlelength=1.7)
    for r,col in [(.5,teal),(2,blue),(4,red)]:
        pts=np.array([[a['ocv_V'],a['cell_plateau_V']] for a in rows if (a['r_ohm'],a['eta'],a['limit_mA'],a['effective_uF'],a['response_us'],a['tx_mA'])==(r,.9,100,13.6,10,0)])
        b.plot(*pts.T,'o-',ms=4,color=col,label=f'{r:g} Ω')
    b.axhspan(2.70,2.90,color='#fae7da',zorder=-2)
    b.text(3.35,2.77,'Protector detection range',color=red,size=9)
    b.plot(3.,2.634,'o',color=red);b.text(3.045,2.609,'2.634 V',color=red,weight='bold')
    b.set(xlabel='Open-circuit source (V)',ylabel='Loaded cell (V)',ylim=(2.51,4.29),xlim=(2.96,4.24))
    b.legend(loc='upper left',frameon=False,ncol=3,fontsize=9,columnspacing=1.1,handlelength=1.6)
    fig.text(.055,.057,'Averaged ngspice sensitivity study. Source resistance is hypothetical. Protection is shown as a threshold only. No cell or converter measurements.',size=9.4,color=grey)
    fig.savefig(D/'wake.png',dpi=170)
    plt.close(fig)

def copper():
    meta=json.loads((ROOT/'hardware/collar/verification/power-layout.json').read_text())
    assert meta['pcb_sha256']==hashlib.sha256((ROOT/'hardware/collar/rogi-collar.kicad_pcb').read_bytes()).hexdigest()
    z=np.loadtxt(D/'passive-ac.csv',delimiter=',',skiprows=1)
    fig=plt.figure(figsize=(13.4,6.4))
    title(fig,'POWER LAYOUT      /      V_SYS','Where the current flows during a load step')
    fig.text(.055,.782,'The switch traces stay on the top layer. The two output capacitors connect through the 3 V plane.',color=grey,size=11)
    a=fig.add_axes([.052,.22,.462,.455])
    a.set_title('01    Top copper at U202',loc='left',size=13,weight='bold',pad=13)
    m=np.array(Image.open(ROOT/'em/revc/F.Cu.png').convert('L'))
    a.imshow(m,cmap=mpl.colors.LinearSegmentedColormap.from_list('c',['#c7d6df','white']),extent=(-14.5487,14.5343,14.5282,-14.25))
    a.set(xlim=(-7.35,3.60),ylim=(10.63,6.0));a.axis('off')
    for key,color in [('LX1',blue),('LX2',teal)]:
        for x,y,u,v,w,*_ in meta['switch_and_strap_routes'][key]['tracks']:
            a.plot([x,u],[y,v],color=color,lw=5.2,solid_capstyle='round')
    for n,x,y in [('L201',-5.865,8.13),('U202',-.32,8.4),('C203',-3.36,7.20),('C202',-3.36,9.54),('R206',2.28,8.52),('R205',2.28,9.58)]:
        a.text(x,y,n,ha='center',va='center',size=9.4,weight='bold',bbox=dict(boxstyle='round,pad=.17',fc='white',ec='none',alpha=.94))
    for via,x,y,drill,net in meta['hole_land_screen']:
        if x>-7.3 and x<3.6 and 6<y<10.6:a.add_patch(plt.Circle((x,y),drill*.5,fc=ink))
    for k,x,col in [('LX1',.075,blue),('LX2',.27,teal)]:
        fig.text(x,.174,k+'    '+str(round(meta['switch_and_strap_routes'][k]['mm'],2))+' mm    /    no vias',weight='bold',color=col,size=9)
    a=fig.add_axes([.59,.223,.373,.442])
    a.set_title('02    Passive output impedance',loc='left',size=13,weight='bold',pad=19)
    for i,c,n in [(1,teal,'1 nH'),(3,blue,'3 nH'),(5,red,'8 nH')]:
        a.loglog(z[:,0],z[:,i],label=n,color=c)
    a.set(xlim=(1e4,1e8),ylim=(.005,2),xlabel='Frequency (Hz)',ylabel='Magnitude (Ω)')
    a.legend(frameon=False,loc='upper right',fontsize=9,title='C603 path',title_fontsize=9);a.grid(color=grid)
    fig.text(.055,.049,'The AC model uses assumed ESR and inductance for C203 and C603. It excludes the regulator control loop. Measure the assembled rail under bias.',color=grey,size=9.5)
    fig.savefig(D/'layout.png',dpi=170)
if __name__=='__main__':
    chart()
    copper()
