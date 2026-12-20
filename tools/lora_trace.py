"""Generate and check ideal 915 MHz meander study geometry. No CAD edits.

All distances in mm. Looking at the outward face, x is right and y is up.
The feed plane is the north edge of the all-layer clearance. The strip is
square-ended at its open tip, flush at its feed and has square outer bends.
"""

import argparse
import json
import math
from itertools import product
from pathlib import Path

WIDTH = 0.40
WINDOW = (-5.0, -13.45, 5.0, -3.45)
RADIUS = 14.55
APERTURE = (6.10, 3.55, 6.70)
PORT = (8.0, -6.70, 0.45)
ANGLE = math.radians(14.0)


def centerline(rows=7):
    """Return ordered XY tuples from feed to open tip."""
    if rows not in (5, 7, 9):
        raise ValueError("Choose five, seven or nine runs")
    pts = [(-3.5, WINDOW[3])]
    for j in range(rows):
        y = round(-5.65 - j * 6 / (rows - 1), 6)
        x = -3.5 if j % 2 == 0 else 3.5
        pts.extend([(x, y), (-x, y)])
    return pts


def rectangles(rows=7):
    """Union these [xmin, ymin, xmax, ymax] boxes to get top copper."""
    pts = centerline(rows)
    h = WIDTH / 2
    boxes = []
    for i, ((x, y), (u, v)) in enumerate(zip(pts, pts[1:])):
        top = max(y, v) + h if i else y
        boxes.append(tuple(round(d, 6) for d in
                           (min(x, u)-h, min(y, v)-h, max(x, u)+h, top)))
    return boxes


def gap(a, b):
    """Euclidean distance between closed, axis-aligned rectangles."""
    return math.hypot(max(a[0]-b[2], b[0]-a[2], 0),
                      max(a[1]-b[3], b[1]-a[3], 0))


def inspect(rows=7):
    pts = centerline(rows)
    boxes = rectangles(rows)
    corners = [p for a, b, c, d in boxes for p in product((a, c), (b, d))]
    if not all(WINDOW[0] <= x <= WINDOW[2] and WINDOW[1] <= y <= WINDOW[3]
               for x, y in corners):
        raise ValueError("Copper leaves antenna window")
    for a, b in zip(boxes, boxes[1:]):
        if any(min(a[k+2], b[k+2]) <= max(a[k], b[k]) for k in (0, 1)):
            raise ValueError("An intended joint is open")

    def circle_gap(circle):
        x, y, radius = circle
        return min(gap(box, (x, y, x, y)) for box in boxes) - radius

    cuts = {
        "bottom_flat": min(y + 13.45 for x, y in corners),
        "outer_circle": RADIUS - max(math.hypot(x, y) for x, y in corners),
        "upper_flat": min(14.25+x*math.sin(ANGLE)-y*math.cos(ANGLE)
                          for x, y in corners),
        "cell_aperture": circle_gap(APERTURE),
        "mic_port": circle_gap(PORT),
    }
    if min(cuts.values()) < 1.5 - 1e-9:
        raise ValueError("Less than 1.5 mm clearance from a profile cut")
    # Exclude consecutive segments. Each pair shares an intentional elbow.
    nearest = min(gap(a, b) for i, a in enumerate(boxes) for b in boxes[i+2:])
    if nearest <= 0:
        raise ValueError("Nonconsecutive segments touch")
    length = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    return {
        "model": f"M{rows}", "units": "mm", "width": WIDTH,
        "centerline_length": round(length, 6), "min_copper_gap": round(nearest, 6),
        "to_window_side": round(5-max(abs(x) for x, y in corners), 6),
        "profile_margins": {k: round(v, 6) for k, v in cuts.items()},
        "window_xyxy": WINDOW, "feed_to_tip_xy": pts, "strip_union_xyxy": boxes,
    }


