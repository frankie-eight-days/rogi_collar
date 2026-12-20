"""Small-signal PCB circuit screening. Run extract.py first to refresh the snapshot."""
from pathlib import Path
from math import dist
import json
import csv
import re
import numpy as np
from scipy.constants import c
from scipy.optimize import brentq
from section import section

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / 'layout.json').read_text())
ST = DATA['stack']
TARGET = dict(TX=14.25+1.24j, RX=60+100j, GNSS=50+0j)
CENTER = dict(TX=915.,RX=915.,GNSS=1575.42)
COMMON = 'COM ANTA ANTB'
NETS = {'TX':'LP BIAS TXA TXB TXC SWT '+COMMON, 'RX':'RXP RXN SWR '+COMMON, 'GNSS':'L1IN L1FEED'}
# A direct switch and ideal 0 ohm jumpers are handled by merging nodes.
BRIDGE = {'TX':('U401.1','U401.5'), 'RX':('U401.3','U401.5')}
PORT = {'TX':('U301.22','GND'), 'RX':('U301.20','U301.21'), 'GNSS':('U501.A4','GND')}
BASELINE = dict(mode='centres', gap=None)
CASES = {
    'lumped': dict(mode='lumped'),
    'centres': BASELINE,
    'edges': dict(mode='edges'),
    'rails': dict(gap=.20),
    'thin': dict(height=.10),
    'narrow': dict(etch=-.02),
    'wide': dict(etch=.02),
    'pad_C': dict(pad_pf=.08),
    'return_L': dict(return_nh=.4),
    'loss_ESL': dict(parasitic=True),
    'combined': dict(pad_pf=.08,return_nh=.4,parasitic=True),
}


def cross(w, height=None, gap=None, **kw):
    return section(round(w,6), height or ST['height'], ST['er'], ST['copper'],ST['mask'],ST['mask_er'],gap=gap, **kw)


def value(code):
    m = re.fullmatch(r'(\d+)([np])(\d*)H?', code)
    a,unit,b = m.groups()
    return float(a+'.'+b)*dict(n=1.e-9,p=1.e-12)[unit]


