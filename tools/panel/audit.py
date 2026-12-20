"""Read the actual saved KiCad board. Emit geometry for the independent profile audit."""

import gc
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

import pcbnew as k
from geometry import BOARD, PANEL, POSITIONS, SHA

gc.disable()
scratch = Path(sys.argv[1])
assert hashlib.sha256(BOARD.read_bytes()).hexdigest() == SHA
src = k.LoadBoard(str(BOARD))
dst = k.LoadBoard(str(PANEL))
original = {f.GetReference(): f for f in src.GetFootprints()}
actual = {f.GetReference(): f for f in dst.GetFootprints()}
assert len(actual) == len(dst.GetFootprints()) == 532
assert len(dst.GetNetsByName()) - 1 == 6 * (len(src.GetNetsByName()) - 1) == 582
assert len(dst.Zones()) == 6 * len(src.Zones()) == 78
assert sum(z.GetIsRuleArea() for z in dst.Zones()) == 54
assert dst.GetDesignSettings().GetBoardThickness() == src.GetDesignSettings().GetBoardThickness() == k.FromMM(0.8)
assert dst.GetCopperLayerCount() == src.GetCopperLayerCount() == 4
via = [t for t in dst.GetTracks() if t.GetClass() == "PCB_VIA"]
assert len(via) == 1050
assert all(t.GetFillingMode() == k.FILLING_MODE_FILLED and t.GetCappingMode() == k.CAPPING_MODE_CAPPED
           and t.GetDrillValue() == 200000 for t in via)


def xy(p):
    return p.x, p.y


assert xy(dst.GetDesignSettings().GetAuxOrigin()) == (50000000, 150000000)


def move(p, d):
    return p.x + d[0], p.y + d[1]


def net(s, i):
    return s if not s or i == 1 else "/Unit" + " ABCDEF"[i] + "/" + s.lstrip("/")


def sig(t, d=(0, 0), n=1):
    attrs = (t.GetClass(), net(t.GetNetname(), n), t.IsLocked())
    if t.GetClass() == "PCB_VIA":
        return attrs + (
            move(t.GetPosition(), d),
            t.GetWidth(k.F_Cu),
            t.GetDrillValue(),
            t.TopLayer(),
            t.BottomLayer(),
        )
    assert t.GetClass() == "PCB_TRACK"
    return attrs + (move(t.GetStart(), d), move(t.GetEnd(), d), t.GetWidth(), t.GetLayer())


def land(a, d=(0, 0), n=1):
    return (
        a.GetNumber(),
        move(a.GetPosition(), d),
        xy(a.GetSize()),
        xy(a.GetDrillSize()),
        net(a.GetNetname(), n),
        a.GetOrientationDegrees(),
        a.GetAttribute(),
        a.GetShape(),
        a.GetLayerSet().FmtHex(),
    )


def zone(z, shift=(0, 0), n=1):
    rules = tuple(getattr(z, "GetDoNotAllow" + kind)() for kind in
                  ("Pads", "Tracks", "Vias", "ZoneFills", "Footprints"))
    contour = ()
    if z.GetIsRuleArea():
        assert z.Outline().OutlineCount() == 1 and not z.Outline().HoleCount(0)
        ring = z.Outline().COutline(0)
        contour = tuple(move(ring.CPoint(i), shift) for i in range(ring.PointCount()))
    return (z.GetZoneName(), z.GetIsRuleArea(), z.GetAssignedPriority(), z.GetLayerSet().FmtHex(),
            net(z.GetNetname(), n), z.GetMinThickness(), z.GetPadConnection(), rules, contour)


