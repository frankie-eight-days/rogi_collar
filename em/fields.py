"""Drive the graded three-dimensional Yee model. All distances in mm and time in ns."""
from pathlib import Path
import argparse, io, json, math, subprocess, time, os
import numpy as np
C=299.792458
Z0=376.730313
D=Path(__file__).resolve().parent
EXE=os.environ.get("ROGI_YEE","/private/tmp/rogi-em/yee")
def extend(core,bound,cap=9.,growth=1.32):
    a=np.array(core,dtype=float)
    for i in range(2):
        while a[-1]<bound:
            a=np.append(a,a[-1]+min(cap,growth*(a[-1]-a[-2])))
        a=-a[::-1]
    return a

def axes(test,fine,bound):
    if test:
        return [extend([-2.,-1.,0.,1.,2.],bound) for _ in range(2)]+[
           extend(np.r_[np.linspace(-78,-.8,32),0.,.8,np.linspace(1.6,78.8,32)],bound+78)]
    dx=.35 if fine else .5
    # Both edges of every M7 turn land on mesh nodes. Width is one Yee edge line.
    x=extend(np.r_[np.arange(-6,round(7/dx)+1)*dx-3.5,np.linspace(3.5,14.5,23 if fine else 17)[1:]],bound)
    if fine: x[int(abs(x+1.4).argmin())]=-1.5
    m=3 if fine else 2
    y=extend(np.r_[np.linspace(-12.65,-5.65,7*m+1),np.linspace(-5.65,-3.45,2*m+1)[1:],
                   np.linspace(-3.45,7.35,15 if fine else 13)[1:],
                   np.linspace(7.35,12.35,5*m+1)[1:],12.85,13.35],bound)
    z=extend([-6.76,-5.76,-4.76,-4.04,-3.24,-2.44,-1.62,-.80,0,.76,1.52,2.28,3.16],bound)
    return x,y,z