def svg(model):
    """Dimensioned plan generated directly from the copper union."""
    x = lambda u: 388 + 50*u
    y = lambda v: 150 + 50*(-3.45-v)
    bottom = y(-13.45)
    cuts = model["profile_margins"]
    parts = ['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1170 750"
 width="1170" height="750" role="img" aria-labelledby="title desc">
<title id="title">915 MHz meander geometry</title>
<desc id="desc">Top copper in an all-layer clearance window. The source is
at upper left. The free tip is at lower right. Dimensions in millimeters.</desc>
<style>
text {font-family:Arial,Helvetica,sans-serif;fill:#193531;font-size:18px}
.head {font-size:31px;font-weight:bold}.note{font-size:15px;fill:#47615c}
.dim {stroke:#4b6a63;stroke-width:1.25;fill:none}
.v {font-weight:bold;text-anchor:end}
</style>
<rect width="1170" height="750" fill="#f9faf7"/>
<text class="head" x="44" y="51">915 MHz printed meander</text>
<text class="note" x="44" y="80">Outward PCB face  /  millimeters  /  +Y points up</text>
<rect x="138" y="150" width="500" height="500" fill="#ebf2ed"
 stroke="#669584" stroke-width="1.5" stroke-dasharray="7 5"/>
<path d="M138 145V108m500 37V108M138 117H348M428 117H638" class="dim"/>
<text x="388" y="123" text-anchor="middle">10.00</text>
<path d="M130 150H92M130 650H92M102 150V365M102 435V650" class="dim"/>
<text x="102" y="400" text-anchor="middle" transform="rotate(-90 102 400)">10.00</text>
<path d="M111 650H665" stroke="#193531" stroke-width="4"/>
<text x="388" y="681" text-anchor="middle">Lower board edge</text>''']
    for a, b, c, d in model["strip_union_xyxy"]:
        parts.append(f'<rect x="{x(a):g}" y="{y(d):g}" width="{50*(c-a):g}"'
                     f' height="{50*(d-b):g}" fill="#aa511e"/>')
    x0, y0 = model["feed_to_tip_xy"][0]
    xt, yt = model["feed_to_tip_xy"][-1]
    parts.extend([
        f'<circle cx="{x(x0):g}" cy="{y(y0):g}" r="6" fill="#193531"/>',
        '<path d="M219 155L249 180H282" class="dim"/>',
        '<text x="290" y="187">Feed (−3.50, −3.45)</text>',
        f'<circle cx="{x(xt):g}" cy="{y(yt):g}" r="5" fill="#fff"/>',
        '<text x="552" y="609" text-anchor="end">Open tip (+3.50, −11.65)</text>',
        f'<path d="M581 570H628M605 570V{bottom:g}" class="dim"/>',
        f'<text x="597" y="634" text-anchor="end">{cuts["bottom_flat"]:.2f}</text>',
        f'<text class="head" x="720" y="143">{model["model"]} geometry</text>',
    ])
    metrics = [
        ("Copper width", WIDTH), ("Centerline length", model["centerline_length"]),
        ("Clear gap between runs", model["min_copper_gap"]),
        ("Side clearance", model["to_window_side"]),
        ("Clearance to outer circle", cuts["outer_circle"]),
        ("Clearance to cell opening", cuts["cell_aperture"]),
        ("Clearance to mic port", cuts["mic_port"]),
    ]
    for i, (label, value) in enumerate(metrics):
        t = 199 + 47*i
        parts.append(f'<text x="720" y="{t}">{label}</text>'
                     f'<text class="v" x="1115" y="{t}">{value:.2f}</text>'
                     f'<path d="M720 {t+13}H1115" stroke="#cddad4"/>')
    parts.append('''<rect x="720" y="547" width="24" height="15" fill="#aa511e"/>
<text x="758" y="561">Radiator copper</text>
<rect x="720" y="582" width="24" height="15" fill="#ebf2ed" stroke="#669584"/>
<text x="758" y="596">Ground and routing exclusion</text>
<text class="note" x="720" y="644">Feed launch and matching parts omitted.</text>
<text class="note" x="720" y="670">Intact substrate throughout the window.</text>
<text x="44" y="727" class="note">Geometry study only. Electrical performance and production tolerances remain open.</text>
</svg>''')
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, choices=(5, 7, 9), default=7)
    parser.add_argument("--svg", type=Path, help="Write a dimensioned study drawing")
    args = parser.parse_args()
    model = inspect(args.rows)
    if args.svg:
        args.svg.write_text(svg(model), encoding="utf-8")
    print(json.dumps(model, indent=2))
