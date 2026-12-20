"""Rogi Home Rev G. Plot projected copper excluding all drill locations and slots.

Keep the same denominator as F, even at the four filled and capped thermal
vias. The coverage metric is for checking copper balance on the laminate.
"""
from pathlib import Path
import csv, json, re, subprocess, tempfile, sys, os, hashlib
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
ROOT=Path(os.environ.get('ROGI_LAYOUT_ROOT',Path(__file__).resolve().parents[2])).resolve()
HW=ROOT/'hardware/home/rogi-home.kicad_pcb'
OUT=ROOT/'docs/home'
LAYERS=['F.Cu','In1.Cu','In2.Cu','B.Cu']

def export(d):
    for layer in LAYERS:
        svg=d/(layer+'.svg')
        subprocess.run(['kicad-cli','pcb','export','svg','-l',layer,'--mode-single',
                        '--page-size-mode','2','--drill-shape-opt','2','--exclude-drawing-sheet',
                        '-o',str(svg),str(HW)],check=True)
        subprocess.run(['rsvg-convert','-w','4005','-b','white',str(svg),'-o',str(svg.with_suffix('.png'))],check=True)

def measure(d):
    evidence=json.loads((OUT/'layout.json').read_text())
    assert evidence['revision']=='G' and hashlib.sha256(HW.read_bytes()).hexdigest()==evidence['board_sha256']
    svg=(d/'F.Cu.svg').read_text()
    assert 'width="37.9984mm" height="53.9750mm"' in svg
    holes=[tuple(map(float,i)) for i in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="(0\.1500|0\.3250|0\.4500|0\.4953|0\.5000|1\.5000)"',svg)]
    assert len(holes)==int(evidence['vias'])+21 and (3.65,3.65,1.5) in holes and (21.11,48.65,.325) in holes
    assert all((x,y,.15) in holes for x,y in evidence['filled_capped_vias_required']['U5.17'])
    slots=re.findall(r'stroke:#FFFFFF; stroke-width:0.6000;[^<]*<path d="M([\d.]+) ([\d.]+)\s*L([\d.]+) ([\d.]+)',svg)
    assert len(slots)==4
    dx=37.9984/4005
    x=(np.arange(int(38/dx+.5))+.5)*dx
    y=(np.arange(int(54/dx+.5))+.5)*dx
    face=(np.maximum(abs(x-19)-16.5,0)[None,:]**2+np.maximum(abs(y-27)-24.5,0)[:,None]**2<=2.5**2)
    def cut(a,b,c,r):
        xi=slice(*np.searchsorted(x,[a-r,a+r]))
        yi=slice(*np.searchsorted(y,[b-r,c+r]))
        face[yi,xi]&=((x[xi][None,:]-a)**2+np.maximum(np.maximum(b-y[yi],y[yi]-c),0)[:,None]**2>=r**2)
    for a,b,r in holes:cut(a,b,b,r)
    for seg in slots:
        a,b,k,c=map(float,seg)
        assert a==k and c>b
        cut(a,b,c,.30)
    base=float(face.sum()*dx**2)
    def coverage(z):
        sectors=[[z[slice(*np.searchsorted(y,[j,j+4])),slice(*np.searchsorted(x,[i,i+4]))].sum()
                  for i in range(0,38,4)] for j in range(0,54,4)]
        return np.array(sectors)
    print('Substrate area',round(base,3))
    cells=coverage(face)
    maps=[]; perc=[]; colors=['#0C746F','#075044','#B56825','#0C746F']
    fig,axs=plt.subplots(1,4,figsize=(13,6.2))
    fig.patch.set_facecolor('#F6F5EF')
    fig.subplots_adjust(.035,.13,.966,.80,wspace=.09)
    fig.text(.045,.921,'R O G I    /    H O M E       +       G',color='#0C746F',weight='bold',size=10)
    fig.text(.045,.853,'Copper coverage across the station',color='#153443',weight='bold',size=20)
    for i,(ax,n) in enumerate(zip(axs,LAYERS)):
        rgb=np.asarray(Image.open(d/(n+'.png')).convert('RGB'))
        # A channel contrast threshold at half of the layer hue discards both black holes and white stock.
        img=np.ptp(rgb,axis=2)
        assert 55<img.max()<=255
        copper=np.zeros_like(face)
        copper[:img.shape[0],:img.shape[1]]=img>=(int(img.max())/2)
        copper &= face
        assert copper.sum()>.60*face.sum(), n
        maps.append(100*coverage(copper)/cells)
        perc.append(100*copper.sum()/face.sum())
        print(n,round(perc[-1],2))
        # Downsample only the display. All counts use the source pixels.
        sample=np.array(Image.fromarray(face.astype('uint8')+copper.astype('uint8')).resize((760,1080),Image.Resampling.NEAREST))
        ax.imshow(sample,vmin=0,vmax=2,interpolation='nearest',cmap=ListedColormap(['#f6f5ef','#e4dbc9',colors[i]]))
        ax.axis('off')
        ax.set_title(['Top','Ground','3.3 V','Bottom'][i]+'    '+format(perc[-1],'.1f')+'%',fontsize=12,fontweight='bold',color='#193743',pad=9)
    with (OUT/'tiles.csv').open('w',newline='') as f:
        wr=csv.writer(f,lineterminator='\n');wr.writerow(['x_mm','y_mm','width_mm','height_mm','substrate_mm2',*(n+'_pct' for n in LAYERS)])
        for j in range(14):
            for i in range(10):wr.writerow([4*i,4*j,min(38-4*i,4),min(54-4*j,4),round(cells[j,i]*dx**2,3),*(round(z[j,i],3) for z in maps)])
    for i,k in [(0,3),(1,2)]:
        diff=np.abs(maps[i]-maps[k]);j,u=np.unravel_index(np.argmax(diff),diff.shape)
        print('Opposed layers',LAYERS[i],LAYERS[k],'global delta',round(abs(perc[i]-perc[k]),3),'pp, max tile',round(diff[j,u],3),'pp at',u*4,j*4)
    fig.text(.045,.066,'Viewed from the component side    /    38 × 54 mm    /    Drilled holes, slots and corner cuts excluded',color='#254552',size=11)
    fig.savefig(OUT/'copper.png',dpi=170)
    plt.close(fig)

if __name__=='__main__':
    if len(sys.argv)>1:
        measure(Path(sys.argv[1]))
    else:
        with tempfile.TemporaryDirectory() as tmp:
            export(Path(tmp))
            measure(Path(tmp))
