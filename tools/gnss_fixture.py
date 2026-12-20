"""Demonstrate non-uniqueness of Pulse's three fixture markers. No antenna EM here.

Python 3.9+, standard library. See docs/gnss-em.md for assumptions and limitations.
"""

import cmath
import math
import json
from pathlib import Path


Z0 = 50.0
# ANT3216LL15R1575A, p. 4, complete evaluation fixture. Frequency in Hz.
MARKERS = ((1551e6, -10.0), (1575e6, -20.1), (1602e6, -10.0))


def fit():
    """Return a series RLC that exactly interpolates the rounded |S11| markers."""
    (lo, edge_db), (mid, mid_db), (hi, _) = MARKERS
    edge, center = 10 ** (edge_db / 10), 10 ** (mid_db / 10)
    # Equal reflection magnitudes at lo and hi place resonance at sqrt(lo*hi).
    # With z=r+jx normalized to Z0, x^2=4r/(1-|gamma|^2)-(1+r)^2.
    # t is x(mid)^2/x(hi)^2. Eliminate x and solve r + 1/r = v.
    t = ((mid - lo * hi / mid) / (hi - lo)) ** 2
    v = 4 * (1 / (1 - center) - t / (1 - edge)) / (1 - t) - 2
    r = (v - math.sqrt(v * v - 4)) / 2
    x = math.sqrt(4 * r / (1 - edge) - (1 + r) ** 2)
    inductance = Z0 * x / (math.tau * (hi - lo))
    return Z0 * r, inductance, 1 / (math.tau ** 2 * lo * hi * inductance)


def reflection(z):
    return (z - Z0) / (z + Z0)


def main():
    r, l, c = fit()
    # The impedance dual is a passive parallel RLC with Zb=Z0^2/Za.
    rp, lp, cp = Z0 ** 2 / r, Z0 ** 2 * c, l / Z0 ** 2
    print("Ideal fixture counterexamples only. Do not use as matching values.")
    for name, a, b, d in (("series", r, l, c), ("parallel", rp, lp, cp)):
        print(f"{name:8} {a:.5f} ohm, {b * 1e9:.6f} nH, {d * 1e12:.6f} pF")
    for f, db in MARKERS:
        jw = 1j * math.tau * f
        za = r + jw * l + 1 / (jw * c)
        zb = 1 / (1 / rp + 1 / (jw * lp) + jw * cp)
        ga, gb = reflection(za), reflection(zb)
        assert abs(ga + gb) < 1e-10
        print(f"{f * 1e-6:.0f} MHz")
        for z, g in ((za, ga), (zb, gb)):
            model_db = 20 * math.log10(abs(g))
            assert abs(model_db - db) < 1e-8
            print(f"  Z={z:.3f} ohm, S11={model_db:.2f} dB, "
                  f"phase={math.degrees(cmath.phase(g)):+.2f} deg")

    path = Path(__file__).resolve().parents[1] / "mechanical" / "fit.json"
    data = json.loads(path.read_text())
    # Geometry of the two rectangular ground exclusions in docs/antennas.md.
    ground = data["checks"]["board_area_mm2"] - 10 * 10 - 5 * 6
    ant = data["items"]["GPSantenna"]
    assert ant["x"] == 0
    angle = math.radians(ant["angle"])
    x, y = -ant["y"] * math.sin(angle), ant["y"] * math.cos(angle)
    centers = math.hypot(x, y + 8.45)
    wavelength = 299792458 / 1575.42e6 * 1000
    print(f"Ground area ceiling {ground:.3f} mm^2, "
          f"{100 * ground / (90 * 40 - 5 * 6):.2f}% of fixture area after window")
    print(f"GPS center ({x:.3f}, {y:.3f}) mm, {centers:.3f} mm from LoRa window center")
    print(f"L1 wavelength {wavelength:.3f} mm, board diameter "
          f"{2 * data['board'][0] / wavelength:.3f} wavelengths")


if __name__ == "__main__":
    main()
