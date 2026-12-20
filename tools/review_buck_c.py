"""Audit the fitted Rev C power stage from KiCad IPC-2581, XML and fresh saved-file checks.
Run from the project root with NumPy, SciPy, Matplotlib, Shapely 2 and kicad-cli 10.
No changes to the original KiCad files. Output paths are relative to docs/power-c.
"""
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

import numpy as np
from scipy import sparse
from scipy.ndimage import label
from scipy.sparse.linalg import splu
from shapely import Point, LineString, box, contains_xy, get_parts, union_all
from shapely.affinity import translate

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'em/ac'))
from extract import ANCHORS, copper_pad, lines, zones  # noqa: E402

SRC = ROOT / 'hardware/collar'
DST = ROOT / 'docs/power-c'
BOARD = SRC / 'rogi-collar.kicad_pcb'
LAYERS = ('F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu')
RHO = .01724  # mΩ mm, annealed copper at 20 °C


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def export(d):
    # Take an isolated snapshot. Never save, refill or touch the working editor.
    shutil.copytree(SRC, d / 'project', ignore=shutil.ignore_patterns(
        '*-backups', '*.lck', '*.kicad_prl', 'verification', 'Rogi.3dshapes'))
    pcb = d / 'project' / BOARD.name
    sch = pcb.with_suffix('.kicad_sch')
    assert digest(BOARD) == digest(pcb)
    for args in [
        ['pcb', 'export', 'ipc2581', '-o', d/'board.xml', pcb],
        ['sch', 'export', 'netlist', '--format', 'kicadxml', '-o', d/'sch.xml', sch],
        ['sch', 'erc', '--severity-all', '--exit-code-violations', '-o', d/'erc.rpt', sch],
        ['pcb', 'drc', '--all-track-errors', '--severity-all', '--refill-zones', '--schematic-parity',
         '--exit-code-violations', '--format', 'json', '-o', d/'all.json', pcb],
    ]:
        subprocess.run(['kicad-cli', *args], check=True)
    assert 'ERC messages: 0  Errors 0  Warnings 0' in (d/'erc.rpt').read_text()
    drc = json.loads((d/'all.json').read_text())
    assert all(not drc[k] for k in ('violations', 'unconnected_items', 'schematic_parity'))
    assert digest(BOARD) == digest(pcb)


def approx(x):
    return round(float(x), 6)


def earth(p):
    """IPC uses +Y up. Translate to a local board origin, retaining +Y up."""
    return translate(p, xoff=-100, yoff=100)


