"""Rev D panel CAM audit. Run from the project root with the export scratch directory."""
import json
import re
import sys
from collections import Counter
from pathlib import Path
from math import dist

import shapely as sh
from shapely.affinity import scale, translate

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / 'tools'))
from revd_evidence import BODY, THERMAL, import_copper
from geometry import POSITIONS, SHA, PANEL

def mapped(ref, n):
    match = re.fullmatch(r'([A-Z]+)([0-9]+)', ref)
    return match[1] + str(int(match[2]) + n * 1000)

def flashes(path):
    """Expand actual KiCad aperture definitions and polygons at 1 nm precision."""
    s = path.read_text()
    assert '%FSLAX46Y46*%' in s and '%MOMM*%' in s and '%LPC' not in s
    tools = dict(re.findall(r'%ADD(\d+)(.*?)\*%', s))
    ref = ''
    region = None
    for line in s.split('END LIST*')[-1].splitlines():
        if line.startswith('%TO.C,'):
            ref = line[6:-2]
        elif line.startswith('%TD'):
            ref = ''
        elif line.startswith('D'):
            tool = tools[line[1:-1]]
        elif line == 'G36*':
            region = []
        elif line == 'G37*':
            assert len(region) == 5 and region[0] == region[-1]
            yield ref, 'region', tuple(region)
            region = None
        elif line.startswith('X'):
            x, y, code = re.fullmatch(r'X(\d+)Y-(\d+)D0([123])\*',line).groups()
            if code == '3':
                assert region is None
                yield ref, tool, ((int(x), int(y)),)
            else:
                region.append((int(x), int(y)))
        else:
            assert line in ('', 'M02*', 'G01*', 'G75*'), line

def translated(points, dx, dy):
    return tuple((x+round(dx*1e6), y+round(dy*1e6)) for x,y in points)

def holelist(path):
    tools = {}
    hits = []
    for s in path.read_text().splitlines():
        if s.startswith('T') and 'C' in s:
            key, val = s.split('C')
            tools[key] = float(val)
        elif s.startswith('T'):
            t = tools[s]
        elif s.startswith('X'):
            x,y = s[1:].split('Y-')
            hits.append((t, (float(x), float(y))))
    return hits

def drills(T):
    def points(path):
        return [(x/1e6, y/1e6) for _, tool, ((x,y),) in flashes(path) if tool == 'C,0.200000']
    unit = holelist(next((T/'single/art').glob('*-PTH.drl')))
    port = holelist(next((T/'single/art').glob('*-NPTH.drl')))
    assert len(unit) == 175 and len(port) == 4
    for suffix, original in (('PTH', unit),('NPTH',port)):
        raw = holelist(next((T/'run/prints').glob('*-'+suffix+'.drl')))
        submitted = Counter((d, round(x,3), round(y,3)) for d,(x,y) in raw)
        expected = Counter((d, round(x+cx-50,3),round(y+cy-50,3))
                           for cx,cy in POSITIONS for d,(x,y) in original)
        assert not expected-submitted
        if suffix=='NPTH':
            assert len(raw)==100 and sum((submitted-expected).values())==76
            continue
        assert expected==submitted and set(d for d,_ in raw)=={.2}
        physical = [p for _,p in raw]
    x2 = points(next((T/'panel-x2').glob('*-PTH-drl.gbr')))
    assert len(set(x2)) == len(x2) == 1050
    assert Counter((round(x,3),round(y,3)) for x,y in x2)==Counter(physical)
    native = json.loads((T/'run/native.json').read_text())
    assert Counter((round(a[0][0]+50,6), round(a[0][1]+50,6)) for k,r,a in native['copper'] if k=='via')==Counter(x2)
    for mode in ('filling','capping'):
        for folder in ('panel-x2','noflag'):
            f = next((T/folder).glob('*-'+mode+'-front-back.gbr'))
            assert Counter(points(f)) == Counter(x2) and len(list(flashes(f)))==1050
            assert 'AperFunction,Other,' + mode.title() in f.read_text()
    assert all((round(95.15+x-50,6),round(92.25+y-50,6)) in x2 for x,y in POSITIONS)
    return dict(vias_native_x2_excellon=1050,filling=1050,capping=1050,npth_excluded=100,
                excluded_drills_mm={'0.50':6,'0.80':72,'0.991':18,'2.00':4},C503_ground_vias=6)

