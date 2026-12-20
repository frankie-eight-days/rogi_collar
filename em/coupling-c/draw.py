"""Scaled views from the exported conductor polygons, with no manual copper."""
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.path import Path
from matplotlib.patches import PathPatch
from shapely import Point, box, get_parts
from shapely.geometry.polygon import orient
from layout import HERE, WINDOW

ink, mid, dark, fog = '#163448','#415d70','#587d89','#d9e6ed'
gold, purple, orange, green = '#e9a13e','#7446a0','#bf452c','#008273'


def fill(ax,geom,color,z=2,**kwargs):
    for item in get_parts(geom):
        if item.geom_type=='MultiPolygon':
            fill(ax,item,color,z,**kwargs)
        if item.geom_type!='Polygon' or item.area<1e-8:
            continue
        poly = orient(item,sign=1)
        path = Path.make_compound_path(*[Path(r.coords) for r in [poly.exterior,*poly.interiors]])
        ax.add_patch(PathPatch(path,facecolor=color,zorder=z,**kwargs))


def plot(out,geom):
    data,plane,top,vias,cu,profile = geom
    fig = plt.figure(figsize=(14,7.4),facecolor='white')
    fig.text(.04,.938,'Rev C    /    RF copper and return paths',size=21,weight='bold',color=ink)
    fig.text(.04,.887,'KiCad IPC-2581   •   view from the component side   •   dimensions in mm   •   ground vias shown at actual land diameter',size=10.5,color=mid)
    boxes = [(93.15,103.60,85.45,94.65),(99.24,107.45,108.93,114.83),(93.68,95.12,90.71,91.94)]
    labels = ['GNSS   /   5 × 6 opening','LoRa   /   grounded launch','Detail   /   C503 and mic data']
    axes = [fig.add_axes(a) for a in [[.042,.225,.39,.58],[.473,.405,.28,.39],[.79,.405,.18,.39]]]
    for a,(xl,xr,yt,yb),title in zip(axes,boxes,labels):
        frame = box(xl,-yb,xr,-yt)
        a.set(xlim=(xl,xr),ylim=(-yb,-yt),aspect='equal')
        a.set_title(title,color=ink,weight='bold',fontsize=12,loc='left',pad=11)
        def layer(g,col,level=2,**kw):
            fill(a,g.intersection(frame),col,level,**kw)
        layer(profile,'#fdfaf1',0,edgecolor=ink,linewidth=1)
        layer(plane,fog,1,edgecolor='none')
        colors = {data['nets'][k]['net']:gold for k in ('COM','ANTA','ANTB','L1IN','L1FEED')}
        colors.update({'GND':dark, 'Net-(MK701-SD)':purple})
        for n,g in cu['F.Cu'].items():
            layer(g,colors.get(n,'#abb4b7'),3,edgecolor='none')
        for x,y in vias:
            if frame.covers(Point(x,y)):
                a.add_patch(plt.Circle((x,y),.1,facecolor='white',edgecolor=ink,lw=.55,zorder=4))
        for pin,record in out['returns'].items():
            points = record['path_kicad_mm']
            a.plot([p[0] for p in points],[-p[1] for p in points],color='#9affdf',
                   lw=1.4,zorder=5,marker='.',ms=3)
        a.tick_params(labelsize=8,colors=mid,length=3)
        a.yaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda x,p:f'{-x:g}'))
        a.xaxis.set_major_locator(mpl.ticker.MaxNLocator(5))
        a.yaxis.set_major_locator(mpl.ticker.MaxNLocator(5))
        for sp in a.spines.values():
            sp.set_color('#b4cad3')
    a,b,c = axes
    a.plot(*WINDOW.exterior.xy,'--',lw=1.2,color=orange,zorder=6)
    def mark(ax,point,txt,to):
        ax.annotate(txt,xy=point,xytext=to,color=ink,fontsize=9,weight='bold',
                    va='center',ha='center',bbox=dict(facecolor='white',edgecolor='none',alpha=.93,pad=2.5),
                    zorder=7,arrowprops=dict(arrowstyle='-',lw=1,color=ink,shrinkB=1))
    mark(a,(99.18,-86.7),'S1',(96.35,-86.7))
    mark(a,(101.58,-87.2),'S2',(101,-88.64))
    mark(a,(95.79,-93.32),'A4',(94.12,-93.77))
    mark(a,(96.01,-90.26),'R501.1',(95.38,-89.26))
    mark(a,(94.63,-91.28),'C503.1',(94.25,-92.43))
    mark(a,(100.05,-91.75),'Inner ground edge',(100.60,-90.92))
    mark(b,(101.75,-112.90),'TP401',(104.74,-113.52))
    mark(b,(101.72,-111.14),'R402.2',(101.2,-109.73))
    mark(b,(106.61,-110.38),'Switch GND',(105.34,-109.56))
    mark(c,(94.15,-91.59),'SD',(93.95,-91.78))
    mark(c,(94.63,-91.28),'C503.1',(94.67,-90.88))
    c.annotate('',(94.32,-91.42),(94.21,-91.42),zorder=8,
               arrowprops=dict(arrowstyle='|-|',lw=1.25,color=orange,shrinkA=0,shrinkB=0))
    mark(c,(94.265,-91.42),'0.110',(94.54,-91.75))
    fig.text(.475,.321,'The C503 land remains on RF_IN when the part is omitted.',size=11.5,weight='bold',color=ink)
    fig.text(.475,.262,'No top ground fits between that land and the microphone data trace.\nThe first inner layer still provides the RF reference.',color=mid,size=10.3,linespacing=1.55)
    handles = [Patch(color=col,label=label) for col,label in
               [(fog,'In1 ground'),(dark,'Top ground'),(gold,'RF copper'),(purple,'Mic data'),('#abb4b7','Other copper')]]
    handles += [Line2D([],[],color=orange,ls='--',label='GNSS window'),
                Line2D([],[],color='#42bd9f',lw=2,label='Path to via')]
    fig.legend(handles=handles,ncol=7,loc='lower center',bbox_to_anchor=(.5,.075),
               fontsize=10,frameon=False,labelcolor=ink)
    fig.savefig(HERE/'layout.png',dpi=175,bbox_inches='tight',pad_inches=.22)
