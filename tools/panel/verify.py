"""Check real KiCad output. Run audit.py with KiCad Python before this script."""

import csv
import hashlib
import json
import re
import shutil
import sys
from collections import Counter
from math import dist

import numpy as np
import shapely as sh
from geometry import (
    ANGLE,
    BITE_R,
    BLEND,
    COUNT,
    DOCS,
    FILLET,
    HOLE,
    PANEL,
    PITCH,
    POSITIONS,
    RAIL,
    SUPPORT,
    TAB,
    TOOLING,
    Path,
    R,
    holes,
    pi,
    tangent,
)

D = Path(sys.argv[1])
plots = D / "prints"


def path(ext):
    return next(plots.glob("rogi-6up*" + ext))


def drills(p):
    tools = {}
    rows = []
    assert "METRIC" in p.read_text()
    for s in p.read_text().splitlines():
        if s.startswith("T") and "C" in s:
            n, d = s.split("C")
            tools[n] = float(d)
        elif s.startswith("T"):
            tool = tools[s]
        elif s.startswith("X"):
            x, y = s[1:].split("Y")
            rows.append((tool, (float(x) - 50, -float(y) - 50)))
    return rows


def gerber():
    # KiCad's 4.6 mm format with multi-quadrant interpolation. Convert to y-down coordinates.
    p = path(".gm1").read_text()
    assert "%FSLAX46Y46*%" in p and "%MOMM*%" in p
    edges = []
    starts = []
    radii = []
    motion = 1
    last = None
    for line in p.splitlines():
        if line in ("G01*", "G02*", "G03*"):
            motion = int(line[1:3])
        if not line.startswith("X"):
            continue
        m = re.fullmatch(r"X(-?\d+)Y(-?\d+)(?:I(-?\d+)J(-?\d+))?D0([12])\*", line)
        assert m, line
        x, y, i, j, mode = map(int, m.groups("0"))
        q = (x - 50000000, -y - 50000000)
        if mode == 1:
            assert last is not None
            a = np.array(last) / 1e6
            b = np.array(q) / 1e6
            starts.extend([last, q])
            if motion == 1:
                pts = [a, b]
            else:
                c = a + np.array([i, -j]) / 1e6
                r = dist(a, c)
                radii.append(r)
                assert abs(r - dist(b, c)) < 0.001
                start = tangent(c, a)
                sign = 1 if motion == 2 else -1
                span = sign * ((sign * (tangent(c, b) - start)) % (2 * pi))
                assert abs(span) < pi
                angles = np.linspace(start, start + span, 1 + max(8, int(abs(span) * 250)))
                pts = c + r * np.stack((np.cos(angles), np.sin(angles)), axis=-1)
                pts[0] = a
                pts[-1] = b
            edges.append(sh.LineString(pts))
        last = q
    assert len(edges) == 152 and len(radii) == 98
    # KiCad regenerates arc endpoints from centres and angles in the Gerber writer.
    # Measure the worst join and snap only sub-0.1 µm export rounding for topology.
    counts = Counter(starts)
    assert set(counts.values()) <= {1, 2}
    unmatched = [p for p in counts if counts[p] == 1]
    mapping = {}
    worst = 0.0
    for p in unmatched:
        (q,) = [q for q in unmatched if q != p and dist(p, q) < 100]
        worst = max(worst, dist(p, q))
        mapping[p] = min(p, q)
    for j, g in enumerate(edges):
        pts = np.array(g.coords)
        for i in [0, -1]:
            p = tuple(np.rint(pts[i] * 1e6).astype(int))
            pts[i] = np.array(mapping.get(p, p)) / 1e6
        edges[j] = sh.LineString(pts)
    assert all(
        abs(r - FILLET) < 0.001 or abs(r - 1) < 0.001 or abs(r - BLEND) < 0.005 or abs(r - R) < 0.001
        for r in radii
    )
    loops = list(sh.line_merge(sh.MultiLineString(edges)).geoms)
    assert len(loops) == 9 and all(q.is_ring for q in loops)
    regions = sorted((sh.Polygon(q) for q in loops), key=lambda q: -q.area)
    assert regions[0].bounds == (0, 0, 100, 100) and regions[0].area == 10000
    shape = sh.Polygon(regions[0].exterior, [r.exterior for r in regions[1:]])
    assert shape.is_valid
    return shape, dict(
        contours=len(loops),
        lines=len(edges) - len(radii),
        arcs=len(radii),
        max_join_rounding_nm=round(worst, 2),
        smallest_inside_diameter_mm=2 * FILLET,
        outer_width_mm=100,
        outer_height_mm=100,
    )


