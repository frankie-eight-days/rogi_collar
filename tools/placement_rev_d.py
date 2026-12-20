"""Rebuild docs/collar-placement.png from a live KiCad 10 IPC-2581 export.

Run from anywhere with kicad-cli on PATH and Matplotlib available. The electrical
identities and site counts are checked before writing the Rev D guide.
"""
from collections import defaultdict
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib import patheffects as fx
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Polygon, FancyBboxPatch

ROOT=Path(__file__).resolve().parents[1]
PCB=ROOT/'hardware/collar/rogi-collar.kicad_pcb'
OUT=ROOT/'docs/collar-placement.png'
RF={'L401':'3n3','C401':'5p1','C405':'2p7','L405':'10nH','C412':'3p3'}
POWER={'Y301':'32 MHz / 10 pF','U601':'LIS2DW12TR','U201':'XB6166IS','U202':'TPS63900DSKR','R201':'1k','R203':'100k','R204':'47k','C202':'22u','C203':'22u','L201':'2u2','R205':'511R','R206':'13k3'}
EMPTY={'C407','C408','C413','C502','C503'}
BARE={'J801','TP401','TP501'}
INK='#153449'
SUB='#405f72'
GRAY='#dde7eb'
BLUE='#2459aa'
TEAL='#00756e'
PLUM='#7f4498'
RED='#ac411e'
PALETTE={
    'fit':(INK,'#c9dee3'),
    'RF':(PLUM,'#dec6ef'),
    'power':(BLUE,'#bbd6fa'),
    'empty':(RED,'#fce7d9'),
    'board':(TEAL,'#a3dfd6')
}


def location(node):
    return float(node.get('x')),float(node.get('y'))


def polygon(node):
    pts=[location(seg) for seg in node if seg.tag in ('PolyBegin','PolyStepSegment')]
    assert len(pts)>=4 and node.find('PolyStepCurve') is None
    return pts


def read_export():
    with TemporaryDirectory() as temp:
        path=Path(temp)/'ipc.xml'
        subprocess.run(['kicad-cli','pcb','export','ipc2581','-o',path,PCB],check=True)
        root=ET.parse(path)
    for node in root.iter():
        node.tag=node.tag.rsplit('}',1)[-1]
    profile=polygon(root.find('.//Profile/Polygon'))
    components={e.get('refDes'):e for e in root.findall('.//Component')}
    dnp={r for r,e in components.items() if e.get('part').endswith('_DNP')}
    bare={r for r,e in components.items() if e.get('mountType')=='OTHER'}
    back={r for r,e in components.items() if e.get('layerRef')=='B.Cu'}
    assert len(components)==85 and back=={'BT201'} and dnp==EMPTY and bare==BARE
    assert components['BT201'].get('packageRef').startswith('MY_2032_12_')
    for ref,value in {**RF,**POWER}.items():
        assert components[ref].get('part').endswith('_'+value),ref
    primitives={e.get('id'):e[0] for e in root.findall('.//EntryStandard')}
    lands=defaultdict(list)
    for side in ['F','B']:
        layer=root.find(f'.//LayerFeature[@layerRef="{side}.Cu"]')
        for pad in layer.findall('Set/Pad'):
            pin=pad.find('PinRef')
            if pin is None or pin.get('pin').startswith('NPTH'):
                continue
            primitive=primitives[pad.find('StandardPrimitiveRef').get('id')]
            x,y=location(pad.find('Location'))
            rot=pad.find('Xform')
            angle=float(rot.get('rotation',0)) if rot is not None else 0.
            if primitive.tag=='Circle':
                w=h=float(primitive.get('diameter'))
                rad=w/2
            else:
                assert primitive.tag in ('RectCenter','RectRound')
                w,h,rad=[float(primitive.get(k,0)) for k in ('width','height','radius')]
            ref=pin.get('componentRef')
            assert components[ref].get('layerRef')==side+'.Cu',ref
            lands[ref].append((x,y,w,h,rad,angle,pin.get('pin')))
    holes=[(*location(e),float(e.get('diameter'))/2) for e in root.findall('.//Hole')
           if e.get('platingStatus')=='NONPLATED']
    assert set(lands)==set(components) and len(holes)==4
    fab=root.find('.//LayerFeature[@layerRef="B.Fab"]/Set[@componentRef="BT201"]/Features/UserPrimitiveRef')
    part=root.find('.//EntryUser[@id="'+fab.get('id')+'"]/UserSpecial/Contour/Polygon')
    nets={p.find('PinRef').get('pin'):s.get('net').split('/')[-1]
          for s in root.findall('.//LayerFeature[@layerRef="B.Cu"]/Set') for p in s.findall('Pad')
          if p.find('PinRef') is not None and p.find('PinRef').get('componentRef')=='BT201'}
    assert nets=={'1':'PACK_P','2':'CELL_N'}
    return profile,components,lands,holes,polygon(part)


