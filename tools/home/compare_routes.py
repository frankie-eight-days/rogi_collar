"""Compare KiCad tracks and pad-to-pad placement with the immutable station E checkpoint."""
import csv
from collections import defaultdict
import gc
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess
import tempfile
import pcbnew as p

gc.disable()
base = 'c5cfd57a5a78bbd3487e38195c3894c5c65c53ef'
root = Path(__file__).resolve().parents[2]
out = root / 'docs/home'
name = 'hardware/home/rogi-home.kicad_pcb'
old = subprocess.check_output(['git', 'show', base + ':' + name], cwd=root)
assert sha256(old).hexdigest() == '8959a5332d889eb49c0dce5f6ba003589c3517cf5b24a4349696fe0396ce9509'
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
    for n in traces:
        traces[n].append(mst(pads[n]) if n not in ('GND','+3V3') else 0.)
    return traces, positions, sorted(keys)

with tempfile.TemporaryDirectory() as tmp:
    E = Path(tmp)/'baseline.kicad_pcb'
    E.write_bytes(old)
    a, orig, orig_pads = extract(p.LoadBoard(str(E)))
b, new, new_pads = extract(p.LoadBoard(str(root/name)))
assert orig.keys()==new.keys() and orig_pads==new_pads
def summary(rows):
    def total(index, skip=()):
        return round(sum(row[index] for n,row in rows.items() if n not in skip),3)
    return dict(track_mm=total(0),bottom_mm=total(2),vias=total(1),
                non_ground_vias=total(1,['GND']),signal_and_power_vias_excluding_planes=total(1,['GND','+3V3']),
                common_pad_tree_mm=total(3),no_plane_track_mm=total(0,['GND','+3V3']))
metrics = dict(checkpoint=base,before_pcb_sha256=sha256(old).hexdigest(),
               after_pcb_sha256=sha256((root/name).read_bytes()).hexdigest(),
               common_pad_instances=len(orig_pads),original_centers_changed=sum(orig[r]!=new[r] for r in orig),
               rev_E=summary(a),rev_F=summary(b))
with (out/'routes.csv').open('w',newline='') as stream:
    writer=csv.writer(stream,lineterminator='\n')
    writer.writerow(['net','E_mm','F_mm','change_mm','E_vias','F_vias','E_back_mm','F_back_mm','E_tree_mm','F_tree_mm'])
    for n in sorted(a.keys()|b.keys(),key=lambda n:(-b[n][0],n)):
        e,f=a[n],b[n]
        writer.writerow([n,*[round(i,3) for i in (e[0],f[0],f[0]-e[0],e[1],f[1],e[2],f[2],e[3],f[3])]])
(out/'layout-check.json').write_text(json.dumps(metrics,indent=2)+'\n')
print(json.dumps(metrics))