def artwork(data, shape, centres):
    # Circle/line pad bounds are conservative, the zones are KiCad's actual saved contours.
    groups = {}
    points = sh.MultiPoint(centres)
    for kind, ref, info in data["copper"]:
        if kind == "pad":
            geom = sh.box(*info)
        elif kind == "via":
            geom = sh.Point(info[0]).buffer(info[1], quad_segs=32)
        elif kind == "trace":
            geom = sh.LineString(info[:2]).buffer(info[2], quad_segs=32)
        else:
            geom = sh.Polygon(info).buffer(0)
            kind = "fill " + ref
        groups.setdefault(kind, []).append((ref, geom))
    nearest = {}
    outline = {}
    for k, items in groups.items():
        d, ref = min((geo.distance(points) - HOLE / 2, ref) for ref, geo in items)
        nearest[k] = dict(mm=round(d, 4), feature=ref)
        assert d > 0.25, (k, d, ref)
        edge = min(geo.distance(shape.boundary) for ref, geo in items)
        outline[k] = round(edge, 4)
        assert edge > 0.4999, (k, edge)
    return nearest, outline, groups


def verify():
    data = json.loads((D / "native.json").read_text())
    result = data["summary"]
    assert result["sha256"] == hashlib.sha256(PANEL.read_bytes()).hexdigest()
    fab, dims = gerber()
    # Measure each straight land at three stations along the snip approach.
    # The two continuous side rails and spine are also checked against Gerber boundaries.
    samples = []
    for x, y in POSITIONS:
        for side in [-1, 1]:
            for depth in [0.6, 2.6, 4.5]:
                cut_x = x + side * (R + depth)
                probe = sh.LineString([(cut_x, y - 11), (cut_x, y + 11)])
                section = fab.intersection(probe)
                assert section.geom_type == "LineString" and abs(section.length - TAB) < 0.001
                samples.append(section.length)
    for x in [0, 50 - RAIL / 2, 100 - RAIL]:
        assert fab.covers(sh.box(x + 0.001, 0.001, x + RAIL - 0.001, 99.999))
    dims.update(
        rail_and_spine_width_mm=RAIL,
        minimum_rail_to_rim_mm=round(SUPPORT - R, 3),
        measured_throat_range_mm=[round(min(samples), 4), round(max(samples), 4)],
        throat_measurement_count=len(samples),
    )
    result["profile"] = dims
    job = json.loads(next(plots.glob("*.gbrjob")).read_text())["GeneralSpecs"]
    dims["ink_bounds_in_gbrjob_mm"] = job["Size"]
    assert job["BoardThickness"] == 0.8 and job["LayerNumber"] == 4
    drc = json.loads((D / "drc.json").read_text())
    assert not drc["violations"] and not drc["unconnected_items"] and drc["source"] == PANEL.name
    result["drc"] = {
        "KiCad": drc["kicad_version"],
        "violations": 0,
        "unconnected": 0,
        "schematic_parity": "single-board source only, no panel schematic",
    }
    raw = drills(path("-NPTH.drl"))
    hits = drills(path("-PTH.drl"))
    counts = Counter(d for d, _ in raw)
    assert counts == {HOLE: 12 * COUNT, 2.0: 4, 0.5: 6, 0.991: 18} and Counter(d for d, _ in hits) == {
        0.2: 1050
    }
    result["npth_by_diameter_mm"] = dict(sorted(counts.items()))
    result["pth_by_diameter_mm"] = {0.2: 1050}
    bites = [p for d, p in raw if d == HOLE]
    for d, ideal in (
        (2.0, TOOLING),
        (HOLE, [h for c in POSITIONS for a in [ANGLE, ANGLE + 180] for h in holes(c, a)]),
    ):
        assert all(min(dist(h, p) for size, p in raw if size == d) < 0.00075 for h in ideal)
    # Verify that only the two ends of each row intentionally open into the router reliefs.
    end = []
    webs = []
    for o in POSITIONS:
        for ang in [ANGLE, ANGLE + 180]:
            row = [min(bites, key=lambda p: dist(h, p)) for h in holes(o, ang)]
            webs.extend(dist(a, b) - HOLE for a, b in zip(row, row[1:]))
            for n, p in enumerate(row):
                assert fab.contains(sh.Point(p))
                opened = HOLE / 2 - fab.boundary.distance(sh.Point(p))
                if n in (0, COUNT - 1):
                    end.append(opened)
                else:
                    assert opened < 0
    assert min(end) > 0.095 and max(end) < 0.13
    assert min(webs) > 0.298 and max(webs) < 0.302
    result["breakaway"] = dict(
        rows=12,
        arc_center_inset_mm=round(R - BITE_R, 3),
        throat_mm=TAB,
        bridge_material_per_row_mm=round((COUNT - 1) * (PITCH - HOLE), 3),
        holes_per_row=COUNT,
        drill_pitch_mm=PITCH,
        between_holes_nominal_mm=round(PITCH - HOLE, 3),
        end_bores_open_to_route=len(end),
        min_nominal_overlap_mm=round(min(end), 4),
        deepest_scallop_inboard_mm=round(R - BITE_R + HOLE / 2, 3),
    )
    # Nominally sever the small uncut lands between holes. No alternate bridge may remain.
    cuts = []
    for o in POSITIONS:
        for ang in (ANGLE, ANGLE + 180):
            cuts.append(sh.LineString(holes(o, ang)).buffer(0.001))
    perforations = sh.union_all([sh.Point(p).buffer(d / 2, quad_segs=48) for d, p in raw])
    routed = fab.difference(perforations)
    assert routed.geom_type == "Polygon" and routed.is_valid
    separated = routed.difference(sh.union_all(cuts))
    pieces = sorted(separated.geoms, key=lambda p: -p.area)
    assert len(pieces) == 7 and all(650 < p.area < 665 for p in pieces[1:]), [p.area for p in pieces]
    result["breakaway"]["pieces_after_ideal_cut"] = len(pieces)
    extension = max(
        max(dist(pt, o) for pt in next(p for p in pieces[1:] if p.contains(sh.Point(o))).exterior.coords)
        - R
        for o in POSITIONS
    )
    assert extension < 0.001, extension
    result["breakaway"]["ideal_max_radius_mm"] = round(extension + R, 3)
    rows = list(csv.DictReader((plots / "placement.csv").open()))
    for row in rows:
        x, y, angle = data["positions"][row["Ref"]]
        assert dist((x, y), (float(row["PosX"]), float(row["PosY"]))) < 0.000002, row
        assert abs((float(row["Rot"]) - angle + 180) % 360 - 180) < 0.000002, row
    result["placement_positions_and_angles_compared"] = len(rows)
    assert len({r["Ref"] for r in rows}) == len(rows) == 462
    result["placement_by_side"] = dict(Counter(r["Side"] for r in rows))
    assert result["placement_by_side"] == {"top": 456, "bottom": 6}
    # Join each populated position to the recorded unit BOM, including flagged lines.
    bom = list(csv.DictReader((DOCS.parent / "collar-bom.csv").open()))
    loaded = [r for r in bom if r["first_unit_usd"]]
    fitted = {}
    for r in loaded:
        assert len(r["references"].split()) == int(r["qty_sites"])
        for unit in range(1, 7):
            for ref in r["references"].split():
                prefix, num = re.fullmatch(r"([A-Z]+)(\d+)", ref).groups()
                fitted[prefix + str(1000 * unit + int(num))] = {"F": "top", "B": "bottom"}[r["side"]]
    assert fitted == {r["Ref"]: r["Side"] for r in rows}
    price = next(row for row in csv.DictReader((DOCS / "cost.csv").open()) if row["units"] == "6")
    assert int(price["placements"]) == len(rows)
    result["recorded_parts_only_usd"] = price["parts_only_usd"]
    result["parts_after_catalog_minimums_usd"] = price["after_catalog_min_qty_usd"]
    assert len(list(plots.glob("rogi-6up-*_*.g*"))) == 11
    for key in ["F_Paste", "B_Paste"]:
        text = next(plots.glob("*" + key + ".g*")).read_text()
        assert "D03*" in text
        result[key + "_flashes"] = text.count("D03*")
    distances, edges, groups = artwork(data, fab, bites)
    # Compare centred hole rows against the same pads, traces and vias before deciding the usable sector.
    centered = sh.MultiPoint([p for o in POSITIONS for angle in (0, 180) for p in holes(o, angle)])
    result["centred_rows_rejected_clearance_mm"] = {
        k: round(min(g.distance(centered) - HOLE / 2 for _, g in groups[k]), 4)
        for k in ("pad", "trace", "via")
    }
    result["bore_wall_min_copper_clearance"] = distances
    result["routed_edge_min_copper_clearance_mm"] = edges
    (DOCS / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
    shutil.copyfile(D / "drc.json", DOCS / "drc.json")
    shutil.copyfile(plots / "drill.txt", DOCS / "drill.txt")
    print(json.dumps(result, indent=2))
    return fab, raw, groups, pieces


if __name__ == "__main__":
    verify()
