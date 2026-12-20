"""Export Rogi Home board-local evidence via KiCad's read-only Python API."""
import gc,json,hashlib,sys
from pathlib import Path
import pcbnew as p
gc.disable()
src=Path('hardware/home/rogi-home.kicad_pcb')
out=Path(sys.argv[1])
out.mkdir(parents=True,exist_ok=True)
sha=hashlib.sha256(src.read_bytes()).hexdigest()
assert sha==json.load(open('docs/home/layout.json'))['board_sha256']
b=p.LoadBoard(str(src.resolve()))
def pt(q):return [round(x-100,6) for x in p.ToMM(q)]
tr=[];vs=[];pd=[]
for t in b.GetTracks():
 d=dict(net=t.GetNetname(),width=p.ToMM(t.GetWidth(p.F_Cu) if t.GetClass()=='PCB_VIA' else t.GetWidth()))
 if t.GetClass()=='PCB_VIA':
  vs.append(dict(**d,at=pt(t.GetPosition()),drill=p.ToMM(t.GetDrill())))
 else:
  assert t.GetClass()=='PCB_TRACK'
  tr.append(dict(**d,layer=b.GetLayerName(t.GetLayer()),a=pt(t.GetStart()),b=pt(t.GetEnd()),locked=bool(t.IsLocked())))
for f in b.GetFootprints():
 for a in f.Pads():
  pd.append(dict(net=a.GetNetname(),ref=f.GetReference(),pin=a.GetNumber(),value=f.GetValue(),at=pt(a.GetPosition()),size=list(p.ToMM(a.GetSize())),angle=a.GetOrientationDegrees(),drill=list(p.ToMM(a.GetDrillSize())),shape=int(a.GetShape())))
assert len(tr)==778 and len(vs)==201 and len(set(a['ref'] for a in pd))==101
(out/'board.json').write_text(json.dumps(dict(sha=sha,tracks=tr,vias=vs,pads=pd)))
print(len(tr),len(vs),len(pd))
for z in b.Zones():
 l=z.GetLayer()
 if z.GetIsRuleArea() or l not in [p.In1_Cu,p.In2_Cu]:continue
 polys=z.GetFilledPolysList(l)
 def ring(s):return [pt(s.CPoint(j)) for j in range(s.PointCount())]
 paths=[dict(outline=ring(polys.COutline(i)),holes=[ring(polys.CHole(i,k)) for k in range(polys.HoleCount(i))]) for i in range(polys.OutlineCount())]
 print(z.GetNetname(),len(paths))
 (out/(b.GetLayerName(l)+'.json')).write_text(json.dumps(paths))
