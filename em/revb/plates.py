"""Plot field solutions and numerical controls. Every number is read from a saved solve."""
import csv, json, sys
from pathlib import Path
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Patch
from matplotlib.lines import Line2D
from matplotlib.colors import ListedColormap
from scipy.interpolate import RegularGridInterpolator
from PIL import Image
D=Path(__file__).resolve().parent
ink='#142d41';slate='#476578';teal='#00796b';orange='#c44d27';blue='#2267b5';grid='#d9e3e9'
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':ink,'axes.labelcolor':slate,
     'xtick.color':slate,'ytick.color':slate,'axes.edgecolor':'#b2c5ce','axes.spines.right':False,'axes.spines.top':False})
def get(name):
    with np.load(D/(name+'.npz')) as data:return dict(data)
def meta(name):return json.loads((D/(name+'.json')).read_text())
def head(n,label,title,caption):
    fig=plt.figure(figsize=(14,8),facecolor='white')
    fig.text(.045,.946,f'{n}    /    {label}',color=teal,size=11,weight='bold')
    fig.text(.956,.946,'ROGI    /    COLLAR    •    REV B',ha='right',color=slate,size=11,weight='bold')
    fig.text(.043,.877,title,size=22,weight='bold')
    fig.text(.045,.832,caption,size=12,color=slate)
    return fig
def save(fig,name,note):
    fig.add_artist(Line2D([.045,.955],[.075,.075],color=grid,transform=fig.transFigure,lw=1))
    fig.text(.045,.031,note,size=10,color=slate)
    fig.savefig(D/(name+'.png'),dpi=155,facecolor='white')
    plt.close(fig)
def mesh():
    fig=head('04','FDTD GEOMETRY','Which copper made it into the field model?',
        'The top row shows KiCad copper exports. The lower row shows the retained nodes of the 3D solver, viewed from above.')
    names=['F.Cu','In1.Cu','In2.Cu','B.Cu'];r=get('long')
    colours=['#f4f7f9','#2a6576','#ee6834','#8638a2','#64b9aa']
    for i,name in enumerate(names):
        xpos=.052+.235*i
        ax=fig.add_axes([xpos,.478,.193,.304])
        ax.set_title(['L1    /    Components','L2    /    Ground','L3    /    3.0 V','L4    /    Retainer'][i],size=12,weight='bold',loc='center')
        ax.imshow(np.asarray(Image.open(D/(name+'.png'))),interpolation='lanczos');ax.axis('off')
        ax=fig.add_axes([xpos,.15,.193,.304])
        x,y=r['x'],r['y']
        ax.pcolormesh(x,y,r['metal'][i],cmap=ListedColormap(colours),vmin=-.5,vmax=4.5,shading='nearest')
        ax.add_patch(Circle((0,0),14.55,ec=slate,lw=.7,fill=False))
        ax.set(xlim=(-15.1,15.1),ylim=(15.1,-15.1),aspect='equal')
        if i==0:ax.plot([1.75,1.75],[12.9,15.1],color=colours[2],lw=2)
        ax.axis('off')
    fig.legend(handles=[Patch(color=c,label=l) for c,l in zip(colours[1:],['Ground','Strap feed','Open GNSS feed','Floating supply pour'])],
        loc='center',bbox_to_anchor=(.5,.113),ncol=4,frameon=False,fontsize=11)
    save(fig,'mesh','The display groups nodes by conductor. The solver uses PEC edges. Fine features may disappear on this mesh. Battery can and wire extension are omitted here.')
def field():
    fig=head('05','NEAR FIELD','Where the two launches concentrate the field',
        'Vertical electric field 1.20 mm above the board for a 1 V source spectrum. Both ports use a 50 Ω reference.')
    for left,name,t in [(.054,'long','915 MHz    /    82 mm strap'),(.533,'long_reverse','1575.42 MHz    /    open GNSS feed')]:
        r=get(name);x,y=r['x'],r['y']
        z=r['above_Ez'];u=np.linspace(-18,18,520)
        X,Y=np.meshgrid(u,u)
        f=RegularGridInterpolator((y,x),z)((Y,X))
        ax=fig.add_axes([left,.225,.407,.527])
        ax.set_title(t,fontsize=12,weight='bold',pad=10)
        pic=ax.imshow(20*np.log10(abs(f)+1e-14),cmap='inferno',extent=[-18,18,18,-18],vmin=-75,vmax=0)
        ax.set(xlabel='x (mm)',ylabel='y (mm)',xticks=[-15,-10,-5,0,5,10,15],yticks=[-15,-10,-5,0,5,10,15])
        th=np.linspace(-np.pi/2+np.arccos(14.25/14.55),3*np.pi/2-np.arccos(14.25/14.55),512)
        ax.plot(np.r_[14.55*np.cos(th),14.55*np.cos(th[0])],np.r_[14.55*np.sin(th),14.55*np.sin(th[0])],c='white',alpha=.8,lw=.9)
        for a,b,tg in [(1.72,11.14,'R402'),(-3.99,-9.74,'R501')]:
            ax.scatter(a,b,s=27,ec='white',fc='none',lw=1.3)
            ax.annotate(tg,(a,b),xytext=(a+4,b-.2),va='center',color='white',size=9.5,weight='bold',
                bbox=dict(boxstyle='round,pad=.3',fc=ink,ec='none',alpha=.86),arrowprops=dict(arrowstyle='-',color='w',lw=.9))
        ax.plot([1.75,1.75],[12.9,18],color='w',lw=1,ls='--')
    ax=fig.add_axes([.18,.139,.64,.017])
    fig.colorbar(pic,cax=ax,orientation='horizontal',ticks=[-75,-60,-45,-30,-15,0])
    fig.text(.844,.14,'dB re 1 V/mm',fontsize=10,color=slate)
    save(fig,'launches','The GNSS feed is driven by reciprocity with the chip absent. Interpolation is for display only. These slices do not measure antenna gain, isolation or GPS sensitivity.')
