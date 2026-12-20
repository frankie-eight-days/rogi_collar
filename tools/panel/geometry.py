"""Millimetre geometry, x right and y down. Panel coordinates have origin at upper left."""

from math import acos, asin, atan2, cos, hypot, pi, radians, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BOARD = ROOT / "hardware/collar/rogi-collar.kicad_pcb"
SHA = "dc681422aecfe2d62eff0cec1709b9fb6206c550518fed93dccbbbf17cd760ac"
PANEL = ROOT / "hardware/panel/rogi-6up.kicad_pcb"
DOCS = ROOT / "docs/panel"
R = 14.55
FILLET = 0.80
SLOT = 2.0
FLAT = 14.25
RAIL = 6.50
SUPPORT = (100 - RAIL * 3) / 4
TAB = 5.02  # straight width at the narrowest cross-section, before drilling
RELIEF = 0.135
BLEND = 2.0
ANGLE = 155.2
BITE_R = 14.44
HOLE = 0.80
PITCH = 1.10
COUNT = 6
Y = [19.05, 49.85, 80.65]
X = [RAIL + SUPPORT, 100 - RAIL - SUPPORT]
POSITIONS = [(x, y) for y in Y for x in X]
TOOLING = [(x, y) for y in (3.85, 96.15) for x in (3.85, 96.15)]
FIDUCIALS = [(3.85, 10), (3.85, 90), (96.15, 10)]


def point(o, t, r):
    return o[0] + r * cos(t), o[1] + r * sin(t)


def tangent(p, q):
    return atan2(q[1] - p[1], q[0] - p[0])


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def multiply(v, s):
    return (v[0] * s, v[1] * s)


def arc(c, a, b, direction=0):
    u = tangent(c, a)
    v = tangent(c, b)
    span = (v - u + pi) % (2 * pi) - pi
    if direction > 0 and span < 0:
        span += 2 * pi
    elif direction < 0 and span > 0:
        span -= 2 * pi
    return (a, point(c, u + span / 2, hypot(a[0] - c[0], a[1] - c[1])), b)


def shoulder(o, left, top):
    # Straight shearing lands. The projected separation of the round cutter
    # centres is the chosen throat width plus one full cutter diameter.
    h = -1 if left else 1
    s = h if top else -h
    theta = radians(ANGLE + (0 if left else 180))
    d = R + FILLET - RELIEF
    angle = theta - s * asin((TAB + 2 * FILLET) / (2 * d * abs(cos(theta))))
    q = point(o, angle, d)
    # Inboard end relief blends tangentially back into the unit circle.
    e = R - BLEND
    alpha = acos((d * d + e * e - (BLEND + FILLET) ** 2) / (2 * d * e))
    z = point(o, angle - s * alpha, e)
    p = point(o, angle - s * alpha, R)
    join = point(z, tangent(z, q), BLEND)
    k = (o[0] + h * (SUPPORT - FILLET), q[1])
    radial = (0, FILLET if top else -FILLET)
    a = add(q, radial)
    b = add(k, radial)
    end = (o[0] + h * SUPPORT, k[1])
    return [arc(z, p, join), arc(q, join, a), (a, b), arc(k, b, end)]


def reverse(seq):
    return [tuple(reversed(item)) for item in reversed(seq)]


def bridge(o, top):
    L = shoulder(o, True, top)
    Rr = shoulder(o, False, top)
    l = L[0][0]
    rr = Rr[0][0]
    if not top:
        return reverse(Rr) + [arc(o, rr, l, 1)] + L
    dx = (R**2 - FLAT**2) ** 0.5
    a = (o[0] - dx, o[1] - FLAT)
    b = (o[0] + dx, o[1] - FLAT)
    return reverse(L) + [arc(o, l, a, 1), (a, b), arc(o, b, rr, 1)] + Rr


def outerwall(x, top):
    y = 2.8 if top else 97.2
    i = 1 if top else -1
    left = x - SUPPORT
    right = x + SUPPORT
    a = (right, y + i)
    b = (right - 1, y)
    c = (left + 1, y)
    d = (left, y + i)
    pieces = [arc((right - 1, y + i), a, b), (b, c), arc((left + 1, y + i), c, d)]
    return pieces if top else reverse(pieces)


def windows():
    outline = [(0, 0), (100, 0), (100, 100), (0, 100), (0, 0)]
    yield list(zip(outline, outline[1:]))
    for x in X:
        for j in range(4):
            a = bridge((x, Y[j]), True) if j < 3 else outerwall(x, False)
            b = bridge((x, Y[j - 1]), False) if j else outerwall(x, True)
            seq = a + [(a[-1][-1], b[0][0])] + b + [(b[-1][-1], a[0][0])]
            assert all(abs(i[0][0] - i[-1][0]) < 0.0001 for i in (seq[len(a)], seq[-1]))
            yield seq


def holes(o, angle):
    return [
        point(o, radians(angle) + (j - (COUNT - 1) / 2) * 2 * asin(PITCH / 2 / BITE_R), BITE_R)
        for j in range(COUNT)
    ]
