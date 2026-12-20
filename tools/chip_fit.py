"""Search collar rearrangements with Amphenol's full 10x10 mm clearance.
This is a plan-view geometry test. Feed parts, other components and fins require
a subsequent placement. Numerical search failure cannot imply impossibility.
"""
from pouch_fit import np, gap, radial, support, differential_evolution, minimize

def margins(z, width=11.3, length=12.5):
    x,y,a,u,v,b=z
    # Conservative continuous bands over all pads and stencil heads.
    # Keep the narrower land array distinct from the wider module body.
    envelopes=[(width,9.8,0.),(9.5,11.3,.2)] if width>10 else [(width,length,.2)]
    if length>12: envelopes.append((9.5,12.5,0.))
    s,c=np.sin(b),np.cos(b)
    gps=(-11.25*s,11.25*c,b,2.50,3.)
    rf=(0.,-8.45,0.,5.,5.)
    def cell(r):
        dx,dy=u-r[0],v-r[1]
        ca,sa=np.cos(r[2]),np.sin(r[2])
        return np.hypot(np.maximum(0,abs(dx*ca+dy*sa)-r[3]),
                        np.maximum(0,abs(dy*ca-dx*sa)-r[4]))-6.7
    def bottom(r): return r[1]-support(r,np.pi/2)+13.45
    def upper(r): return 14.25+r[0]*s-r[1]*c-support(r,b+np.pi/2)
    checks={}
    for w,h,d in envelopes:
        m=(x,y,a,w/2,h/2)
        for direction,g in [('edge',radial(m,14.55)-d),('lower',bottom(m)-d),('upper',upper(m)-d),
                            ('cell',cell(m)-d),('LoRa',gap(m,rf)),('GPS',gap(m,gps))]:
            checks[str(h)+' '+direction]=g
    return {**checks,'cell edge':14.55-6.70-.79-np.hypot(u,v),'cell lower flat':13.45+v-6.70-.79,
            'cell upper flat':14.25+s*u-c*v-6.70-.79,'cell LoRa':cell(rf),'cell GPS':cell(gps),
            'RF separation':gap(rf,gps),'GPS lower flat':bottom(gps),'LoRa upper flat':upper(rf)}

def search(size,seeds=8):
    def terms(z): return np.stack(list(margins(z,*size).values()))
    def cost(z): return -np.min(terms(z),axis=0)
    bounds=[(-10,10),(-10,10),(-np.pi/2,np.pi/2),(-8,8),(-8,8),(0,np.pi/2)]
    runs=[]
    for seed in range(seeds):
        trial=differential_evolution(cost,bounds,seed=seed,popsize=16,tol=1e-7,
                                     maxiter=280,vectorized=True,updating='deferred',polish=False)
        opt=minimize(lambda v:-v[-1],np.r_[trial.x,-trial.fun],bounds=bounds+[(-15,15)],
                     method='SLSQP',constraints={'type':'ineq','fun':lambda v:terms(v[:-1])-v[-1]},
                     options={'ftol':1e-10,'maxiter':150})
        runs.extend([trial.x,opt.x[:-1]])
    z=min(runs,key=cost)
    q=z.copy()
    q[[2,5]]=np.rad2deg(q[[2,5]])
    print(size,'best extra gap',round(-cost(z),5),'MAX x y deg, cell x y, GPS deg',q.round(5),flush=True)
    print({k:round(float(v),5) for k,v in margins(z,*size).items()},flush=True)
if __name__=='__main__':
    for size in [(11.3,12.5),(11.3,11.3),(6,6)]:
        search(size)