def network(port, mhz, *, mode='centres', gap=None, etch=0, height=None, pad_pf=0,
            return_nh=0, parasitic=False, load=50., scale=None):
    """Return outward driving impedance, imposing +1 A at P and -1 A at N."""
    freq,load = np.broadcast_arrays(np.atleast_1d(mhz)*1.e6,np.atleast_1d(load))
    omega = 2*np.pi*freq
    jw = 1j*omega
    parent = {}
    def root(t):
        while t in parent:
            t = parent[t]
        return t
    def short(a,b):
        a,b = root(a),root(b)
        if a!=b:
            parent[a] = b
    def point(name,pt):
        return (name,*pt)
    pins, tl, branches = {}, [], []
    cut = tuple(DATA['gnss_cut'])
    for name in NETS[port].split():
        item=DATA['nets'][name]
        for ref,positions in item['pins'].items():
            if ref == 'AE501.1':
                continue
            assert len(positions)==1
            pins[ref] = point(name, positions[0])
        for x1,y1,x2,y2,w,bare in item['segments']:
            a,b = (x1,y1),(x2,y2)
            if name=='L1FEED' and max(x1,x2)>cut[0]:
                continue
            length = bare if mode=='edges' else dist(a,b)
            p,q = point(name,a),point(name,b)
            if mode=='lumped' or length<1e-7:
                short(p,q)
            else:
                tl.append((p,q,length,w))
    if port=='GNSS':
        pins['CUT'] = point('L1FEED',cut)
    if pad_pf:
        for pin,pt in pins.items():
            if pin!='CUT':
                branches.append((pt,None,jw*pad_pf*1e-12))
    if port in BRIDGE:
        a,b = [pins[n] for n in BRIDGE[port]]
        if parasitic:
            branches.append((a,b,1/3.))
        else:
            short(a,b)
    refs = sorted({pin.split('.')[0] for pin in pins if pin[0] in 'LCR' and pin!='CUT'})
    for r in refs:
        code = DATA['parts'][r]
        p = pins[r+'.1']
        q = pins.get(r+'.2')
        if q is None:
            assert r+'.2' in DATA['return_pads'], r
        if code=='DNP':
            continue
        if code=='0R':
            if not parasitic:
                short(p,q)
                continue
            z = .05+jw*.35e-9
        else:
            val = value(code)*(scale or {}).get(r,1.)
            if r[0]=='L':
                z = jw*val
                if parasitic:
                    z = z+omega*val/35
            else:
                assert r[0]=='C'
                z = 1/(jw*val)
                if parasitic:
                    z = z+.08+jw*.25e-9
                if q is None:
                    z = z+jw*return_nh*1.e-9
        branches.append((p,q,1/z))
    term = pins['CUT' if port=='GNSS' else 'TP401.1']
    branches.append((term,None,1/load))
    pos,neg = [pins.get(pin) for pin in PORT[port]]
    nodes = sorted({root(n) for el in tl+branches for n in el[:2] if n is not None})
    idx = {key:i for i,key in enumerate(nodes)}
    def index(n):
        return idx[root(n)]
    Y = np.zeros((len(freq),len(nodes),len(nodes)),complex)
    for p,q,y in branches:
        i = index(p)
        Y[:,i,i] += y
        if q is not None:
            j = index(q)
            Y[:,j,j] += y
            Y[:,i,j] -= y
            Y[:,j,i] -= y
    for a,b,length,w in tl:
        z0,eff = cross(w+etch,height,gap)
        # Lossless reciprocal line. Keep losses out of the reference case.
        theta = omega*np.sqrt(eff)*length*.001/c
        diag,off = 1/(1j*z0*np.tan(theta)), -1/(1j*z0*np.sin(theta))
        i,j = index(a),index(b)
        Y[:,i,i] += diag
        Y[:,j,j] += diag
        Y[:,i,j] += off
        Y[:,j,i] += off
    src = np.zeros((len(freq),len(nodes),1),complex)
    src[:,index(pos),0] = 1
    if neg is not None:
        src[:,index(neg),0] = -1
    v = np.linalg.solve(Y,src)
    assert np.max(abs(Y@v-src)) < 1.e-7
    result = (src*v).sum(axis=(1,2))
    assert np.all(np.isfinite(result)) and np.min(result.real)>0
    return result


def mismatch(port,z):
    t = TARGET[port]
    return abs((z-t)/(z+t.conjugate()))


def write(fname,head,rows):
    with (HERE/fname).open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(head.split())
        for row in rows:
            out.writerow([f'{x:.9g}' if isinstance(x,(float,np.floating)) else x for x in row])


def sections():
    rows, convergence = [], []
    # With every dielectric replaced by air, the recovered effective
    # permittivity must be unity for both line geometries.
    for gap in [None,.2]:
        assert abs(section(.17,ST['height'],1,ST['copper'],ST['mask'],1,gap=gap)[1]-1)<1.e-10
        for h in [.1,.15,ST['height']]:
            widths = np.unique(np.r_[np.arange(.1,.501,.025),.14,.17,.22,.23].round(5))
            for w in widths:
                z,e = cross(w,h,gap)
                rows.append([gap or 'open',h,w,z,e])
        nominal = brentq(lambda w:cross(w,gap=gap)[0]-50,.18,.56,xtol=.00005)
        print('width for 50 ohm, mm',gap,round(nominal,4))
        for step,extent in [(.012,20),(.006,20),(.003,20),(.006,40)]:
            z,e = cross(.17,gap=gap,step=step,extent=extent)
            convergence.append([gap or 'open',step,extent,z,e,nominal])
            print('convergence',gap,step,extent,round(z,4),round(e,4))
    write('convergence.csv','side_gap_mm mesh_mm extent_h Z0_ohm epsilon_eff nominal_50_ohm_width_mm',convergence)
    write('sections.csv','side_gap_mm h_mm width_mm Z0_ohm epsilon_eff',rows)