zones = Counter()
expected = Counter()
models = pads = 0
for n, (x, y) in enumerate(POSITIONS, 1):
    shift = (k.FromMM(x + 50) - k.FromMM(100), k.FromMM(y + 50) - k.FromMM(100))
    zones.update(zone(z, shift, n) for z in src.Zones())
    for ref, f in original.items():
        r = re.fullmatch(r"([A-Z]+)(\d+)", ref)
        g = actual[r[1] + str(int(r[2]) + n * 1000)]
        assert move(f.GetPosition(), shift) == xy(g.GetPosition()), (
            ref,
            move(f.GetPosition(), shift),
            xy(g.GetPosition()),
        )
        for method in (
            "GetFPIDAsString",
            "GetValue",
            "GetOrientationDegrees",
            "GetLayer",
            "GetAttributes",
            "IsLocked",
        ):
            assert getattr(f, method)() == getattr(g, method)(), (ref, method)
        assert Counter(land(a, shift, n) for a in f.Pads()) == Counter(land(a) for a in g.Pads()), ref
        pads += len(list(g.Pads()))
        assert len(f.Models()) == len(g.Models())
        for model in g.Models():
            assert Path(model.m_Filename.replace("${KIPRJMOD}", str(PANEL.parent))).is_file(), (
                model.m_Filename
            )
            models += 1
    expected.update(sig(t, shift, n) for t in src.GetTracks())
saved_zones = Counter(zone(z) for z in dst.Zones())
assert saved_zones == zones, (list((zones - saved_zones).items())[:1], list((saved_zones - zones).items())[:1])
result = Counter(sig(t) for t in dst.GetTracks())
assert result == expected, (list((result - expected).items())[:1], list((expected - result).items())[:1])


# Assembly rail features have no nets. Collect exact tracks, conservative pad bounds and filled contours.
def mm(p):
    return (round(k.ToMM(p.x) - 50, 6), round(k.ToMM(p.y) - 50, 6))


graphics = []
for ref, f in actual.items():
    if ref.startswith(("MB", "FID", "H")):
        continue
    for a in f.Pads():
        if a.GetAttribute() == k.PAD_ATTRIB_NPTH:
            continue
        b = a.GetBoundingBox()
        graphics.append(
            [
                "pad",
                ref + "." + a.GetNumber(),
                [
                    round(k.ToMM(v) - 50, 6)
                    for v in [b.GetLeft(), b.GetTop(), b.GetRight(), b.GetBottom()]
                ],
            ]
        )
for t in dst.GetTracks():
    if t.GetClass() == "PCB_VIA":
        graphics.append(["via", t.GetNetname(), [mm(t.GetPosition()), k.ToMM(t.GetWidth(k.F_Cu)) / 2]])
    else:
        graphics.append(
            ["trace", t.GetNetname(), [mm(t.GetStart()), mm(t.GetEnd()), k.ToMM(t.GetWidth()) / 2]]
        )
for z in dst.Zones():
    if z.GetIsRuleArea():
        continue
    filled = z.GetFilledPolysList(z.GetLayer())
    assert filled.OutlineCount()
    for j in range(filled.OutlineCount()):
        poly = filled.COutline(j)
        assert not filled.HoleCount(j), "expected fractured contours"
        graphics.append(
            [
                "zone",
                dst.GetLayerName(z.GetLayer()),
                [mm(poly.CPoint(i)) for i in range(poly.PointCount())],
            ]
        )
summary = dict(
    sha256=hashlib.sha256(PANEL.read_bytes()).hexdigest(),
    source_sha256=SHA,
    signal_nets=len(dst.GetNetsByName()) - 1,
    unit_footprints=len(original) * 6,
    models_resolved=models,
    pads_compared=pads,
    tracks_and_vias_compared=sum(result.values()),
    zones=len(dst.Zones()),
    rule_contours_compared=sum(z.GetIsRuleArea() for z in dst.Zones()),
    fill_and_cap_overrides=len(via),
    total_footprints=len(actual),
)
positions = {
    ref: [k.ToMM(fp.GetPosition().x), -k.ToMM(fp.GetPosition().y), fp.GetOrientationDegrees()]
    for ref, fp in actual.items()
}
(scratch / "native.json").write_text(json.dumps(dict(summary=summary, copper=graphics, positions=positions)))
print("PASS", summary, flush=True)
