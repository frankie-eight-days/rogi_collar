"""Capture two field planes directly from the Yee solver at 25 ps intervals."""
from pathlib import Path
import tempfile, os, numpy as np
import simulate as sim
D=sim.D
with tempfile.TemporaryDirectory() as td:
    sim.D=Path(td)
    def board_model(**options):
        sim.D=D
        g=build(**options)
        sim.D=Path(td)
        x,y,z=g['grid']
        stride=round(.025*sim.C/g['dt'])
        os.environ.update(ROGI_MOVIE_RAW=str(sim.D/'raw'),ROGI_MOVIE_X=str(g['wire_x']),
                          ROGI_MOVIE_Z=str(sim.idx(z,.95)),ROGI_MOVIE_INTERVAL=str(stride))
        return g
    build=sim.model
    sim.model=board_model
    sim.solve('pulse',end=3.6)
    r=np.load(sim.D/'pulse.npz')
    x,y,z=[r[k] for k in ('x','y','z')]
    k=int(os.environ['ROGI_MOVIE_INTERVAL'])
    t=r['time_ns']; stride_ns=(t[1]-t[0])*k
    fields=np.fromfile(sim.D/'raw','<f4').reshape(-1,(len(x)+len(z))*len(y))
    time_ns=np.arange(1,len(fields)+1)*stride_ns
    xy=fields[:,:len(x)*len(y)].reshape(-1,len(y),len(x))
    side=fields[:,len(x)*len(y):].reshape(-1,len(z),len(y))
    assert np.isfinite(fields).all()
    ref=np.load(D/'nominal.npz')
    error=abs(ref['measured_V'][:len(t)]-r['measured_V']).max()
    print('Peak trace deviation from reference',error)
    assert error<5e-6
    np.savez_compressed(D/'pulse.npz',time_ns=time_ns,x=x,y=y,z=z,above=xy,side=side,
        source_t=t,source_V=r['drive_V'],port_V=r['measured_V'],error=error)
