"""Build the six project-local component STEP proxies and check a KiCad IPC export.

Run with Python 3.11 and pythonocc-core 7.8.1.1. The standard macOS FreeCAD
bundle supplies OCC directly, without loading a GUI or opening a KiCad design.
See docs/models-semiconductors.md for drawings, dimensions and invocation.
"""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import xml.etree.ElementTree as ET

BUNDLE = Path("/Applications/FreeCAD.app/Contents/Resources/lib/python3.11/site-packages")
if BUNDLE.exists() and sys.version_info[:2] == (3, 11):
    sys.path.append(str(BUNDLE))

from OCC.Core.Bnd import Bnd_Box
from OCC.Core.BRep import BRep_Builder
from OCC.Core.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCC.Core.BRepBndLib import brepbndlib
from OCC.Core.BRepBuilderAPI import (BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakePolygon,
                                     BRepBuilderAPI_Transform)
from OCC.Core.BRepCheck import BRepCheck_Analyzer
from OCC.Core.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCC.Core.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakePrism
from OCC.Core.gp import gp_Ax2, gp_Dir, gp_Pnt, gp_Trsf, gp_Vec
from OCC.Core.IFSelect import IFSelect_RetDone
from OCC.Core.Interface import Interface_Static
from OCC.Core.NCollection import NCollection_String
from OCC.Core.StdPrs import StdPrs_BRepFont, StdPrs_BRepTextBuilder
from OCC.Core.STEPControl import STEPControl_AsIs, STEPControl_Reader, STEPControl_Writer
from OCC.Core.STEPConstruct import STEPConstruct_Styles
from OCC.Core.TopAbs import TopAbs_SOLID, TopAbs_FACE, TopAbs_EDGE
from OCC.Core.TopExp import TopExp_Explorer
from OCC.Core.TopoDS import TopoDS_Compound, topods

ROOT = Path(__file__).resolve().parents[2]
PCB = ROOT / "hardware" / "collar" / "rogi-collar.kicad_pcb"
OUT = PCB.parent / "Rogi.3dshapes"
FONT = os.getenv("ROGI_FONT", "/System/Library/Fonts/Supplemental/Arial.ttf")
RESIN, CAP, MASK, LAMINATE = "303338", "26292D", "194332", "3C403A"
METAL, GOLD, MARK, CORE = "C3C6C8", "D3B265", "B9BDBA", "3C3B3A"
INK = .003  # included in height, mm
# Nominal outlines, maximum height where the manufacturer provides only a limit.
DIM = {"ZOE_M8Q":(4.5,4.5,1.045), "LIS2DW12":(2,2,.7), "XB6166IS":(2,2,.75),
       "BGS12SN6":(.7,1.1,.375), "TXU0304_RUT":(1.7,2,.55), "LQM2MPN":(2,1.6,.9)}


def entities(shape, kind):
    itr = TopExp_Explorer(shape,kind)
    while itr.More():
        yield itr.Current()
        itr.Next()


def bounds(shape):
    box=Bnd_Box()
    brepbndlib.AddOptimal(shape,box,False,False)
    return box.Get()


def box(x,y,z,w,d,h,r=0):
    """Box centered on x and y, with bottom face at z."""
    sh=BRepPrimAPI_MakeBox(gp_Pnt(x-w/2,y-d/2,z),w,d,h).Shape()
    if r:
        fillet=BRepFilletAPI_MakeFillet(sh)
        for e in entities(sh,TopAbs_EDGE):
            fillet.Add(r,topods.Edge(e))
        sh=fillet.Shape()
    return sh


def circle(x,y,z,r,h):
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,0,1)),r,h).Shape()


def polygon(points,z,h):
    ring=BRepBuilderAPI_MakePolygon()
    for x,y in points:
        ring.Add(gp_Pnt(x,y,z))
    ring.Close()
    return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(ring.Wire()).Face(),gp_Vec(0,0,h)).Shape()


def rect_id(x,y,w,d,h,bevel=0):
    if not bevel:
        return box(x,y,0,w,d,h)
    l,r,b,t=x-w/2,x+w/2,y-d/2,y+d/2
    return polygon([(l,b),(r-bevel,b),(r,b+bevel),(r,t),(l,t)],0,h)


def compound(pieces):
    out=TopoDS_Compound()
    builder=BRep_Builder()
    builder.MakeCompound(out)
    for piece in pieces:
        builder.Add(out,piece)
    return out


