"""Compare saved Rev G tracks and common-pad placement with the Rev F checkpoint."""
import csv
from collections import defaultdict
import gc
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile
import pcbnew as p

gc.disable()
base = 'f0019762077c63e3f25a7bdbcbf4c6c913c74eef'
repo = Path(__file__).resolve().parents[2]
root = Path(os.environ.get('ROGI_LAYOUT_ROOT', repo)).resolve()
out = root / 'docs/home'
name = 'hardware/home/rogi-home.kicad_pcb'
old = subprocess.check_output(['git', 'show', base + ':' + name], cwd=repo)
assert sha256(old).hexdigest() == '0d63db9fc84fb347d6b674f1c648d92f8b8706156b500c6cef395bb4ea9f5eef'
new_caps = {'C25','C26'}
def point(pos):
    return tuple(p.ToMM(pos))

def mst(points):
    """Euclidean Prim tree, ignoring obstacles, no planes or diagnostic taps."""
    if not points:
        return 0.
    unseen = set(points)
    path = [unseen.pop()]
    length = 0.
    while unseen:
        d, v = min((math.dist(v,u), v) for u in path for v in unseen)
        length += d
        path.append(v)
        unseen.remove(v)
    return length

def extract(board):
    pads = defaultdict(list)
    positions = {}
    keys = []
    for f in board.GetFootprints():
        ref = f.GetReference()
        if ref.startswith(('TP','H')):
            continue
        positions[ref] = point(f.GetPosition())
        for pad in f.Pads():
            net = pad.GetNetname()
            if pad.GetNumber() and net:
                # Keep the same 322 pads for both ratlines. Measured routing
                # below includes all diagnostic taps and both new capacitors.
                if ref not in new_caps:
                    pads[net].append(point(pad.GetPosition()))
                keys.append((ref, pad.GetNumber(),net))
    traces = defaultdict(lambda: [0.,0,0.])
    for t in board.GetTracks():
        row = traces[t.GetNetname()]
        if t.GetClass() == 'PCB_VIA':
            row[1] += 1
        else:
            length = math.dist(point(t.GetStart()),point(t.GetEnd()))
            row[0] += length
            if t.GetLayer() == p.B_Cu:
                row[2] += length
    return {n:[*row,mst(pads[n]) if n not in ('GND','+3V3') else 0.] for n,row in traces.items()}, positions, sorted(keys)

with tempfile.TemporaryDirectory() as tmp:
    baseline = Path(tmp)/'baseline.kicad_pcb'
    baseline.write_bytes(old)
    a, orig, orig_pads = extract(p.LoadBoard(str(baseline)))
b, new, new_pads = extract(p.LoadBoard(str(root/name)))
assert new.keys()==orig.keys()|new_caps
assert len(orig_pads)==322 and orig_pads==[p for p in new_pads if p[0] not in new_caps]
assert [p for p in new_pads if p[0] in new_caps]==[
    ('C25','1','/VBUS'),('C25','2','GND'),('C26','1','+3V3'),('C26','2','GND')]
assert a.keys()==b.keys(), a.keys()^b.keys()
def summary(rows):
    def total(index, skip=()):
        return round(sum(row[index] for n,row in rows.items() if n not in skip),3)
    return dict(track_mm=total(0),bottom_mm=total(2),vias=total(1),
                non_ground_vias=total(1,['GND']),signal_and_power_vias_excluding_planes=total(1,['GND','+3V3']),
                common_pad_tree_mm=total(3),no_plane_track_mm=total(0,['GND','+3V3']))
metrics = dict(checkpoint=base,before_pcb_sha256=sha256(old).hexdigest(),
               after_pcb_sha256=sha256((root/name).read_bytes()).hexdigest(),
               common_pad_instances=len(orig_pads),original_centers_changed=sum(orig[r]!=new[r] for r in orig),
               added_references=sorted(new_caps),
               moved_references=sorted(r for r in orig if orig[r]!=new[r]),
               rev_F=summary(a),rev_G=summary(b))
with (out/'routes.csv').open('w',newline='') as stream:
    writer=csv.writer(stream,lineterminator='\n')
    writer.writerow(['net','F_mm','G_mm','change_mm','F_vias','G_vias','F_back_mm','G_back_mm','F_tree_mm','G_tree_mm'])
    for n in sorted(b,key=lambda n:(-b[n][0],n)):
        f,g=a[n],b[n]
        writer.writerow([n,*[round(i,3) for i in (f[0],g[0],g[0]-f[0],f[1],g[1],f[2],g[2],f[3],g[3])]])
(out/'layout-check.json').write_text(json.dumps(metrics,indent=2)+'\n')
print(json.dumps(metrics))
