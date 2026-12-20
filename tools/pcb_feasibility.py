"""Independent planar feasibility study of mechanical/fit.json. Requires Shapely 2.x."""
from pathlib import Path
import json
import math
from shapely import Point, MultiPoint, box, union_all
from shapely.affinity import rotate, translate
from shapely.ops import nearest_points

ROOT = Path(__file__).resolve().parents[1]
FIT = json.loads((ROOT / "mechanical/fit.json").read_text())
ITEMS = FIT["items"]
R, Z0, Z1 = FIT["board"]
BX, BY, BR = FIT["bore"]
G = ITEMS["GPSantenna"]["angle"]
GX, GY = ITEMS["GNSS"]["x"], ITEMS["GNSS"]["y"]
QX, QY = ITEMS["Radio"]["x"], ITEMS["Radio"]["y"]
EDGE = .20
# Flats, microphone trial bore and contact radii come from mechanical/build_fit.py.
MIC = (8., -6.7, .45)
HOLES = [(BX, BY, BR), MIC]


def rect(x, y, w, h):
    return box(x-w/2, y-h/2, x+w/2, y+h/2)


def spin(p, angle):
    return rotate(p, angle, origin=(0, 0))


def disk(x, y, r):
    return Point(x, y).buffer(r, quad_segs=256)


def shape(item):
    return spin(rect(*(item[k] for k in ("x", "y", "w", "d"))), item["angle"])


OUTER = disk(0, 0, R) & box(-30, -13.45, 30, 30) & spin(box(-30, -30, 30, 14.25), G)
BOARD = OUTER - union_all([disk(*h) for h in HOLES])
WINDOWS = {"915": rect(0, -8.45, 10, 10), "GPS": spin(rect(0, 11.25, 5, 6), G)}
SKIP = union_all(list(WINDOWS.values()))
PART = {k: shape(v) for k, v in ITEMS.items()}
CONTACT = union_all([disk(x, y, .68) for x, y in FIT["contacts"]])
# UBX-20053088 R05, figures 30 and 31. Mirror x for through-board view.
LAND, PASTE = {}, {}
for row in (-1, 1):
    for i in range(9):
        n = i+1 if row == -1 else 18-i
        x = (4-i)*1.1
        width = .7 if i in (0, 8) else .8
        LAND[n] = rect(x, row*4.75, width, 1.8)
        PASTE[n] = rect(x, row*5.55, width, 1.4) | rect(x, row*4.4, width-.2, .9)
