"""Use public KiCad CLI exports. No direct access to native design internals."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import xml.etree.ElementTree as ET
import json
from math import dist
from collections import defaultdict
from shapely import LineString, Point, Polygon, box, union_all, get_parts
from shapely.affinity import rotate

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1] / 'hardware/collar/rogi-collar'
# Identify each net by an unambiguous terminal, then use connectivity from XML.
ANCHORS = {
    'LP': 'U301.22', 'RXP': 'U301.20', 'RXN': 'U301.21', 'BIAS': 'U301.24',
    'TXA': 'C401.1', 'TXB': 'C403.1', 'TXC': 'C404.2', 'SWT': 'U401.1',
    'SWR': 'U401.3', 'COM': 'U401.5', 'ANTA': 'R402.1', 'ANTB': 'R402.2',
    'L1IN': 'U501.A4', 'L1FEED': 'R501.1'}
CUT = (97.50, -90.26)
# IPC-2581 uses +Y up. This revision's GNSS opening begins at x=97.5.
WINDOWS = [(99.68, -113.93, 110.66, -102.76), (93.77, -93.9, 103.1, -85.42)]


def export():
    with TemporaryDirectory(dir=HERE) as temp:
        base = Path(temp)
        subprocess.run(['kicad-cli', 'pcb', 'export', 'ipc2581', '-o', base/'b.xml',
                        PROJECT.with_suffix('.kicad_pcb')], check=True)
        subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '--format', 'kicadxml',
                        '-o', base/'s.xml', PROJECT.with_suffix('.kicad_sch')], check=True)
        return extract(base/'b.xml', base/'s.xml')


def xy(e, prefix=''):
    return tuple(round(float(e.get(prefix + c)), 5) for c in ('XY' if prefix else 'xy'))


def copper_pad(p, primitives):
    x, y = xy(p.find('Location'))
    t = primitives[p.find('StandardPrimitiveRef').get('id')]
    if t.tag == 'Circle':
        return Point(x, y).buffer(float(t.get('diameter'))/2)
    assert t.tag in ('RectCenter', 'RectRound'), t.tag
    w, h = float(t.get('width'))/2, float(t.get('height'))/2
    r = float(t.get('radius', 0))
    geom = box(x-w+r, y-h+r, x+w-r, y+h-r)
    if r:
        geom = geom.buffer(r)
    rot = p.find('Xform')
    return geom if rot is None else rotate(geom, float(rot.get('rotation', 0)), origin=(x,y))


def zones(sets):
    shapes = []
    for s in sets:
        for polygon in s.findall('.//Polygon'):
            assert all(v.tag in ('PolyBegin', 'PolyStepSegment') for v in polygon)
            # KiCad's contour may walk slit bridges to interior voids.
            poly = Polygon([xy(v) for v in polygon])
            assert abs(poly.buffer(0).area - poly.area) < 1.e-4
            shapes.append(poly.buffer(0))
    return shapes


def lines(sets):
    for s in sets:
        assert not s.findall('.//Arc')
        for k in s.findall('.//Line'):
            yield LineString([xy(k, 'start'), xy(k, 'end')]), float(k[0].get('lineWidth'))


def extract(board, schematic):
    b, s = ET.parse(board), ET.parse(schematic)
    for e in b.iter():
        e.tag = e.tag.rsplit('}', 1)[-1]
    st = b.find('.//Stackup')
    layers = {e.get('layerOrGroupRef'): float(e.get('thickness')) for e in st.iter('StackupLayer')}
    def dielectric(layer, prop='DIELECTRIC_CONSTANT'):
        return float(b.find(f'.//Spec[@name="{layer}_1"]/Dielectric[@type="{prop}"]/Property').get('value'))
    stack = dict(status=st.get('stackupStatus'), height=layers['DIELECTRIC_1'],
                 er=dielectric('DIELECTRIC_1'), tan_delta=dielectric('DIELECTRIC_1','LOSS_TANGENT'),
                 copper=layers['F.Cu'], mask=layers['F.Mask'], mask_er=dielectric('F.Mask'))
    primitives = {e.get('id'): e[0] for e in b.findall('.//EntryStandard')}
    def layer(name):
        nets = defaultdict(list)
        for net in b.find(f'.//LayerFeature[@layerRef="{name}"]').findall('Set'):
            nets[net.get('net')].append(net)
        return nets
    f, ref = layer('F.Cu'), layer('In1.Cu')
    ground = union_all(zones(ref['GND']))
    assert 500 < ground.area < 680
    ground_items = zones(f['GND'])
    ground_items += [ln.buffer(w/2) for ln, w in lines(f['GND'])]
    vias, g_pins, g_shapes = [], {}, {}
    def pin(p):
        n = p.find('PinRef')
        return n.get('componentRef') + '.' + n.get('pin')
    for net in f['GND']:
        for p in net.findall('Pad'):
            ground_items.append(copper_pad(p,primitives))
            pt = xy(p.find('Location'))
            if p.find('PinRef') is None:
                vias.append(pt)
            else:
                g_pins[pin(p)] = pt
                g_shapes[pin(p)] = ground_items[-1]
    side_gnd = union_all(ground_items)
    net_by_pin = {p.get('ref')+'.'+p.get('pin'): net.get('name')
                  for net in s.findall('nets/net') for p in net.findall('node')}
    by_ref = {p.get('ref'): p.findtext('value') for p in s.findall('components/comp')}
    nets, tracks, pads = {}, {}, {}
    used_refs = set()
    for key, anchor in ANCHORS.items():
        name = net_by_pin[anchor]
        entries = f[name]
        assert not any(n.findall('.//Contour') for n in entries)
        assert all(p.find('PinRef') is not None for n in entries for p in n.findall('Pad'))
        coords = defaultdict(list)
        pads[key] = []
        for n in entries:
            for p in n.findall('Pad'):
                coords[pin(p)].append(xy(p.find('Location')))
                pads[key].append((pin(p), copper_pad(p, primitives)))
                used_refs.add(pin(p).split('.')[0])
        assert set(coords) == {p for p, k in net_by_pin.items() if k == name}, name
        # Dissolve the repeated GNSS segment, split junctions, retain each width.
        raw = list(lines(entries))
        center = union_all([ln for ln,w in raw])
        graph = []
        pad_metal = union_all([shape for ref,shape in pads[key]])
        for part in get_parts(center):
            for a,bp in zip(part.coords, list(part.coords)[1:]):
                ln = LineString([a,bp])
                w = max(w for path, w in raw if path.distance(ln.centroid) < 1.e-7)
                graph.append([*a, *bp, w, round(ln.difference(pad_metal).length,7)])
        nodes = {tuple(pt) for edge in graph for pt in [edge[:2],edge[2:4]]}
        assert all(pt in nodes for points in coords.values() for pt in points), (name,coords,nodes)
        if key=='L1FEED':
            assert CUT in nodes
        tracks[key] = union_all([ln.buffer(w/2) for ln,w in raw])
        nets[key] = dict(net=name, pins=dict(sorted(coords.items())), segments=sorted(graph),
                         length_mm=round(center.length,5), raw_mm=round(sum(a.length for a,w in raw),5),
                         off_ground_mm=round(center.difference(ground).length,5),
                         near_edge_mm=round(center.difference(ground.buffer(-stack['height'])).length,5),
                         nearest_side_ground_mm=round(tracks[key].distance(side_gnd), 5))
    parts = {r:by_ref[r] for r in sorted(used_refs)}
    returns = {p:dict(xy=pt, nearest_via_mm=round(min(dist(pt,v) for v in vias),5))
               for p,pt in sorted(g_pins.items()) if p.split('.')[0] in parts and p[0] in 'CLU'
               and not p.startswith(('U301.', 'U501.'))}
    for terminal, info in returns.items():
        pt = info['xy']
        island = next(geom for geom in get_parts(side_gnd) if geom.covers(Point(pt)))
        same = [v for v in vias if island.covers(Point(v))]
        nearest = min(same,key=lambda v: dist(v,pt))
        info.update(same_island_via=nearest,same_island_mm=round(dist(nearest,pt),5),
                    straight_copper=bool(island.covers(LineString([nearest,pt]))))
    out = dict(stack=stack, parts=parts, nets=nets, return_pads=returns, gnss_cut=CUT)
    return out, (ground, side_gnd, vias, tracks, pads, g_shapes)


if __name__ == '__main__':
    data, drawing = export()
    (HERE/'layout.json').write_text(json.dumps(data,indent=2)+'\n')
    from charts import layout
    layout(data,drawing)
