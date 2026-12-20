"""Lower-cap spiral trial for the collar. Print a reproducible NEC screen.

Use the Python environment in README.md. This imports the shared solver, keeps
both ports, the pickup and the can, and replaces only the LoRa wire and the
lower part of its return grid. No production board files are changed.
"""
import argparse
import json
from math import asin, cos, dist, hypot, sin, sqrt
from pathlib import Path

import solve


def spiral(pitch=0.96):
    """Open spiral in the peripheral cap. Radii, coordinates and pitch in mm."""
    pts = [(-3.50, -3.45), (-3.50, -5.30)]
    for side in range(5):
        turn = side // 2
        radius = 12.65 - turn * pitch
        top = -5.30 - turn * pitch
        bottom = -11.65 + turn * pitch
        sign = 1 if side % 2 == 0 else -1
        y1, y2 = (top, bottom) if sign > 0 else (bottom, top - pitch)
        a1, a2 = asin(y1 / radius), asin(y2 / radius)
        n = max(1, round(abs(a2 - a1) * radius / 1.25))
        for k in range(n + 1):
            angle = a1 + (a2 - a1) * k / n
            pts.append((round(sign * radius * cos(angle), 6),
                        round(radius * sin(angle), 6)))
    return pts


def point_segment(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)
    t = min(1, max(0, t))
    return dist(p, (a[0] + t * dx, a[1] + t * dy))


def segment_gap(a, b, c, d):
    def side(u, v, w):
        return (v[0]-u[0])*(w[1]-u[1]) - (v[1]-u[1])*(w[0]-u[0])
    if side(a,b,c)*side(a,b,d) < 0 and side(c,d,a)*side(c,d,b) < 0:
        return 0
    return min(point_segment(a,c,d), point_segment(b,c,d),
               point_segment(c,a,b), point_segment(d,a,b))


def dimensions(pts):
    """Test hypothetical round-corner 0.4 mm copper separately from NEC wires."""
    lines = list(zip(pts, pts[1:]))
    def hole(x, y, radius):
        return min(point_segment((x,y), a, b) for a,b in lines) - radius - 0.20
    def primitive(y):
        r = 14.55
        return y * sqrt(r*r-y*y) + r*r*asin(y/r)
    metrics = dict(
        length_mm=sum(dist(a,b) for a,b in lines),
        min_gap_mm=min(segment_gap(a,b,c,d) for i,(a,b) in enumerate(lines)
                       for c,d in lines[i+2:]) - 0.40,
        to_flat_mm=min(y for x,y in pts) + 13.45 - 0.20,
        to_rim_mm=14.55 - max(hypot(x,y) for x,y in pts) - 0.20,
        to_cell_mm=hole(6.10, 3.55, 6.70),
        to_original_mic_mm=hole(8.0, -6.70, 0.45),
        gross_cap_mm2=primitive(13.45) - primitive(3.45),
    )
    assert metrics['min_gap_mm'] > 0
    assert min(metrics[k] for k in ('to_flat_mm','to_rim_mm','to_cell_mm')) >= 1.5
    return metrics


def geometry(pts, grid=1.8, radius=0.085, segment=1.10):
    edges = []
    for edge in solve.model(pitch=grid, rad=radius):
        tag, _, a, b, _ = edge
        if tag == 3 or (tag == 5 and min(a[1],b[1]) < -3.450001):
            continue
        edges.append(edge)
    for a,b in zip(pts, pts[1:]):
        edges.append((3, max(1, round(dist(a,b)/segment)), (*a,0), (*b,0), radius))
    return edges


def illustration(pts):
    """Draw the lower end of the board with the displaced mic hole shown."""
    xy = ' '.join(f'{x},{y}' for x,y in pts)
    tip_x, tip_y = pts[-1]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 635"
 width="1080" height="635" role="img" aria-labelledby="title desc">