def read(d):
    pcb = ET.parse(d/'board.xml')
    sch = ET.parse(d/'sch.xml')
    for t in pcb.iter():
        t.tag = t.tag.split('}')[-1]
    primitives = {p.get('id'): p[0] for p in pcb.findall('.//EntryStandard')}
    holes = {a.get('name'): float(a.find('PadstackHoleDef').get('diameter'))
             for a in pcb.findall('.//PadStackDef') if a.find('PadstackHoleDef') is not None}
    stack = {s.get('layerOrGroupRef'): float(s.get('thickness'))
             for s in pcb.find('.//Stackup').iter('StackupLayer')}
    pin_net = {n.get('ref')+'.'+n.get('pin'): net.get('name')
               for net in sch.findall('nets/net') for n in net.findall('node')}
    cells = {c.get('ref'): c.findtext('value') for c in sch.findall('components/comp')}
    expect = {'U202':'TPS63900DSKR', 'L201':'2u2', 'R205':'511R', 'R206':'13k3',
              'C202':'22u', 'C203':'22u', 'C603':'10u'}
    assert all(cells[n] == value for n,value in expect.items())
    for pins in ('U202.1 U202.10 C202.1 BT201.1', 'U202.6 C203.1 C603.1 U204.1',
                 'U202.2 U202.3 U202.8 U202.11 R205.2 R206.2 C202.2 C203.2 C603.2 J801.5',
                 'U202.4 R205.1', 'U202.5 R206.1', 'U202.7 L201.2', 'U202.9 L201.1'):
        assert len({pin_net[p] for p in pins.split()}) == 1, pins
    nets, tracks, pads, fills, drilled = {}, {}, {}, {}, {}
    for key in [*LAYERS, 'F.Mask', 'F.Paste']:
        copper, routes, lands, fill, via = defaultdict(list), defaultdict(list), {}, defaultdict(list), {}
        for s in pcb.find(f'.//LayerFeature[@layerRef="{key}"]').findall('Set'):
            n = s.get('net')
            for pad in s.findall('Pad'):
                ref = pad.find('PinRef')
                g = earth(copper_pad(pad, primitives))
                copper[n].append(g)
                if ref is not None:
                    name = ref.get('componentRef')+'.'+ref.get('pin')
                    if key in LAYERS and name.split('.')[0] in expect:
                        assert pin_net[name] == n, (name,n,pin_net[name])
                    lands[name] = g
                elif key == 'F.Cu':
                    drill = holes[pad.get('padstackDefRef')]
                    via[tuple(map(approx,g.centroid.coords[0]))] = (n, drill)
            if key in LAYERS:
                for ls, w in lines([s]):
                    q = earth(ls)
                    routes[n].append((q,w))
                    copper[n].append(q.buffer(w/2))
                for q in zones([s]):
                    g = earth(q)
                    fill[n].append(g)
                    copper[n].append(g)
        nets[key] = {n:union_all(shapes) for n,shapes in copper.items()}
        tracks[key], pads[key] = routes, lands
        fills[key] = {n:union_all(gs) for n,gs in fill.items()}
        if key=='F.Cu':
            drilled=via
    assert len(drilled)==175
    assert 'GND' in fills['In1.Cu'] and stack['In1.Cu']==.01520
    return stack, pin_net, nets, tracks, pads, fills, drilled


def resistance(plane, srcs, sinks, pitch, t, field):
    """DC equal-potential via ports. The finite sheet has insulating outer boundaries.
    A 0.2 mm drill is a contact in the sheet, no barrel or plating resistance.
    A square cell joined to four neighbors models one square per conduction edge.
    """
    x=np.arange(-6.0+pitch/2, 1.5,pitch)
    y=np.arange(-11.0+pitch/2,-5.7,pitch)
    X,Y=np.meshgrid(x,y)
    active=contains_xy(plane,X,Y)
    ids,_=label(active)
    terminals=[((X-p.x)**2+(Y-p.y)**2 <= .1**2) for p in [*srcs,*sinks]]
    island=int(ids[terminals[0]][0])
    assert island>0 and all(np.all(ids[m]==island) and m.any() for m in terminals)
    mask=ids==island
    index=np.full(mask.shape,-1,int)
    index[mask]=np.arange(mask.sum())
    electrodes=[index[m] for m in terminals]
    boundary=np.concatenate(electrodes)
    assert len(np.unique(boundary)) == len(boundary)
    free=np.setdiff1d(index[mask],boundary)
    pairs=[]
    for a,b in [(index[:,1:],index[:,:-1]),(index[1:,:],index[:-1,:])]:
        good=(a>=0)&(b>=0)
        pairs.append(np.array([a[good],b[good]]))
    p,q=np.hstack(pairs)
    n=int(mask.sum())
    a=sparse.coo_matrix((np.ones(len(p)),(p,q)),shape=(n,n)).tocsr()
    a=a+a.T
    lap=sparse.diags(np.array(a.sum(axis=1)).ravel())-a
    # Solve for one unit of injected current, grounding the four EP contacts.
    # The other capacitor port floats at equipotential instead of being a sink.
    row=np.r_[free,*electrodes[:len(srcs)]]
    col=np.r_[np.arange(len(free)), *[np.full(len(m),len(free)+j)
                                     for j,m in enumerate(electrodes[:len(srcs)])]]
    projection=sparse.coo_matrix((np.ones(len(row)),(row,col)),shape=(n,len(free)+len(srcs))).tocsc()
    M=(projection.T @ lap @ projection).tocsc()
    B=np.zeros((M.shape[0],len(srcs)))
    B[-len(srcs):,:]=np.eye(len(srcs))
    result=splu(M).solve(B)
    # Voltages in mV with 1 A drive. Check current conservation at the sink.
    full=projection @ result
    sinkflow=-(lap@full)[np.concatenate(electrodes[len(srcs):])].sum(axis=0)
    assert np.allclose(sinkflow,1,atol=1e-7)
    if pitch == .025:
        # Edge currents averaged back onto grid nodes. Outside edges are insulated.
        field.update(x=x,y=y)
        for j in range(len(srcs)):
            drop=full[:,j]
            current=[]
            for i in range(2):
                r,s=pairs[i]
                edge=drop[s]-drop[r]
                val=np.bincount(np.r_[r,s],weights=np.r_[edge,edge],minlength=n)/(2*pitch)
                current.append(val)
            field[j]=np.full(mask.shape,np.nan)
            field[j][mask]=np.hypot(*current)
    R=result[-len(srcs):,:]*RHO/t
    assert np.allclose(R,R.T)
    return dict(grid_um=round(pitch*1000,3),nodes=n,R_mohm=R.round(6).tolist())