def cut(body,tools):
    # Keep the decorative leads and case as distinct, non-interpenetrating solids.
    op=BRepAlgoAPI_Cut(body,compound(tools))
    if not op.IsDone():
        raise ValueError("Mold cut failed")
    solid, = entities(op.Shape(),TopAbs_SOLID)
    return solid


def text_shapes(value,size,x,y,z):
    font=StdPrs_BRepFont(NCollection_String(str(FONT)),size,0)
    glyphs=StdPrs_BRepTextBuilder().Perform(font,NCollection_String(value))
    x0,y0,_,x1,y1,_=bounds(glyphs)
    move=gp_Trsf()
    move.SetTranslation(gp_Vec(x-(x0+x1)/2,y-(y0+y1)/2,z))
    for face in entities(glyphs,TopAbs_FACE):
        lifted=BRepPrimAPI_MakePrism(face,gp_Vec(0,0,INK)).Shape()
        yield BRepBuilderAPI_Transform(lifted,move,True).Shape()


class Model:
    def __init__(self, name):
        self.name=name
        self.parts=[]
        self.terminals={}
        self.w,self.d,self.h=DIM[name]

    def add(self, name, color, solid):
        assert BRepCheck_Analyzer(solid).IsValid(), (self.name,name)
        self.parts.append((name,color,solid))

    def pad(self, number, solid, color=METAL):
        assert number not in self.terminals
        self.terminals[number]=len(self.parts)
        self.add("Contact "+number,color,solid)

    def legend(self, value, size, x=0, y=0):
        for i,solid in enumerate(text_shapes(value,size,x,y,self.h-INK)):
            self.add("Mark "+value+" "+str(i+1),MARK,solid)

    def index(self, x, y, r):
        self.add("Pin 1 index",MARK,circle(x,y,self.h-INK,r,INK))

    def body(self, z, radius, cut_leads=False):
        body=box(0,0,z,self.w,self.d,self.h-INK-z,radius)
        if cut_leads:
            body=cut(body,[self.parts[i][2] for i in self.terminals.values()])
        self.add("Mold compound",RESIN,body)


def zoe():
    m=Model("ZOE_M8Q")
    # u-blox Fig 5, A1 at the north-west corner in top view.
    for row,cols in zip("ABCDEFGHJ",("123456789","19","1345679","13469","1379",
                                    "134679","1345679","19","123456789")):
        for col in cols:
            x=(int(col)-5)*.5
            y=(4-"ABCDEFGHJ".index(row))*.5
            m.pad(row+col,circle(x,y,0,.135,.045))
    m.add("Organic substrate",MASK,box(0,0,.045,4.5,4.5,.30,.012))
    m.body(.345,.038)
    m.index(-1.72,1.64,.165)
    m.legend("ZOE-M8Q",.73,0,.47)
    m.legend("GNSS",.44,0,-.62)
    return m


def lis():
    m=Model("LIS2DW12")
    for i,y in enumerate((.75,.25,-.25,-.75)):
        m.pad(str(1+i),rect_id(-.7625,y,.275,.25,.025,.075 if not i else 0),GOLD)
        m.pad(str(10-i),rect_id(.7625,y,.275,.25,.025),GOLD)
    for i,x in enumerate((-.25,.25)):
        m.pad(str(5+i),rect_id(x,-.7625,.25,.275,.025),GOLD)
        m.pad(str(12-i),rect_id(x,.7625,.25,.275,.025),GOLD)
    m.add("Base laminate",LAMINATE,box(0,0,.025,2,2,.105,.009))
    m.body(.130,.026)
    m.index(-.706,.693,.095)
    m.legend("LIS2",.335,0,.19)
    m.legend("DW12",.335,0,-.235)
    return m


def protector():
    m=Model("XB6166IS")
    for i,y in enumerate((.65,0,-.65)):
        m.pad(str(i+1),rect_id(-.825,y,.35,.275,.19))
        m.pad(str(6-i),rect_id(.825,y,.35,.275,.19))
    m.pad("7",polygon([(-.35,-.60),(.35,-.60),(.35,.60),(-.23,.60),(-.35,.48)],0,.19))
    m.body(.025,.025,True)
    m.index(-.71,.70,.096)
    m.legend("6166IS",.39)
    return m


