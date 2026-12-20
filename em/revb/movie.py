"""Render the instrumented Yee frames. No time interpolation or independent frame scaling."""
from pathlib import Path
import subprocess, tempfile
import numpy as np
from scipy.interpolate import RegularGridInterpolator
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,Normalize
from matplotlib.patches import Circle
from matplotlib.lines import Line2D
D=Path(__file__).resolve().parent
d=np.load(D/'pulse.npz')
x,y,z=[d[k] for k in ('x','y','z')]
t=d['time_ns']; above=d['above'];side=d['side']
zm=z+np.diff(z,append=2*z[-1]-z[-2])/2
L='#e6eef8';S='#9db9ce';base='#091625';sea='#0a1a2f';teal='#53e3cb'
cmap=LinearSegmentedColormap.from_list('signed',['#aefffa','#019dd1','#104688',base,'#733151','#f87846','#ffe394'],256)
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':L,'axes.labelcolor':S,'xtick.color':S,'ytick.color':S,'axes.edgecolor':'#35516c','font.size':10})
def level(m):return np.arcsinh(m/.00015)/np.arcsinh(.06/.00015)
def section(y,x,w=616,h=284):
    a,b=np.meshgrid(np.linspace(-64,150,w),np.linspace(-49,49,h))
    return lambda f:level(RegularGridInterpolator((x,y),f,bounds_error=True)((b,a)))
def main():
    fig=plt.figure(figsize=(12,7.3),dpi=100,facecolor=base)
    fig.text(.048,.934,'ROGI    /    REV B        +        TRANSIENT ELECTRIC FIELD',color=teal,size=11,weight='bold')
    fig.text(.045,.854,'A pulse from the collar into the wire',weight='bold',size=24)
    fig.text(.047,.805,'3D FDTD    /    R402.2 driven with a Gaussian derivative    /    82 mm wire with a 0.6 mm rise    /    air',color=S,size=12)
    stamp=fig.text(.945,.868,'',ha='right',size=20,weight='bold',color='#ffdc91',fontfamily='DejaVu Sans Mono')
    panels=[]; funcs=[section(y,x),section(y,zm)]
    for i,title in enumerate(['Above the PCB    ·    z = 1.20 mm','Through the wire    ·    x = 1.75 mm']):
        left=.05+.475*i
        ax=fig.add_axes([left,.352,.425,.427],facecolor=base)
        im=ax.imshow(np.zeros((284,616)),origin='lower',extent=[-64,150,-49,49],cmap=cmap,vmin=-1,vmax=1,interpolation='bilinear')
        panels.append(im)
        ax.set_title(title,loc='left',weight='bold',fontsize=12,pad=10,color=L)
        ax.set_xticks([-50,0,50,100,150]);ax.set_yticks([-40,0,40])
        ax.set_ylabel(['x  (mm)','z  (mm)'][i]);ax.set_xlabel('Position along wire  (mm)',labelpad=5)
        if i==0:
            ax.add_patch(Circle((0,0),14.55,fill=False,ec=L,lw=.85,alpha=.8))
        else:
            ax.plot([-14.25,14.55],[-.4,-.4],lw=1.35,c=L)
            ax.fill_between([-7.3,12.7],-4.2,-1,facecolor='#91aec4',alpha=.6)
        ax.plot([12.9,12.9,94.3],[1.75]*3 if i==0 else [0,.6,.6],lw=.85,c='white',alpha=.94)
        ax.scatter([12.9],[1.75 if i==0 else 0],s=17,fc=base,ec=L,zorder=3)
    ax=fig.add_axes([.052,.104,.495,.152],facecolor=base)
    ax.axhline(0,color='#304b60',lw=.8)
    for key,nm,color in [('source_V','Source',teal),('port_V','Feed voltage','#ffc47b')]:
        v=d[key];ax.plot(d['source_t'],v[:,0] if v.ndim==2 else v,c=color,lw=1.5,label=nm)
    ax.set_xlim(.5,3.6);ax.set_ylim(-.72,.72);ax.set_yticks([-.5,0,.5]);ax.set_ylabel('V')
    ax.spines[['top','right']].set_visible(False)
    ax.legend(loc='upper right',frameon=False,ncol=2,fontsize=9)
    ax.set_xlabel('Time (ns)')
    cursor=ax.axvline(0,color='white',lw=1.1)
    bar=fig.add_axes([.62,.182,.325,.026]);bar.imshow(np.linspace(-1,1,256)[None,:],extent=[-1,1,0,1],aspect='auto',cmap=cmap)
    bar.set_yticks([]);bar.set_xticks(level(np.array([-.06,-.003,0,.003,.06])),['−60','−3','0','+3','+60'])
    fig.text(.62,.238,'Signed Eᶻ   /   mV per mm',weight='bold',size=11)
    fig.text(.62,.105,'Fixed nonlinear scale, clipped at ±60 mV/mm.',size=10,color=S)
    fig.text(.62,.068,'Field slices show the pulse, not antenna gain.',size=10,color=S)
    with tempfile.TemporaryDirectory() as tmp:
        for i,k in enumerate(np.flatnonzero((t>.59)&(t<3.54))):
            for f,im,m in zip(funcs,panels,[above[k].T,side[k]]):im.set_data(f(m))
            cursor.set_xdata([t[k],t[k]]);stamp.set_text(f'{t[k]:.3f} ns')
            fig.savefig(Path(tmp)/f'frame{i:03d}.png',dpi=100)
            if i==44:fig.savefig(D/'instant.png',dpi=165)
        subprocess.run(['ffmpeg','-v','error','-y','-framerate','20','-i',tmp+'/frame%03d.png','-filter_complex',
          'scale=920:-2:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff:max_colors=180[p];[b][p]paletteuse=dither=none:diff_mode=rectangle',
          '-loop','0',str(D/'pulse.gif')],check=True)
if __name__=='__main__':main()