def geometry(test=False,fine=False,bound=146.,can=True,dielectric=True,gap=None,cover=True,rows=7,fold=False,revised=False,loss=False,board_sigma=.004):
    x,y,z=axes(test,fine,bound)
    feed=-5.15 if revised else -3.45
    if revised:
        assert not fine and not test
        y[int(abs(y-feed).argmin())]=feed
    nx,ny,nz=len(x),len(y),len(z)
    grid=[x,y,z]
    h=[np.r_[np.diff(a),a[-1]-a[-2]] for a in grid]
    dt=.94/sum(b.min()**-2 for b in h)**.5
    idx=lambda a,v:int(abs(a-v).argmin())
    # Per-cell permittivity and bulk conductivity in S/m.
    def points(axes):
        xx,yy,zz=(a.reshape([len(a) if j==2-i else 1 for j in range(3)]) for i,a in enumerate(axes))
        return xx,yy,zz
    X,Y,Z=points([a+b*.5 for a,b in zip(grid,h)])
    er=np.ones((nz,ny,nx)); sig=np.zeros_like(er)
    a=np.deg2rad(14)
    def board(X,Y,R=14.55,bore=6.70):
        return ((X*X+Y*Y<=R**2)&(Y>=-13.45)&(Y*np.cos(a)-X*np.sin(a)<=14.25)
                &((X-6.1)**2+(Y-3.55)**2>=bore**2)&((X-8)**2+(Y+6.7)**2>=.45**2))
    if not test:
        if dielectric:
            mask=board(X,Y)&(Z<0)&(Z>-.8)
            er[mask]=4.2
            sig[mask]=board_sigma
        if cover:
            # Subcell average the 0.16 mm gap above the metal can under the lid.
            housing=((X*X+Y*Y<15.8**2)&(Z>=-4.76)&(Z<=3.16)&
                    ((Z>=2.44)|(Z<=-4.04)|(X*X+Y*Y>14.8**2)))
            er[housing]=2.7
            er[housing&(Z>2.28)&(X*X+Y*Y<14.8**2)]=1+1.7*.72/.88
        if gap is not None:
            load=(X*X+Y*Y<25**2)&(Z<=-4.76-gap)&(Z>=-4.76-gap-25)
            er[load]=40; sig[load]=.9
    if test:
        loc=[(idx(z,0),idx(y,0),idx(x,0))]*2
    else:
        loc=[(idx(z,-.8),idx(y,v),idx(x,-3.5)) for v in (feed,7.35)]
    # PEC edges. The M7 centerline and the pickup are grid-aligned.
    metal=np.zeros((3,nz,ny,nx),dtype=bool)
    def draw(p,q):
        i,j=idx(x,p[0]),idx(y,p[1]); k,l=idx(x,q[0]),idx(y,q[1])
        assert (i==k) != (j==l)
        assert max(abs(x[i]-p[0]),abs(y[j]-p[1]),abs(x[k]-q[0]),abs(y[l]-q[1]))<1.e-5
        if j==l: metal[0,idx(z,0),j,min(i,k):max(i,k)]=True
        else: metal[1,idx(z,0),min(j,l):max(j,l),i]=True
    if test:
        metal[2,idx(z,-78):idx(z,78.8),idx(y,0),idx(x,0)]=True
        metal[2][loc[0]]=False
    else:
        pts=[(-3.5,feed)]
        for row in range(rows):
            end=3.5*(-1)**row
            pts += [(-end,-5.65-6*row/(rows-1)),(end,-5.65-6*row/(rows-1))]
        for p,q in zip(pts,pts[1:]): draw(p,q)
        if fold:
            gps=[(-3.5,7.35),(-3.5,8.85),(-1.5,8.85),(-1.5,9.85),(-4.,9.85),(-4.,10.85),
                 (-1.5,10.85),(-1.5,11.85),(-4.,11.85),(-4.,12.85),(-1.5,12.85)]
            for p,q in zip(gps,gps[1:]):draw(p,q)
        else:
            draw((-3.5,7.35),(-3.5,12.35))
            draw((-3.5,12.35),(-1.5,12.35))
        # Require both endpoints of a PEC edge in the same conductor. Midpoint
        # rasterization can silently bond a floating can across a narrow clearance.
        X,Y,Z=points(grid)
        u=X*np.cos(a)+Y*np.sin(a);v=Y*np.cos(a)-X*np.sin(a)
        gnd=(board(X,Y,14.35,6.90)&((abs(X)>=5)|(Y>=feed-1.e-7))&((abs(u)>=2.50)|(v<=8.25)))
        from scipy.ndimage import label
        ground_ids,num=label(gnd[0])
        gnd=(ground_ids==ground_ids[loc[0][1:]])[None,:,:]
        assert ground_ids[loc[0][1:]]>0
        batt=((X-6.1)**2+(Y-3.55)**2<=6.35**2)&(Z>=-2.44)&(Z<=2.28)
        assert not np.any(gnd & batt)
        iz=idx(z,-.8)
        for d in range(3):
            if d!=2: metal[d,iz]=(gnd & np.roll(gnd,-1,axis=2-d))[0]
            if can: metal[d]|=batt & np.roll(batt,-1,axis=2-d)
        # Count connected sets of conductive edges, including the two isolated
        # radiators. Catch shorts, disconnected ground islands and open wires.
        par={}
        def root(a):
            while par.setdefault(a,a)!=a:
                par[a]=par[par[a]]; a=par[a]
            return a
        for d,step in enumerate((1,nx,ny*nx)):
            for p in np.flatnonzero(metal[d]):par[root(p)]=root(p+step)
        groups={root(k) for k in par}
        assert len(groups)==3+int(can),('Wrong conductor count',len(groups))
        port_nodes=[int(np.ravel_multi_index(p,er.shape)) for p in loc]
        assert root(port_nodes[0])==root(port_nodes[1])
        assert len({root(port_nodes[0]),*(root(p+nx*ny) for p in port_nodes)})==3
        for iz,iy,ix in loc:
            assert metal[0,iz,iy,ix] or metal[0,iz,iy,ix-1]
            assert metal[1,iz+1,iy,ix] or metal[1,iz+1,iy-1,ix]
    coeff=[]
    probe=[];weights=[]
    vol=np.prod(np.broadcast_arrays(*points(h)),axis=0) if loss else None
    for d in range(3):
        e,s=er,sig
        for t in range(3):
            if t==d:continue
            dist=points(h)[t]
            prev=np.roll(dist,1,axis=2-t)
            e=(e*dist+np.roll(e,1,axis=2-t)*prev)/(prev+dist)
            s=(s*dist+np.roll(s,1,axis=2-t)*prev)/(prev+dist)
        # At each electric edge, assign one fourth of each adjacent cell's
        # conductivity times volume to that edge. Group FR4 and dummy load.
        if loss:
            w=np.stack([np.where(sig==k,sig*vol,0.) for k in (board_sigma,.9)])
            for t in range(3):
                if t!=d: w=.5*(w+np.roll(w,1,axis=3-t))
            selected=np.flatnonzero((s>0)&~metal[d])
            weights.append(w.reshape(2,-1)[:,selected])
            probe.append(selected)
        else:
            probe.append(np.empty(0,dtype=int))
        b=dt*Z0*s/2000.
        sources=[]
        if d==2:
            for iz,iy,ix in set(loc):
                assert not metal[2,iz,iy,ix]
                # Thevenin source with 50-ohm series resistance as a Norton equivalent.
                area=(x[ix+1]-x[ix-1])*(y[iy+1]-y[iy-1])*.25
                b[iz,iy,ix]+=dt*Z0*h[2][iz]/(100*area)
            for pos in loc:
                sources.append(dt*Z0/(50*((x[pos[2]+1]-x[pos[2]-1])*(y[pos[1]+1]-y[pos[1]-1])*.25)*(e[pos]+b[pos])))
        coeff.append((np.where(metal[d],0,(e-b)/(e+b)),np.where(metal[d],0,dt/(e+b))))
    return dict(probe=probe,weights=weights,grid=grid,coeff=coeff,src=sources,dt=dt,ports=[int(np.ravel_multi_index(p,er.shape)) for p in loc],
                dz=[h[2][p[0]] for p in loc],h=h)

