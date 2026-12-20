"""Independent local 3D electrostatic sensitivity solve at C503, in SI units.

On the two copper faces, eliminate the dielectric slabs analytically in 2D
Fourier space. Solve for surface charges given conductor potentials. The
periodic padding surrounds a clipped patch, not a repeated entire PCB.
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from scipy.constants import epsilon_0
from scipy.fft import rfft2, irfft2, fftfreq, rfftfreq
from scipy.sparse.linalg import LinearOperator, cg
from shapely import box, contains_xy, union_all
from layout import analyze, HERE

SD, RF = 'Net-(MK701-SD)', 'Net-(U501-RF_IN)'


def solve(copper, pitch=.01, crop=2.4, period=3.2, variant='board', reverse=False):
    n = round(period/pitch)
    assert n % 2 == 0 and abs(n*pitch-period)<1e-6 and crop < period
    a = (np.arange(n)+.5-n/2)*pitch
    x,y = 94.265+a[None,:], -91.420+a[:,None]
    keep = (abs(a[None,:])<crop/2) & (abs(a[:,None])<crop/2)
    frame = box(94.265-crop/2,-91.42-crop/2,94.265+crop/2,-91.42+crop/2)
    shapes = [copper[SD],copper[RF],union_all([g.intersection(frame) for name,g in
              copper.items() if name not in (SD,RF) and g.intersects(frame)])]
    m = [contains_xy(g,x,y) & keep for g in shapes]
    mask = np.logical_or.reduce(m)
    assert mask.sum() == sum(v.sum() for v in m)
    h, t, coat = .0994e-3, .035e-3, .01524e-3
    eps = 1. if variant=='air' else 3.8
    k = 2*np.pi*np.hypot(rfftfreq(n,pitch*1e-3)[None,:],fftfreq(n,pitch*1e-3)[:,None])
    k[0,0] = 1.e-6  # analytic DC limits follow from coth(x) -> 1/x
    # k * epsilon * coth(kd) is the diagonal admittance of a dielectric slab.
    # The exterior of the mask is open air. Y maps the two potentials to charge.
    upper = eps*(1 + eps*np.tanh(k*coat))/(eps+np.tanh(k*coat))
    common = eps*k/np.tanh(k*t)
    low = 4.1*k/np.tanh(k*h)+common
    high = k*upper+common
    cross = eps*k/np.sinh(k*t)
    inv_det = 1/(low*high-cross**2)
    green = np.array([[high,cross],[cross,low]])*inv_det
    ids = np.flatnonzero(mask)
    values = [np.tile(v.ravel()[ids].astype(float),2) for v in m[:2]]
    tmp = np.zeros((2,n*n))
    def apply(q):
        tmp[:,ids] = q.reshape(2,-1)
        qfft = rfft2(tmp.reshape(2,n,n))
        field = irfft2(np.einsum('abij,bij->aij',green,qfft))
        return field.reshape(2,-1)[:,ids].ravel()
    goal = values[int(reverse)]
    mat = LinearOperator((len(goal),)*2, matvec=apply,dtype=float)
    q,status = cg(mat,goal,rtol=2.e-8,maxiter=400)
    assert status==0
    residual = np.linalg.norm(apply(q)-goal)/np.linalg.norm(goal)
    cap = (q @ values[1-int(reverse)])*epsilon_0*(pitch*1e-3)**2
    assert cap < 0 and residual<2.1e-8
    return dict(variant=variant, drive='RF' if reverse else 'SD', pitch_um=1000*pitch,
                crop_mm=crop,period_mm=period,unknowns=len(q),residual=residual,
                mutual_fF=-cap*1e15,
                **{f'weak_50ohm_{f:g}_dB':20*np.log10(2*np.pi*f*1e6*50*abs(cap))
                   for f in (915,1575.42)})



if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('exports', type=Path, help='Directory containing Cipc.xml, Dipc.xml, C.xml and D.xml')
    base = args.parse_args().exports
    rows = []
    for revision in 'CD':
        files = [base/(revision+ext) for ext in ('ipc.xml','.xml')]
        options = {} if revision=='D' else {'source':json.loads((HERE.parent/'revc/board.json').read_text())}
        report, (_,_,_,_,cu,_) = analyze(*files,**options)
        (HERE/('layout-'+revision+'.json')).write_text(json.dumps(report,indent=2)+'\n')
        for pitch in [.01,.005]:
            for reverse in [False,True]:
                row = dict(revision=revision, **solve(cu['F.Cu'],pitch=pitch,reverse=reverse))
                print(row,flush=True)
                rows.append(row)
            assert abs(rows[-1]['mutual_fF']-rows[-2]['mutual_fF']) < 1e-4
    with (HERE/'fringe.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
