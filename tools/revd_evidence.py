"""Compare actual IPC-2581, schematic XML and X2 exports. See docs/rev-d."""
import argparse
import csv
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

import matplotlib.pyplot as plt
from shapely import box, union_all, Point
from shapely.affinity import scale
from shapely.plotting import plot_polygon

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'em/ac'))
from extract import copper_pad, lines, zones

OUT = ROOT / 'hardware/collar/verification/revd'
BODY = box(95.46, 101.50, 97.56, 103.60)
THERMAL = box(108.67, 100.46, 109.02, 103.34)
LAYERS = ('F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu')


def physical(file):
    groups = {net.get('name'): sorted(p.get('ref')+'.'+p.get('pin') for p in net.findall('node'))
              for net in ET.parse(file).findall('nets/net')}
    assert len(groups) == 97 and sum(map(len, groups.values())) == 329
    return groups


def import_copper(file):
    tree = ET.parse(file)
    for e in tree.iter():
        e.tag = e.tag.split('}')[-1]
    primitives = {p.get('id'): p[0] for p in tree.findall('.//EntryStandard')}
    for layer in LAYERS:
        for s in tree.find(f'.//LayerFeature[@layerRef="{layer}"]').findall('Set'):
            net = s.get('net')
            for p in s.findall('Pad'):
                ref = p.find('PinRef')
                label = ref.get('componentRef')+'.'+ref.get('pin') if ref is not None else 'via'
                yield layer, net, label, copper_pad(p, primitives)
            for line, width in lines([s]):
                yield layer, net, 'line', line.buffer(width/2)
            for z in zones([s]):
                yield layer, net, 'fill', z


def apertures(path, ext, pads):
    data = next((path/'cam').glob('*.'+ext)).read_text()
    u = data.split('%TO.C,U601*%')[1].split('%TD*%')[0]
    regions = re.findall(r'G36\*(.*?)G37\*', u, re.S)
    assert len(regions) == 12
    result = {}
    for s in regions:
        x, y = zip(*[(int(x)/1e6, int(y)/1e6) for x, y in re.findall(r'X(\d+)Y-(\d+)D0[12]', s)])
        assert len(x) == 5 and len(set(x)) == len(set(y)) == 2
        g = box(min(x), min(y), max(x), max(y))
        key = min(pads, key=lambda k: pads[k][1].centroid.distance(g.centroid))
        assert key.startswith('U601.') and key not in result
        land = pads[key][1]
        expected = land.buffer(.02, join_style='mitre') if ext == 'gts' else scale(land, .9, .9)
        assert g.hausdorff_distance(expected) < .000003
        result[key] = g
    y301 = data.split('%TO.C,Y301*%')
    tool = y301[0].rstrip().splitlines()[-1][1:-1]
    definition = re.search('%ADD'+tool+r'(.*?)\*%', data)[1]
    assert definition.startswith('RoundRect,0.050000X-0.425000X-0.375000' if ext == 'gts'
                                 else 'R,0.850000X0.750000')
    coords = re.findall(r'X(\d+)Y-(\d+)D03', y301[1].split('%TD*%')[0])
    assert len(coords) == 4
    for j, (x, y) in enumerate(coords, 1):
        assert pads[f'Y301.{j}'][1].centroid.distance(Point(int(x)/1e6, int(y)/1e6)) < 1e-5
    return result