def cross():
    fig=head('06','WIRE LENGTH','The same wire behaves differently near a lossy load',
             'Reflection at R402.2, before antenna tuning. Solid lines represent air. Dashed lines include the homogeneous test block.')
    colors=[blue,'#8955a0',teal,orange];names=['long','long87','long92','long100'];lens=[82,87,92,100]
    a=fig.add_axes([.069,.23,.524,.515]);b=fig.add_axes([.672,.23,.277,.515])
    for ax in (a,b):
        ax.set_axisbelow(True);ax.grid(color=grid,alpha=.78)
    a.axvspan(902,928,facecolor=teal,alpha=.09);a.axvline(915,c=ink,lw=.7,alpha=.45)
    for name,c,l in zip(names,colors,lens):
        for suf,ls in [('', '-'),('_load','--')]:
            r=get(name+suf);f=r['MHz'];db=20*np.log10(abs(r['S'][:,0]));j=np.argmin(abs(f-915))
            a.plot(f,db,ls,c=c,lw=2)
            a.plot(f[j],db[j],'o',color=c,mfc='white' if suf else c,mew=1.6,ms=6,zorder=5)
            p=r['Z_ohm'][j];b.plot(p.real,p.imag,'o',color=c,mfc='white' if suf else c,mew=2,ms=9,zorder=4)
            if not suf:p0=p
            else:b.plot([p0.real,p.real],[p0.imag,p.imag],color=c,lw=1.4,ls=':')
    a.set(xlabel='Frequency (MHz)',ylabel='S11 (dB)',xlim=(710,1120),ylim=(-35,0))
    a.set_title('Frequency sweep',loc='left',size=13,weight='bold',pad=13)
    b.axhline(0,c='#a5b5c0',lw=1);b.axvline(50,c='#a5b5c0',lw=1)
    b.scatter([50],[0],marker='+',s=190,lw=2.5,color=ink,zorder=7)
    b.set(xlabel='Resistance (Ω)',ylabel='Reactance (Ω)')
    b.set_title('Feed impedance at 915 MHz',size=13,loc='left',weight='bold',pad=13)
    fig.legend(handles=[Line2D([],[],color=c,lw=3,label=str(l)+' mm') for c,l in zip(colors,lens)]+[
        Line2D([],[],color=ink,lw=1.7,marker='o',label='Air'),Line2D([],[],color=ink,ls='--',marker='o',mfc='white',label='Lossy block'),
        Line2D([],[],color=ink,ls='none',marker='+',markersize=11,mew=2,label='50 Ω target')],loc='center',bbox_to_anchor=(.5,.126),ncol=7,frameon=False,fontsize=11)
    save(fig,'lengths','The shaded band is 902–928 MHz. A low reflection can result from absorption. No radiation efficiency, field range or wearable safety result is implied.')
def audit():
    paired=['long','long87','long92','long100','long_load','long87_load','long92_load','long100_load','long_fine','long_far','long_reverse','loss82','nominal']
    with (D/'results.csv').open('w',newline='') as out:
        wr=csv.writer(out)
        wr.writerow(['case','length_mm','body','source','MHz','R_ohm','X_ohm','S_own_dB','S_other_dB','delta_S_75pct','dt_ps','sample_count','peak_v','tail_v'])
        for n in paired:
            m=meta(n);r=get(n)
            import hashlib
            assert m['board_sha256']==hashlib.sha256((D.parents[1]/'hardware/collar/rogi-collar.kicad_pcb').read_bytes()).hexdigest()
            assert np.isfinite(r['S']).all() and len(r['time_ns'])==m['steps']
            assert abs(r['S'][:,0]).max()<1.001
            row=[n,m['options'].get('length',82),m['options'].get('load',False),['R402.2','R501.1'][m['port']],m['f0_MHz'],
                 *m['z_ohm'],*m['db_own_through'],m['dS_75pct'][0],m['dt_ps'],m['steps'],m['peak_V'],m['last_ns_max_V']]
            wr.writerow(row);print(n,*[round(i,4) for i in row[5:10]])
    f=get('long');rev=get('long_reverse')
    mat=np.stack([f['S'],rev['S'][:,::-1]],axis=-1)
    comp=dict(max_forward_reverse_abs_diff=float(np.max(abs(mat[:,0,1]-mat[:,1,0]))),
          peak_singular_value=float(np.linalg.svd(mat,compute_uv=False).max()),
          absorption_replay_max_V_error=float(np.max(abs(get('long_load')['measured_V']-get('loss82')['measured_V']))),
          max_transient_probe_delta_V=float(get('pulse')['error']),block_loss_fraction=meta('loss82')['block_fraction_of_accepted'])
    print(comp)
    assert comp['max_forward_reverse_abs_diff']<1e-4 and comp['peak_singular_value']<1.001
    assert 0<comp['block_loss_fraction']<1 and comp['absorption_replay_max_V_error']<5e-6
    (D/'checks.json').write_text(json.dumps(comp,indent=2)+'\n')
if __name__=='__main__':
    for name in sys.argv[1:] or ['mesh','field','cross','audit']:
        {'mesh':mesh,'field':field,'cross':cross,'audit':audit}[name]()