def switch():
    m=Model("BGS12SN6")
    for i,y in enumerate((-.40,0,.40)):
        m.pad(str(i+1),box(.20,y,0,.20,.20,.015))
        m.pad(str(6-i),box(-.20,y,0,.20,.20,.015))
    m.body(.015,.010)
    m.add("Pin 1 triangle",MARK,polygon([(.085,-.28),(.265,-.28),(.175,-.437)],m.h-INK,INK))
    m.legend("T",.28,0,.15)
    return m


def translator():
    m=Model("TXU0304_RUT")
    for i,y in enumerate((.80,.40,0,-.40,-.80)):
        m.pad(str(1+i),rect_id(-.60,y,.5,.2,.15,.065 if not i else 0))
        m.pad(str(11-i),rect_id(.60,y,.5,.2,.15))
    m.pad("6",rect_id(0,-.75,.2,.5,.15))
    m.pad("12",rect_id(0,.75,.2,.5,.15))
    m.body(.025,.020,True)
    m.index(-.59,.72,.085)
    m.legend("1J6",.46)
    return m


def inductor():
    m=Model("LQM2MPN")
    m.pad("1",box(-.75,0,0,.5,1.60,.9,.056))
    m.pad("2",box(.75,0,0,.5,1.60,.9,.056))
    m.add("Ferrite core",CORE,box(0,0,.028,1.00,1.55,.844,.027))
    return m


def style_step(path, model):
    """One AP214 shape, with a named solid and surface style for each material."""
    data=path.read_text()
    ids=[int(i) for i in re.findall(r"(?m)^#(\d+) = MANIFOLD_SOLID_BREP\(",data)]
    assert len(ids)==len(model.parts),(len(ids),len(model.parts))
    context, = re.findall(r"(?m)^#(\d+) = \( GEOMETRIC_REPRESENTATION_CONTEXT\(3\)",data)
    first=max(map(int,re.findall(r"(?m)^#(\d+) =",data)))+1
    appended=[]
    def entity(expr):
        key=f"#{first+len(appended)}"
        appended.append(f"{key} = {expr};")
        return key
    paints={}
    styles=[]
    for sid,(name,hexcolor,_) in zip(ids,model.parts):
        data=data.replace(f"#{sid} = MANIFOLD_SOLID_BREP('',",f"#{sid} = MANIFOLD_SOLID_BREP('{name}',")
        if hexcolor not in paints:
            rgb=','.join(f"{int(hexcolor[i:i+2],16)/255:.7f}" for i in (0,2,4))
            color=entity(f"COLOUR_RGB('',{rgb})")
            swatch=entity(f"FILL_AREA_STYLE_COLOUR('',{color})")
            area=entity(f"FILL_AREA_STYLE('',({swatch}))")
            surface=entity(f"SURFACE_STYLE_FILL_AREA({area})")
            side=entity(f"SURFACE_SIDE_STYLE('',({surface}))")
            use=entity(f"SURFACE_STYLE_USAGE(.BOTH.,{side})")
            paints[hexcolor]=entity(f"PRESENTATION_STYLE_ASSIGNMENT(({use}))")
        styles.append(entity(f"STYLED_ITEM('color',({paints[hexcolor]}),#{sid})"))
    chunks=[','.join(styles[i:i+8]) for i in range(0,len(styles),8)]
    entity("MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',(\n"+
           ",\n".join(chunks)+f"),#{context})")
    data=data.replace("ENDSEC;\nEND-ISO-10303-21;",'\n'.join(appended)+"\nENDSEC;\nEND-ISO-10303-21;")
    data=re.sub(r"Open CASCADE STEP translator [0-9.]+ [0-9]+'",model.name+"'",data)
    data=data.replace("'Open CASCADE Shape Model'",f"'{model.name}.step'")
    assert data.count("STYLED_ITEM(")==len(model.parts)
    path.write_text(data)


def write_step(path, model):
    writer=STEPControl_Writer()
    # Flatten the assembly, preserving individual B-reps and analytic geometry.
    Interface_Static.SetIVal("write.step.assembly",0)
    Interface_Static.SetIVal("write.surfacecurve.mode",0)
    assert writer.Transfer(compound(part[2] for part in model.parts),STEPControl_AsIs)==IFSelect_RetDone
    assert writer.Write(str(path))==IFSelect_RetDone
    style_step(path,model)


