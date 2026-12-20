"""Three-port passive Rev C FDTD experiments, using the SHA-checked KiCad masks.

Run from repo root with ROGI_YEE pointing at the extended em/yee.cpp binary.
One process per drive. No KiCad editor or board writes.
"""
from pathlib import Path
import argparse
import io
import json
import os
import subprocess
import sys
import time

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'revc'))
import simulate as rev  # noqa: E402

# Coordinates in the board-centered KiCad frame (+y toward the strap).
VIA = [(2.90, -12.80), (-4.42, -12.84), (-2.70, -7.05), (-4.85, -7.75),
       (0.05, 10.25), (3.60, 10.60), (0., 13.58), (3.05, 13.23), (6.50, 9.91)]
CASES = {
    'raw': {}, 'rawfine': dict(refine=True), 'air': {}, 'fine': dict(refine=True), 'far': dict(far=184),
    'nocell': dict(can=False), 'case': {}, 'worn': dict(load=True),
    'infill': {}, 'cut': {}, 'stitches': {},
}
FREQ = np.unique(np.r_[902.:929., 1551., 1565., 1575.42, 1585., 1602.])
idx = rev.idx


def prepare(case):
    from functools import partial
    from perturb import perturb
    log = {}
    opts = {'length': 92, **CASES[case]}
    if not case.startswith('raw'):
        opts['trial'] = partial(perturb, case, log)
    g = rev.model(**opts)
    g['edits'] = log
    x, y, z = g['grid']
    nx, ny, nz = map(len, g['grid'])
    f = idx(z, 0.)
    via = [(f-1, idx(y, b), idx(x, a)) for a, b in VIA]
    assert all(g['coeff'][2][1][p] == 0 for p in via)
    # P3: a small test bridge joining the two antenna lands via a 50 ohm gap
    # at the first vertical edge over the feed. No inferred chip internals.
    j, i, k = idx(y, -12.80), idx(x, -.825), idx(x, 1.575)
    if g['metal'][0, j, i] != 3:
        # At some grid spacings the 0.14 bridge between split lands is lost.
        j = idx(y, -12.27)
    assert g['metal'][0, j, i] == 3 and g['metal'][0, j, k] == 1
    lift = idx(z, .60)
    def pec(d, selection):
        for a in g['coeff'][d]:
            a[selection] = 0.
    pec(2, (slice(f+1, lift), j, i))
    pec(0, (lift, j, slice(i, k)))
    pec(2, (slice(f, lift), j, k))
    p = (f, j, i)
    area = (x[i+1]-x[i-1]) * (y[j+1]-y[j-1]) / 4
    a, b = g['coeff'][2]
    assert a[p] == 1 and b[p] > 0
    beta = g['dt'] * rev.Z0 * (z[f+1]-z[f]) / (100*area)
    a[p] = (1-beta)/(1+beta)
    b[p] /= 1+beta
    g['src'].append(float(b[p]) * rev.Z0 / (50*area))
    g['ports'].append(np.ravel_multi_index(p, (nz, ny, nx)))
    g['dz'].append(z[f+1]-z[f])
    g['bridge'] = [x[i], x[k], y[j], z[lift]]
    g['via'] = via
    if case == 'stitches':
        # Open only the S2 via between the front land and the inner reference.
        # Retain the S2 trace and check for a connected alternative via.
        from scipy.ndimage import label
        island = label(g['metal'][0] == 1)[0]
        assert island[j,k] == island[via[2][1:]] != 0
        edge = via[0]
        beta = g['dt'] * rev.Z0 * (2*np.pi*915e6*8.8541878128e-12*.018*4.1) / 2000
        a[edge] = (4.1-beta)/(4.1+beta)
        b[edge] = g['dt']/(4.1+beta)
        g['edits']['open_via_xy'] = VIA[0]
    return g


def solve(case, drive, folder, end):
    start = time.monotonic()
    g = prepare(case)
    dims = list(map(len, g['grid']))
    nt = round(end*rev.C/g['dt'])
    t = (np.arange(nt)+.5)*g['dt']/rev.C
    a = (t-1.1)/.12
    pulse = (a*np.exp(-.5*a*a)).astype('<f4')
    order = np.roll(np.arange(3), -drive)
    p, q, r = np.array(g['ports'])[order]
    f = io.BytesIO()
    def wr(data, ty='<f4'):
        f.write(np.asarray(data, dtype=ty).tobytes())
    wr([*dims, nt, -p, q], '<i4')
    wr([g['dt'], g['src'][drive]])
    for h, ab in zip(g['h'], g['coeff']):
        wr(h)
        wr(ab[0])
        wr(ab[1])
    wr(pulse)
    wr([0, 0, 0], '<i4')
    wr(np.zeros(2*nt), '<f8')
    wr([r, len(VIA)], '<i4')
    wr([np.ravel_multi_index(site, dims[::-1]) for site in g['via']], '<i4')
    tag = case + str(drive+1)
    print(tag, dims, nt, g['bridge'], 'running', flush=True)
    out = subprocess.run([os.environ['ROGI_YEE']], input=f.getvalue(),
                         stdout=subprocess.PIPE, check=True).stdout
    data = np.frombuffer(out, '<f4')
    v = data[:3*nt].reshape(nt, 3)[:, np.argsort(order)] * g['dz']
    current = data[3*nt:].reshape(nt, len(VIA)).astype(float) / rev.Z0
    assert np.isfinite(data).all()
    def extract(stop):
        wave = rev.kernel(t[:stop], FREQ)
        normalization = (wave @ pulse[:stop])[:, None]
        s = 2*(wave @ v[:stop]) / normalization
        s[:, drive] -= 1
        return s, 100*(wave @ current[:stop]) / normalization
    s, iv = extract(nt)
    short, iv_short = extract(round(.75*nt))
    print(tag, 'seconds', round(time.monotonic()-start, 1),
          'dB', 20*np.log10(abs(s[np.isin(FREQ, [915., 1575.42])])),
          'max dS', abs(short-s).max(), flush=True)
    metadata = dict(case=case, drive=drive+1, board_sha256=rev.meta['board_sha256'],
                    mesh=dims, steps=nt, dt_ps=g['dt']*1000/rev.C, duration_ns=end,
                    bridge=g['bridge'], via_sites=g['via_count'], edits=g.get('edits', {}),
                    tail_peak_ratio=float(abs(v[t>end-1]).max()/abs(v).max()))
    folder.mkdir(exist_ok=True, parents=True)
    np.savez_compressed(folder/(tag+'.npz'), MHz=FREQ, S=s, short=short, via=iv,
                        via_short=iv_short, metadata=json.dumps(metadata),
                        voltage=v, t=t, pulse=pulse, x=g['grid'][0], y=g['grid'][1],
                        z=g['grid'][2], metal=g['metal'])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('jobs', nargs='+', choices=[key+str(i) for key in CASES for i in (1,2,3)],
                    help='e.g. air1 air2 air3')
    ap.add_argument('--folder', type=Path, required=True)
    ap.add_argument('--ns', type=float, default=22.)
    args = ap.parse_args()
    for job in args.jobs:
        solve(job[:-1], int(job[-1])-1, args.folder, args.ns)
