"""Independent 2D electrostatic FEM of the 3313 top-layer line. Dimensions in mm."""

import csv
from pathlib import Path

import numpy as np
from scipy.constants import c, epsilon_0
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve


def axis(cuts, step, reach):
    """Put nodes exactly at each material interface, then coarsen in free space."""
    knots = [0.0]
    for stop in cuts:
        count = int(np.ceil((stop - knots[-1]) / step))
        assert count > 0
        knots.extend(np.linspace(knots[-1], stop, count + 1)[1:])
    while knots[-1] < reach:
        knots.append(knots[-1] + step)
        step *= 1.12
    return np.array(knots)


def solve(width, gap, step, extent=32, height=.0994, copper=.04064,
          inset=.00889, mask=.01524, base_mask=.03048, dk=4.1, mask_dk=3.8):
    """Return quasi-TEM impedance and effective permittivity from two solves.

    The half-section starts at the signal center. Grounded lateral copper
    starts at the base edge plus gap. Use gap=None for an open microstrip.
    """
    w = width / 2
    cuts = [w, w + mask]
    offsets = [0, -inset, -inset]
    rail = np.inf
    if gap is not None:
        rail = w + gap
        cuts.extend([rail - mask, rail])
        offsets.extend([inset, inset])
    cuts.append(cuts[-1] + .075)
    offsets.append(0)

    # Mesh in rectangular coordinates, then map both etched sidewalls.
    top = height + copper
    x_ref, y_ref = np.meshgrid(
        axis(cuts, step, cuts[-1] + extent * height),
        axis([height, height + base_mask, top, top + mask], step, top + extent * height),
    )
    taper = np.clip((y_ref - height) / copper, 0, 1)
    x = (x_ref + taper * np.interp(x_ref, [0] + cuts, offsets)).ravel()
    y = y_ref.ravel()
    nodes = np.arange(x.size).reshape(x_ref.shape)
    a, b, d, e = [v.ravel() for v in (
        nodes[:-1, :-1], nodes[:-1, 1:], nodes[1:, :-1], nodes[1:, 1:])]
    cells = np.vstack((np.column_stack((a, b, e)), np.column_stack((a, e, d))))
    metal = (y_ref >= height) & (y_ref <= top)
    signal = ((x_ref <= w) & metal).ravel()
    ground = (((x_ref >= rail) & metal) | (y_ref == 0)).ravel()
    xc = x_ref.ravel()[cells].mean(axis=1)
    yc = y[cells].mean(axis=1)
    coating = ((yc < height + base_mask) |
               ((yc < top + mask) & ((xc < w + mask) | (xc > rail - mask))))
    er = np.where(yc < height, dk, np.where(coating, mask_dk, 1.0))

    # Linear triangular shape functions. Length units cancel in the 2D energy.
    xt, yt = x[cells], y[cells]
    px = np.roll(yt, -1, axis=1) - np.roll(yt, 1, axis=1)
    py = np.roll(xt, 1, axis=1) - np.roll(xt, -1, axis=1)
    twice_area = (xt * px).sum(axis=1)
    assert (twice_area > 0).all()
    local = ((px[:, :, None] * px[:, None, :] + py[:, :, None] * py[:, None, :])
             / (2 * twice_area[:, None, None]))
    rows = np.broadcast_to(cells[:, :, None], local.shape).ravel()
    cols = np.broadcast_to(cells[:, None, :], local.shape).ravel()
    free = ~(signal | ground)

    def capacitance(relative_permittivity):
        coeffs = (local * relative_permittivity[:, None, None]).ravel()
        matrix = coo_matrix((coeffs, (rows, cols)), shape=(len(x), len(x))).tocsr()
        potential = signal.astype(float)
        potential[free] = spsolve(matrix[free, :][:, free], -(matrix @ potential)[free])
        residual = matrix @ potential
        assert np.max(np.abs(residual[free])) < 1e-8
        # Unit voltage. Factor two restores the other half-section.
        return 2 * epsilon_0 * (potential @ residual)

    loaded = capacitance(er)
    vacuum = capacitance(np.ones(len(cells)))
    assert 0 < vacuum <= loaded
    return 1 / (c * np.sqrt(loaded * vacuum)), loaded / vacuum


def main():
    results = {}
    for gap in (.16, .20, None):
        for width in (.14, .15, .16, .17):
            steps = [.006, .003, .0015] if width in (.15, .16) else [.003]
            for step in steps:
                results[width, gap, step, 32] = solve(width, gap, step)
        results[.15, gap, .003, 64] = solve(.15, gap, .003, extent=64)
        fine = results[.15, gap, .0015, 32][0]
        medium = results[.15, gap, .003, 32][0]
        larger = results[.15, gap, .003, 64][0]
        print(f"Gap {gap} mm  Z0 {fine:.3f} Ω  mesh Δ {fine-medium:+.3f} Ω"
              f"  boundary Δ {larger-medium:+.3f} Ω")
        assert abs(fine - medium) < .1 and abs(larger - medium) < .1
    with Path(__file__).with_suffix('.csv').open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['base_mm', 'gap_mm', 'step_mm', 'extent_heights', 'Z0_ohm', 'eps_eff'])
        for params, (z, er) in results.items():
            writer.writerow([*params, f'{z:.5f}', f'{er:.6f}'])


if __name__ == '__main__':
    main()
