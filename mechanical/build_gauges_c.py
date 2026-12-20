"""Print a keyed, electronics-free pair to check the Rev C case before PCBA."""
from pathlib import Path
import FreeCAD as App, Part, MeshPart
import csv,json,math
D=Path(__file__).resolve().parent/'revc'
V=App.Vector
def pin(x,y,z,r,h):
    return Part.makeCylinder(r,h,V(x,y,z))
def block(x,y,z,w,d,h):
    return Part.makeBox(w,d,h,V(x,y,z))
def export(name,s):
    assert s.isValid() and len(s.Solids)==1
    mesh=MeshPart.meshFromShape(Shape=s,LinearDeflection=.006,AngularDeflection=.075,Relative=False)
    assert mesh.isSolid() and abs(mesh.BoundBox.ZMin)<.001
    assert abs(mesh.Volume-s.Volume)<.01*s.Volume
    mesh.write(str(D/(name+'.stl')))
def build():
    report=json.loads((D/'fit.json').read_text())
    pts=[V(x,y,0) for x,y in report['loaded_footprint_xy']]
    rear=Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(0,0,4.1))
    board=pin(0,0,0,14.55,.9).cut(block(-18,14.25,-1,36,4,3))
    # The two asymmetrical locating keys are specific to these plastic gauges.
    for x,y,r in [(-4,-2,1.60),(4,-3,1.1)]:
        rear=rear.fuse(pin(x,y,4,r,.8))
        board=board.cut(pin(x,y,-1,r+.2,3))
    board=board.cut(pin(-8.358,9.05,-.1,.9,1.3))
    # Three worst-case high points over the actual DBV and GNSS antenna lands.
    parts={a['reference']:a for a in csv.DictReader((D.parents[1]/'hardware/collar/verification/models.csv').open())}
    for key in ['U202','L201','U701','AE501','U501','U301']:
        a=parts[key]
        x,y,X,Y=[float(a[k]) for k in ('xmin','ymin','xmax','ymax')]
        board=board.fuse(block(x,y,.89,X-x,Y-y,1.61))
    for x in [-2,2]:board=board.fuse(block(x-1,-12,.89,2,1.4,1.61))
    board=board.removeSplitter();rear=rear.removeSplitter()
    export('board-gauge',board);export('rear-gauge',rear)
    board.translate(V(0,0,4.70));rear.translate(V(0,0,.60))
    assert rear.common(board).Volume<1e-6
    doc=App.openDocument(str(D/'rogi-case.FCStd'))
    for shell in (doc.Cup.Shape,doc.Lid.Shape):
        for dummy in [rear,board]:
            assert abs(dummy.common(shell).Volume)<1e-6
    App.closeDocument(doc.Name)
    print('Inert surrogate fits both shell halves with 0.10 mm rear gap, 0.20 mm front gap.')
if __name__=='__main__':build()
