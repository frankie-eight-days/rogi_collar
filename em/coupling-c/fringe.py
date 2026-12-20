"""Independent local 3D electrostatic sensitivity solve at C503, in SI units.

On the two copper faces, eliminate the dielectric slabs analytically in 2D
Fourier space. Solve for surface charges given conductor potentials. The
periodic padding surrounds a clipped patch, not a repeated entire PCB.
"""
import csv
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy.constants import epsilon_0
from scipy.fft import rfft2, irfft2, fftfreq, rfftfreq
from scipy.sparse.linalg import LinearOperator, cg
from shapely import LineString, box, contains_xy, union_all
from shapely.affinity import translate
from layout import analyze, HERE, PCB, PROJECT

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
    if variant.startswith('move_'):
        # Separate the two local groups without deleting the tuning land.
        # Slice through the clearance, extending only the existing ground
        # across the new strip. This is a cropped field test, not a reroute.
        dx = int(variant.split('_')[1])/1000
        left,bottom,right,top = frame.bounds
        mid = 94.265
        split = LineString([(mid,bottom),(mid,top)])
        assert all(name=='GND' or g.disjoint(split) for name,g in copper.items())
        cross = copper['GND'].intersection(split)
        assert cross.geom_type=='LineString'
        shapes[0] = translate(shapes[0].intersection(frame),xoff=-dx)
        shapes[2] = union_all([shapes[2].intersection(box(mid,bottom,right,top)),
                              translate(shapes[2].intersection(box(left,bottom,mid,top)),xoff=-dx),
                              box(mid-dx,cross.bounds[1],mid,cross.bounds[3])])
        assert abs(shapes[0].distance(shapes[1].intersection(frame))-.110-dx)<1e-6
    if variant=='without_stub':
        # Counterfactual removal of C503.1 and branch only. Leave the main line.
        shapes[1] = shapes[1].difference(box(94.2,-91.65,94.91,-90.91))
    if variant=='isolated':
        shapes = shapes[:2]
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


def main():
    with TemporaryDirectory() as tmp:
        b,s = Path(tmp)/'b.xml',Path(tmp)/'s.xml'
        subprocess.run(['kicad-cli','pcb','export','ipc2581','-o',b,PCB],check=True)
        subprocess.run(['kicad-cli','sch','export','netlist','--format','kicadxml','-o',s,
                        PROJECT.with_suffix('.kicad_sch')],check=True)
        _,(_,_,_,_,cu,_) = analyze(b,s)
    rows = []
    for opt in [dict(pitch=.02), {}, dict(reverse=True), dict(variant='without_stub'),
                dict(variant='air'), dict(variant='isolated'), dict(period=4.8),
                dict(crop=3.6,period=4.8), dict(pitch=.005), dict(pitch=.005,variant='without_stub'),
                dict(variant='move_100'), dict(variant='move_200'), dict(variant='move_300'),
                dict(pitch=.005,variant='move_200')]:
        row = solve(cu['F.Cu'],**opt)
        print(row,flush=True)
        rows.append(row)
    assert abs(rows[1]['mutual_fF']-rows[2]['mutual_fF'])<1e-4
    with (HERE/'fringe.csv').open('w',newline='') as stream:
        writer = csv.DictWriter(stream,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


if __name__=='__main__':
    main()