def group(ref):
    return ('power' if ref in POWER else 'RF' if ref in RF else 'empty' if ref in EMPTY
            else 'board' if ref in BARE else 'fit')


def draw_pad(ax,pad,kind):
    x,y,w,h,rad,angle,_=pad
    color,fill=PALETTE[kind]
    edge=color if kind!='fit' else 'none'
    if w==h and abs(2*rad-w)<1e-6:
        ax.add_patch(Circle((x,y),w/2,facecolor=fill,edgecolor=edge,lw=.55,zorder=2))
    else:
        shape=FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle=f'round,pad=0,rounding_size={rad}',
                             facecolor=fill,edgecolor=edge,lw=.64,zorder=2)
        shape.set_transform(mpl.transforms.Affine2D().rotate_deg_around(x,y,angle)+ax.transData)
        ax.add_patch(shape)


def outline(ax,outline_pts,holes,back=False):
    ax.set_aspect('equal')
    ax.set(xlim=(114.75,85.25) if back else (85.25,114.75), ylim=(-114.75,-85.55))
    ax.axis('off')
    ax.add_patch(Polygon(outline_pts,closed=True,ec=INK,lw=1.25,fc='#fcfefe',zorder=0))
    for x,y,r in holes:
        ax.add_patch(Circle((x,y),r,fc='#2e5362',ec='white',lw=.45,zorder=5))


