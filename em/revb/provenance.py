"""Verify the model-only save against the solved electrical commit. Read-only for KiCad."""
import hashlib, json, subprocess
from pathlib import Path

D=Path(__file__).resolve().parent
ROOT=D.parents[1]
PCB=ROOT/'hardware/collar/rogi-collar.kicad_pcb'
REV='4c2cd8409e048dc7f1bb565e3e652a9dfa048fda'
def sha(data):return hashlib.sha256(data).hexdigest()
def archived(path):
    return subprocess.check_output(['git','show',REV+':'+str(path.relative_to(ROOT))],cwd=ROOT)
def normalized(data):
    import sexpdata as sex
    board=sex.loads(data.decode())
    def visit(x):
        if not isinstance(x,list) or not x:return
        if str(x[0])=='footprint':
            x[:]=[n for n in x if not isinstance(n,list) or str(n[0])!='model']
        # KiCad explicitly serialized its default stroke for these 1.27 mm fields.
        if str(x[0])=='font' and len(x)==2 and str(x[1][0])=='size' and x[1][1:]==[1.27,1.27]:
            x.append([sex.Symbol('thickness'),0.15])
        for i in x:visit(i)
    visit(board)
    return board
def prove():
    old=archived(PCB)
    new=PCB.read_bytes()
    assert normalized(old)==normalized(new)
    masks={}
    for layer in ['F','In1','In2','B']:
        path=D/(layer+'.Cu.png')
        assert archived(path)==path.read_bytes(),layer
        masks[path.name]=sha(path.read_bytes())
    before=json.loads(archived(D/'board.json'))
    after=json.loads((D/'board.json').read_text())
    assert before.pop('board_sha256')==sha(old) and after.pop('board_sha256')==sha(new)
    assert before==after
    assert sha(old)==json.loads(archived(D/'long.json'))['board_sha256']
    record=dict(electrical_commit=REV,solved_sha256=sha(old),models_sha256=sha(new),
                exceptions=['footprint STEP references','implicit vs explicit 0.15 mm font stroke for 1.27 mm fields'],
                copper_sha256=masks,via_count=len(before['vias']))
    (D/'provenance.json').write_text(json.dumps(record,indent=2)+'\n')
    print('Verified board objects, pads, vias and all four copper masks against',REV)
def validate_run(run_hash,source_hash):
    live=sha(PCB.read_bytes())
    assert source_hash==live
    if run_hash==live:return
    record=json.loads((D/'provenance.json').read_text())
    assert (run_hash,live)==(record['solved_sha256'],record['models_sha256'])
    assert record['electrical_commit']==REV
    for f,digest in record['copper_sha256'].items():assert sha((D/f).read_bytes())==digest
if __name__=='__main__':prove()
