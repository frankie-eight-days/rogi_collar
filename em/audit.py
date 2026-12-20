"""Recheck the 3D field sweep and network assumptions without rerunning FDTD."""
import json
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
W0=2*np.pi*915e6
BAND=[902,910,915,920,928]
def complex_array(data):
    a=np.array(data)
    return a[...,0]+1j*a[...,1]
def load(n):
    d=json.loads((D/('field_'+n+'.json')).read_text())
    assert d['version']=='isolated-1' and d['time_ns']==16
    f=np.array(d['MHz'])
    s=complex_array(d['s_ri'])
    z=complex_array(d['z_ohm'])
    np.testing.assert_allclose(z,50*(1+s[:,0])/(1-s[:,0]))
    assert np.isfinite(z).all()
    return f,z,s,np.array(d['delta_z_last_quarter'])
def match(z,q):
    """Series L at antenna, source-side shunt C. Constant inductor Q. SI units."""
    from scipy.optimize import brentq
    # At 915 MHz, request that the series path conductance be 1/50 S.
    # Solve for positive residual reactance after series cancellation.
    def err(x):
        r=z.real+(x-z.imag)/q
        return r*r+x*x-50*r
    x=brentq(err,0,25.)
    r=z.real+(x-z.imag)/q
    return (x-z.imag)/W0,x/(50*r*W0)
def power(f,z,net=(0.,0.),q=np.inf):
    """Fraction reaching antenna port, including any model dielectric and pickup loss."""
    l,c=net
    w=2*np.pi*f*1e6
    esr=w*l/q
    y=1/(z+esr+1j*w*l)+1j*w*c
    gamma=(1-50*y)/(1+50*y)
    accepted=1-abs(gamma)**2
    return accepted*z.real/(z.real+esr)
def bench():
    import PyNEC
    c=PyNEC.nec_context()
    c.get_geometry().wire(1,61,0,0,-.0784,0,0,.0784,.00025,1,1)
    c.geometry_complete(0);c.fr_card(0,1,915.,0.)
    c.ex_card(0,1,31,0,1.,0.,0.,0.,0.,0.);c.xq_card(0)
    return c.get_input_parameters(0).get_impedance()[0]
def audit():
    cases=sorted(p.stem[6:] for p in D.glob('field_*.json'))
    required={'main','reverse','revised','revised_rev','fold','fold_rev','load','load_rev',
              'dipole','far','fine','zero','halfloss'}
    assert required.issubset(cases),('Missing outputs', required-set(cases))
    for case in cases:
        if case in {'main','revised','load','far','fine','zero','halfloss'}:
            parts=json.loads((D/('field_'+case+'.json')).read_text())['power_915_relative_to_accepted']
            assert all(0<=v<=1 for v in parts.values()) and abs(sum(parts.values())-1)<1.e-8
            print(case,'915 MHz loss and residual / accepted',parts)
        f,z,s,dz=load(case)
        print(case,'915 / 1575.42')
        for h in [915,1575.42]:
            i=list(f).index(h)
            print('  %.2f MHz Z %.3f %+.3fj, %.4f dB, %.3f%% accepted, dZ %.4f, norm %.6f'%
               (h,z[i].real,z[i].imag,20*np.log10(abs(s[i,0])),100*power(h,z[i]),dz[i],np.linalg.norm(s[i])))
        select=(f>=902)&(f<=928)
        assert np.max(np.linalg.norm(s[select],axis=1)) < 1.00001
    for a,b in [('main','reverse'),('revised','revised_rev'),('load','load_rev'),('fold','fold_rev')]:
        if not {a,b}<=set(cases):continue
        f,_,s,_=load(a); t=load(b)[2]
        mat=np.stack((s,t[:,::-1]),axis=-1)
        sv=np.linalg.svd(mat,compute_uv=False)[:,0]
        diff=abs(s[:,1]-t[:,1])
        i=list(f).index(915)
        print(a,'max sv at 915, L1, all',sv[i],sv[list(f).index(1575.42)],max(sv),'max reciprocity error',max(diff))
        print('  S21 dB at 915, 1575.42',20*np.log10(abs(s[[i,list(f).index(1575.42)],1])))
        assert max(diff)<1e-4
        assert max(sv)<=1.00001
    if 'dipole' in cases: print('Dipole NEC2++ at 915 MHz, radius 0.25 mm',bench())
    if 'main' not in cases:return
    f,z,s,_=load('main'); z0=z[list(f).index(915)]
    ix=[list(f).index(h) for h in BAND]
    for q in (np.inf,80.,40.):
        net=match(z0,q)
        print('Q',q,'L (nH) / C (pF)',np.round(np.array(net)*[1e9,1e12],4))
        for case in ['main','fine','load','far','revised']:
            if case not in cases:continue
            z=load(case)[1]
            print('  ',case,'antenna input % for',BAND,np.round(power(f[ix],z[ix],net,q)*100,2))
    print('33 nH + 2.7 pF, ideal 915 MHz, antenna input %',100*power(915,z0,(33e-9,2.7e-12)))
if __name__=='__main__': audit()
