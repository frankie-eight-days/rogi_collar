"""Measure routed centerlines against the two adjacent KiCad zone fills. Units are mm."""
from pathlib import Path
from collections import defaultdict
import json,sys,csv
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union
import shapely
import math
inp=Path(sys.argv[1])
out=Path('docs/home/physics')
d=json.loads((inp/'board.json').read_text())
assert d['sha']==json.loads(Path('docs/home/layout.json').read_text())['board_sha256']
plane={}
for layer,z in [('F.Cu','In1.Cu'),('B.Cu','In2.Cu')]:
    raw=json.loads((inp/(z+'.json')).read_text())
    polys=[]
    for part in raw:
        # KiCad fracture lines join an outline to interior holes. Drop these
        # zero-area bridges. The preserved signed area checks winding.
        p=Polygon(part['outline'],part['holes'])
        clean=p.buffer(0)
        assert abs(p.area-clean.area)<1e-6
        polys.append(clean)
    plane[layer]=unary_union(polys)
    assert plane[layer].geom_type=='Polygon'
def rows():
    tr=defaultdict(list)
    for t in d['tracks']:
        n=t['net']
        if n in ['GND','+3V3']:continue
        tr[n,t['layer']].append(t)
    for (n,l),tt in sorted(tr.items()):
        ref=plane[l]
        via=[Point(v['at']).buffer(.50,quad_segs=64) for v in d['vias'] if v['net']==n]
        pins=[Point(p['at']).buffer(max(p['size'])/2+.20,quad_segs=64) for p in d['pads'] if p['net']==n and p['drill'][0]>0]
        endpoints=unary_union(via+pins)
        whole=miss=clean_miss=off_edge=0
        for t in tt:
            path=LineString([t['a'],t['b']])
            whole+=path.length
            lack=path.difference(ref)
            miss+=lack.length
            run=path.difference(endpoints)
            left=lack.difference(endpoints)
            clean_miss+=left.length
            off_edge+=run.difference(ref.buffer(-t['width']/2)).length
            if left.length>.0001:
                print('Off reference',n,l,round(left.length,4),[round(x,3) for x in left.bounds])
        yield [n,l,*[round(x,5) for x in [whole,miss,clean_miss,off_edge]],len(tt)]
if __name__=='__main__':
    data=list(rows())
    with (out/'reference.csv').open('w')as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(['net','layer','centerline_mm','off_fill_mm','off_fill_excl_launch_mm','partial_width_over_void_excl_launch_mm','segments'])
        w.writerows(data)
    for l in plane:
        print(l,[round(sum(r[i] for r in data if r[1]==l),4) for i in range(2,7)])
    for n in ['USB_DP','USB_DM','LOG_MISO','LOG_MOSI','LOG_CS_N','LOG_SCK','SWDIO','SWCLK','LX1','LX2']:
        paths=[t for t in d['tracks'] if t['net'].endswith('/'+n) and t['layer']=='F.Cu' and (not n.startswith('USB') or max(t['a'][1],t['b'][1])<47.2051)]
        margin=min(LineString([t['a'],t['b']]).distance(plane['F.Cu'].boundary)-t['width']/2 for t in paths)
        print(n,round(margin,4))
