"""Draw the IPC-2581 copper review and AC data using the archived CSV files."""
import csv
from pathlib import Path
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Rectangle, Patch
from matplotlib.lines import Line2D
from matplotlib.path import Path as MplPath

HERE = Path(__file__).resolve().parent
INK = '#142d41'
SUB = '#466174'
GRID = '#d9e3e9'
PAPER = '#ffffff'
TEAL = '#007e70'
SKY = '#2167b2'
ORANGE = '#ce4d26'
GOLD = '#a86a08'
VIOLET = '#6e4a9d'
GROUND, POUR = '#e2f0f0', '#b9d3d0'
mpl.rcParams.update({'font.family':'DejaVu Sans', 'font.size':10,'axes.spines.top':False,
                     'axes.spines.right':False, 'axes.spines.left':False, 'axes.spines.bottom':False,
                     'text.color':INK, 'axes.labelcolor':SUB, 'xtick.color':SUB,'ytick.color':SUB,
                     'xtick.major.size':0, 'ytick.major.size':0, 'legend.frameon':False,
                     'axes.titleweight':'bold', 'axes.titlelocation':'left', 'axes.titlecolor':INK,
                     'axes.titlepad':12, 'axes.labelpad':8, 'axes.grid':True, 'grid.color':GRID,
                     'grid.linewidth':.7, 'axes.axisbelow':True, 'figure.facecolor':PAPER})


def header(fig, series, title, detail):
    fig.text(.045,.941, series.upper(),fontsize=9.5,weight='bold',color=TEAL)
    fig.text(.955,.941,'ROGI   /   COLLAR   •   REV A',ha='right',fontsize=9,weight='bold',color=SUB)
    fig.text(.044,.876,title,fontsize=20,weight='bold')
    fig.text(.045,.831,detail,fontsize=11,color=SUB)


def save(fig, name, note):
    fig.add_artist(Line2D([.045,.955],[.074,.074],color=GRID,lw=1,transform=fig.transFigure))
    fig.text(.045,.032,note,fontsize=9.5,color=SUB)
    fig.savefig(HERE/(name+'.png'),dpi=160,facecolor=PAPER)
    plt.close(fig)


def rows(file):
    with (HERE/(file+'.csv')).open() as f:
        return list(csv.DictReader(f))


def shape(ax,obj,color,stroke='none',lw=.5,order=1):
    from shapely.geometry.polygon import orient
    if obj.is_empty:
        return
    if obj.geom_type!='Polygon':
        for sub in getattr(obj,'geoms',()):
            shape(ax,sub,color,stroke,lw,order)
        return
    obj=orient(obj)
    path=MplPath.make_compound_path(*[MplPath(np.array(r.coords)) for r in [obj.exterior,*obj.interiors]])
    ax.add_patch(PathPatch(path,fc=color,ec=stroke,lw=lw,zorder=order))


