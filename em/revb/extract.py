"""Run with KiCad's bundled Python. Read-only geometric facts for the field mesh."""
import hashlib, json, subprocess, tempfile
from pathlib import Path
import pcbnew as k
root=Path(__file__).resolve().parents[2]
pcb=root/'hardware/collar/rogi-collar.kicad_pcb'
b=k.LoadBoard(str(pcb))
def xy(v):
    return [round(k.ToMM(c)-100,6) for c in (v.x,v.y)]
pads={}
for f in b.GetFootprints():
    for a in f.Pads():
        pads.setdefault(f.GetReference()+'.'+a.GetNumber(),[]).append(xy(a.GetPosition()))
vias=sorted([*xy(v.GetPosition()),v.GetNetname()] for v in b.GetTracks() if v.GetClass()=='PCB_VIA')
assert len(vias)==171 and b.GetCopperLayerCount()==4 and k.ToMM(b.GetDesignSettings().GetBoardThickness())==.8
D=Path(__file__).resolve().parent
data=dict(board_sha256=hashlib.sha256(pcb.read_bytes()).hexdigest(),vias=vias,
   pads={n:pads[n] for n in ['R402.2','R501.1','AE501.1','AE501.2','TP401.1','C408.1','C502.1','MK701.','J801.']})
with tempfile.TemporaryDirectory() as td:
    for layer in ['F.Cu','In1.Cu','In2.Cu','B.Cu']:
        svg=Path(td)/(layer+'.svg')
        subprocess.run(['kicad-cli','pcb','export','svg','--layers',layer,'--mode-single','--page-size-mode','2','--drill-shape-opt','0','--exclude-drawing-sheet','-o',str(svg),str(pcb)],check=True)
        assert 'width="29.0830mm" height="28.7782mm"' in svg.read_text()
        subprocess.run(['rsvg-convert','-w','2908','-b','white','-o',str(D/(layer+'.png')),str(svg)],check=True)
(D/'board.json').write_text(json.dumps(data,indent=1)+'\n')
print('Saved board SHA-256',data['board_sha256'],data['pads'])
