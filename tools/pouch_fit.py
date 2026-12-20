"""Numerically search 2D pouch and GNSS placements. All lengths in mm."""
import argparse
import numpy as np
from scipy.optimize import differential_evolution, minimize


def support(rect, angle):
    """Half-width of a rectangle on a unit axis."""
    _, _, a, w, h = rect
    return w * abs(np.cos(angle - a)) + h * abs(np.sin(angle - a))


def gap(r, s):
    """Largest separating-axis gap. A negative value means penetration."""
    dx, dy = r[0] - s[0], r[1] - s[1]
    def project(a):
        return abs(dx*np.cos(a) + dy*np.sin(a)) - support(r, a) - support(s, a)
    return np.maximum.reduce([project(a) for a in
                              (r[2], r[2]+np.pi/2, s[2], s[2]+np.pi/2)])


def radial(r, radius):
    """Worst corner relative to a disk, using local center coordinates."""
    x, y, a, w, h = r
    c, s = np.cos(a), np.sin(a)
    return radius - np.hypot(abs(c*x+s*y)+w, abs(c*y-s*x)+h)


def margins(z, length, width, depth):
    x, y, a, u, v, b, t = z
    p = (x, y, a, length/2, width/2)
    g = (u, v, b, 5.65, 4.9)
    # Lower flat y=-13.45. Upper flat is y'=14.25 in a rotated frame.
    rf = (0., -13.45+depth/2, 0., 5., depth/2)
    gps = (-11.25*np.sin(t), 11.25*np.cos(t), t, 2.5, 3.)
    def top_flat(r):
        return (14.25 + r[0]*np.sin(t) - r[1]*np.cos(t)
                - support(r, t+np.pi/2))
    def bottom_flat(r):
        return 13.45 + r[1] - support(r, np.pi/2)
    return {
        'pack_disk': radial(p, 14.50), 'receiver_disk': radial(g, 14.55),
        'receiver_lower_flat': bottom_flat(g), 'receiver_upper_flat': top_flat(g),
        'pack_receiver': gap(p, g), 'pack_LoRa': gap(p, rf),
        'receiver_LoRa': gap(g, rf), 'pack_GPS': gap(p, gps),
        'receiver_GPS': gap(g, gps), 'RF_windows': gap(rf, gps),
        'LoRa_upper_flat': top_flat(rf), 'GPS_lower_flat': bottom_flat(gps),
    }


def search(case, seed, steps, angle=180., omit_gps=False):
    def all_gaps(z):
        values = margins(z, *case)
        if omit_gps:
            values = {k: values[k] for k in ('pack_disk', 'receiver_disk',
                      'receiver_lower_flat', 'pack_receiver', 'pack_LoRa', 'receiver_LoRa')}
        return np.stack(list(values.values()))
    def cost(z):
        return -np.min(all_gaps(z), axis=0)
    # The lower window is mirror-symmetric, so only one GPS semicircle is needed.
    bounds = [(-8, 8), (-8, 8), (-np.pi/2, np.pi/2),
              (-10, 10), (-10, 10), (-np.pi/2, np.pi/2), (0, np.deg2rad(angle))]
    trial = differential_evolution(cost, bounds, seed=seed, popsize=18, tol=1e-8,
                                   maxiter=steps, vectorized=True, updating='deferred',
                                   polish=False)
    # Maximize m with a separate inequality gap_i >= m for every pair and edge.
    result = minimize(lambda v: -v[-1], np.r_[trial.x, -trial.fun],
                      bounds=bounds + [(-10, 10)], method='SLSQP',
                      constraints={'type': 'ineq',
                                   'fun': lambda v: all_gaps(v[:-1])-v[-1]},
                      options={'ftol': 1e-11, 'maxiter': 300})
    # Re-evaluate actual margins independent of the optimizer's report.
    z = min((trial.x, result.x[:-1]), key=cost)
    return -float(cost(z)), z


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seeds', type=int, default=4)
    parser.add_argument('--steps', type=int, default=400)
    parser.add_argument('--max-angle', type=float, default=180.,
                        help='Largest GPS window rotation from +Y, in degrees.')
    parser.add_argument('--omit-gps', action='store_true',
                        help='Relaxation only. Omit GPS antenna window and its flat.')
    parser.add_argument('--case', type=float, nargs=3, action='append',
                        metavar=('LENGTH', 'WIDTH', 'LORA_DEPTH'))
    args = parser.parse_args()
    if min(args.seeds, args.steps) < 1 or not 0 < args.max_angle <= 180:
        parser.error("Use positive seeds/steps and an angle in (0, 180].")
    cases = args.case or [(22.5, 10.5, 10), (20, 10, 10), (18, 9, 10),
                          (16, 8, 10), (22.5, 10.5, 8), (22.5, 10.5, 6)]
    for case in cases:
        if not (0 < case[0] <= 29 and 0 < case[1] <= 29 and 0 < case[2] <= 10):
            parser.error("Use positive sizes and a LoRa depth of at most 10 mm.")
        runs = [search(case, seed, args.steps, args.max_angle, args.omit_gps)
                for seed in range(args.seeds)]
        m, z = max(runs, key=lambda r: r[0])
        coords = z.copy()
        coords[[2, 5, 6]] = np.rad2deg(coords[[2, 5, 6]])
        print(f'{case}  best {m:+.5f} mm  seeds', [round(r[0], 5) for r in runs])
        print(' pack xy°, receiver xy°, GPS °:', np.round(coords, 6).tolist())
        if args.omit_gps:
            print(' GPS angle/window and upper flat ignored. Their margins below are diagnostic only.')
        print(' margins:', {k: round(float(v), 5)
                            for k, v in margins(z, *case).items()}, flush=True)


if __name__ == '__main__':
    main()