def layout(data,drawing):
    from extract import WINDOWS
    from shapely import box,Point
    ground,side_gnd,vias,tracks,pads,g_shapes=drawing
    fig=plt.figure(figsize=(13.2,8.0))
    header(fig,'01    /    Copper audit','Where the RF traces meet the ground plane',
           'Top view from KiCad IPC-2581. Only the selected nets and ground copper are shown. Scale bars are 1 mm.')
    colors = {'LP':ORANGE,'TXA':ORANGE,'TXB':ORANGE,'TXC':ORANGE,'SWT':ORANGE,
              'RXP':SKY,'RXN':SKY,'SWR':SKY,'BIAS':GOLD,'COM':VIOLET,'ANTA':VIOLET,
              'ANTB':VIOLET,'L1IN':TEAL,'L1FEED':TEAL}
    def label(ax,xy,txt,where):
        ax.annotate(txt,xy,xytext=where,fontsize=9.3,weight='bold',color=INK,
                    va='center',ha='center',zorder=9,
                    bbox=dict(fc=PAPER,ec='none',boxstyle='round,pad=.28',alpha=.96),
                    arrowprops=dict(arrowstyle='-',lw=.9,color=INK,shrinkA=2,shrinkB=2))
    for index,(x0,y0,x1,y1) in enumerate(WINDOWS):
        ax=fig.add_axes([.033+index*.466,.185,.466,.555])
        region=box(x0,y0,x1,y1)
        ax.set(xlim=(x0,x1),ylim=(y0,y1),aspect='equal')
        ax.axis('off')
        ax.set_title(['915 MHz    /    Switch and matching networks','GNSS    /    Receiver to antenna launch'][index],fontsize=12)
        ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fc='#fbf5e9',ec='none',zorder=-2))
        shape(ax,ground.intersection(region),GROUND,'#8daaa9',.8,-1)
        shape(ax,side_gnd.intersection(region),POUR,order=0)
        for p in vias:
            if region.contains(Point(p)):
                shape(ax,Point(p).buffer(.105),PAPER,'#6d9294',.55,1)
        for name in [*data['return_pads'], 'AE501.2']:
            shape(ax,g_shapes[name].intersection(region),'#799b9d',PAPER,.65,4)
        for key,track in tracks.items():
            shape(ax,track.intersection(region),colors[key],order=2)
            for ref,pad in pads[key]:
                shape(ax,pad.intersection(region),colors[key],PAPER,.7,4)
        # Thin links indicate the two terminals of each component, including the grounded ends.
        loc = {k:v[0] for info in data['nets'].values() for k,v in info['pins'].items()}
        loc.update({p:element['xy'] for p,element in data['return_pads'].items()})
        for ref,value in data['parts'].items():
            if ref[0] in 'LRC':
                p,q=loc[ref+'.1'],loc[ref+'.2']
                if region.contains(Point(p)):
                    ax.plot([p[0],q[0]],[p[1],q[1]],color=INK,lw=1.25,
                            ls=':' if value=='DNP' else '-',zorder=3)
        if index==0:
            label(ax,(104.9,-103.35),'RX + / −',(102.0,-103.77))
            label(ax,(105.9,-103.35),'LP',(106.26,-103.05))
            label(ax,(105.96,-106.96),'L402',(102.06,-106.33))
            label(ax,(108.06,-106.27),'C401 GND',(109.42,-106.74))
            label(ax,(106.61,-110.59),'U401',(108.99,-110.26))
            label(ax,(101.75,-112.9),'TP401  ·  50 Ω test load',(105.25,-113.19))
            barx,bary=100.10,-109.79
        else:
            label(ax,(95.79,-93.32),'A4  ·  ZOE-M8Q',(98.20,-93.20))
            label(ax,(95.5,-90.26),'R501',(95.10,-89.25))
            label(ax,(99.175,-86.67),'AE501',(100.96,-86.12))
            label(ax,(97.5,-90.26),'50 Ω model cut',(99.94,-91.05))
            ax.scatter(97.5,-90.26,marker='|',s=490,color=ORANGE,zorder=8,linewidth=2.2)
            ax.text(100.56,-88.68,'Ground\nopening',color='#845a15',ha='center',va='center',fontsize=9.1,weight='bold')
            barx,bary=94.15,-86.20
        ax.plot([barx,barx+1],[bary,bary],lw=2.3,color=INK,zorder=9,solid_capstyle='butt')
    fig.legend([Patch(fc=c) for c in [ORANGE,SKY,VIOLET,GOLD,TEAL,GROUND,POUR]],
               ['TX','RX','Shared','PA bias','GNSS','In1 ground','Top ground'],loc='center',
               bbox_to_anchor=(.5,.123),ncol=7,handlelength=1.45,columnspacing=1.8)
    save(fig,'layout','Dark links show parts. Dotted links are unpopulated. White circles locate ground vias. Both antenna loads are substitutes in the AC model.')