def run(d):
    stack, pin, nets, tracks, pads, fills, vias = read(d)
    F=pads['F.Cu']
    ep=F['U202.11']
    fp=nets['F.Cu']['GND']
    plane=fills['In1.Cu']['GND']
    assert any(g.covers(ep.centroid) and g.covers(F['U202.8'].centroid)
               for g in get_parts(fp))
    drc=json.loads((d/'all.json').read_text())
    checks={key:len(drc[key]) for key in ('violations','unconnected_items','schematic_parity')}
    checks['ignored_checks']=[item['key'] for item in drc['ignored_checks']]
    checks['kicad_version']=drc['kicad_version']
    local=['C202.1','C202.2','C203.1','C203.2','U202.11']
    ports={p:[Point(xy) for xy,(n,w) in vias.items() if F[p].covers(Point(xy))] for p in local}
    for p,vs in ports.items():
        assert len(vs)==(4 if p=='U202.11' else 1)
        for v in vs:
            assert vias[tuple(v.coords[0])]==(pin[p],.2)
            if pin[p]=='GND':
                assert plane.covers(v.buffer(.2))
    paste=union_all([shape for name,shape in pads['F.Paste'].items()
                     if name.startswith('U202.') and ep.covers(shape.centroid)])
    assert len(get_parts(paste))==2 and ep.covers(paste)
    assert all(paste.covers(p.buffer(.1)) for p in ports['U202.11'])
    assert all(F['U202.'+str(i)].equals_exact(pads['F.Mask']['U202.'+str(i)],1e-5)
               for i in range(1,12))
    data=dict(board_sha256=digest(BOARD),refilled_drc=checks,dielectric1_mm=stack['DIELECTRIC_1'],
              outer_copper_mm=stack['F.Cu'],plane_copper_mm=stack['In1.Cu'],
              ep_paste_coverage_pct=approx(100*paste.area/ep.area),
              ep_via_offsets_mm=sorted([approx(p.x-ep.centroid.x),approx(p.y-ep.centroid.y)] for p in ports['U202.11']),
              via_in_pads={k:len(vs) for k,vs in ports.items()})
    def series(k,a,b):
        net=pin[a];start=F[a].centroid;end=F[b].centroid
        path=LineString([start,end])
        segments=tracks['F.Cu'][net]
        if k in ('VIN','VOUT'):
            segments=[(s,w) for s,w in segments if path.buffer(.13).covers(s)]
        assert len(segments)>0
        assert len({w for s,w in segments}) == 1
        lengths=sum(s.length for s,w in segments)
        w=segments[0][1]
        shape=union_all([s.buffer(w/2) for s,w in segments])
        assert len(get_parts(shape))==1 and shape.covers(start) and shape.covers(end)
        area=shape.difference(union_all([F[a],F[b]])).area
        resistance=lengths*RHO/(w*stack['F.Cu'])
        print(k,'length',lengths,'coverage',shape.intersection(plane).area/shape.area,'top_other_gap',min((shape.distance(g),n or '') for n,g in nets['F.Cu'].items() if n!=net))
        data[k]=dict(centerline_mm=approx(lengths),width_mm=w,
                     trace_outside_lands_mm2=approx(area),trace_only_mohm=approx(resistance),
                     In1_under_trace_pct=approx(100*plane.intersection(shape).area/shape.area),
                     In1_under_exposed_strip_pct=approx(100*plane.intersection(shape.difference(union_all([F[a],F[b]]))).area/area),
                     nearest_other_net_mm=approx(min(shape.distance(g) for n,g in nets['F.Cu'].items() if n!=net)))
    for k,a,b in [('VIN','U202.10','C202.1'),('VOUT','U202.6','C203.1'),('LX1','U202.9','L201.1'),
                  ('LX2','U202.7','L201.2'),('CFG2','U202.4','R205.1'),('CFG3','U202.5','R206.1')]:
        series(k,a,b)
    paths=[]
    for p in ('C202.2','C203.2'):
        start=ports[p][0]
        end=min(ports['U202.11'],key=start.distance)
        path=LineString([start,end])
        bend = end.y + math.copysign(.20, end.y-start.y)
        ref_path=LineString([start,(start.x+abs(start.y-bend),bend),(end.x-.20,bend),end])
        paths.append(ref_path)
        gnd_top=any(part.covers(start) and part.covers(ep.centroid) for part in get_parts(fp))
        local=fp.intersection(box(-7,-11,2,-5)).buffer(-.125)
        wide=any(q.covers(start) and q.covers(ep.centroid) for q in get_parts(local))
        data[p]=dict(top_copper_contiguous=gnd_top,front_local_025mm_corridor=wide,
                 direct_top_line=fp.covers(LineString([start,ep.centroid])),
                 nearest_EP_via_mm=approx(start.distance(end)),
                 direct_chord_clear=plane.covers(path),path_to_EP_mm=approx(ref_path.length),
                 narrowest_radial_room_mm=approx(ref_path.distance(plane.boundary)))
        assert plane.covers(ref_path.buffer(.125))
    switch={pin['U202.9'],pin['U202.7']}
    assert all(n not in switch for n,w in vias.values())
    assert all(not switch.intersection(nets[layer]) for layer in LAYERS[1:])
    lx=union_all([nets['F.Cu'][n] for n in sorted(switch)])
    pin_names=set(ANCHORS.values())
    rf=union_all([nets['F.Cu'][pin[p]] for p in pin_names])
    data['selected_rf_nets']=sorted(pin[p] for p in pin_names)
    data['nearest_selected_RF_mm']=approx(lx.distance(rf))
    data['rf_spacing_mm']={k:approx(lx.distance(nets['F.Cu'][pin[p]])) for k,p in ANCHORS.items()}
    data['full_LX_copper_mm2']=approx(lx.area)
    data['plane_under_full_LX_pct']=approx(100*plane.intersection(lx).area/lx.area)
    data['minimum_plane_border_at_LX_mm']=approx(lx.distance(plane.boundary))
    data['pad_to_circle_mm']={name:approx(14.55-max(math.hypot(x,y) for x,y in F[name].envelope.exterior.coords)) for name in ['L201.1','C202.2','U203.3','U201.3']}
    for k in ('C202.2','C203.2'):print(k,data[k])
    print('metal',data['plane_under_full_LX_pct'],data['minimum_plane_border_at_LX_mm'])
    print('closed',len(get_parts(fp)),len(get_parts(plane)))
    srcs=[ports['C202.2'][0],ports['C203.2'][0]]
    data['dc_contact_order']=['C202.2','C203.2']
    field={}
    data['sheet_solve']=[resistance(plane,srcs,ports['U202.11'],h,stack['In1.Cu'],field)
                         for h in (.05,.025,.0125)]
    assert np.max(np.abs(np.array(data['sheet_solve'][-1]['R_mohm'])-
                         data['sheet_solve'][-2]['R_mohm'])) < .05
    print(data['sheet_solve'])
    (DST/'review-layout.json').write_text(json.dumps(data,indent=2)+'\n')
    diagram(data,pin,nets,F,plane,ports,paths,paste,field)


