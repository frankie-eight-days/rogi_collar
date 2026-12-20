"""Plot Rev D at one scale and measure Cu coverage on the drilled substrate.

Needs KiCad 10 CLI, rsvg-convert, numpy, Pillow and matplotlib. The outline and
bore checks deliberately refer to Rev D. Revisit them for an outline change.
"""
from pathlib import Path
import csv, re, subprocess, tempfile
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parents[1]
HW = BASE / 'hardware/collar'
LAYERS = ['F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu']
N = 6

def extract(folder):
    for layer in LAYERS:
        svg = folder / (layer+'.svg')
        subprocess.run(['kicad-cli','pcb','export','svg','-l',layer,'--mode-single',
                        '--page-size-mode','2','--drill-shape-opt','2','--exclude-drawing-sheet',
                        '-o',str(svg),str(HW/'rogi-collar.kicad_pcb')],check=True)
        subprocess.run(['rsvg-convert','-w','2908','-b','white',str(svg),'-o',str(svg.with_suffix('.png'))],check=True)

def report(folder):
    plots = [(folder/(name+'.svg')).read_text() for name in LAYERS]
    if not all('width="29.0830mm" height="28.7782mm"' in s for s in plots):
        raise ValueError('Changed plot bounds. Recheck board and origin.')
    holes = [tuple(map(float,h)) for h in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="(0\.1000|0\.4953|0\.2500)"',plots[0])]
    if len(holes)!=179 or (6.1907,5.2,.25) not in holes:
        raise ValueError('Drill table or origin has changed.')
    w,h=Image.open(folder/'F.Cu.png').size
    dx=29.0830/w
    # Guard against the plotted extent clipping the few outermost microns.
    x=np.arange(-1,w+3)*dx+dx*.5
    y=np.arange(0,h+3)*dx+dx*.5
    mask=((x[None,:]-14.5487)**2+(y[:,None]-14.25)**2<=14.55**2)
    for a,b,r in holes:
        l,u=np.searchsorted(x,[a-r,a+r])
        t,v=np.searchsorted(y,[b-r,b+r])
        mask[t:v,l:u] &= (x[None,l:u]-a)**2+(y[t:v,None]-b)**2>r**2
    tile=(np.clip(((y[:,None]+.3)*N/29.1).astype(int),0,N-1)*N+
          np.clip(((x[None,:]-14.5487+14.55)*N/29.1).astype(int),0,N-1))
    def count(m):
        return np.r_[m.sum(),np.bincount(tile[m],minlength=N*N)]
    area=count(mask)
    all_cu=[]
    plt.rcParams.update({'font.family':'DejaVu Sans','text.color':'#162f40'})
    fig=plt.figure(figsize=(11,12.4),facecolor='white')
    fig.text(.055,.963,'ROGI    /    COLLAR                                     REV D     •     COPPER REVIEW',weight='bold',color='#167678',fontsize=11)
    fig.text(.055,.916,'Four copper layers',weight='bold',fontsize=26)
    fig.text(.055,.888,'All layers viewed from above    /    29.10 × 28.80 mm    /    0.80 mm nominal stack',fontsize=11)
    names=['Components, RF and ground','Ground reference','3.0 V and signal routing','Cell contacts, signals and ground']
    for i,layer in enumerate(LAYERS):
        rgb=np.asarray(Image.open(folder/(layer+'.png')).convert('RGB'))
        if rgb.shape[:2]!=(h,w): raise ValueError('Unequal plot sizes')
        # Deepest channel relative to paper gives the area-weighted edge coverage.
        ink=255-rgb.min(axis=2)
        ink[np.ptp(rgb,axis=2)==0]=0
        copper=np.zeros_like(mask)
        copper[:h,1:1+w]=ink>int(ink.max())*.5
        density=count(copper & mask)*100/area
        all_cu.append(density)
        left=.05+.47*(i%2)
        top=.844-.401*(i//2)
        fig.text(left,top,f'{i+1:02}   {layer}',weight='bold',fontsize=14)
        fig.text(left+.417,top,f'{density[0]:.1f}%',fontsize=14,ha='right',color='#167678',weight='bold')
        fig.text(left,top-.021,names[i],fontsize=10.5)
        ax=fig.add_axes([left,top-.382,.417,.344])
        ax.imshow(rgb,interpolation='lanczos')
        ax.axis('off')
    fig.text(.055,.031,'Coverage excludes the 175 via drills, three guide holes and microphone bore. Grid values are in copper.csv.',fontsize=9)
    fig.savefig(BASE/'docs/collar-copper.png',dpi=180)
    plt.close(fig)
    d=np.array(all_cu)
    with (HW/'verification/copper.csv').open('w',newline='') as out:
        writer=csv.writer(out,lineterminator='\n')
        writer.writerow(['cell_from_top_left','substrate_mm2',*[s+'_pct' for s in LAYERS],'outer_delta_pp','inner_delta_pp'])
        for k in range(area.size):
            a,b,c,e=d[:,k]
            writer.writerow(['whole' if not k else chr(65+(k-1)//N)+str(1+(k-1)%N),f'{area[k]*dx*dx:.3f}',
                             *[f'{v:.2f}' for v in [a,b,c,e,abs(a-e),abs(b-c)]]])
    print('Global copper %',d[:,0].round(2))
    for a,b in [(0,3),(1,2)]:
        delta=abs(d[a,1:]-d[b,1:])
        k=delta.argmax()
        print('Largest local difference',LAYERS[a],LAYERS[b],chr(65+k//N)+str(1+k%N),round(delta[k],2),'pp',round(area[k+1]*dx*dx,2),'mm2')

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as name:
        extract(Path(name))
        report(Path(name))
