"""NEC2++ engineering screens, dimensions in mm. No product antenna models.
Run with the environment in README.md. Keep variants identifiable in JSON.
"""
from math import cos,sin,pi,sqrt,hypot,radians
from pathlib import Path
import argparse,json,time
import numpy as np
import PyNEC
D=Path(__file__).resolve().parent
alpha=radians(14)
def world(x,y): return (x*cos(alpha)-y*sin(alpha),x*sin(alpha)+y*cos(alpha))
def local(x,y): return (x*cos(alpha)+y*sin(alpha),-x*sin(alpha)+y*cos(alpha))
def wire_grid_ok(x,y):
    u,v=local(x,y)
    return (hypot(x,y)<=14.35 and y>=-13.45 and v<=14.25
            and hypot(x-6.1,y-3.55)>=6.90 and (y>=-3.450001 or abs(x)>=5.)
            and (v<=8.25 or abs(u)>=2.50))

def model(pitch=1.8,cell=True,probe='open',rows=7,rad=.085):
    # First two segments define voltage ports with common polarity, from ground up.
    edges=[]
    def line(a,b,tag,r=rad,n=1):
        edges.append((tag, int(n),tuple(a),tuple(b),r))
    def strip(points,tag):
        for a,b in zip(points,points[1:]):
            line((*a,0),(*b,0),tag,rad,max(1,round(hypot(a[0]-b[0],a[1]-b[1])/1.1)))
    for i,y in enumerate((-3.45,7.35)):
        line((-3.50,y,-.8),(-3.50,y,0),1+i)
    # Deliberately synthesized M7 radiator. Not the artwork of a vendor.
    points=[(-3.5,-3.45)]
    for row in range(rows):
        x=3.5*(-1)**row
        points.extend([(-x,-5.65-6*row/(rows-1)),(x,-5.65-6*row/(rows-1))])
    strip(points,3)
    # A field pickup and an optional independent serpentine, neither models Pulse.
    gps=[(-3.5,7.35)]
    if probe=='open':
        gps.extend([world(-1.5,12.70),world(1.5,12.70)])
    elif probe=='fold':
        for j in range(6):
            x=1.75*(-1)**j
            gps.extend([world(-x,9.0+j*.9),world(x,9.0+j*.9)])
    elif probe=='stub':
        gps.append(world(-1.5,9.20))
    else:
        raise ValueError(probe)
    strip(gps,4)
    # Finite return grid, both RF windows, flats and aperture excluded.
    # Common anchor spacing 10.80 is divisible by each allowed grid pitch.
    assert abs(10.8/pitch-round(10.8/pitch))<1.e-6
    nodes=set()
    for i in range(-20,21):
        for j in range(-20,21):
            p=(-3.50+i*pitch,-3.45+j*pitch)
            if not wire_grid_ok(*p):continue
            for dx,dy in ((pitch,0),(0,pitch)):
                q=(p[0]+dx,p[1]+dy)
                if all(wire_grid_ok(p[0]+s*dx,p[1]+s*dy) for s in (.25,.5,.75,1)):
                    line((*p,-.8),(*q,-.8),5,pitch/(4*pi))
                    nodes.update((tuple(np.round(p,5)),tuple(np.round(q,5))))
    assert {(-3.5,-3.45),(-3.5,7.35)}<=nodes
    # Floating cage includes rim, side and end current paths but no battery leads.
    if cell:
        m=16
        def circ(k,z,r=6.35):
            return (6.1+r*cos(2*pi*k/m),3.55+r*sin(2*pi*k/m),z)
        for k in range(m):
            for z in (-2.44,-.08,2.28):
                line(circ(k,z),circ(k+1,z),6,.17)
            for z in (-2.44,2.28):
                line(circ(k,z),circ(k,z,3.175),6,.16)
                line(circ(k,z,3.175),circ(k+1,z,3.175),6,.13)
                if k%2==0: line(circ(k,z,3.175),circ(k,z,.95),6,.12)
                if k%2==0: line(circ(k,z,.95),circ(k+2,z,.95),6,.07)
            for z in (-2.44,-.08):line(circ(k,z),circ(k,z+2.36),6,.17)
    return edges

def simulate(edges,freq,drive,body=None):
    c=PyNEC.nec_context()
    g=c.get_geometry()
    dz=0 if body is None else 4.76+body
    for t,n,a,b,r in edges:
        g.wire(t,n,a[0]/1000,a[1]/1000,(a[2]+dz)/1000,
               b[0]/1000,b[1]/1000,(b[2]+dz)/1000,r/1000,1.,1.)
    c.geometry_complete(0 if body is None else 1)
    c.set_extended_thin_wire_kernel(True)
    if body is not None: c.gn_card(2,0,40.,.9,0.,0.,0.,0.)
    c.fr_card(0,1,float(freq),0.)
    c.ex_card(0,drive+1,1,0,1.,0.,0.,0.,0.,0.)
    c.xq_card(0)
    i=c.get_structure_currents(0).get_current()[:2].copy()
    assert abs(i[drive]-c.get_input_parameters(0).get_current()[0])<1.e-9
    return i

def solve(edges,freq,body=None):
    y=np.column_stack([simulate(edges,freq,d,body) for d in (0,1)])
    e=np.eye(2)
    s=(e-50*y)@np.linalg.inv(e+50*y)
    return s

def record(s):
    # Reference-impedance termination on the other port.
    z=50*(1+np.diag(s))/(1-np.diag(s))
    db=20*np.log10(abs(s))
    return dict(s_ri=np.stack([s.real,s.imag],axis=-1).tolist(),
       z_ohm=[[v.real,v.imag] for v in z],s11_db=db[0,0],s22_db=db[1,1],
       s21_db=db[1,0],s12_db=db[0,1],reciprocity_error=abs(s[1,0]-s[0,1]),
       max_singular_value=np.linalg.svd(s,compute_uv=False)[0])

def run(name,opts,freqs):
    model_opts=dict(opts)
    body=model_opts.pop('body',None)
    edges=model(**model_opts)
    results=dict(options=opts,segments=sum(t[1] for t in edges),results={})
    for f in freqs:
        start=time.monotonic()
        result=record(solve(edges,f,body))
        results['results'][str(f)]=result
        print(name,f,results['segments'],np.round(result['z_ohm'],2).ravel(),
              'S21 %.2f dB, reciprocity err %.1e, max sv %.8f, %.2fs'%
              (result['s21_db'],result['reciprocity_error'],result['max_singular_value'],time.monotonic()-start),flush=True)
    (D/(name+'.json')).write_text(json.dumps(results,indent=2)+'\n')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('case',choices=['base','dense','coarse','nocell','fold','stub','thin','wide','body2','body8','short','long'])
    ap.add_argument('freqs',nargs='*',type=float)
    args=ap.parse_args()
    options={'base':{},'dense':{'pitch':1.35},'coarse':{'pitch':2.16},'nocell':{'cell':False},
             'fold':{'probe':'fold'},'stub':{'probe':'stub'},'thin':{'rad':.065},'wide':{'rad':.1},
             'body2':{'body':2},'body8':{'body':8},'short':{'rows':5},'long':{'rows':9}}
    run(args.case,options[args.case],args.freqs or [902,915,928,1565,1575.42,1585])
