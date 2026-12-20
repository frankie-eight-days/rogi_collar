"""Port projection and small-signal analysis derived from ../ac/solve.py."""
from pathlib import Path
from math import dist
import json
import re
import numpy as np
from scipy.constants import c
from section import section

HERE = Path(__file__).resolve().parent
OLD = json.loads((HERE.parent / "ac/layout.json").read_text())
TARGET = dict(TX=14.25+1.24j, RX=60+100j, GNSS=50+0j)
CENTER = dict(TX=915.,RX=915.,GNSS=1575.42)
COMMON = 'COM ANTA ANTB'
NETS = {'TX':'LP BIAS TXA TXB TXC SWT '+COMMON, 'RX':'RXP RXN SWR '+COMMON, 'GNSS':'L1IN L1FEED'}
# A direct switch and ideal 0 ohm jumpers are handled by merging nodes.
BRIDGE = {'TX':('U401.1','U401.5'), 'RX':('U401.3','U401.5')}
PORT = {'TX':('U301.22','GND'), 'RX':('U301.20','U301.21'), 'GNSS':('U501.A4','GND')}


def value(code):
    m = re.fullmatch(r'(\d+)([np])(\d*)H?', code)
    a,unit,b = m.groups()
    return float(a+'.'+b)*dict(n=1.e-9,p=1.e-12)[unit]


def network(DATA, port, mhz, names=(), *, mode='centres', gap=None, etch=0, height=None,
            pad_pf=0, return_nh=0, parasitic=False, load=50., scale=None, trace_mask=None,
            substrate_mask=None, mask_er=None, er=None, wire=False, extra_shunt=None):
    """Return outward driving impedance, imposing +1 A at P and -1 A at N."""
    freq,load = np.broadcast_arrays(np.atleast_1d(mhz)*1.e6,np.atleast_1d(load))
    omega = 2*np.pi*freq
    jw = 1j*omega
    ST = DATA['stack']
    def cross(width):
        return section(round(width,6),height or ST['height'],er or ST['er'],ST['copper'],
                       trace_mask or ST['mask'],mask_er or ST['mask_er'],gap=gap,substrate_mask=substrate_mask)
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
        if wire and name=='ANTB':
            # The FDTD port is at the antenna-side land of R402. The entire
            # downstream tree, TP401 and open C408 land are already in this Z.
            pins['R402.2']=point(name,item['pins']['R402.2'][0])
            continue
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
            if pin!='CUT' and not (wire and pin=='R402.2'):
                branches.append((pt,None,jw*pad_pf*1e-12))
    if port in BRIDGE:
        a,b = [pins[n] for n in BRIDGE[port]]
        if parasitic:
            branches.append((a,b,1/3.))
        else:
            short(a,b)
    refs = sorted({pin.split('.')[0] for pin in pins if pin[0] in 'LCR' and pin!='CUT'})
    base_y = {}
    for r in refs:
        code = DATA['parts'][r]
        p = pins[r+'.1']
        q = pins.get(r+'.2')
        if q is None:
            assert r+'.2' in DATA['return_pads'], r
        if code=='DNP':
            if r=='C407' and extra_shunt is not None:
                assert wire and q is None
                branches.append((p,None,extra_shunt))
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
        base_y[r] = 1/z
    term = pins['R402.2' if wire else ('CUT' if port=='GNSS' else 'TP401.1')]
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
        z0,eff = cross(w+etch)
        # Lossless reciprocal line. Keep losses out of the reference case.
        theta = omega*np.sqrt(eff)*length*.001/c
        diag,off = 1/(1j*z0*np.tan(theta)), -1/(1j*z0*np.sin(theta))
        i,j = index(a),index(b)
        Y[:,i,i] += diag
        Y[:,j,j] += diag
        Y[:,i,j] += off
        Y[:,j,i] += off
    src = np.zeros((len(freq),len(nodes),2+len(names)),complex)
    src[:,index(pos),0] = 1
    if neg is not None:
        src[:,index(neg),0] = -1
    src[:,index(term),1] = 1
    for k,name in enumerate(names,2):
        src[:,index(pins[name+'.1']),k] = 1
        if name+'.2' in pins:
            src[:,index(pins[name+'.2']),k] = -1
    v = np.linalg.solve(Y,src)
    assert np.max(abs(Y@v-src)) < 1.e-6
    Z = src.transpose(0,2,1) @ v
    assert np.max(abs(Z-Z.transpose(0,2,1)))<1.e-5
    if not names:
        return Z[:,0,0],Z[:,1,0]
    y0 = np.stack([base_y[r] for r in names],axis=-1)
    z0 = np.array([value(DATA['parts'][r]) for r in names])
    ideal = np.array([r.startswith('L') for r in names])
    coef = np.where(ideal,1e-9,1e-12)
    base = z0 / coef
    def impedance(vals):
        val = vals[:,None,:]*coef
        # Preserve the fixed series parasitics already present in the base circuit.
        w = omega[None,:,None]
        return np.where(ideal, (1j+(1/35 if parasitic else 0))*w*val, 1/(1j*w*val))
    base_extra = (1/y0) - impedance(base[None,:])
    def run(vals):
        # Branch updates by port projection / Woodbury identity, shape trials × f.
        vals = np.atleast_2d(vals)
        dy = 1/(impedance(vals)+base_extra) - y0
        sys = np.eye(len(names)) + dy[:,:,:,None]*Z[None,:,2:,2:]
        rhs = (dy*Z[None,:,2:,0])[:,:,:,None]
        corr = np.linalg.solve(sys, rhs)
        z = Z[None,:,:2,0]-(Z[None,:,:2,2:] @ corr)[...,0]
        return z[:,:,0],z[:,:,1]
    return run


def mismatch(port,z):
    target = TARGET[port]
    return abs((z-target)/(z+target.conjugate()))


def gain(z,v,r=14.25):
    """Transducer gain in dB from a real Thevenin source into the 50 ohm termination."""
    return 10*np.log10(np.maximum(1e-20,(4*r/50)*abs(v/(z+r))**2))
