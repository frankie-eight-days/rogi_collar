"""Compare the two SCK paths with an image-current model, using board-local mm.

Run in the repo root with F and G board.json from the KiCad export pipeline:
  python3 clock_field.py f/board.json g/board.json docs/home/physics

The path is a 1 mA filament at the top copper midplane. It has an opposite
image 2*h below that plane and vertical closures at both IC terminals. The
ideal solid L2 reference excludes apertures, current spreading near launches,
packages, pads, traces carrying other signals, the module and its shield.
The plotted values describe field per unit current for these assumed loops.
No receiver, coupling coefficient, radiation or sensitivity is modeled.
"""
import argparse
import csv
import json
import math
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm, LinearSegmentedColormap
from matplotlib.ticker import FixedLocator, FuncFormatter
from matplotlib.patches import Circle
import numpy as np
from shapely.geometry import LineString, Point, box
from shapely.ops import linemerge

SCK='/Field/LOG_SCK'
SPI=[SCK,'/Field/LOG_CS_N','/Field/LOG_MISO','/Field/LOG_MOSI']
DIELECTRIC=.0994  # mm from F.Cu underside to L2
THICKNESS=.04064  # nominal finished outer copper
H=DIELECTRIC+THICKNESS/2
FACTOR=100.0       # mu0/(4*pi) in nT mm/mA
FR='0d63db9fc84fb347d6b674f1c648d92f8b8706156b500c6cef395bb4ea9f5eef'

def clock_path(board):
    """Order the exact unbranched L1 polyline, checking both endpoints."""
    ts=[t for t in board['tracks'] if t['net']==SCK]
    assert all(t['layer']=='F.Cu' for t in ts)
    assert not any(v['net']==SCK for v in board['vias'])
    line=linemerge([LineString((t['a'],t['b'])) for t in ts])
    assert line.geom_type=='LineString' and line.is_simple
    pins={p['ref']:p['at'] for p in board['pads'] if p['net']==SCK}
    if math.dist(line.coords[0],pins['U1'])>0.01:
        line=LineString(list(line.coords)[::-1])
    assert math.dist(line.coords[0],pins['U1'])<0.01
    assert math.dist(line.coords[-1],pins['U13'])<0.01
    return line

def loop(line,h=H):
    path=np.asarray(line.coords)
    top=np.column_stack((path,np.zeros(len(path))))
    image=top[::-1]-[0,0,h*2]
    return np.vstack((top,image,top[:1]))

def field(path,q):
    """Analytic finite straight-segment Biot–Savart integral. Returns nT/mA."""
    result=np.zeros_like(q,dtype=float)
    for start,end in zip(path,path[1:]):
        r=q-start
        s=q-end
        a=np.linalg.norm(r,axis=-1)
        b=np.linalg.norm(s,axis=-1)
        # u is the oriented tangent. This is the vector form of integrating
        # u cross (q-x) / |q-x|^3 along each finite straight wire.
        scale=(1/a+1/b)/(a*b+(r*s).sum(axis=-1))
        result+=np.cross(r,s)*scale[...,None]
    return result*FACTOR

def quadrature(path,q):
    # Independent 256-midpoint-per-segment check at the sampling axis.
    ans=np.zeros(3)
    for a,b in zip(path,path[1:]):
        ds=(b-a)/256
        dist=q-a-(np.arange(256)[:,None]+.5)*ds
        ans+=(np.cross(ds,dist)/np.linalg.norm(dist,axis=-1)[:,None]**3).sum(axis=0)
    return ans*FACTOR