def check(T):
    import hashlib
    native = json.loads((T/'run/native.json').read_text())['summary']
    assert native['sha256']==hashlib.sha256((ROOT/'hardware/panel'/PANEL.name).read_bytes()).hexdigest()
    summary = dict(source=SHA,panel=native['sha256'],drill_check=drills(T),artwork={},units={})
    for ext in ['gts','gtp','gbs','gbp']:
        source = list(flashes(next((T/'single/art').glob('*.'+ext))))
        actual = Counter(flashes(next((T/'panel/art').glob('*.'+ext))))
        expected = Counter((mapped(ref,i),tool,translated(points,cx-50,cy-50))
                          for i,(cx,cy) in enumerate(POSITIONS,1) for ref,tool,points in source)
        extra = actual-expected
        assert not expected-actual, (ext, (expected-actual).most_common(2))
        assert all(ref.startswith(('FID','MB','H')) for ref,tool,points in extra)
        assert sum(extra.values()) == (79 if ext in ['gts','gbs'] else 0)
        summary['artwork'][ext] = dict(unit_features=len(source),repeated=sum(expected.values()),auxiliary=sum(extra.values()))
        if ext in ['gts','gtp']:
            assert sum(1 for r,t,p in source if r=='U601' and t=='region')==12
            assert sum(1 for r,t,p in source if r=='Y301')==4
    data = [(l,n,k,scale(g,1,-1,origin=(0,0))) for l,n,k,g in import_copper(T/'panel.xml')]
    baseline = json.loads((ROOT/'em/revd/layout-D.json').read_text())
    window = sh.box(97.5,85.75,102.5,91.75)
    for i,(cx,cy) in enumerate(POSITIONS,1):
        dx,dy = cx-50,cy-50
        letter = ' ABCDEF'[i]
        def net(n):
            return n if i==1 else '/Unit'+letter+'/'+n.lstrip('/')
        area = sh.box(85+dx,85+dy,115+dx,115+dy)
        local = [(l,n,k,translate(g,-dx,-dy)) for l,n,k,g in data if area.intersects(g)]
        top = [(n,k,g) for l,n,k,g in local if l=='F.Cu']
        pads = {k:g for n,k,g in top if '.' in k}
        gaps = [g.distance(pads[mapped('C503',i)+'.1']) for n,k,g in top if n==net('Net-(MK701-SD)')]
        assert abs(min(gaps)-.44)<1e-6
        assert pads[mapped('C503',i)+'.2'].contains(sh.Point(95.15,92.25))
        assert any(n==net('GND') and k=='via' and g.centroid.distance(sh.Point(95.15,92.25))<1e-6 for n,k,g in top)
        ground = sh.union_all([g for l,n,k,g in local if l=='In1.Cu' and n==net('GND')])
        body = [g for n,k,g in top if k in ('fill','via') and g.intersects(BODY)]
        assert not body
        assert abs(BODY.difference(ground).area-.0521874)<1e-5
        for n,k,g in top:
            if k=='line' and BODY.intersects(g):
                lands=sh.union_all([p for a,b,p in top if a==n and b.startswith(mapped('U601',i)+'.')])
                assert g.intersection(BODY.buffer(-.10001)).difference(lands).area<1e-8
        strip, opening = {},{}
        for layer in ['F.Cu','In1.Cu','In2.Cu','B.Cu']:
            strip[layer] = round(sh.union_all([g for l,n,k,g in local if l==layer and k=='fill' and g.intersects(THERMAL)]).intersection(THERMAL).area,7)
            opening[layer] = round(sh.union_all([g for l,n,k,g in local if l==layer and g.intersects(window)]).intersection(window).area,7)
            assert abs(strip[layer]-(.5371586 if layer=='In1.Cu' else 0))<1e-5,strip
            assert abs(opening[layer]-(5.7783912 if layer=='F.Cu' else 0))<1e-5,opening
        nets = [v['net'] for v in baseline['signal'].values()] + ['Net-(U301-OSC_IN)','Net-(U301-OSC_OUT)']
        off = {}
        for signal in nets:
            path = sh.union_all([g for n,k,g in top if n==net(signal) and k=='line'])
            assert not path.is_empty, signal
            residual = path.difference(ground)
            if signal=='Net-(AE501-FEED)':
                residual = residual.difference(window)
            off[signal]=round(residual.area,8)
        assert max(off.values())<1e-6,off
        summary['units'][letter]=dict(shift_mm=[dx,dy],C503_SD_mm=round(min(gaps),6),
            region_count_each_U601_layer=12,body_top_fill_and_via_mm2=0,window_mm2=opening,
            thermal_fill_mm2=strip,paths_checked=len(nets),off_plane_outside_window_mm2=sum(off.values()))
    print(json.dumps(summary['units']['A'],indent=2))
    return summary

if __name__=='__main__':
    T = Path(sys.argv[1])
    (T/'cam-check.json').write_text(json.dumps(check(T),indent=2)+'\n')
