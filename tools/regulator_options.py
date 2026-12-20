"""Energy and current sensitivity for a 3 V rail. Requires NumPy and matplotlib.

Compares the same typical outing at constant loaded terminal voltages. No claim
about time spent at each voltage, a cell discharge curve or switching ripple.
"""
from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

DOCS=Path(__file__).resolve().parents[1]/"docs"
H=16
def ledger():
    with (DOCS/'power-rev-b.csv').open() as f:
        r=next(r for r in csv.DictReader(f) if r['test']=='outing' and r['hours']==str(H) and r['case']=='Typical')
    total=float(r['demand_mAh'])
    # From power_rev_b.runtime. U201 and switched samples remain input-side.
    outside=.0028*H+(.008+4.2/147)*.010*(H*12)/3600
    output=total-outside-.0065*H
    assert abs(total-33.61)<.02
    return total,outside,output

def main():
    baseline,outside,demand=ledger()
    v=np.linspace(2.75,4.20,146)
    efficiencies=[.85,.90,.95]
    rows=[]
    for eta in efficiencies:
        for u in v:
            peak=72*3/u/eta
            mah=outside+.000075*H+demand*3/u/eta
            rows.append([round(u,2),eta,round(peak,4),round(mah,4),round(100*(1-mah/baseline),2)])
    with (DOCS/'regulator-options.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['loaded_V','conversion_efficiency','input_for_216mW_mA','equivalent_16h_mAh','charge_saved_percent_vs_ldo_budget'])
        w.writerows(rows)
    assert abs(next(r[2] for r in rows if r[:2]==[3,.9])-80)<.01
    for a in rows:
        if a[0] in (2.75,3.0,3.2,3.7,4.2) and a[1]==.9:print(a)
    ink='#142d41';mute='#476578';teal='#00796b';blue='#246ab4';rust='#bd4b28'
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':ink,
        'axes.labelcolor':mute,'ytick.color':mute,'xtick.color':mute,
        'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#b4c3cf'})
    fig=plt.figure(figsize=(13,6.85),facecolor='white')
    fig.text(.048,.94,'POWER OPTIONS     /     3.0 V RAIL',color=teal,weight='bold',size=11)
    fig.text(.949,.94,'ROGI    /    REV B',ha='right',color=mute,weight='bold',size=11)
    fig.text(.046,.851,'A buck-boost saves charge at high cell voltage',size=23,weight='bold')
    fig.text(.048,.79,'At 3.0 V input, the same 72 mA load needs 80 mA from the cell at 90% efficiency.',size=13,color=mute)
    left=fig.add_axes([.085,.247,.368,.412]);right=fig.add_axes([.58,.247,.367,.412])
    for ax,what,col,title,lab in [(left,2,teal,'GNSS and host sizing case','Battery current (mA)'),
                                   (right,3,blue,'Typical 16-hour outing','Equivalent battery charge (mAh)')]:
        ax.set_title(title,size=13,weight='bold',pad=14,loc='left')
        ax.grid(axis='y',color='#dce6eb',lw=.8)
        ax.set_axisbelow(True)
        x=np.array([i[what] for i in rows]).reshape(3,-1)
        ax.fill_between(v,x[0],x[2],color=col,alpha=.14)
        ax.plot(v,x[1],color=col,lw=2.35)
        ax.set(xticks=[2.75,3.,3.3,3.7,4.,4.2],xlim=(2.73,4.22),
               xlabel='Loaded cell voltage (V)',ylabel=lab)
        threshold=70 if what==2 else baseline
        ax.axhline(threshold,ls='--',color=rust,lw=1.45)
        ax.text(2.775,threshold-(1.3 if what==2 else .55),
                '70 mA cell test point' if what==2 else f'{baseline:.2f} mAh LDO budget',color=rust,
                size=9.5,va='top',bbox=dict(facecolor='white',edgecolor='none',alpha=.93,pad=1.2))
        for u in (3.,3.7):
            value=np.interp(u,v,x[1])
            ax.scatter([u],[value],color=col,edgecolor='white',zorder=5,s=63)
            ax.annotate(f'{value:.1f}',(u,value),xytext=(7,8),textcoords='offset points',weight='bold',color=col)
    fig.add_artist(Line2D([.048,.951],[.125,.125],transform=fig.transFigure,color='#d5e0e8',lw=1))
    fig.text(.048,.067,'Solid lines assume 90% conversion efficiency. Shading spans 85–95%. Each point holds voltage fixed for the comparison.',size=10.5,color=mute)
    fig.text(.048,.031,'The 70 mA test point does not qualify pulses. The LDO budget assumes the rail remains operational. Real usable capacity requires a discharge test.',size=9.5,color=mute)
    fig.savefig(DOCS/'regulator-options.png',dpi=150)
if __name__=='__main__':main()
