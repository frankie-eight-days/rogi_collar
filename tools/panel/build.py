"""Regenerate the manufacturing derivative with KiCad 10's native Python API.
The saved source is opened read-only and pinned by content hash. No S-expression edits.
Run prepare.py once first. Never use the panel as the editable electrical source.
"""

import gc
import hashlib
import os
import re

import pcbnew as k
from geometry import (
    ANGLE,
    BITE_R,
    BOARD,
    FIDUCIALS,
    PANEL,
    POSITIONS,
    SHA,
    TOOLING,
    Path,
    Y,
    point,
    radians,
    windows,
)

gc.disable()
mm = k.FromMM


def pt(p):
    return k.VECTOR2I(mm(50 + p[0]), mm(50 + p[1]))


def check_source():
    assert hashlib.sha256(BOARD.read_bytes()).hexdigest() == SHA
    assert (PANEL.with_suffix(".kicad_pro")).read_bytes() == (
        BOARD.with_suffix(".kicad_pro")
    ).read_bytes()
    for directory in (PANEL.parent, BOARD.parent):
        assert not list(directory.glob("*.lck")) and not list(directory.glob("*auto*save*"))
    assert (PANEL.parent / "RogiPanel.pretty/Break_6x080_R1444.kicad_mod").is_file()


def edge(path):
    for segment in path:
        s = k.PCB_SHAPE(dst)
        s.SetLayer(k.Edge_Cuts)
        s.SetWidth(mm(0.05))
        if len(segment) == 3:
            s.SetShape(k.SHAPE_T_ARC)
            s.SetArcGeometry(*(pt(p) for p in segment))
        else:
            s.SetShape(k.SHAPE_T_SEGMENT)
            s.SetStart(pt(segment[0]))
            s.SetEnd(pt(segment[1]))
        s.SetLocked(True)
        dst.Add(s)


def label(pos, string, height, rot=0):
    t = k.PCB_TEXT(dst)
    t.SetText(string)
    t.SetPosition(pt(pos))
    t.SetTextSize(k.VECTOR2I(mm(height), mm(height)))
    t.SetTextThickness(mm(max(0.13, 0.155 * height)))
    t.SetLayer(k.F_SilkS)
    t.SetTextAngle(k.EDA_ANGLE(rot, k.DEGREES_T))
    t.SetLocked(True)
    dst.Add(t)


def aux(lib, name, ref, pos, rot=0, back=False):
    path = (PANEL.parent if lib == "RogiPanel" else std) / (lib + ".pretty")
    f = plugin.FootprintLoad(str(path), name, False)
    assert f
    f.SetFPID(k.LIB_ID(lib, name))
    f.SetReference(ref)
    f.SetValue(name)
    for g in f.GetFields():
        g.SetVisible(False)
    f.SetAttributes(f.GetAttributes() | k.FP_EXCLUDE_FROM_BOM | k.FP_EXCLUDE_FROM_POS_FILES)
    f.Models().clear()
    dst.Add(f)
    f.SetPosition(pt(pos))
    if back:
        f.Flip(pt(pos), k.FLIP_DIRECTION_LEFT_RIGHT)
    f.SetOrientationDegrees(rot)
    f.SetLocked(True)


def clip(z, o):
    # Preserve KiCad's original edge clipping everywhere except the two intentional tab lands.
    # Pull pours in radially near the drills, so no plane extends into a scrap bridge.
    poly = k.SHAPE_POLY_SET()
    poly.NewOutline()
    for j in range(360):
        d = abs(((j - ANGLE + 90) % 180) - 90)
        r = 13.68 if d <= 16 else 14.64
        poly.Append(pt(point(o, radians(j), r)))
    z.SetOutline(poly)
    poly.thisown = False


def name_n(r, n):
    m = re.fullmatch(r"([A-Z]+)([0-9]+)", r)
    assert m, r
    return m[1] + str(1000 * n + int(m[2]))


