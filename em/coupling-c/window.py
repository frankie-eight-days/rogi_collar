"""Electrostatic loading of the exposed R501.1 antenna tree on Rev C.

Use the actual in-plane shapes on four metal sheets in a stratified
dielectric. This approximation intentionally resolves the PCB, not the chip.
The bounds in Z model distant reference plates. Units are mm until charge
integration. Verify Gauss's law, spectral residual and numerical sensitivity.
"""
import csv
import subprocess
from tempfile import TemporaryDirectory
from pathlib import Path

import numpy as np
from scipy.constants import epsilon_0
from scipy.fft import rfft2, irfft2, fftfreq, rfftfreq
from scipy.sparse.linalg import LinearOperator, cg
from shapely import box, contains_xy, union_all
from shapely.affinity import translate

from layout import HERE, PROJECT, PCB, LAYERS, analyze


def spectral(n, pitch, height, dielectric):
    k = 2*np.pi*np.hypot(rfftfreq(n,pitch)[None,:],fftfreq(n,pitch)[:,None])
    k[0,0] = 1.e-8
    # Eliminate the interior of each uniform dielectric slab, matching the
    # potentials and normal displacement at the conductor sheets.
    y = np.zeros((*k.shape,4,4))
    y[:,:,0,0] = y[:,:,3,3] = k/np.tanh(k*height)
    for i,(d,er) in enumerate(zip((.0994,.6012,.0994),dielectric)):
        y[:,:,i,i] += er*k/np.tanh(k*d)
        y[:,:,i+1,i+1] += er*k/np.tanh(k*d)
        y[:,:,i,i+1] = y[:,:,i+1,i] = -er*k/np.sinh(k*d)
    g = np.linalg.inv(y)
    assert np.max(abs(g@y-np.eye(4))) < 1e-9
    return g.transpose(2,3,0,1).copy(), y.transpose(2,3,0,1).copy()


def trial(geometry, pitch=.05, period=12.8, crop=11., height=12., kind='saved'):
    n = round(period/pitch)
    assert n%2==0 and abs(period-n*pitch)<1e-6 and crop<period
    axis = (np.arange(n)+.5-n/2)*pitch
    x,y = 99.50+axis[None,:], -90.60+axis[:,None]
    keep = (abs(axis[:,None])<crop/2)&(abs(axis[None,:])<crop/2)
    metal = list(geometry[:4])
    antenna = geometry[4]
    if kind=='setback_030':
        # Shift both lands toward the edge by 0.25 mm. Extend the straight
        # feed and retain the original return tongue and via locations.
        s1 = antenna.intersection(box(98.25,-88.5,100.,-85.75))
        s2 = metal[0].intersection(box(101.125,-88.1,102.025,-86.3))
        assert abs(s2.area-.90*1.8)<1e-6
        launch = union_all([translate(s1,yoff=.25),box(98.5,-88.5,99.25,-88.25)])
        ground = translate(s2,yoff=.25)
        antenna = antenna.difference(s1).union(launch)
        metal[0] = metal[0].difference(s1).difference(s2).union(ground).union(launch)
        assert antenna.geom_type=='Polygon' and abs(antenna.bounds[3]+86.05)<1e-6
        assert ground.touches(box(102.025,-87.44,102.5,-86.96))
    if kind=='fill':
        metal[1] = metal[1].union(box(97.5,-91.75,102.5,-86.31))
    if kind=='lip':
        metal[1] = metal[1].union(box(97.5,-91.75,98.,-86.31))
    if kind=='retreat':
        metal[1] = metal[1].difference(box(97.,-91.75,97.5,-86.31))
    in_mask = lambda shape: contains_xy(shape,x,y)&keep
    mask = np.stack([in_mask(m) for m in metal])
    signal = in_mask(antenna)
    assert np.all(mask[0,signal])
    dielectric = (4.1,4.48,4.1) if kind!='low_dk' else (3.3,3.6,3.3)
    g,y_op = spectral(n,pitch,height,dielectric)
    flat = np.flatnonzero(mask)
    rhs = np.zeros_like(mask,dtype=float)
    rhs[0,signal] = 1.
    rhs = rhs.ravel()[flat]
    work = np.zeros(mask.shape)
    def apply(vec,coeff):
        work.ravel()[flat] = vec
        return irfft2(np.einsum('abij,bij->aij',coeff,rfft2(work))).ravel()[flat]
    def op(coeff):
        return LinearOperator((len(rhs),)*2,matvec=lambda v:apply(v,coeff),dtype=float)
    charge, status = cg(op(g),rhs,rtol=1.e-7,M=op(y_op),maxiter=160)
    assert status == 0
    residual = np.linalg.norm(apply(charge,g)-rhs)/np.linalg.norm(rhs)
    q = np.zeros(mask.shape)
    q.ravel()[flat] = charge*epsilon_0*pitch**2*1e9  # pF
    volts = np.einsum('abij,bij->aij',g,rfft2(q))
    outer = (volts[0,0,0]+volts[-1,0,0]).real/height
    assert abs(q.sum()-outer)<1e-7 and residual < 1.1e-7
    c = q[0,signal].sum()
    q[0,signal]=0
    frac = -q.sum(axis=(1,2))/c
    assert abs(frac.sum()+outer/c-1)<1e-6
    return [kind,pitch,period,crop,height,len(rhs),residual,c,*frac,outer/c]


def main():
    with TemporaryDirectory() as d:
        b,s = Path(d)/'b.xml',Path(d)/'s.xml'
        subprocess.run(['kicad-cli','pcb','export','ipc2581','-o',b,PCB],check=True)
        subprocess.run(['kicad-cli','sch','export','netlist','--format','kicadxml','-o',s,
                        PROJECT.with_suffix('.kicad_sch')],check=True)
        out,(_,_,_,_,cu,_) = analyze(b,s)
    metal = [union_all(list(cu[layer].values())) for layer in LAYERS]
    metal.append(cu['F.Cu'][out['signal']['L1FEED']['net']])
    rows = []
    for opts in [dict(pitch=.1), {}, dict(kind='lip'), dict(kind='retreat'), dict(kind='fill'),
                 dict(kind='low_dk'), dict(period=16.,height=24.), dict(pitch=.025),
                 dict(pitch=.025,kind='lip'),dict(pitch=.025,kind='retreat'),dict(pitch=.025,kind='fill'),
                 dict(kind='setback_030'),dict(pitch=.025,kind='setback_030')]:
        rows.append(trial(metal,**opts))
        print(rows[-1],flush=True)
    with (HERE/'window.csv').open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['kind','pitch_mm','period_mm','crop_mm','plate_distance_mm','unknowns',
                    'residual','C_pF','top_fraction','In1_fraction','In2_fraction','B_fraction','outer_fraction'])
        w.writerows(rows)


if __name__=='__main__':
    main()