<title id="title">Peripheral spiral and the microphone conflict</title>
<desc id="desc">The antenna exclusion grows on both sides, covering the
microphone port on the right and both charging pad positions on the left.</desc>
<style>text {{font:18px Arial,Helvetica,sans-serif;fill:#193531}}
.headline {{font-size:29px;font-weight:bold}} .hint {{font-size:16px;fill:#465f5b}}</style>
<rect width="1080" height="635" fill="#f9faf7"/>
<text x="40" y="46" class="headline">Peripheral spiral   /   placement cost</text>
<text x="40" y="78" class="hint">Lower part of the board, outward face. The spiral requires all three shaded regions.</text>
<defs><clipPath id="board"><circle r="14.55"/></clipPath></defs>
<g transform="translate(540 32) scale(34 -34)">
 <g clip-path="url(#board)">
  <rect x="-15" y="-13.45" width="30" height="10" fill="#f2dfcf"/>
  <rect x="-5" y="-13.45" width="10" height="10" fill="#d3e8df"/>
  <path d="M-5 -3.45V-13.45M5 -3.45V-13.45" stroke="#548971" stroke-width=".05" stroke-dasharray=".2 .15"/>
  <path d="M-15 -3.45H15M-15 -13.45H15" stroke="#193531" stroke-width=".055"/>
  <polyline points="{xy}" fill="none" stroke="#994314" stroke-width=".40"
   stroke-linecap="round" stroke-linejoin="round"/>
  <g stroke="#912d40" fill="#fceded" fill-opacity=".6" stroke-width=".08">
   <circle cx="8.0" cy="-6.70" r=".45"/>
   <circle cx="-10.15" cy="-7.25" r=".84"/>
   <circle cx="-7.35" cy="-7.25" r=".84"/>
  </g>
  <circle cx="-3.50" cy="-3.45" r=".20" fill="#193531"/>
  <circle cx="{tip_x}" cy="{tip_y}" r=".11" fill="#fff"/>
 </g>
</g>
<g fill="none" stroke="#912d40" stroke-width="1.6">
 <path d="M196 250L134 123H80M290 250L218 123H134"/>
 <path d="M812 244L896 123H970"/>
</g>
<text x="78" y="115">Charge openings</text>
<text x="972" y="115" text-anchor="end">Mic hole</text>
<text x="421" y="134" text-anchor="middle">Feed</text>
<rect x="43" y="539" width="25" height="15" fill="#d3e8df"/>
<text x="82" y="552">Original 100 mm²</text>
<rect x="363" y="539" width="25" height="15" fill="#f2dfcf"/>
<text x="402" y="552">Extra 124.89 mm²</text>
<rect x="711" y="539" width="25" height="15" fill="#994314"/>
<text x="750" y="552">0.40 mm trial strip</text>
<text class="hint" x="43" y="598">The mic hole overlaps copper by 0.21 mm. Moving only the port would still leave other conflicts.</text>
</svg>
"""


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', action='store_true', help='Include coordinates and full solver output')
    parser.add_argument('--svg', type=Path, help='Write a placement illustration')
    args = parser.parse_args()
    pts = spiral()
    if args.svg:
        args.svg.write_text(illustration(pts), encoding='utf-8')
    report = dict(points_mm=pts, geometry=dimensions(pts), cases={})
    cases = {'nominal': {}, 'dense': {'grid': 1.35}, 'coarse': {'grid': 2.16},
             'fine_wire': {'radius': 0.065}, 'wide_wire': {'radius': 0.10},
             'finer_segments': {'segment': 0.80}, 'body_2mm': {'body': 2}}
    if not args.json:
        print(json.dumps(report['geometry'], indent=2))
        print('case          MHz     R/ohm     X/ohm   S11/dB    |S21-S12|   max_sv')
    for name, params in cases.items():
        edges = geometry(pts, **{k:v for k,v in params.items() if k != 'body'})
        case = dict(params=params, segments=sum(e[1] for e in edges), results={})
        report['cases'][name] = case
        for f in (902,915,928):
            data = solve.record(solve.solve(edges, f, params.get('body')))
            case['results'][f] = data
            if not args.json:
                r,x = data['z_ohm'][0]
                print(f"{name:14s} {f} {r:9.3f} {x:9.3f} {data['s11_db']:8.3f} "
                      f"{data['reciprocity_error']:12.5g} {data['max_singular_value']:10.7f}")
    if args.json:
        print(json.dumps(report, indent=2))


if __name__ == '__main__':
    run()