def export_colored_step(path, parts):
    """Write (label, OCC shape, sRGB tuple in 0..1) as one AP214 model.

    Each shape may be a solid or a compound of solids. The STEP writer
    produces B-rep entities, so no XCAF/GUI document needs to be initialized.
    """
    path=Path(path)
    prepared=[]
    for name,shape,rgb in parts:
        assert len(rgb)==3 and all(0<=v<=1 for v in rgb),rgb
        color=''.join(f'{round(v*255):02X}' for v in rgb)
        label=name.encode('ascii','replace').decode().replace("'","''")
        members=list(entities(shape,TopAbs_SOLID))
        if not members:
            raise ValueError(f"{name} contains no solids")
        prepared.extend((label,color,solid) for solid in members)
    if not prepared:
        raise ValueError("No shapes supplied")
    write_step(path,SimpleNamespace(name=path.stem,parts=prepared))


def ipc_pads(path):
    root=ET.parse(path).getroot()
    for elem in root.iter():
        elem.tag=elem.tag.split("}")[-1]
    primitives={e.get("id"):e[0] for e in root.iter("EntryStandard")}
    pads={}
    for pkg in root.iter("Package"):
        name=pkg.get("name").rsplit("_",1)[0]
        if name not in DIM:
            continue
        local={}
        for pin in pkg.findall("Pin"):
            if pin.get("electricalType")!="ELECTRICAL":
                continue
            loc=pin.find("Location")
            prim=primitives[pin.find("StandardPrimitiveRef").get("id")]
            # IPC package-local axes already point right and up.
            local[pin.get("number")]=tuple(float(v) for v in (loc.get("x"),loc.get("y"),
                                    prim.get("width",prim.get("diameter")),prim.get("height",prim.get("diameter"))))
        pads[name]=local
    assert set(pads)==set(DIM),set(pads)
    return pads


def check(path,model,pads):
    r=STEPControl_Reader()
    assert r.ReadFile(str(path))==IFSelect_RetDone
    assert r.TransferRoots() > 0
    styles=STEPConstruct_Styles(r.WS())
    assert styles.LoadStyles() and styles.NbStyles()==len(model.parts),model.name
    shape=r.OneShape()
    solids=list(entities(shape,TopAbs_SOLID))
    assert len(solids)==len(model.parts),model.name
    assert BRepCheck_Analyzer(shape).IsValid(),model.name
    assert set(model.terminals)==set(pads),(model.name, set(model.terminals)^set(pads))
    expected=(-model.w/2,-model.d/2,0,model.w/2,model.d/2,model.h)
    assert max(abs(a-b) for a,b in zip(bounds(shape),expected)) < .00001,(model.name,bounds(shape))
    for pin,index in model.terminals.items():
        x,y,w,d=pads[pin]
        x0,y0,z0,x1,y1,_=bounds(solids[index])
        # Each modeled contact is seated at the PCB datum. Compare projected
        # extents with the correct copper opening, before paste and solder.
        overlap_x=min(x+w/2,x1)-max(x-w/2,x0)
        overlap_y=min(y+d/2,y1)-max(y-d/2,y0)
        assert abs(z0)<.00001 and overlap_x>0 and overlap_y>0,(model.name,pin)
        assert overlap_x >= .95*min(w,x1-x0) and overlap_y >= .95*min(d,y1-y0),(model.name,pin)
    print(f"{model.name:14} {len(solids):2} valid solids, {len(pads):2} contacts, "
          f"{model.w:.3f} x {model.d:.3f} x {model.h:.3f} mm")


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ipc",type=Path,help="Use an existing KiCad IPC-2581 export")
    ap.add_argument("--out",type=Path,default=OUT)
    ap.add_argument("--check-only",action="store_true")
    args=ap.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as temp:
        ipc=args.ipc or Path(temp)/"collar.xml"
        if not args.ipc:
            subprocess.run(["kicad-cli","pcb","export","ipc2581","-o",str(ipc),str(PCB)],check=True)
        footprints=ipc_pads(ipc)
        for build in (zoe,lis,protector,switch,translator,inductor):
            item=build()
            target=args.out/(item.name+".step")
            if not args.check_only:
                tmp=Path(temp)/target.name
                write_step(tmp,item)
                check(tmp,item,footprints[item.name])
                target.write_bytes(tmp.read_bytes())
            else:
                check(target,item,footprints[item.name])