def sections():
    from solve import cross, ST
    fig=plt.figure(figsize=(13.2,7.25))
    header(fig,'02    /    Section impedance','The routed 0.17 mm line sits above 50 Ω',
           'A 2D electrostatic solve uses the proposed stack. Side copper and dielectric height change the result.')
    ax=fig.add_axes([.065,.288,.365,.405])
    x,y,v=cross(.17,gap=.2,field=True)
    xx=np.r_[-x[:0:-1],x]
    vv=np.column_stack((v[:,:0:-1],v))
    art=ax.contourf(xx,y,vv,levels=np.linspace(0,1,81),cmap='viridis')
    ax.contour(xx,y,vv,levels=np.arange(.1,1,.1),colors='white',linewidths=.45,alpha=.75)
    h=ST['height']
    ax.axhline(h,color=PAPER,lw=.85,ls='--',alpha=.85)
    for a,w in [(-.085,.17),(-.55,.265),(.285,.265)]:
        ax.add_patch(Rectangle((a,h),w,ST['copper'],fc='#efb54f',ec=INK,lw=.65))
    ax.add_patch(Rectangle((-.55,-.035),1.1,.035,fc='#efb54f',ec=INK,lw=.65))
    ax.set(xlim=(-.5,.5),ylim=(-.035,.54),xticks=[-.4,-.2,0,.2,.4],yticks=[0,.2,.4],
           xlabel='Lateral position (mm)',ylabel='Height (mm)')
    ax.grid(False)
    ax.set_title('Potential with 0.20 mm side gaps')
    ax.text(0,.411,'Signal   1 V',ha='center',color=PAPER,weight='bold')
    ax.text(-.398,.303,'GND',ha='center',color=PAPER,weight='bold',fontsize=9)
    ax.text(.398,.303,'GND',ha='center',color=PAPER,weight='bold',fontsize=9)
    ax.text(.335,.048,'FR-4',ha='center',color=PAPER,weight='bold',fontsize=9)
    cb=fig.colorbar(art,cax=fig.add_axes([.108,.143,.28,.014]),orientation='horizontal',ticks=[0,.25,.50,.75,1])
    cb.outline.set_visible(False)
    cb.ax.set_xticklabels(['0 V','0.25','0.50','0.75','1 V'])
    ax=fig.add_axes([.543,.222,.403,.472])
    ax.set_title('Characteristic impedance by trace width')
    results=rows('sections')
    for gap,h,color,label in [('open',.213333,SKY,'0.213 mm · open'),('0.2',.213333,TEAL,'0.213 mm · side ground'),('open',.1,VIOLET,'0.100 mm · open')]:
        matched=[r for r in results if r['side_gap_mm']==gap and abs(float(r['h_mm'])-h)<1e-6]
        width,z=np.array([(float(r['width_mm']),float(r['Z0_ohm'])) for r in matched]).T
        ax.plot(width,z,color=color,lw=2.5,label=label)
        z0=np.interp(.17,width,z)
        ax.scatter(.17,z0,s=54,color=color,edgecolor=PAPER,zorder=6)
        if color==SKY:
            ax.text(.183,z0+.65,f'{z0:.1f} Ω',fontsize=9.5,color=color,weight='bold',va='bottom')
        else:
            ax.text(.16,z0-1,f'{z0:.1f} Ω',fontsize=9.5,color=color,weight='bold',ha='right',va='top')
    ax.axhline(50,ls='--',lw=1.2,color=INK)
    ax.axvline(.17,ls=':',lw=1.2,color=SUB)
    ax.text(.171,89,'  0.17 mm',ha='left',va='top',color=SUB,fontsize=9)
    ax.set(xlim=(.1,.5),ylim=(20,90),xlabel='Trace width (mm)',ylabel='Z₀ (Ω)')
    ax.legend(fontsize=9.4,loc='upper right',handlelength=1.7)
    save(fig,'sections','Proposed stack    /    35 µm copper    •    213 µm dielectric    •    εᵣ 4.5    •    10 µm mask    /    Side rails are idealized. Confirm the final stack and gap with the fabricator.')


