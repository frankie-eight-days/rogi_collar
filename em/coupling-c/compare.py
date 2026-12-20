"""Plot simulated port values from completed field records."""
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from archive import OUT, HERE, db, FREQ

ink, mid, grid = '#173347', '#496373', '#d9e6ed'
blue, green, orange, purple = '#2258a0','#007b6c','#b84223','#74518a'
cases = {'air':'Bare board + cell','nocell':'Cell removed','case':'Shell + strap',
         'worn':'Shell + strap + block','stitches':'S2 via open','cut':'LoRa plane cut','infill':'GNSS plane filled'}
records = {k:np.load(OUT/(k+'1.npz')) for k in cases}
plt.rcParams.update({'text.color':ink, 'axes.labelcolor':mid,
                     'xtick.color':mid,'ytick.color':mid,'axes.spines.top':False,
                     'axes.spines.right':False,'axes.edgecolor':'#afc3ce','font.size':10})
fig = plt.figure(figsize=(14,7),facecolor='white')
fig.text(.052,.928,'Rev C    /    What changes the two RF ports?',size=22,weight='bold')
fig.text(.052,.866,'92 mm straight wire    •    R402.2 driven    •    R501.1 terminated    •    test bridge with 50 Ω gap in place of the ceramic antenna',size=11,color=mid)
left = fig.add_axes([.075,.226,.347,.515])
right = fig.add_axes([.625,.226,.33,.515])
sub=FREQ<=928
left.set_title('LoRa reflection at the wire feed',loc='left',weight='bold',size=13,pad=16)
left.set(xlim=(902,928),ylim=(-36,0),xlabel='Frequency (MHz)',ylabel='S11 (dB)')
left.set_xticks([902,908,915,922,928])
left.grid(axis='y',color=grid)
for key,color,ls in [('air',blue,'-'),('nocell',purple,'--'),('case',green,'-'),('worn',orange,'-')]:
    left.plot(FREQ[sub],db(records[key]['S'][sub,0]),color=color,label=cases[key],lw=2.3,ls=ls)
left.legend(loc='lower left',framealpha=.94,edgecolor='none',fontsize=9)
right.set_title('Transfer to the GNSS test port',loc='left',weight='bold',size=13,pad=16)
right.set(xlabel='S21 (dB)   •   farther right means more pickup',ylim=(6.6,-.6))
right.set_yticks(np.arange(len(cases)),cases.values())
right.tick_params(axis='y',pad=10,length=0)
right.spines['left'].set_visible(False)
right.set_axisbelow(True)
right.grid(axis='x',color=grid)
right.axhline(3.5,color='#cbd8dd',ls='--')
extrema = []
for j,k in enumerate(cases):
    values = db(records[k]['S'][np.isin(FREQ,[915,1575.42]),1])
    extrema.extend(values)
    right.plot(values,[j,j],color='#b6cad4',lw=2,zorder=1)
    for v,other,col,shape,n in zip(values,values[::-1],[blue,orange],['o','D'],['915 MHz','1575.42 MHz']):
        right.plot(v,j,marker=shape,color=col,ms=7,label=n if j==0 else None,zorder=2)
        right.annotate(f'{v:.1f}',(v,j),xytext=(7 if v>=other else -7,0),
                       ha='left' if v>=other else 'right',va='center',color=col,
                       fontsize=9,textcoords='offset points')
right.set_xlim(min(extrema)-7,max(extrema)+7)
right.legend(loc='lower right',bbox_to_anchor=(1.03,1.13),ncol=2,frameon=False,fontsize=9)
fig.text(.051,.080,'Each point compares signals at the same frequency. L1 transfer does not show conversion from 915 MHz or establish receiver immunity.',size=10,color=mid)
fig.text(.051,.042,'The ground changes are diagnostic controls. The block is a lossy dielectric. All four reflection curves retain the saved ground geometry.',size=10,color=mid)
fig.savefig(HERE/'compare.png',dpi=170)
