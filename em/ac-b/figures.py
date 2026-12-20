"""Figures drawn only from the archived circuit and FDTD load sweep tables."""
from pathlib import Path
import csv
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

HERE=Path(__file__).resolve().parent
INK='#142d41'
SUB='#466174'
GRID='#d9e3e9'
TEAL='#007e70'
BLUE='#2167b2'
ORANGE='#c75327'
GOLD='#ae6900'
VIOLET='#6e4a9d'
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
                     'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,
                     'text.color':INK,'axes.labelcolor':SUB,'xtick.color':SUB,'ytick.color':SUB,
                     'xtick.major.size':0,'ytick.major.size':0,'legend.frameon':False,
                     'axes.titleweight':'bold','axes.titlelocation':'left','axes.titlecolor':INK,
                     'axes.titlepad':11,'axes.labelpad':8,'axes.grid':True,'grid.color':GRID,
                     'grid.linewidth':.7,'axes.axisbelow':True,'figure.facecolor':'white'})


def start(kicker,title,deck):
    fig=plt.figure(figsize=(13.2,8.1))
    fig.text(.045,.942,kicker.upper(),fontsize=9.5,weight='bold',color=TEAL)
    fig.text(.955,.942,'ROGI   /   COLLAR   •   REV B',ha='right',fontsize=9,weight='bold',color=SUB)
    fig.text(.044,.875,title,fontsize=19.5,weight='bold')
    fig.text(.045,.827,deck,fontsize=10.9,color=SUB)
    return fig


def save(fig,name,note):
    fig.add_artist(Line2D([.045,.955],[.072,.072],color=GRID,lw=1,transform=fig.transFigure))
    fig.text(.045,.033,note,fontsize=9.4,color=SUB)
    fig.savefig(HERE/(name+'.png'),dpi=150)
    plt.close(fig)