def draw():
    board,comps,lands,holes,holder=read_export()
    mpl.rcParams.update({'font.family':'DejaVu Sans','text.color':INK})
    fig=plt.figure(figsize=(16.8,11.9),facecolor='white')
    def text(x,y,txt,size=10,weight='normal',color=INK,**kw):
        return fig.text(x,y,txt,fontsize=size,weight=weight,color=color,**kw)
    def rule(x1,x2,y):
        fig.add_artist(Line2D([x1,x2],[y,y],lw=.9,color=GRAY,transform=fig.transFigure))
    text(.034,.956,'ROGI   /   COLLAR   •   REV D',11,'bold',TEAL)
    text(.966,.956,'PLACEMENT REVIEW     /     IPC-2581',9.5,'bold',SUB,ha='right')
    text(.033,.904,'Component locations',28,'bold')
    text(.034,.871,'Front view   ·   76 proposed parts, 5 empty tuning sites and 3 bare PCB features. The flat edge is at the top.',11.4,color=SUB)
    rule(.034,.966,.852)
    ax=fig.add_axes([.021,.052,.565,.787])
    outline(ax,board,holes)
    for ref in sorted(comps):
        if ref=='BT201':
            continue
        for pad in lands[ref]:
            draw_pad(ax,pad,group(ref))
    for ref,comp in comps.items():
        if ref=='BT201':
            continue
        x,y=location(comp.find('Location'))
        color=PALETTE[group(ref)][0]
        pads=lands[ref]
        rotation=0
        if len(pads)==2:
            if abs(pads[0][1]-pads[1][1])>abs(pads[0][0]-pads[1][0]):
                rotation=90
        size=7.5 if group(ref) in ['power','RF','empty'] else 7.1
        if ref.startswith(('U','Y','TP','MK','AE','L50')):
            size=8.3
        if ref=='MK701':
            x+=.23
        if ref=='U401':
            size=6.5
        if ref=='J801':
            y+=1.38
            size=12
        if ref in ('U301','U501'):
            size=14
            ax.text(x,y-.45,{'U301':'STM32WLE5','U501':'ZOE-M8Q'}[ref],fontsize=9.4,weight='bold',
                    ha='center',va='center',zorder=6,path_effects=[fx.withStroke(linewidth=2.0,foreground='white')])
            y+=.2
        ax.text(x,y,ref,ha='center',va='center',rotation=rotation,color=color,fontsize=size,weight='bold',
                zorder=7,path_effects=[fx.withStroke(linewidth=2.2,foreground='white')])
    fig.add_artist(Line2D([.598,.598],[.056,.833],color=GRAY,lw=1.05,transform=fig.transFigure))
    x0=.622
    text(x0,.812,'Battery holder on the reverse',15,'bold')
    text(x0,.782,'BT201   ·   MY-2032-12   ·   Viewed from the back',10.3,color=SUB)
    bx=fig.add_axes([.657,.514,.268,.249])
    outline(bx,board,holes,back=True)
    bx.add_patch(Polygon(holder,closed=True,fc='#e8f2f4',ec=SUB,lw=.9,zorder=1))
    for pad in lands['BT201']:
        draw_pad(bx,pad,'board')
        bx.text(*pad[:2], '−' if pad[-1]=='2' else '+',ha='center',va='center',color=INK,
                fontsize=13,weight='bold',zorder=6)
    bx.text(100,-98.0,'BT201',ha='center',va='center',fontsize=10.8,weight='bold')
    bx.text(100,-107.1,'CELL −',ha='center',va='center',fontsize=8.7,weight='bold',color=TEAL)
    text(x0,.487,'The center pad contacts cell negative. Both tabs are positive.',9.7,color=SUB)
    rule(x0,.966,.468)
    text(x0,.433,'Rev D assembly checks',14.4,'bold')
    text(x0,.400,'Clock, motion and GNSS',11,'bold',BLUE)
    text(x0,.373,'Y301    NDK NX2016SA    ·    32 MHz, 10 pF',10.2)
    text(x0,.347,'U601    Pin 1 lower left    ·    81% paste area',10.2)
    text(x0,.323,'C503 stays empty. Fill and cap its ground via.',9.1,color=RED)
    text(x0,.288,'915 MHz matching network',11,'bold',PLUM)
    text(x0,.263,'L401   3.3 nH     ·     C401   5.1 pF     ·     C405   2.7 pF',10.2)
    text(x0,.240,'L405   10 nH     ·     C412   3.3 pF',10.2)
    rule(x0,.966,.220)
    text(x0,.190,'Leave empty',11,'bold',RED)
    text(x0,.163,'C407, C408, C413, C502 and C503',10.2)
    text(x0,.132,'Bare PCB features',11,'bold',TEAL)
    text(x0,.104,'J801   Tag-Connect     ·     TP401   Strap wire',10.2)
    text(x0,.079,'TP501   GNSS safe boot',10.2)
    rule(.034,.966,.049)
    text(.034,.018,'Labels identify footprint origins over copper lands. The rear outline follows the fabrication layer. Verify polarity, pin 1 and rotation in the assembly preview.',9.35,color=SUB)
    fig.savefig(OUT,dpi=170,facecolor='white')
    plt.close(fig)
    print('Wrote',OUT,'from',len(comps),'IPC component records.')


if __name__=='__main__':
    draw()