def sample(geom,end=10.,drive=0):
    g=geom;dt=g['dt']; dims=list(map(len,g['grid']))
    nt=round(end*C/dt); t=(np.arange(nt)+.5)*dt/C
    a=(t-1.1)/.12
    pulse=a*np.exp(-.5*a*a)
    f=io.BytesIO()
    f.write(np.array(dims+[nt,g['ports'][drive],g['ports'][1-drive]],'<i4').tobytes())
    def write(v):f.write(np.asarray(v,'<f4').tobytes())
    write([dt,g['src'][drive]])
    for h,ab in zip(g['h'],g['coeff']):
        write(h);write(ab[0]);write(ab[1])
    write(pulse)
    f.write(np.asarray(list(map(len,g['probe'])),'<i4').tobytes())
    for a in g['probe']: f.write(a.astype('<i4').tobytes())
    # Reindex the trapezoidal edge voltage exactly, including taper.
    ph=kernel(t,[915.])[0]
    centered=.5*(ph+np.r_[ph[1:],0j])
    for a in (centered.real,centered.imag):f.write(a.astype('<f8').tobytes())
    print('Mesh',dims,'steps',nt,'dt ps',round(dt*1000/C,4),flush=True)
    start=time.monotonic()
    out=subprocess.run([EXE],input=f.getvalue(),stdout=subprocess.PIPE,check=True)
    v=np.frombuffer(out.stdout,dtype='<f4',count=2*nt).reshape(nt,2)*np.roll(g['dz'],-drive)
    assert np.isfinite(v).all()
    print('seconds',round(time.monotonic()-start,2),'peak/last ns',abs(v).max(),abs(v[t>end-1]).max(),flush=True)
    if g['weights']:
        pos=nt*8
        dissipated=np.zeros(2)
        for w,ids in zip(g['weights'],g['probe']):
            n=len(ids)
            v2=np.frombuffer(out.stdout,dtype='<f8',count=2*n,offset=pos).reshape(2,n)
            pos+=16*n
            dissipated+=w@np.sum(v2**2,axis=0)
        assert len(out.stdout)==pos
        g['watts_relative']=dissipated*1.e-3*200/abs(ph@pulse)**2
    return t,pulse,v