def rows(name):
    with (HERE/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def match():
    fig=start('01    /    Matching network','Five passive changes bring both ports closer to target',
              'The same JLC 3313 stack and 50 Ω test load are used for both boards. Solid curves use pad centers. Dashed curves use the exposed traces.')
    data=rows('sweeps')
    types=[('A_on_JLC',ORANGE,'A'),('B',TEAL,'B')]
    for i,(p,title,limit) in enumerate([('TX','TX    /    Load at the low-power PA',.46),
                                       ('RX','RX    /    Differential source at the LNA',.215)]):
        ax=fig.add_axes([.075+.475*i,.482,.397,.248])
        for name,color,short in types:
            for case,style in [('centres','-'),('edges','--')]:
                points=[(float(r['MHz']),float(r['error'])) for r in data if r['revision']==name
                        and r['case']==case and r['port']==p and r['harmonic']=='1']
                freq,g=np.array(points).T
                ax.plot(freq,g,color=color,ls=style,lw=2.15,label='Rev '+short+' · '+('centers' if case=='centres' else 'edges'))
                ax.scatter(915,g[freq==915][0],s=43,edgecolors='white',color=color,zorder=5)
        ax.set_title(title,fontsize=11.8)
        ax.set(xticks=[902,908,915,922,928],xlim=(902,928),ylim=(0,limit),
               xlabel='Frequency (MHz)',ylabel='Target error  |Γₜ|')
    fig.legend(*ax.get_legend_handles_labels(),bbox_to_anchor=(.5,.367),loc='center',ncol=4,fontsize=10.4,
               columnspacing=2.1,handlelength=2.4)
    ax=fig.add_axes([.138,.151,.43,.139])
    ax.set_title('Peak error across the three test channels',fontsize=11.1)
    corners=rows('corners')
    for y,(port,case,label) in enumerate([('RX','edges','RX · edges'),('RX','centres','RX · centers'),
                                         ('TX','edges','TX · edges'),('TX','centres','TX · centers')]):
        row=next(x for x in corners if x['revision']=='B' and x['port']==port and x['case']==case)
        lo,hi,nom=[float(row[k]) for k in ['min_of_max_error','max_of_max_error','nominal_max_error']]
        ax.plot([lo,hi],[y,y],lw=5.8,color='#9ad6c8',solid_capstyle='round')
        ax.scatter(nom,y,marker='D',color=TEAL,edgecolors='white',s=57,zorder=5)
        ax.text(hi+.006,y,f'{hi:.3f}',va='center',fontsize=9.5,weight='bold',color=SUB)
    ax.set(xlim=(0,.205),ylim=(-.6,3.6),yticks=[0,1,2,3],yticklabels=['RX · edges','RX · centers','TX · edges','TX · centers'],
           xticks=[0,.05,.10,.15,.20])
    ax.yaxis.grid(False)
    fig.text(.622,.279,'How far can component values move the match?',weight='bold',fontsize=11.1)
    fig.text(.622,.248,'Diamonds mark Rev B at nominal values. Bars span\n4,096 TX and 16 RX tolerance combinations, each\nscored at its worst of 902, 915 and 928 MHz.\nThese are component corners, not yield forecasts.',va='top',linespacing=1.49,fontsize=10.1,color=SUB)
    save(fig,'match','Targets   /   TX 14.25 + j1.24 Ω    •    RX 60 + j100 Ω    /    Zero target error is an exact match. The two vertical scales differ. Installed antennas are excluded.')


def harmonics():
    fig=start('02    /    Passive transfer','Filtering depends on the pad and component model',
              'Hypothetical 14.25 Ω resistive source and 50 Ω load. Each point is the passive network’s power transfer at twice or three times the carrier.')
    data=rows('sweeps')
    types=[('A_on_JLC','centres',ORANGE,'-','A · centers'),('A_on_JLC','edges',ORANGE,'--','A · edges'),
           ('B','centres',TEAL,'-','B · centers'),('B','edges',TEAL,'--','B · edges'),
           ('B','stress',VIOLET,':','B · stress')]
    for i,(h,title) in enumerate([(2,'Second harmonic    /    1804–1856 MHz'),(3,'Third harmonic    /    2706–2784 MHz')]):
        ax=fig.add_axes([.075+.475*i,.397,.397,.333])
        for rev,case,color,style,label in types:
            points=[(float(r['MHz']),float(r['transducer_dB'])) for r in data if r['revision']==rev
                    and r['case']==case and r['port']=='TX' and int(r['harmonic'])==h]
            freq,v=np.array(points).T
            ax.plot(freq,v,color=color,ls=style,lw=2.15,label=label)
            ax.scatter(h*915,v[freq==h*915][0],s=38,edgecolors='white',color=color,zorder=5)
        ax.set_title(title,fontsize=11.8)
        ax.set(xticks=np.array([902,908,915,922,928])*h,xlim=(902*h,928*h),ylim=(-111,-30),
               xlabel='Harmonic frequency (MHz)',ylabel='Transducer gain (dB)')
    fig.legend(*ax.get_legend_handles_labels(),bbox_to_anchor=(.5,.281),loc='center',ncol=5,
               fontsize=10.2,columnspacing=2,handlelength=2)
    fig.text(.075,.197,'More negative values mean less power reaches the 50 Ω load.',weight='bold',fontsize=11.2)
    fig.text(.075,.153,'A narrow null can move with pad length or disappear with loss. The stress case adds finite inductor Q, capacitor and link parasitics,',fontsize=10.2,color=SUB)
    fig.text(.075,.119,'ground inductance and switch resistance. Actual PA harmonic generation, enclosure coupling and radiation require measurements.',fontsize=10.2,color=SUB)
    save(fig,'harmonics','Linear circuit comparison    /    These values are in dB of transducer gain. They do not establish radiated emissions, a dBc level or a compliance margin.')


def cascade():
    data=rows('wire')
    lengths=sorted({int(r['mm']) for r in data})
    fig=start('03    /    Loaded feed','A change in the wire load reaches both radio ports',
              'Each result uses the simulated complex impedance at R402.2. The AC calculation stops at that pad to avoid counting the feed twice.')
    for i,port in enumerate(['TX','RX']):
        ax=fig.add_axes([.075+.475*i,.396,.397,.33])
        for env,color,label,offset in [('0',BLUE,'Air',-.085),('1',ORANGE,'Lossy block',.085)]:
            for ix,mm in enumerate(lengths):
                group={r['case']:float(r['error']) for r in data if float(r['MHz'])==915. and r['loading']==env and int(r['mm'])==mm and r['port']==port}
                a,b=group['centres'],group['edges']
                x=ix+offset
                ax.plot([x,x],[a,b],lw=3,color=color)
                ax.scatter([x],[a],s=68,color=color,edgecolors='white',lw=.9,zorder=5)
                ax.scatter([x],[b],s=50,marker='s',facecolors='white',edgecolors=color,lw=1.7,zorder=5)
        ax.set_title(port+'    /    Target error at 915 MHz',fontsize=11.8)
        ax.set(xticks=np.arange(len(lengths)),xticklabels=lengths,xlim=(-.45,len(lengths)-.55),ylim=(0,1),
               xlabel='Total wire length (mm)',ylabel='Target error  |Γₜ|')
        ax.xaxis.grid(False)
    handles=[Patch(fc=BLUE,label='Air'),Patch(fc=ORANGE,label='Lossy block'),
             Line2D([],[],color=INK,ls='',marker='o',label='Pad centers'),
             Line2D([],[],color=INK,mfc='white',ls='',marker='s',label='Pad edges')]
    fig.legend(handles=handles,bbox_to_anchor=(.5,.28),loc='center',ncol=4,fontsize=10.5,columnspacing=2.15)
    fig.text(.075,.198,'Wire length and loading are separate uncertainties.',weight='bold',fontsize=11.2)
    fig.text(.075,.153,'The block is a controlled change in dielectric loading. It does not represent the animal’s anatomy. A better impedance match can occur',fontsize=10.2,color=SUB)
    fig.text(.075,.119,'because energy is absorbed in a nearby material. Field tests are still needed to evaluate efficiency and useful range.',fontsize=10.2,color=SUB)
    save(fig,'wire','FDTD feed impedance + AC matching network    /    Lower is closer to the IC target. This one-way cascade omits direct coupling into the matching components.')


if __name__=='__main__':
    import sys
    match()
    harmonics()
    if '--wire' in sys.argv:
        cascade()