def response():
    rows_ac,loads=rows('sweeps'),rows('load_sweep')
    fig=plt.figure(figsize=(13.2,8.7))
    header(fig,'03    /    Small-signal AC','The transmit match is sensitive to the routed copper',
           'Each panel looks outward from the IC pins. A perfect target match scores zero. Antennas are replaced by test loads.')
    cases=[('lumped',SUB,'Schematic only','--'),('edges',SKY,'Pad edges','-'),
           ('centres',ORANGE,'Pad centers','-'),('rails',TEAL,'Centers + side ground',':')]
    for i,(p,t,f0,ticks) in enumerate([('TX','TX   ·   PA load',915,[902,915,928]),
                                        ('RX','RX   ·   Differential source',915,[902,915,928]),
                                        ('GNSS','GNSS   ·   Receiver input',1575.42,[1559,1575.42,1606])]):
        ax=fig.add_axes([.073+.311*i,.487,.258,.248])
        ax.set_title(t,fontsize=11.6)
        for case,color,label,style in cases:
            points=np.array([(float(r['MHz']),float(r['abs_gamma_target'])) for r in rows_ac
                             if r['port']==p and r['case']==case])
            ax.plot(*points.T,color=color,ls=style,lw=2.2,label=label)
            ax.scatter(f0,points[points[:,0]==f0,1][0],s=31,zorder=6,c=color,edgecolors=PAPER,lw=.7)
        ax.set(xticks=ticks,xticklabels=['1575.42' if t==1575.42 else str(t) for t in ticks],
               xlim=(ticks[0],ticks[-1]),ylim=(-.019,.55),xlabel='Frequency (MHz)')
        if i==0:
            ax.set_ylabel('Target error  |Γₜ|')
            fig.legend(*ax.get_legend_handles_labels(),bbox_to_anchor=(.511,.385),loc='center',ncol=4,fontsize=10.5,
                       columnspacing=2.25,handlelength=2.1)
        else:
            ax.tick_params(labelleft=False)
    ax=fig.add_axes([.111,.153,.501,.144])
    ax.set_title('Load phase sensitivity at the center frequency',fontsize=11.4,pad=11)
    for p,y,color in [('TX',2,ORANGE),('RX',1,SKY),('GNSS',0,TEAL)]:
        g=np.array([float(r['abs_gamma_target']) for r in loads if r['port']==p])
        ref=next(float(row['abs_gamma_target']) for row in rows('centers') if row['case']=='centres' and row['port']==p)
        ax.plot([g.min(),g.max()],[y,y],color=color,lw=6,solid_capstyle='round')
        ax.text(g.min()-.018,y,f'{g.min():.2f}',ha='right',va='center',fontsize=9,color=SUB)
        ax.text(g.max()+.018,y,f'{g.max():.2f}',ha='left',va='center',fontsize=9,color=SUB)
        ax.scatter([ref],[y],marker='D',color=INK,edgecolor=PAPER,zorder=6,s=60)
    ax.set(xlim=(0,.8),ylim=(-.58,2.58),yticks=[0,1,2],yticklabels=['GNSS','RX','TX'],xlabel='Target error  |Γₜ|')
    ax.yaxis.grid(False)
    fig.text(.667,.277,'What changes with the antenna?',weight='bold',fontsize=11.4)
    fig.text(.667,.248,'Diamonds mark the 50 Ω load. Bars span\n360 phases of a hypothetical 2:1 VSWR\nload with the pad-center model. These\nranges describe load sensitivity only.',va='top',linespacing=1.55,fontsize=10.1,color=SUB)
    save(fig,'response','Reference impedances held fixed across the sweeps    /    TX 14.25 + j1.24 Ω    •    RX 60 + j100 Ω    •    GNSS 50 Ω    /    This metric does not predict radiated power.')


if __name__ == '__main__':
    sections()
    response()