def kernel(t,mhz):
    # Smooth the end of the sampled response to suppress truncated ringing.
    taper=0.5+0.5*np.cos(np.pi*np.clip((t/t[-1]-.55)/.45,0.,1.))
    wave=np.exp(-2j*np.pi*np.outer(np.asarray(mhz)/1000,t))*taper
    return wave

def spectrum(t,pulse,v,mhz):
    wave=kernel(t,mhz)
    s=2*(wave@v)/(wave@pulse)[:,None]
    s[:,0]-=1
    return s

def check(name,end,drive=0,**opts):
    g=geometry(**opts)
    t,pulse,v=sample(g,end=end,drive=drive)
    freqs=np.unique(np.r_[np.arange(700.,2001.,10.),902.,915.,928.,1565.,1575.42,1585.])
    s=spectrum(t,pulse,v,freqs)
    prev=t<end*.75
    s0=spectrum(t[prev],pulse[prev],v[prev],freqs)
    if opts.get('test'):
        s=s[:,:1];s0=s0[:,:1]
    z=50*(1+s[:,0])/(1-s[:,0])
    z0=50*(1+s0[:,0])/(1-s0[:,0])
    data=dict(version='isolated-1',name=name,options=opts,drive=drive,steps=len(t),time_ns=end,step_ps=1000*t[0]*2,
              mesh=list(map(len,g['grid'])),bounds_mm=[[a[0],a[-1]] for a in g['grid']],
              peak_V=float(abs(v).max()),tail_V=float(abs(v[t>end-1]).max()),
              MHz=freqs.tolist(),z_ohm=np.stack([z.real,z.imag],axis=-1).tolist(),
              delta_z_last_quarter=abs(z-z0).tolist(),delta_s_last_quarter=abs(s-s0).tolist(),
              s_ri=np.stack([s.real,s.imag],axis=-1).tolist())
    if 'watts_relative' in g:
        j=list(freqs).index(915)
        accepted=1-abs(s[j,0])**2
        loss=g['watts_relative']/accepted
        pickup=abs(s[j,1])**2/accepted
        data['power_915_relative_to_accepted']=dict(board=loss[0],phantom=loss[1],pickup=pickup,
            residual=1-sum(loss)-pickup)
        print(data['power_915_relative_to_accepted'],flush=True)
    for f in [915,1575.42]:
        i=list(freqs).index(f)
        print(f, z[i], 'prev Z',z0[i],'S dB',20*np.log10(abs(s[i])),flush=True)
    (D/(name+'.json')).write_text(json.dumps(data,separators=(',',':'))+'\n')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    runs={'halfloss':dict(board_sigma=.002),'zero':dict(board_sigma=0.),'dipole':dict(test=True),'main':{},'reverse':dict(drive=1),'far':dict(bound=220),
          'fine':dict(fine=True),'air':dict(dielectric=False,cover=False),'no_can':dict(can=False),
          'revised':dict(revised=True),'revised_rev':dict(revised=True,drive=1),'fold':dict(fold=True),'fold_rev':dict(fold=True,drive=1),'load':dict(gap=2.),'load_rev':dict(gap=2.,drive=1),'fine_rev':dict(fine=True,drive=1)}
    ap.add_argument('cases',choices=runs,nargs='+')
    ap.add_argument('--end',type=float,default=16)
    ap.add_argument('--loss',action='store_true')
    args=ap.parse_args()
    for name in args.cases:
        check('field_'+name,args.end,loss=args.loss,**runs[name])