def evaluate(path, rev, axes):
    copper = [(l,n,k,scale(g,1,-1,origin=(0,0))) for l,n,k,g in import_copper(path/(rev+'ipc.xml'))]
    top = [(n,k,g) for l,n,k,g in copper if l == 'F.Cu']
    pads = {k:(n,g) for n,k,g in top if '.' in k}
    with (ROOT/'docs/sensor-leads.csv').open() as stream:
        for row in csv.DictReader(stream):
            if row['mpn'] != 'LIS2DW12TR':
                continue
            # Pin datum is top view with Y down. U601 has 90 degrees CCW rotation.
            x = 96.51 + float(row['y_mm'])
            y = 102.55 - float(row['x_mm'])
            w, h = float(row['height_mm']), float(row['width_mm'])
            assert pads['U601.'+row['pad']][1].hausdorff_distance(box(x-w/2,y-h/2,x+w/2,y+h/2)) < 1e-6
    ground = union_all([g for l,n,k,g in copper if l == 'In1.Cu' and n == 'GND'])
    exits = [(n,g.difference(union_all([p for key,(net,p) in pads.items()
              if key.startswith('U601.') and net == n])).intersection(BODY))
             for n,k,g in top if k == 'line' and g.intersects(BODY)]
    via = union_all([g for n,k,g in top if k == 'via'])
    gap = min(g.distance(pads['C503.1'][1]) for n,k,g in top if n == 'Net-(MK701-SD)')
    sd = union_all([g for n,k,g in top if n == 'Net-(MK701-SD)' and k=='line'])
    stats = dict(sd_to_C503_mm=gap, body_in1_missing_mm2=BODY.difference(ground).area,
                 body_to_via_land_mm=BODY.distance(via),
                 body_via_land_mm2=BODY.intersection(via).area,
                 body_gnd_fill_mm2=sum(g.intersection(BODY).area for n,k,g in top if k=='fill' and n=='GND'),
                 body_track_outside_lands_mm2=union_all([g for n,g in exits]).area,
                 track_inset_beyond_toes_mm2=union_all([g for n,g in exits]).intersection(BODY.buffer(-.10001)).area,
                 strip_fill_mm2={l:union_all([g.intersection(THERMAL) for layer,n,k,g in copper
                                               if layer == l and k == 'fill']).area for l in LAYERS},
                 osc_trace_off_in1_mm2={n:union_all([g for net,k,g in top if k=='line' and net==n]).difference(ground).area
                                         for n in ('Net-(U301-OSC_IN)','Net-(U301-OSC_OUT)')})
    if rev == 'D':
        for i, (dx,dy) in enumerate([(-.675,.525),(.675,.525),(.675,-.525),(-.675,-.525)],1):
            expected=Point(110.18+dx,101.95+dy)
            assert expected.distance(pads[f'Y301.{i}'][1].centroid)<1e-6
        assert max(stats['osc_trace_off_in1_mm2'].values()) < 1.e-8
        assert gap >= .31 and not via.intersects(BODY)
        assert stats['body_gnd_fill_mm2'] < 1.e-8 and stats['track_inset_beyond_toes_mm2'] < 1.e-8
        masks, paste = [apertures(path, ext, pads) for ext in ('gts','gtp')]
        stats['u601_min_dam_mm'] = min(a.distance(b) for a in masks.values() for b in masks.values() if a!=b)
        stats['u601_mask_to_other_net_line_mm'] = min(a.distance(b) for i,a in masks.items()
                    for n,k,b in top if k=='line' and n!=pads[i][0])
        stats['u601_mask_to_any_fill_mm'] = min(a.distance(b) for a in masks.values() for n,k,b in top if k=='fill')
        stats['u601_mask_to_foreign_copper_mm'] = min(a.distance(b) for i,a in masks.items()
                    for n,k,b in top if n!=pads[i][0])
        assert stats['u601_mask_to_foreign_copper_mm'] >= .089999
        assert stats['u601_min_dam_mm'] >= .10 and stats['u601_mask_to_other_net_line_mm'] >= .09
        holes = next((path/'cam').glob('*.drl')).read_text()
        assert 'X91.642Y-90.95' in holes and 'X95.15Y-92.25' in holes
        stats['drill_counts'] = [len(re.findall('^X', s, re.M)) for s in re.split('^T[123]$',holes,flags=re.M)[1:]]
        assert stats['drill_counts'] == [175,1,3]
        details, panels = plt.subplots(1,2,figsize=(11,5),layout='constrained')
        for panel, cx, cy, title in zip(panels,[96.51,109.48],[102.55,101.95],
                ['U601    Copper, mask and stencil','Y301    Inner ground and HSE routes']):
            panel.set_title(title,loc='left',color='#17394b')
            panel.set(xlim=(cx-1.92,cx+1.92),ylim=(cy+1.81,cy-1.81),aspect='equal')
            panel.set_facecolor('#f3f6fa')
            if panel is panels[0]:
                for n,key,g in top:
                    if g.intersects(BODY.buffer(.9)):
                        plot_polygon(g.intersection(BODY.buffer(.95)),ax=panel,add_points=False,
                                     color='#c4d5df',alpha=1,lw=0)
                for key,mask in masks.items():
                    panel.plot(*mask.exterior.xy,color='#00615f',lw=1.1)
                    plot_polygon(pads[key][1],ax=panel,add_points=False,color='#c8863c',alpha=1,lw=0)
                    plot_polygon(paste[key],ax=panel,add_points=False,color='#253d57',alpha=1,lw=0)
                    panel.text(*mask.centroid.coords[0],key.split('.')[1],ha='center',va='center',color='white')
                panel.plot(*BODY.exterior.xy,ls='--',color='#2c3948',lw=1)
            else:
                plot_polygon(ground.intersection(THERMAL.buffer(3)),ax=panel,add_points=False,color='#74b8ac',alpha=1,lw=0)
                for n,key,g in top:
                    if 'OSC_' in n:
                        plot_polygon(g,ax=panel,add_points=False,color='#823b1e',alpha=.9,lw=0)
                    if key.startswith('Y301'):
                        panel.plot(*g.exterior.xy,color='#26384b',lw=1.2)
                        panel.text(*g.centroid.coords[0],key[-1],ha='center',va='center',
                                   color='white' if n!='GND' else '#26384b')
                panel.plot(*THERMAL.exterior.xy,ls='--',color='#26384b',lw=1)
        details.savefig(ROOT/'docs/rev-d/detail.png',dpi=185)
        plt.close(details)
        with (OUT/'lands.csv').open('w') as stream:
            writer = csv.writer(stream,lineterminator='\n')
            writer.writerow(['land','net','x_mm','y_mm','w_mm','h_mm','mask_mm2','paste_mm2','paste_fraction'])
            for net,key,g in sorted(top,key=lambda row:row[1]):
                if not key.startswith(('U601.', 'Y301.', 'AE501.', 'C503.', 'MK701.', 'Y501.')):
                    continue
                x,y,r,b = g.bounds
                values = [g.centroid.x,g.centroid.y,r-x,b-y]
                if key in masks:
                    values.extend([masks[key].area,paste[key].area,paste[key].area/g.area])
                if key.startswith('Y301.'):
                    assert abs(r-x-.85)+abs(b-y-.75)<1e-6
                writer.writerow([key,net]+[round(v,6) for v in values])
    stats['sd_track_to_land_mm'] = {key:sd.distance(pads[key][1]) for key in
                                    ('MK701.1','MK701.6','MK701.7','C503.1')}
    views = [('Audio and GNSS',94.5,91.4), ('Motion',96.51,102.55), ('HSE',109.6,101.95)]
    for ax,(name,x,y) in zip(axes,views):
        frame = box(x-2.3,y-1.64,x+2.3,y+1.64)
        ax.set_facecolor('#f1f4f8')
        for n,k,g in sorted(top, key=lambda row:row[1]!='fill'):
            if not g.intersects(frame):
                continue
            color = '#97aebe' if n=='GND' else '#c2c9cf'
            if 'RF_IN' in n or 'OSC_IN' in n or 'MOTION_INT' in n:
                color = '#cf5a23'
            if 'MK701-SD' in n or 'OSC_OUT' in n or 'I2C' in n:
                color = '#006377'
            if 'V_' in n:
                color = '#ab8bc3'
            plot_polygon(g.intersection(frame),ax=ax,add_points=False,color=color,alpha=1,lw=0)
            if k=='via':
                plot_polygon(g.centroid.buffer(.10),ax=ax,add_points=False,color='white',alpha=1,lw=0,zorder=2)
            if k.startswith(('Y301.','U601.','C503.','MK701.')):
                ax.text(g.centroid.x,g.centroid.y,k.split('.')[1],color='#182635',ha='center',va='center',size=8,clip_on=True,
                        bbox=dict(boxstyle='circle,pad=.1',fc='white',ec='none',alpha=.8))
        if name=='Motion':
            ax.plot(*BODY.exterior.xy,ls='--',color='#2c3948',lw=1)
        if name=='HSE':
            ax.plot(*THERMAL.exterior.xy,ls='--',color='#2c3948',lw=1)
        if name.startswith('Audio'):
            name += f'    {gap:.3f} mm'
        ax.set_title('Rev '+rev+'    '+name,loc='left',color='#1f3846',size=12)
        ax.set(xlim=(x-2.3,x+2.3), ylim=(y+1.64,y-1.64), aspect='equal')
        ax.tick_params(labelsize=8)
    return stats


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exports',type=Path)
    path = parser.parse_args().exports
    assert physical(path/'C.xml') == physical(path/'D.xml') == json.loads((OUT.parent/'connectivity.json').read_text())
    fig, axes = plt.subplots(3,2,figsize=(12,14),layout='constrained')
    stats = {rev:evaluate(path,rev,axes[:,col]) for col,rev in enumerate('CD')}
    (OUT/'geometry.json').write_text(json.dumps(stats,indent=2,default=float)+'\n')
    fig.savefig(ROOT/'docs/rev-d/copper.png',dpi=180)