BODY = translate(PART["GNSS"], -GX, -GY)
KEEP = rect(0, 0, 11.1, 10.1)
# ST DS13105 Rev 12, figure 32. Pin 1 at top left, viewed from the top.
QFN, VIA = {}, {}
for i in range(48):
    offset = 2.75-(i % 12)*.5
    turn = 90*(i//12)
    QFN[i+1] = translate(spin(rect(-3.375, offset, .55, .3), turn), QX, QY)
    VIA[i+1] = translate(spin(Point(-4.05, offset), turn), QX, QY)
EP = rect(QX, QY, 5.6, 5.6)
QMAX = rect(QX, QY, 7.1, 7.1)
QPADS = union_all([EP, *QFN.values()])
QSPACE = (QMAX | QPADS).buffer(1., quad_segs=64)


def at(pattern, x=GX, y=GY, angle=0):
    return {n: translate(spin(p, angle), x, y) for n, p in pattern.items()}


def vertices(poly):
    return list(poly.convex_hull.exterior.coords)[:-1]


def blocked(obstacle, moving):
    """Minkowski sum of convex obstacle and reflected convex moving polygon."""
    return MultiPoint([(x-u, y-v) for x, y in vertices(obstacle)
                       for u, v in vertices(moving)]).convex_hull


def centers(angle, paste=True, slack=0., body=BODY, obstacles=(), gap=0., windows=SKIP):
    """All admissible translations. Positive slack relaxes constraints for exclusion proofs.

    A convex outside boundary only needs checks at the extreme vertices. For each
    hole or window, exclude centers for each *individual* rectangle. Paste stems
    lie inside copper, so only rectangular heads add constraints.
    """
    parts = [(spin(body, angle), 0.)] + [(spin(p, angle), EDGE) for p in LAND.values()]
    if paste:
        parts += [(spin(rect((4-i)*1.1, s*5.55, .7 if i in (0, 8) else .8, 1.4),
                        angle), 0.) for i in range(9) for s in (-1, 1)]
    valid = OUTER
    for setback in (0., EDGE):
        hull = union_all([p for p, d in parts if d == setback]).convex_hull
        lim = OUTER.buffer(slack-setback, join_style="mitre")
        for x, y in vertices(hull):
            valid = valid & translate(lim, -x, -y)
            if valid.is_empty:
                return valid
    # Inexpensive convex bounding-box rejection skips distant obstacles.
    for p, d in parts:
        a, b, c, e = p.bounds
        for x, y, r in HOLES:
            obstacle = translate(spin(p, 180), x, y).buffer(r+d-slack, quad_segs=128)
            valid = valid - obstacle
            if valid.is_empty:
                return valid
        for obj in [*windows.geoms, *obstacles]:
            l, t, r, u = valid.bounds
            if box(l+a-gap, t+b-gap, r+c+gap, u+e+gap).disjoint(obj):
                continue
            forbidden = blocked(obj, p)
            if slack != gap:
                forbidden = forbidden.buffer(gap-slack, quad_segs=32)
            valid = valid - forbidden
            if valid.is_empty:
                return valid
    return valid


def travel_limit(angle, step=0.001):
    """How far must the north edge of 915 move for this orientation?"""
    low, high = 0., 4.
    while high-low > step:
        d = (high+low)/2
        # Relax for the inscribed outer arc to give a lower bound, not a safe fit.
        if centers(angle, slack=.0002, windows=trim(d)).is_empty:
            low = d
        else:
            high = d
    return low


def trim(d):
    return union_all([WINDOWS["GPS"], box(-5, -13.45, 5, -3.45-d)])


def sweep(body, paste, cut=0., step=1.):
    """Reject even between samples by relaxing constraints for half-step motion.

    Refine only unresolved angular bins. Each bin is a closed interval centered
    on its angle. A pose at any point in that interval must still fit at the
    middle if obstacles are shrunk by at least the maximum vertex displacement.
    """
    windows = trim(cut)
    unresolved = []
    def interval(a, width):
        # Maximum radius is 7.851 or less, including the ±0.30 tab shift.
        slack = .001 + 8*math.radians(width/2)
        if centers(a, paste, slack, body, windows=windows).is_empty:
            return
        if width <= step:
            unresolved.append(a)
            return
        for sign in (-1, 1):
            interval(a+sign*width/4, width/2)
    for a in range(180 if body.equals(spin(body, 180)) else 360):
        interval(a, 1.)
    return unresolved


def via_screen():
    """Test a single direct via row. Pairwise spacing permits alternate slots."""
    opposite = union_all([*at(LAND).values(), *at(PASTE).values()])
    blocked_by_reserves = union_all([CONTACT] + [PART[k] for k, v in ITEMS.items()
                                                if v["kind"] == "reserve"])
    mask = {}
    for n, p in VIA.items():
        annulus = disk(p.x, p.y, .225)
        if (not BOARD.buffer(-EDGE).covers(annulus) or SKIP.intersects(annulus)
                or annulus.distance(QPADS) < .15 or annulus.distance(opposite) < .15):
            mask[n] = "pad"
        elif annulus.distance(blocked_by_reserves) < .15:
            mask[n] = "reserve"
        else:
            mask[n] = "free"
    selected = []
    for n, status in mask.items():
        if status == "free" and (n % 12 == 1 or n-1 not in selected):
            selected.append(n)
    return mask, selected


def passive_count(key):
    """Simple 0402 land-envelope arrays, uniform orientation, anchored at corners."""
    block = PART[key]
    l, b, r, t = block.bounds
    best = 0
    for w, h in [(1.45, .65), (.65, 1.45)]:
        for x, sx in [(l, 1), (r, -1)]:
            for y, sy in [(b, 1), (t, -1)]:
                count = 0
                for i in range(math.floor((r-l+.15)/(w+.15))):
                    for j in range(math.floor((t-b+.15)/(h+.15))):
                        pad = rect(x+sx*(w/2+i*(w+.15)), y+sy*(h/2+j*(h+.15)), w, h)
                        if not pad.intersects(QSPACE | SKIP) and BOARD.buffer(-EDGE).covers(pad):
                            count += 1
                best = max(best, count)
    return best


def report():
    assert FIT["units"] == "mm" and not ITEMS["GNSS"]["angle"]
    assert abs(BOARD.area - FIT["checks"]["board_area_mm2"]) < .01
    assert len(QFN) == 48 and len(LAND) == len(PASTE) == 18
    assert abs(QFN[1].distance(QFN[2])-.20) < 1e-7
    assert abs(LAND[2].distance(LAND[3])-.30) < 1e-7
    assert abs(QFN[1].distance(EP)-.30) < 1e-7
    print("Substrate, less windows, after edge clearance (mm²)",
          *(round(p.area, 3) for p in (BOARD, BOARD-SKIP, BOARD.buffer(-EDGE)-SKIP)))
    print("Web", round(R-math.hypot(BX, BY)-BR, 4))
    for name, pads in [("Copper", LAND), ("Paste", PASTE)]:
        pads = at(pads)
        for k, v in WINDOWS.items():
            intrusions = {n: round((p & v).area, 6) for n, p in pads.items() if p.intersects(v)}
            print(name, k, intrusions, "area", round(sum(intrusions.values()), 6))
        group = union_all(list(pads.values()))
        print(name, "rim / bore", round(group.distance(OUTER.boundary), 4),
              round(group.distance(disk(BX, BY, BR)), 4))
    for k in ("Clock", "Match", "RFbias", "Protect", "Charge", "Gmatch"):
        p = PART[k]
        print(k, "pins", [i for i, pad in QFN.items() if pad.intersects(p)],
              "gap, max body gap, area remaining, 0402 array",
              round(QPADS.distance(p), 4), round(QMAX.distance(p), 4),
              round((p-QSPACE).area, 3), passive_count(k))
    for a in range(0, 360, 90):
        print("QFN", a, "Match, Clock",
              [[round(rotate(QFN[i], a, (QX, QY)).distance(PART[k]), 3) for i in ns]
               for k, ns in [("Match", range(20,24)), ("Clock", (26,27))]])
    mask, selected = via_screen()
    for kind in ("pad", "reserve", "free"):
        print(kind, [n for n in mask if mask[n] == kind])
    print("Separated via sites", len(selected), selected)
    for angle in (0, 90):
        print("Required 915 retreat, lower bound", angle, travel_limit(angle))
    for x, y, a in [(-7.05, .7, -90)]:
        for name, pattern in [("copper", LAND), ("paste", PASTE), ("body", {0: BODY}),
                              ("keepout", {0: KEEP})]:
            p = union_all(list(at(pattern, x, y, a).values()))
            print("Modified", name, "profile / 915 trimmed 1.7 / GPS / Prog overlap",
                  round(p.distance(BOARD.boundary), 4), round(p.distance(trim(1.7)), 4),
                  round(p.distance(WINDOWS["GPS"]), 4), round((p & PART["Prog"]).area, 4))
    for body, paste, d, step in [(BODY, False, 0., 1.), (KEEP, False, 0., 1.),
                                  (translate(BODY, .30), False, 0., 1.),
                                  (BODY, True, .40, .25)]:
        unresolved = sweep(body, paste, d, step)
        print("Bounds / paste / trim / unresolved bins", body.bounds, paste, d, unresolved)
        assert not unresolved


def figure():
    """Draw both sides in one XY frame. No output goes into the CAD source."""
    from lora_trace import rectangles
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="1070" '
           'viewBox="0 0 1500 1070" role="img" aria-labelledby="title desc">',
           '<title id="title">Collar PCB feasibility, nominal fit study</title>',
           '<desc id="desc">Top and bottom at the same scale, viewed from above. '
           'GNSS pads cross the head of the printed antenna and the GPS window. '
           'The MCU is crowded on three sides.</desc>',
           '<rect width="1500" height="1070" fill="#f9faf7"/>']
    ink, muted, green, amber, red = "#173737", "#4a6466", "#09695d", "#ecb657", "#bb3032"
    def label(x, y, s, size=17, color=ink, weight=400, align="start"):
        out.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{align}" fill="{color}" '
                   f'font-family="Helvetica,Arial,sans-serif" font-size="{size}" '
                   f'font-weight="{weight}">{s}</text>')
    def line(x, y, u, v, color=ink, width=1):
        out.append(f'<path d="M{x} {y} L{u} {v}" stroke="{color}" stroke-width="{width}"/>')
    def path(p, fill, stroke="none", width=1., dash="", opacity=1.):
        if p.is_empty:
            return
        if p.geom_type != "Polygon":
            for z in getattr(p, "geoms", ()):
                path(z, fill, stroke, width, dash, opacity)
            return
        p = p.simplify(.003)
        d = ""
        for ring in (p.exterior, *p.interiors):
            d += "M" + " ".join(f"{X(x):.2f},{Y(y):.2f}" for x, y in ring.coords) + "Z"
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        out.append(f'<path d="{d}" fill-rule="evenodd" fill="{fill}" stroke="{stroke}" '
                   f'stroke-width="{width}" opacity="{opacity}"{extra}/>')
    label(48, 48, "Can the collar PCB route?", 34, ink, 700)
    label(48, 82, "Both faces viewed from above   /   +Y up   /   shared origin and scale   /   dimensions in mm", 19, muted)
    label(1450, 49, "PLACEMENT BLOCKED", 19, red, 700, "end")
    line(48, 104, 1452, 104, "#a8bdb5")
    line(750, 130, 750, 830, "#cbd9d4")
    labels = {"Clock": "XO", "Match": "Match", "Gmatch": "GPS π", "RFbias": "Filter",
              "Protect": "Cell", "Term": "Tab", "Charge": "Charge", "Power": "Power",
              "Accel": "XYZ", "Prog": "Probes"}
    for top, cx in ((True, 382), (False, 1118)):
        def X(x):
            return cx+22.3*x
        def Y(y):
            return 498-22.3*y
        def tag(x, y, s, size=15, color=ink, weight=600):
            label(X(x), Y(y)+.34*size, s, size, color, weight, "middle")
        label(cx-328, 145, "01    OUTWARD FACE" if top else "02    COLLAR FACE   /   THROUGH BOARD", 20, green, 700)
        path(BOARD, "#dcebe4", green, 2)
        path(BOARD.buffer(-EDGE), "none", "#729b90", 1, "3 3")
        path(WINDOWS["915"], "#f6dfce", "#a86743", 1.4, "5 3")
        path(WINDOWS["GPS"], "#c4e2ef", "#4385a3", 1.4, "5 3")
        path(PART["GPSantenna"], "#f9faf7", "#4a7585", 1.4)
        tag(-3.10, 12.5, "L1", 13)
        tag(-2.60, 10.42, "GPS", 15)
        path(union_all([box(*r) for r in rectangles()]), "#b57040" if top else "#deb493")
        tag(BX, BY+.46, "CELL OPENING", 17, ink, 700)
        tag(BX, BY-.60, "Ø13.40", 17, muted)
        tag(0, -12.65, "915 MHz", 16, "#844525")
        if top:
            for k, title in labels.items():
                if ITEMS[k]["side"] != "top":
                    continue
                p = PART[k]
                path(p, "#b3c8cd", "#4d737a", 1.3)
            path(QSPACE, "none", "#955b5d", 1.6, "6 4")
            path(QMAX, "#274948", ink, 1.5)
            path(EP, "#eac276", "#9c6f2b", 1.)
            for n, pad in QFN.items():
                path(pad, red if any(pad.intersects(PART[k]) for k in labels
                                     if ITEMS[k]["side"] == "top") else amber, "#85582b", .65)
            for k, title in labels.items():
                if ITEMS[k]["side"] == "top":
                    p = PART[k].centroid
                    tag(p.x, p.y, title, 13 if k != "Term" else 12)
            tag(QX, QY+.48, "STM32WL", 18)
            tag(QX, QY-.57, "5.6 EP", 16)
            path(CONTACT, amber, "#9c6f2b", 1.2)
            via_mask, selected = via_screen()
            for n, p in VIA.items():
                if n in selected:
                    path(disk(p.x, p.y, .225), green, ink, .7)
                    path(disk(p.x, p.y, .10), "#ffffff")
            path(disk(QX-2.99, QY+2.99, .11), "#fff")
            tag(8.12, -7.89, "Port", 14)
        else:
            path(PART["Prog"], "#b3c8cd", "#4d737a", 1.3)
            tag(-8.55, -5.98, "Probes")
            path(PART["Mic"], "none", muted, 1.4, "4 3")
            path(rect(7.292, -6.7, 3.65, 2.8), "#c0d0d3", "#4d737a", 1.3, opacity=.82)
            path(disk(8, -6.7, .8125)-disk(8, -6.7, .5125), amber, "#9c6f2b")
            path(disk(8, -6.7, .45), "#f9faf7", green)
            tag(7.59, -8.8, "Mic shift", 15)
            path(PART["GNSS"], "#b5cdc5", green, 1.6)
            path(translate(KEEP, GX, GY), "none", muted, 1., "5 4")
            path(QMAX, "none", "#5c8281", 1.5, "6 4")
            tag(GX, GY+.83, "MAX-M10S", 21)
            tag(GX, GY-.29, "11.3 × 9.8", 17)
            tag(GX, GY-1.44, "MCU behind", 15, muted)
            for n, pad in at(LAND).items():
                paste = at(PASTE)[n]
                path(pad, amber, "#9c6f2b")
                path(paste, "none", "#72583b", 1, "3 2")
                path(paste & SKIP, "#ee9f9c", red, 1)
                path(pad & SKIP, red, red)
                tag(pad.centroid.x, pad.centroid.y, str(n), 11)
            path(disk(-3.50, -3.45, .35), "none", red, 2)
            tag(-8.55, -7.03, "", 14)
        line(cx-323, 808, cx-211.5, 808, ink, 3)
        for i in range(6):
            line(cx-323+i*22.3, 801, cx-323+i*22.3, 815, ink, 2)
        label(cx-266, 790, "5 mm", 16, ink, 600, "middle")
    line(48, 855, 1452, 855, "#a8bdb5")
    for x, col, title, note in [
            (49, red, "Land conflicts", "Red pads meet reserved space."),
            (420, green, "9 via sites", "One spaced set in the first row."),
            (780, "#9c6f2b", "Pale red paste", "T-shaped stencil enters both windows."),
            (1160, muted, "Dashed outlines", "See spacing and port notes.")]:
        label(x, 903, title, 21, col, 700)
        label(x, 934, note, 16, muted)
    label(48, 991, "The 915 MHz launch lies directly over MAX pad 2. The opposing layers share the antenna exclusion.", 21, ink, 600)
    label(48, 1028, "The shaded blocks reserve space only. The receiver and MCU use manufacturer land dimensions. No routed nets or filled planes are shown.", 17, muted)
    out.append("</svg>")
    (ROOT / "docs/pcb-feasibility.svg").write_text("\n".join(out)+"\n")


if __name__ == "__main__":
    figure()
    report()
