"""Create the Rev B QFN, DBV and wirewound package proxies as colored AP214 solids.

Run with PythonOCC. Units in millimetres, z=0 at the board, local y points up.
See docs/models.md for mechanical drawings and the scope of each approximation.
"""
from types import SimpleNamespace
from pathlib import Path
from OCC.Core.gp import gp_Pnt, gp_Dir, gp_Ax2, gp_Vec
from OCC.Core.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakePrism
from OCC.Core.BRepBuilderAPI import BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace
from OCC.Core.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCC.Core.BRepCheck import BRepCheck_Analyzer
from semiconductors import write_step, text_shapes, entities, TopAbs_SOLID

OUT=Path(__file__).resolve().parents[2]/'hardware'/'collar'/'Rogi.3dshapes'
OUT.mkdir(parents=True,exist_ok=True)
metal=(.74,.76,.77)
black=(.17,.18,.20)
mark=(.52,.53,.49)
core=(.19,.22,.23)
copper=(.81,.43,.16)

def box(x0,y0,z0,x1,y1,z1):
    return BRepPrimAPI_MakeBox(gp_Pnt(x0,y0,z0),gp_Pnt(x1,y1,z1)).Shape()

def cyl(x,y,z,r,h):
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,0,1)),r,h).Shape()

def prism(points,vector):
    path=BRepBuilderAPI_MakePolygon()
    for pt in points:path.Add(gp_Pnt(*pt))
    path.Close()
    return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(path.Wire()).Face(),gp_Vec(*vector)).Shape()

def write(name,items):
    model=SimpleNamespace(name=name,parts=[])
    for label,shape,rgb in items:
        assert BRepCheck_Analyzer(shape).IsValid(), (name,label)
        color=''.join('%02X'%round(v*255) for v in rgb)
        for solid in entities(shape, TopAbs_SOLID):
            model.parts.append((label,color,solid))
    write_step(OUT/(name+'.step'),model)

def controller():
    # ST DS13105 Rev 12, Table 96. Nominal envelope, pitch and terminal dimensions.
    # Cap above the stamped frame, with a real physical index recess in the NW corner.
    cap=BRepAlgoAPI_Cut(box(-3.5,-3.5,.152,3.5,3.5,.547),cyl(-2.75,2.75,.515,.235,.1)).Shape()
    items=[('UFQFPN48',cap,black),('Index',cyl(-2.75,2.75,.515,.22,.006),mark)]
    # Fill the package underside around all 48 leads. The EP has a clipped index corner.
    slug=prism([(-2.8,-2.8,0),(2.8,-2.8,0),(2.8,2.8,0),(-2.45,2.8,0),(-2.8,2.45,0)],(0,0,.152))
    items.append(('49 GND exposed pad',slug,metal))
    floor=BRepAlgoAPI_Cut(box(-3.5,-3.5,.02,3.5,3.5,.152),slug).Shape()
    for i in range(12):
        c=2.75-i*.5
        for number,coords in [(i+1,(-3.50,c-.125,-3.1,c+.125)),(i+13,(-c-.125,-3.50,-c+.125,-3.1)),
                              (i+25,(3.10,-c-.125,3.5,-c+.125)),(i+37,(c-.125,3.10,c+.125,3.5))]:
            a,b,d,e=coords
            lead=box(a,b,0,d,e,.152)
            floor=BRepAlgoAPI_Cut(floor,lead).Shape()
            items.append(('Pin %d'%number,lead,metal))
    items.append(('Encapsulant',floor,black))
    for text,fontsize,cy in [('STM32WLE5',.88,.62),('CCU6',.67,-.65)]:
        for letter in text_shapes(text,fontsize,0,cy,.547):
            items.append(('Illustrative marking '+text,letter,(.50,.51,.49)))
    write('STM32WLE5CC_UFQFPN48',items)

def dbv():
    # TI DBV0005A. 0.95 pitch, 2.8 mm span, 1.175 seated height.
    top=BRepAlgoAPI_Cut(box(-.80,-1.45,.10,.80,1.45,1.175),cyl(-.47,1.08,1.135,.155,.12)).Shape()
    parts=[('DBV0005A',top,black),('Index',cyl(-.47,1.08,1.135,.145,.009),mark)]
    for i,(s,y) in enumerate([(-1,.95),(-1,0),(-1,-.95),(1,-.95),(1,.95)],1):
        profile=[(.80,.62),(.975,.62),(1.065,.15),(1.4,.15),(1.4,0),(.943,0),(.855,.47),(.8,.47)]
        parts.append(('Pin %d'%i,prism([(s*x,y-.20,z) for x,z in profile],(0,.40,0)),metal))
    write('DBV0005A',parts)

def coil(series):
    # Murata 1006. Model the ceramic cheeks and wraparound terminations;
    # rings show the wound section, not a specific turn count or electrical model.
    outer=.50
    tip=.24 if series=='80D' else .21
    a=outer-tip
    parts=[('Core',box(-a,-.126,.122,a,.126,.374),core)]
    for s in [-1,1]:
        lo,hi=sorted((s*a,s*outer))
        parts.extend([('Terminal',box(lo,-.30,0,hi,.30,.10),metal),
                      ('Ceramic',box(lo,-.30,.10,hi,.30,.50),(.72,.685,.58))])
    for i in range(5):
        ax=gp_Ax2(gp_Pnt(-a+(i+.15)*2*a/5,0,.25),gp_Dir(1,0,0))
        winding=BRepAlgoAPI_Cut(BRepPrimAPI_MakeCylinder(ax,.224,.70*2*a/5).Shape(),
                                 BRepPrimAPI_MakeCylinder(ax,.18,.70*2*a/5).Shape()).Shape()
        parts.append(('Winding detail',winding,copper))
    write('LQW15_'+series,parts)

if __name__=='__main__':
    controller()
    dbv()
    for family in ('00D','80D'):coil(family)