def gnss_check():
    """Independent line transform through the two Rev A open tuning stubs."""
    z0,eps = cross(.17)
    k = 2*np.pi*CENTER['GNSS']*1.e6*np.sqrt(eps)*.001/c
    def through(d,load):
        t = 1j*np.tan(k*d)
        return z0*(load+z0*t)/(z0+load*t)
    def stub(d,load):
        return 1/(1/load+1j*np.tan(k*d)/z0)
    z = through(1.49,50.)
    z = stub(.48+.54*np.sqrt(2),z)  # C502
    z = through(.62,z)
    z = stub(.04+.36*np.sqrt(2),z)  # C503
    z = through(1.64+.80*np.sqrt(2),z)
    assert abs(z-network('GNSS',CENTER['GNSS'])[0]) < 1.e-7


def run():
    gnss_check()
    # Independent limiting checks against the direct series/parallel expressions
    # in docs/radio-reference.md. GNSS has no components fitted except R501.
    expected = dict(TX=14.85761985+1.12014356j,RX=60.51901231+97.56459236j,GNSS=50.)
    curves, center_rows, loads, sensitivity = [], [], [], []
    for port,f0 in CENTER.items():
        freqs = np.unique(np.r_[np.linspace(1559,1606,189),f0]) if port=='GNSS' else np.linspace(902,928,105)
        for name,kwargs in CASES.items():
            z = network(port,freqs,**kwargs)
            if name=='lumped':
                assert abs(z[freqs==f0][0]-expected[port])<1.e-5
            for f,v,g in zip(freqs,z,mismatch(port,z)):
                row = [port,name,f,v.real,v.imag,g]
                curves.append(row)
                if f==f0:
                    center_rows.append(row)
                    print(port,name,np.round(v,2),round(g,4))
        # Vary load reflection phase continuously in 1 degree samples.
        phase = np.arange(360)
        gamma = np.exp(1j*np.deg2rad(phase))/3
        zload = 50*(1+gamma)/(1-gamma)
        z = network(port,f0,load=zload)
        for a,t,v,g in zip(phase,zload,z,mismatch(port,z)):
            loads.append([port,f0,a,t.real,t.imag,v.real,v.imag,g])
        # Exact extrema for any reciprocal lossless two-port mapping a
        # constant-reflection circle. Allow for the 1 degree angular sampling.
        g0 = mismatch(port,network(port,f0))[0]
        lo,hi = abs((g0-1/3)/(1-g0/3)), (g0+1/3)/(1+g0/3)
        sampled = mismatch(port,z)
        assert max(abs(sampled.min()-lo),abs(sampled.max()-hi)) < 1.e-4
        print('2:1 load gamma extremes',port,sampled.min(),sampled.max())
        if port!='GNSS':
            for ref in ['L401','L402','L403','L406','C401','C402','C403','C404','C405','C409','C410','C406'] if port=='TX' else ['L405','C411','C412','C406']:
                for multiplier in [.95,1.05]:
                    v = network(port,f0,scale={ref:multiplier})[0]
                    sensitivity.append([port,f0,ref,multiplier,v.real,v.imag,mismatch(port,v)])
    head = 'port case MHz R_ohm X_ohm abs_gamma_target'
    write('sweeps.csv',head,curves)
    write('centers.csv',head,center_rows)
    write('load_sweep.csv','port MHz gamma_angle_deg load_R_ohm load_X_ohm R_ohm X_ohm abs_gamma_target',loads)
    write('component_sweep.csv','port MHz part scale R_ohm X_ohm abs_gamma_target',sensitivity)


if __name__ == '__main__':
    run()
    sections()
