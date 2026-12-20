"""Plot an actual routed tab before and after nominal separation. Input from verify.py."""

import matplotlib
from geometry import (
    ANGLE,
    BITE_R,
    DOCS,
    HOLE,
    POSITIONS,
    RAIL,
    TAB,
    R,
    cos,
    holes,
    point,
    radians,
    sin,
)
from shapely.affinity import affine_transform
from verify import np, sh, verify

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from shapely.plotting import patch_from_polygon

fab, drills, groups, pieces = verify()
o = POSITIONS[0]
a = radians(ANGLE)
u = np.array([cos(a), sin(a)])
v = np.array([-sin(a), cos(a)])
crop = sh.box(-4.26, -1.30, 4.26, 1.22)


def local(geometry):
    return affine_transform(geometry, [*v, *u, -np.dot(o, v), -np.dot(o, u) - R]).intersection(crop)


def draw(ax, g, fill, edge="none", width=0):
    if g.is_empty:
        return
    if g.geom_type == "Polygon":
        ax.add_patch(patch_from_polygon(g, facecolor=fill, edgecolor=edge, linewidth=width))
    elif hasattr(g, "geoms"):
        for part in g.geoms:
            draw(ax, part, fill, edge, width)


retained = local(next(p for p in pieces[1:] if p.contains(sh.Point(o))))
before = local(fab)
pinholes = sh.union_all([local(sh.Point(p).buffer(d / 2, quad_segs=64)) for d, p in drills if d == HOLE])
near = sh.Point(point(o, a, R)).buffer(5)
copper = sh.union_all([local(g) for items in groups.values() for _, g in items if near.intersects(g)])
ink = "#142F3D"
gold = "#DAA75C"
teal = "#157873"
fog = "#E8EDF0"
rail = "#A8C7CF"
red = "#B33D28"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": ink, "font.size": 10})
fig = plt.figure(figsize=(12, 10.0), facecolor="white")
fig.text(
    0.059,
    0.95,
    "ROGI    /    REV D1     •     100 mm PANEL                                       UNIT A     /     LEFT TAB",
    fontsize=11,
    weight="bold",
    color=teal,
)
fig.text(0.059, 0.899, "A recessed break along the collar rim", fontsize=25, weight="bold")
fig.text(
    0.059,
    0.861,
    "Six Ø0.80 mm unplated holes follow a 14.44 mm radius. Each 1.10 mm pitch leaves a 0.30 mm web.",
    fontsize=12,
)
for i, (title, y) in enumerate([("01    Routed panel", 0.512), ("02    After an ideal cut", 0.153)]):
    ax = fig.add_axes([0.059, y, 0.88, 0.307])
    fig.text(0.059, y + 0.313, title, weight="bold", fontsize=13)
    ax.set_aspect("equal")
    ax.set_xlim(-4.26, 4.26)
    ax.set_ylim(-1.30, 1.22)
    ax.axis("off")
    draw(ax, crop, fog)
    if not i:
        draw(ax, before, rail)
    draw(ax, retained, teal)
    draw(ax, copper, gold)
    if not i:
        draw(ax, pinholes, "white", "#63838B", 0.65)
    x = np.linspace(-4.26, 4.26, 500)
    ax.plot(x, np.sqrt(R * R - x * x) - R, color=ink, ls=(0, (5, 3)), lw=1.45)
    if not i:
        x = np.linspace(-2.73, 2.73, 160)
        ax.plot(x, np.sqrt(BITE_R**2 - x * x) - R, color=red, ls=(0, (3, 2)), lw=1.7)
        ax.text(0, 0.82, "DISCARD  /  RAIL", ha="center", weight="bold", color=ink, fontsize=10)
        ax.text(-3.69, 0.70, "ROUTE", ha="center", color=ink, fontsize=9)
        ax.text(3.69, 0.70, "ROUTE", ha="center", color=ink, fontsize=9)
    else:
        ax.annotate(
            "0.11 mm radial inset at the hole centres",
            xy=(0, -0.11),
            xytext=(0.36, 0.77),
            ha="center",
            weight="bold",
            arrowprops=dict(arrowstyle="->", linewidth=1.1, color=ink),
        )
        ax.text(3.45, 0.72, "1 mm", ha="center", weight="bold")
        ax.plot([2.95, 3.95], [0.59, 0.59], color=ink, lw=2.7, solid_capstyle="butt")