def diagram(data,pin,nets,F,plane,ports,paths,paste,field):
    import matplotlib as mpl
    mpl.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle
    from shapely.plotting import patch_from_polygon
    navy='#102d42'; grey='#4b6778'; green='#00786d'; blue='#315aac'
    rust='#bd4a21'; aubergine='#6b4999'
    plt.rcParams.update({'text.color':navy,'axes.labelcolor':grey,'xtick.color':grey,
                         'ytick.color':grey,'font.size':10,'font.family':'DejaVu Sans'})
    fig=plt.figure(figsize=(14.5,11.25))
    def write(x,y,t,size=11,color=navy,weight='normal',ha='left'):
        fig.text(x,y,t,fontsize=size,weight=weight,color=color,ha=ha)
    write(.05,.95,'ROGI     /     COLLAR    •    REV C         /         U202   TPS63900',10,green,'bold')
    write(.05,.895,'How the two capacitor returns reach ground',24,navy,'bold')
    write(.05,.858,'Both ground paths pass through the first inner plane. Supply via clearances interrupt the shortest straight lines.',11.8,grey)
    def title(x,y,n,text):
        write(x,y,n,13.4,green,'bold')
        write(x+.035,y,text,13.4,navy,'bold')
    title(.05,.796,'01','Front copper and nearby pads')
    title(.634,.796,'02','Exposed pad and stencil')
    # Display the top as viewed from the component side, IPC coordinates +Y up.
    def axes(rect,bounds):
        a=fig.add_axes(rect)
        a.set_aspect('equal')
        a.set_xlim(bounds[0],bounds[2]);a.set_ylim(bounds[1],bounds[3])
        a.axis('off')
        return a,box(*bounds)
    def shape(a,p,col,edge='none',width=.5,**kw):
        for g in get_parts(p):
            if g.geom_type=='Polygon' and g.area>1e-9:
                a.add_patch(patch_from_polygon(g,fc=col,ec=edge,lw=width,**kw))
    def txt(a,x,y,t,color=navy,size=9):
        a.text(x,y,t,color=color,weight='bold',size=size,ha='center',va='center')
    a,view=axes([.05,.515,.545,.258],[-7.09,-10.52,1.32,-6.43])
    shape(a,view,'#f2f6f8')
    highlights={'GND':'#c7d9e0',pin['U202.6']:green,pin['U202.10']:blue,pin['U202.9']:rust,pin['U202.7']:aubergine}
    for n,g in nets['F.Cu'].items():
        if g.intersects(view):
            shape(a,g.intersection(view),highlights.get(n,'#dee5e8'))
    for p in ['L201.1','L201.2','C202.1','C202.2','C203.1','C203.2','U202.11']:
        shape(a,F[p],'none',navy,.62)
    for vs in ports.values():
        for p in vs:a.add_patch(Circle(p.coords[0],.1,fc=navy,ec='white',lw=.8))
    txt(a,-5.87,-7.08,'LX2','white',10)
    txt(a,-5.87,-9.08,'LX1','white',10)
    txt(a,-5.87,-8.08,'L201')
    txt(a,-.32,-8.40,'U202')
    txt(a,-3.35,-6.61,'C203   /   VOUT',green)
    txt(a,-3.35,-10.24,'C202   /   VIN',blue)
    txt(a,-3.37,-8.02,'4.83 mm','white',8.7)
    txt(a,-3.37,-8.77,'4.58 mm','white',8.7)
    a.plot([-.15,.85],[-10.26,-10.26],c=navy,lw=2)
    txt(a,.35,-10.10,'1 mm',size=8)
    b,view=axes([.637,.515,.305,.258],[-2.13,-9.69,1.49,-7.11])
    shape(b,view,'#f2f6f8')
    for n in range(1,12):
        q=F['U202.'+str(n)]
        shape(b,q,'#cedde4',navy,.78)
        if n<=10:txt(b,*q.centroid.coords[0],str(n),navy,8.3)
    shape(b,paste,'#73c2b3',green,.72)
    for v in ports['U202.11']:
        b.add_patch(Circle(v.coords[0],.1,fc=navy,ec='white',lw=.9))
    txt(b,-.32,-8.03,'11',navy,9.2)
    write(.05,.482,'Dark circles mark 0.20 mm drills. Both LX routes stay on the front.',10.7,grey)
    write(.634,.482,'83.8% paste on pad 11. Fill and cap its vias.',10.4,grey)
    solved=data['sheet_solve'][-1]['R_mohm']
    for j,(left,cap,n) in enumerate([(.05,'C202','03'),(.531,'C203','04')]):
        title(left,.418,n,cap+'    /    '+('input' if j==0 else 'output')+' ground return')
        a,view=axes([left,.122,.416,.273],[-6,-10.95,1.5,-5.75])
        shape(a,view,'#d9e5eb',zorder=-2)
        q=a.pcolormesh(field['x'],field['y'],field[j],norm=mpl.colors.LogNorm(.012,1.1),
                       shading='auto',cmap='magma',rasterized=True)
        start=ports[cap+'.2'][0]
        for v in [*ports['U202.11'],start]:
            a.add_patch(Circle(v.coords[0],.10,fc='white',ec='#081026',lw=.9,zorder=5))
        end=min(ports['U202.11'],key=start.distance)
        a.plot([start.x,end.x],[start.y,end.y],ls=(0,(3,2)),lw=1.2,c='#02dbfc',zorder=4)
        a.plot(*paths[j].xy,lw=1.3,c='white',zorder=4)
        for pinid in ['C202.1','C203.1']:
            v=ports[pinid][0]
            a.add_patch(Circle(v.coords[0],.1,fc=navy,ec='white',lw=.9,zorder=5))
        txt(a,-.27,-8.4,'EP','white',9)
        txt(a,-5.07,start.y,cap,'white',10)
        a.text(.045,.887,f"{solved[j][j]:.2f} mΩ     /     DC sheet only",transform=a.transAxes,
               va='center',color='white',weight='bold',size=10)
    cax=fig.add_axes([.054,.082,.222,.013])
    cb=fig.colorbar(q,cax=cax,orientation='horizontal',ticks=[.02,.1,.5,1.])
    cb.ax.set_xticklabels(['0.02','0.1','0.5','1'])
    cb.ax.tick_params(labelsize=9,length=2)
    write(.054,.105,'Sheet current per 1 A drive  (A/mm)',9.6,navy,'bold')
    write(.331,.090,'White shows a clear route. The cyan chord crosses a supply antipad.',10.6,navy,'bold')
    write(.331,.058,'DC spreading model only. Inductance, barrel loss and package impedance are excluded.',10.5,grey)
    fig.savefig(DST/'review-returns.png',dpi=168)
    plt.close(fig)

if __name__=='__main__':
    with TemporaryDirectory() as tmp:
        folder=Path(tmp)
        export(folder)
        run(folder)
