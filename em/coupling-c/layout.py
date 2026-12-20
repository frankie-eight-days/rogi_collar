"""Read-only KiCad 10 exports. Measure the actual RF geometry and independently
verify that both the archived field masks and the netlist describe this PCB.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image
from shapely import LineString, Point, Polygon, box, get_parts, union_all
from shapely.affinity import translate
from shapely.ops import nearest_points

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / 'ac'))
from extract import PROJECT, copper_pad, extract, lines, xy, zones  # noqa: E402

LAYERS = ('F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu')
WINDOW = box(97.50,-91.75,102.50,-85.75)
PINS = ('AE501.2', 'U501.A3', 'U501.A5', 'C502.2', 'C503.2', 'C407.2',
        'C408.2', 'U401.2', 'C401.2', 'C409.2', 'C410.2')
PCB = PROJECT.with_suffix('.kicad_pcb')
SOURCE = json.loads((HERE.parent/'revc/board.json').read_text())
assert hashlib.sha256(PCB.read_bytes()).hexdigest() == SOURCE['board_sha256']


def raster_check(temp):
    result = {}
    for layer in LAYERS:
        svg, png = temp/(layer+'.svg'), temp/(layer+'.png')
        subprocess.run(['kicad-cli', 'pcb', 'export', 'svg', '--layers', layer,
                        '--mode-single', '--page-size-mode', '2', '--drill-shape-opt', '0',
                        '--exclude-drawing-sheet', '-o', svg, PCB], check=True)
        subprocess.run(['rsvg-convert', '-w', '2908', '-b', 'white', '-o', png, svg], check=True)
        pixels = np.asarray(Image.open(png).convert('RGB'))
        before = np.asarray(Image.open(HERE.parent/'revc'/png.name).convert('RGB'))
        assert np.array_equal(pixels,before), layer
        result[layer] = hashlib.sha256(pixels.tobytes()).hexdigest()
    return result


def route(pin, via, front):
    """A feasible in-copper path, not an inductance or current distribution."""
    direct = LineString([pin, via])
    if front.covers(direct):
        return direct
    # Search for a single bend with >= 50 um from a gap along both legs.
    candidates = []
    for a in np.arange(min(pin.x,via.x)-.4,max(pin.x,via.x)+.4,.025):
        for b in np.arange(min(pin.y,via.y)-.4,max(pin.y,via.y)+.4,.025):
            path = LineString([pin,(a,b),via])
            candidates.append((path.length,path))
    usable = front.intersection(direct.buffer(2)).buffer(-.05)
    return next(path for _,path in sorted(candidates,key=lambda p:p[0]) if usable.covers(path))


def analyze(b, s):
    data, (plane, top, vias, tracks, pads, gnd) = extract(b,s)
    compare = json.loads((HERE.parent/'ac-b/layout.json').read_text())
    equal = [k for k in ('parts','nets','stack','gnss_cut')
             if json.loads(json.dumps(data[k])) == compare[k]]
    assert len(equal) == 4, 'Do not reuse historical network geometry after a change'
    tree = ET.parse(b)
    for item in tree.iter():
        item.tag = item.tag.split('}')[-1]
    primitives = {p.get('id'): p[0] for p in tree.findall('.//EntryStandard')}
    profile = Polygon([xy(v) for v in tree.find('.//Profile/Polygon')])
    assert abs(profile.bounds[-1]+85.75) < 1e-6 and profile.covers(WINDOW)
    terminals = {ref:geom for entry in pads.values() for ref,geom in entry}
    terminals.update(gnd)
    out = dict(board_sha256=SOURCE['board_sha256'], stack=data['stack'], parts=data['parts'],
               confirmed_ac_b_fields=equal,
               copper_in_window_mm2={}, signal={}, returns={})
    copper, via_set = {}, []
    for layer in LAYERS:
        items = {}
        for region in tree.find(f'.//LayerFeature[@layerRef="{layer}"]').findall('Set'):
            net = region.get('net')
            pieces = items.setdefault(net,[])
            pieces.extend(zones([region]))
            pieces.extend(seg.buffer(w/2) for seg,w in lines([region]))
            for p in region.findall('Pad'):
                pieces.append(copper_pad(p,primitives))
                if p.find('PinRef') is None and layer=='F.Cu':
                    x,y = xy(p.find('Location'))
                    via_set.append([round(x-100,5),round(-y-100,5),net])
        copper[layer] = {net:union_all(pieces) for net,pieces in items.items() if pieces}
        areas = {net:round(g.intersection(WINDOW).area,7) for net,g in copper[layer].items()}
        out['copper_in_window_mm2'][layer] = {k:a for k,a in areas.items() if a>0}
        allowed = {'GND',data['nets']['L1FEED']['net']} if layer=='F.Cu' else set()
        assert set(out['copper_in_window_mm2'][layer]) <= allowed
    assert sorted(via_set) == sorted(SOURCE['vias'])
    out['via_counts'] = [len(via_set),len(vias)]
    assert not any(WINDOW.covers(Point(100+x,-100-y)) for x,y,n in via_set)
    out['inner_ground_zone_mm2'] = plane.area
    cx,cy = xy(tree.find('.//Component[@refDes="U501"]/Location'))
    out['reference_zone_under_zoe_pct'] = 100*plane.intersection(
        box(cx-2.25,cy-2.25,cx+2.25,cy+2.25)).area/4.5**2
    out['gnss_neighbors'] = {}
    signal = copper['F.Cu'][data['nets']['L1IN']['net']]
    for net,geom in copper['F.Cu'].items():
        if signal.distance(geom) > .5 or geom is signal or net=='GND':
            continue
        a,b = nearest_points(signal,geom)
        out['gnss_neighbors'][net] = dict(gap_mm=a.distance(b), a=[a.x,-a.y], b=[b.x,-b.y],
                                         ground_between=top.intersects(LineString([a,b])))
    assert abs(out['gnss_neighbors']['Net-(MK701-SD)']['gap_mm']-.11)<1e-5
    for key,entry in data['nets'].items():
        if key != 'L1FEED':
            assert entry['off_ground_mm'] == 0
        else:
            centers = union_all([LineString([r[:2],r[2:4]]) for r in entry['segments']])
            assert centers.difference(plane).difference(WINDOW).length < 1e-6
        foreign = {n:g for n,g in copper['F.Cu'].items() if n not in ('GND',entry['net'])}
        other = min(foreign, key=lambda n:tracks[key].distance(foreign[n]))
        out['signal'][key] = {k:entry[k] for k in ('net','length_mm','off_ground_mm',
                                                   'near_edge_mm','nearest_side_ground_mm')}
        out['signal'][key].update(min_gap_other_net_mm=tracks[key].distance(foreign[other]),
                                  other_net=other, widths_mm=sorted(set(v[4] for v in entry['segments'])),
                                  track_area_off_plane_mm2=tracks[key].difference(plane).area)
    out['ae501'] = dict(pad_boxes_ipc_mm=[g.bounds for n,g in pads['L1FEED'] if n=='AE501.1']+
                         [gnd['AE501.2'].bounds], setback_mm=profile.bounds[-1]-gnd['AE501.2'].bounds[-1],
                         to_tp401_mm=terminals['TP401.1'].centroid.distance(Point(100.375,-87.2)))
    footprint = json.loads((ROOT/'mechanical/revc/fit.json').read_text())['loaded_footprint_xy']
    out['window_to_loaded_rear_gauge_mm'] = translate(Polygon(footprint),100,-100).distance(WINDOW)
    out['window_to_nominal_coin_mm'] = Point(100,-102.7).distance(WINDOW)-10
    out['window_to_nearest_via_center_mm'] = min(Point(v).distance(WINDOW) for v in vias)
    for ref in PINS:
        pin = gnd[ref].centroid
        island = next(c for c in get_parts(top) if c.covers(pin))
        via = min((Point(v) for v in vias if island.covers(Point(v))),key=pin.distance)
        assert plane.covers(via.buffer(.2))
        path = route(pin, via, top)
        out['returns'][ref] = dict(via_kicad_mm=[via.x,-via.y], straight_mm=pin.distance(via),
                                    path_mm=path.length, path_kicad_mm=[[a,-b] for a,b in path.coords])
    # Each chosen section is perpendicular to a straight 0.15 mm feed.
    sections = {}
    for name,(x,y,dx,dy) in {'gnss':(95.79,-92.43,1,0), 'wire':(101.75,-111.8,1,0),
                              'switch':(104.4,-111.9,0,1), 'approach':(96.98,-90.26,0,1)}.items():
        gaps = []
        for sign in (-1,1):
            ray = LineString([(x,y),(x+sign*dx,y+sign*dy)])
            gaps.append(Point(x,y).distance(ray.intersection(top))-.075)
        assert np.allclose(gaps,.1605)
        sections[name] = dict(xy_kicad=[x,-y],gaps_mm=gaps)
    out['sections'] = sections
    return out, (data,plane,top,vias,copper,profile)


def main():
    with TemporaryDirectory() as d:
        temp = Path(d)
        b,s = temp/'c.xml',temp/'s.xml'
        subprocess.run(['kicad-cli','pcb','export','ipc2581','-o',b,PCB],check=True)
        subprocess.run(['kicad-cli','sch','export','netlist','--format','kicadxml','-o',s,
                        PROJECT.with_suffix('.kicad_sch')],check=True)
        out, geom = analyze(b,s)
        out['verified_rgb_sha256'] = raster_check(temp)
        out['kicad'] = subprocess.check_output(['kicad-cli','version'],text=True).strip()
    (HERE/'layout.json').write_text(json.dumps(out,indent=2)+'\n')
    from draw import plot
    plot(out,geom)


if __name__=='__main__':
    main()