fig.legend(
    handles=[
        Patch(color=teal, label="Retained laminate"),
        Patch(color=gold, label="Copper envelope"),
        Line2D([0], [0], color=ink, ls="--", label="Original rim"),
        Line2D([0], [0], color=red, ls="--", label="Hole centreline"),
    ],
    loc="lower left",
    bbox_to_anchor=(0.049, 0.088),
    frameon=False,
    ncol=4,
    fontsize=11,
    columnspacing=2.9,
)
fig.text(
    0.059,
    0.062,
    "Profile and drills from the KiCad Gerber and Excellon exports. Copper includes all four layers and conservative pad bounds.",
    fontsize=10,
)
fig.text(
    0.059,
    0.038,
    "The model cuts between hole centres. Actual break quality depends on routing, drill registration, material and handling.",
    fontsize=10,
)
fig.savefig(DOCS / "breakaway.png", dpi=178)

# Separate unrotated view, scaled from the exported outline. All dimensions are in mm.
fig = plt.figure(figsize=(11.8, 7.25), facecolor="white")
fig.text(
    0.055,
    0.934,
    "ROGI    /    COLLAR     •     6 UP                                           TIP CLEARANCE    /    UNIT A",
    fontsize=11,
    weight="bold",
    color=teal,
)
fig.text(0.055, 0.865, "Straight tabs with room for the cutter", weight="bold", fontsize=23)
ax = fig.add_axes([0.055, 0.122, 0.89, 0.694])
crop = sh.box(0, 16.4, 32.8, 32.1)
ax.set_xlim(0, 32.8)
ax.set_ylim(32.1, 16.4)
ax.set_aspect("equal")
ax.axis("off")
draw(ax, crop, fog)
draw(ax, fab.intersection(crop), rail)
draw(ax, next(p for p in pieces if p.contains(sh.Point(o))).intersection(crop), teal)
for d, p in drills:
    if d == HOLE and crop.contains(sh.Point(p)):
        draw(ax, sh.Point(p).buffer(d / 2, quad_segs=64), "white", "#5C707D", 0.7)
row = np.array(holes(o, ANGLE))
ax.plot(*row.T, color=red, lw=1.25, ls="--")
arrow = dict(arrowstyle="<->", linewidth=1.25, color=ink, shrinkA=0, shrinkB=0)


def arrowx(a, b, y, label, dy):
    ax.annotate("", (b, y), (a, y), arrowprops=arrow)
    ax.text((a + b) / 2, y + dy, label, ha="center", weight="bold", fontsize=11)


arrowx(0.04, RAIL, 19.05, "6.50 mm", -0.40)
arrowx(RAIL, o[0] - R, o[1], "5.575 mm", -0.40)
ax.text(3.25, 21, "RAIL", ha="center", weight="bold", color=ink, fontsize=10)
ax.text(9.29, 21, "OPEN", ha="center", weight="bold", color=ink, fontsize=10)
probe = fab.intersection(sh.LineString([(9.65, 16.4), (9.65, 32.1)]))
_, lo, _, hi = probe.bounds
assert abs(hi - lo - TAB) < 0.001
ax.annotate("", (9.65, lo), (9.65, hi), arrowprops=arrow)
ax.text(
    8.95, (lo + hi) / 2, "5.02 mm", ha="center", va="center", rotation=90, weight="bold", fontsize=11
)
ax.text(3.25, (lo + hi) / 2, "FRAME", ha="center", va="center", weight="bold", fontsize=12)
ax.text(24.5, 20.35, "COLLAR   A", ha="center", weight="bold", color="white", fontsize=13)
ax.annotate(
    "Five 0.30 mm webs\nbetween six holes",
    xy=(row[2] + row[3]) / 2,
    xytext=(21.4, 25.8),
    fontsize=12,
    color="white",
    weight="bold",
    arrowprops=dict(arrowstyle="->", color="white", linewidth=1.35),
)
ax.plot([25.0, 30.0], [30.60, 30.60], color="white", lw=3, solid_capstyle="butt")
ax.text(27.5, 30.09, "5 mm", color="white", fontsize=11, ha="center", weight="bold")
ax.text(9.45, 29.93, "OPEN", ha="center", weight="bold", color=ink, fontsize=10)
fig.text(
    0.055,
    0.066,
    "Top view of the routed substrate. Measure the cutter jaws against the opening and support the board during separation.",
    fontsize=10.5,
)
fig.savefig(DOCS / "access.png", dpi=160)