def run(files,dest):
    dest.mkdir(exist_ok=True,parents=True)
    data=[json.loads(f.read_text()) for f in files]
    assert data[0]['sha']==FR and data[1]['sha']!=FR
    iface=json.loads(Path('mechanical/home/interfaces.json').read_text())
    x,y=iface['module_center_pcb']
    width,height,_=iface['module_size']
    socket=np.array(iface['ipx_center_pcb'])
    body=box(x-width/2,y-height/2,x+width/2,y+height/2)
    lines=[clock_path(board) for board in data]
    # Exact row edges. Distinguish interior runs from pad escapes.
    def interior(board):
        pads={p['pin']:p for p in board['pads'] if p['ref']=='U1'}
        gap=lambda pin,side:pads[pin]['at'][1]+side*max(pads[pin]['size'])/2
        region=box(body.bounds[0],gap('16',1),body.bounds[2],gap('1',-1))
        return sum(LineString([t['a'],t['b']]).intersection(region).length
                   for t in board['tracks'] if t['net'] in SPI and t['layer']=='F.Cu')
    inside=list(map(interior,data))
    assert abs(inside[0]-22.3184)<.001
    # Squared vector magnitude over a 1 mm radius disk around the model
    # socket projection. This catches sensitivity to one arbitrary point.
    xx,yy=np.meshgrid(*[np.arange(-100,101)*.01]*2)
    v=xx**2+yy**2<=1.0
    area=np.stack((xx[v],yy[v]),axis=-1)+socket
    heights=(.5,1.,2.)
    rows=[]
    models=[]
    for rev,line,board,overlap in zip(('F','G'),lines,data,inside):
        path=loop(line)
        models.append(path)
        for nominal in heights:
            z=nominal+THICKNESS/2
            axis=np.r_[socket,z]
            vector=field(path,axis)
            eq=quadrature(path,axis)
            qerr=np.linalg.norm(eq-vector)/np.linalg.norm(vector)
            assert qerr<.0001
            pts=np.column_stack((area,np.full(len(area),z)))
            values=np.linalg.norm(field(path,pts),axis=-1)
            rows.append(dict(revision=rev,board_sha256=board['sha'],
                 height_above_top_copper_mm=nominal,plane_offset_mm=round(H,6),
                 top_spi_between_rows_mm=round(overlap,6),sck_length_mm=round(line.length,6),
                 axis_to_sck_xy_mm=round(line.distance(Point(socket)),6),
                 center_nT_per_mA=round(float(np.linalg.norm(vector)),6),
                 disk_rms_nT_per_mA=round(float(np.sqrt(np.mean(values**2))),6),
                 disk_peak_nT_per_mA=round(float(values.max()),6),
                 axis_quadrature_relative_error=round(float(qerr),9)))
    with (dest/'clock-field.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    # One scale shared by both maps. All displayed fields sampled at z = 1 mm.
    ink='#102e38';teal='#00716e';gray='#425963';paper='#fbfbf9'
    cmap=LinearSegmentedColormap.from_list('clock',
            ['#051828','#11536b','#199184','#b7d0a3','#ffd270','#e45831'])
    bounds=(19.95,33.75,12.15,22.75)
    xx,yy=np.meshgrid(np.linspace(*bounds[:2],553),np.linspace(*bounds[2:],425))
    p=np.stack((xx,yy,np.full_like(xx,1+THICKNESS/2)),axis=-1)
    fig=plt.figure(figsize=(13,7.85),facecolor=paper)
    def text(x,y,s,size=11,c=ink,b=False,**kwargs):
        fig.text(x,y,s,fontsize=size,color=c,weight='bold' if b else 'normal',**kwargs)
    text(.045,.94,'ROGI HOME     /     REV F TO G                                FLASH CLOCK    /    MAGNETIC FIELD MODEL',10,teal,True)
    text(.045,.862,'The flash clock moves away from the antenna connector',22,ink,True)
    text(.045,.809,'Magnetic field magnitude per mA, sampled 1 mm above top copper. Shared scale and board-local axes in mm.',12.5,gray)
    for j,(path,line,res) in enumerate(zip(models,lines,(rows[1],rows[4]))):
        x0=.052+.438*j
        ax=fig.add_axes([x0,.235,.406,.49])
        field_map=np.linalg.norm(field(path,p),axis=-1)
        im=ax.imshow(field_map,origin='upper',extent=(*bounds[:2],*bounds[3:1:-1]),
                     cmap=cmap,norm=LogNorm(vmin=.10,vmax=50),aspect='equal')
        ax.plot(*body.exterior.xy,ls=(0,(4,3)),color='white',lw=1,alpha=.65)
        ax.plot(*line.xy,color='white',lw=2.1)
        ax.plot(*np.array([line.coords[0],line.coords[-1]]).T,'o',mec='white',mfc=ink,mew=1.2,ms=5)
        ax.add_patch(Circle(socket,1,facecolor='none',edgecolor='white',lw=1.4))
        ax.plot(*socket,'+',c='white',ms=7,mew=1.2)
        ax.text(socket[0],socket[1]-1.33,'IPEX',ha='center',color=ink,size=10,weight='bold',bbox=dict(fc='white',alpha=.86,pad=1.9,ec='none'))
        ax.text(20.36,13.24,'U1    E77',color='white',weight='bold',size=10)
        ax.text(20.36,22.10,'SCK',color='white',weight='bold',size=10)
        ax.text(32.7,15.73,'U13',color=ink,weight='bold',size=9,ha='center',bbox=dict(fc='white',alpha=.86,pad=1.9,ec='none'))
        ax.set_xlim(*bounds[:2]);ax.set_ylim(*bounds[3:1:-1])
        ax.tick_params(colors=gray,labelsize=9,length=3)
        ax.set_xticks(range(21,34,2));ax.set_yticks(range(14,23,2))
        for s in ax.spines.values():s.set_visible(False)
        text(x0,.739,f"Rev {res['revision']}     /     {res['axis_to_sck_xy_mm']:.2f} mm to socket axis",13.2,ink,True)
        text(x0,.166,f"Disk RMS    {res['disk_rms_nT_per_mA']:.2f} nT/mA",13,teal,True)
        text(x0+.405,.166,f"Clock run    {res['sck_length_mm']:.2f} mm",11.6,gray,False,ha='right')
    cbar=fig.colorbar(im,cax=fig.add_axes([.915,.259,.013,.442]))
    cbar.ax.tick_params(colors=gray,labelsize=9)
    cbar.ax.yaxis.set_major_locator(FixedLocator([.1,.3,1,3,10,30,50]))
    cbar.ax.yaxis.set_major_formatter(FuncFormatter(lambda x,p:f'{x:g}'))
    cbar.outline.set_visible(False)
    text(.915,.729,'nT/mA',9,gray,True,ha='center')
    text(.052,.105,'White line   /   Clock centerline      ·      Dashed line   /   Module body      ·      Circle   /   1 mm radius around modeled socket axis',10,gray)
    text(.052,.062,'Ideal ground image and straight terminal closures. The module, shield and launches are omitted. Receiver sensitivity requires a radio test.',10,gray)
    fig.savefig(dest/'clock-field.png',dpi=165)
    print('Saved clock-field.csv and clock-field.png')
if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('f',type=Path)
    args.add_argument('g',type=Path)
    args.add_argument('dest',type=Path)
    options=args.parse_args()
    run([options.f,options.g],options.dest)