def copy(n, xy):
    prefix = "ABCDEF"[n - 1]
    shift = pt(xy) - k.VECTOR2I(mm(100), mm(100))
    nets = {}
    for raw in src.GetNetsByName().keys():
        key = str(raw)
        if not key:
            continue
        new = key if n == 1 else f"/Unit{prefix}/" + key.lstrip("/")
        net = dst.FindNet(new)
        if not net:
            net = k.NETINFO_ITEM(dst, new)
            dst.Add(net)
        nets[key] = net
    for f in src.GetFootprints():
        g = k.FOOTPRINT.Cast(f.Duplicate(False))
        assert g.GetReference() == f.GetReference()
        g.SetReference(name_n(f.GetReference(), n))
        g.SetPath(k.KIID_PATH())
        dst.Add(g)
        g.Move(shift)
        # SWIG iteration returns detached values. Indexing accesses the mutable vector.
        for j in range(len(g.Models())):
            model = g.Models()[j]
            model.m_Filename = model.m_Filename.replace(
                "${KIPRJMOD}/Rogi.3dshapes/", "${KIPRJMOD}/../collar/Rogi.3dshapes/"
            )
        for a, pa in zip(f.Pads(), g.Pads()):
            assert a.GetNumber() == pa.GetNumber()
            if a.GetNetname():
                pa.SetNet(nets[a.GetNetname()])
    for t in src.GetTracks():
        g = t.Duplicate()
        dst.Add(g)
        g.Move(shift)
        g.SetNet(nets[t.GetNetname()])
        # Manufacturing derivative only. Keep source mask intent, including all pad openings.
        if t.GetClass() == "PCB_VIA":
            assert t.GetDrillValue() == mm(0.20) and (t.TopLayer(), t.BottomLayer()) == (k.F_Cu, k.B_Cu)
            g.SetFillingMode(k.FILLING_MODE_FILLED)
            g.SetCappingMode(k.CAPPING_MODE_CAPPED)
    for item in src.GetDrawings():
        if item.GetLayer() == k.Edge_Cuts:
            continue
        g = item.Duplicate()
        dst.Add(g)
        g.Move(shift)
    for z in src.Zones():
        g = z.Duplicate()
        dst.Add(g)
        g.Move(shift)
        if not z.GetIsRuleArea():
            g.SetNet(nets[z.GetNetname()])
            g.UnFill()
            clip(g, xy)
    for i, ang in enumerate((ANGLE, ANGLE + 180)):
        aux("RogiPanel", "Break_6x080_R1444", f"MB{n}{i + 1}", point(xy, radians(ang), BITE_R), -ang)
    print("Unit", prefix, xy, len(dst.GetFootprints()), len(dst.GetTracks()), flush=True)


if __name__ == "__main__":
    check_source()
    src = k.LoadBoard(str(BOARD))
    dst = k.LoadBoard(str(BOARD))
    assert src.GetCopperLayerCount() == 4 and k.ToMM(src.GetDesignSettings().GetBoardThickness()) == 0.8
    std = Path(
        os.getenv(
            "KICAD10_FOOTPRINT_DIR", "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
        )
    )
    plugin = k.GetPluginForPath(str(std / "Fiducial.pretty"))
    originals = [*dst.GetFootprints(), *dst.GetTracks(), *dst.GetDrawings(), *dst.Zones()]
    for it in originals:
        dst.Remove(it)
    dst.SetFileName(str(PANEL))
    dst.GetDesignSettings().SetAuxOrigin(pt((0, 100)))
    for seq in windows():
        edge(seq)
    for n, p in enumerate(POSITIONS, 1):
        copy(n, p)
    for i, o in enumerate(TOOLING, 1):
        aux("MountingHole", "MountingHole_2mm", f"H{i}", o)
    for i, o in enumerate(FIDUCIALS, 1):
        for side, back in [("T", False), ("B", True)]:
            aux("Fiducial", "Fiducial_1mm_Mask2mm", f"FID{side}{i}", o, back=back)
    for i, y in enumerate(Y):
        label((48.7, y), chr(ord("A") + i * 2), 1.35)
        label((51.3, y), chr(ord("B") + i * 2), 1.35)
    label((50, 7), "ROGI", 1.02)
    label((50, 10), "D1 / 6", 0.8)
    label((50, 90), "100 mm", 0.8)
    label((50, 93), "0.8 mm", 0.8)
    label((3.25, 50), "ROGI    /    COLLAR       D1     +     6 UP", 1.25, 90)
    label((96.75, 50), "SUPPORT THE PCB    /    CUT TABS", 1.25, -90)
    dst.BuildListOfNets()
    dst.BuildConnectivity()
    print("Filling", len(dst.Zones()), flush=True)
    k.ZONE_FILLER(dst).Fill(dst.Zones())
    check_source()
    assert k.SaveBoard(str(PANEL), dst, True)
    print("Saved", PANEL.name, "bytes", PANEL.stat().st_size)
