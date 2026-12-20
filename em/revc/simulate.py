"""Board-derived 3D FDTD launch study. Coordinates in mm, t in ns, E in V/mm."""
from pathlib import Path
import argparse, json, hashlib, os, sys, io, subprocess, time
import numpy as np
from PIL import Image
from scipy.ndimage import label
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from fields import C,Z0,extend,kernel,spectrum
meta=json.loads((D/'board.json').read_text())
pcb=D.parents[1]/'hardware/collar/rogi-collar.kicad_pcb'
assert meta['board_sha256']==hashlib.sha256(pcb.read_bytes()).hexdigest()
P={k:pts[-1] for k,pts in meta['pads'].items()}
wxy=P['TP401.1']
def idx(a,v):return int(abs(a-v).argmin())
def nodes(pieces):
    out=[pieces[0]]
    for last,n in pieces[1:]:
        out.extend(np.linspace(out[-1],last,n+1)[1:])
    return np.asarray(out)
def axes(length,refine,far,h1):
    add=int(refine)
    # Resolve the two traces at their measured pad and bend locations. Coarsen away from both feeds.
    x=nodes([-14.55,(-5.1,12+add*6),(-3.99,3+add),(-3.45,2+add),(-2.50,3+add),
       (-1.65,3+add),(-1.125,2+add),(-.525,2+add),(.52,3+add),(1.12,2+add),(1.75,2+add),
       (2.9,4+add),(4.1,3+add),(14.55,13+add*6)])
    a=12.9+length-.60
    y=nodes([-14.25,(-13.33,3+add),(-12.8,2+add),(-12.27,2+add),(-10.265,6+add*3),
        (-9.74,2+add),(-9.20,2+add),(-8.72,2+add),(-7.9,2+add),(-6.5,2+add),
        (8.0,17+add*8),(10.15,4+add),(11.10,3+add),(12.00,3+add),(12.9,3+add),
        (14.55,5+add),(15.6,2+add),(17.5,2+add),(21,2+add),(a,round((a-21)/(3 if add else 4.5)))])
    # Extend the positive Y face relative to the wire tip, not the origin.
    x=extend(x,far,10,1.39)
    y=extend(y,far,10,1.39)
    while y[-1]<a+far:y=np.r_[y,y[-1]+10.]
    z=extend([-6.6,-5.6,-4.6,-4.2,-3.4,-2.6,-1.8,-1.,-.8,-.8+h1,-.40,-h1,0.,.25,.6,.95,1.45,2.15,3.2],far,10.,1.39)
    return x,y,z
def copper(x,y):
    # Select connected artwork, with independent lookup on every layer.
    maps=[]; pitch=29.083/2908
    def at(a,b):
        return np.floor((b+14.25)/pitch).astype(int),np.floor((a+14.5487)/pitch).astype(int)
    for i,layer in enumerate(['F.Cu','In1.Cu','In2.Cu','B.Cu']):
        im=np.asarray(Image.open(D/(layer+'.png')).convert('RGB'))
        cc,_=label(np.ptp(im,axis=2)>24)
        Y,X=at(x[None,:],y[:,None]); bounds=(X>=0)&(X<cc.shape[1])&(Y>=0)&(Y<cc.shape[0])
        grid=np.where(bounds,cc[Y.clip(0,cc.shape[0]-1),X.clip(0,cc.shape[1]-1)],0)
        ids={int(cc[at(a,b)]) for a,b,net in meta['vias'] if net=='GND'}-{0}
        m=np.isin(grid,list(ids)).astype('u1')
        if i==2:
            vcc=1+np.bincount(cc.ravel())[1:].argmax()
            assert vcc not in ids
            m[grid==vcc]=4
        if i==0:
            for j,refs in enumerate([['R402.2','C408.1','TP401.1'],['R501.1','C502.1','AE501.1']]):
                net={int(cc[at(*P[r])]) for r in refs}
                assert len(net)==1 and not (net&ids) and 0 not in net
                m[grid==net.pop()]=2+j
            assert cc[at(*P['AE501.2'])] in ids
        maps.append(m)
    for a,b,net in meta['vias']:
        if net!='GND':continue
        iy,ix=idx(y,b),idx(x,a)
        # Never bond the supply plane or either signal into an aliased via.
        if any(m[iy,ix] in [2,3] for m in maps):continue
        for m in maps:m[iy,ix]=1
    return maps
def model(length=82,refine=False,far=124,can=True,load=False,thin=False,absorption=False,trial=None):
    h1=.125 if thin else .0994
    x,y,z=axes(length,refine,far,h1)
    grid=[x,y,z]; nx,ny,nz=map(len,grid)
    h=[np.r_[np.diff(a),a[-1]-a[-2]] for a in grid]; dt=.92/sum(b.min()**-2 for b in h)**.5
    def shape(t,a):return a.reshape([len(a) if j==2-t else 1 for j in range(3)])
    def points(v):return [shape(i,a) for i,a in enumerate(v)]
    X,Y,Z=points([a+.5*b for a,b in zip(grid,h)])
    er=np.ones((nz,ny,nx));sig=np.zeros_like(er)
    outline=(X**2+Y**2<=14.55**2)&(Y>=-14.25)
    for a,b in meta['pads']['J801.']:outline&=(X-a)**2+(Y-b)**2>.4953**2
    outline&=(X+8.358)**2+(Y+9.05)**2>.25**2
    board=outline&(Z>-.8)&(Z<0)
    er[board]=4.48
    er[board & ((Z >= -h1) | (Z < -.8 + h1))]=4.1
    # Approximate the design loss tangent by a conductivity held fixed at 915 MHz.
    sig[board]=2*np.pi*915e6*8.8541878128e-12*.018*er[board]
    if load:
        body=((abs(X)<34)&(Y>-28)&(Y<126)&(Z<-6.6)&(Z>-31.6))
        er[body]=40;sig[body]=.9
    maps=copper(x,y); levels=[idx(z,k) for k in (0.,-h1,-.8+h1,-.8)]
    if trial is not None:
        trial(grid, maps, er)
    m=np.zeros(er.shape,dtype=np.uint8)
    for lev,mask in zip(levels,maps):m[lev]=mask
    X,Y,Z=points(grid)
    if can:m[((X**2+(Y-2.7)**2)<=100)&(Z>=-4.2)&(Z<=-1.)]=5
    via=set()
    for a,b,net in meta['vias']:
        if net!='GND':continue
        iy,ix=idx(y,b),idx(x,a)
        if all(mask[iy,ix]==1 for mask in maps):
            m[levels[3]:levels[0]+1,iy,ix]=1
            via.add((iy,ix))
    # Keep independent via filaments. Adjacent barrel nodes do not fill the dielectric.
    metal=np.zeros((3,nz,ny,nx),bool)
    for d in range(2):
        for lev in levels:
            layer=m[lev]
            metal[d,lev]=(layer>0)&(layer==np.roll(layer,-1,axis=1-d))
    for iy,ix in via:metal[2,levels[3]:levels[0],iy,ix]=1
    for d in range(3):metal[d]|=(m==5)&(np.roll(m,-1,axis=2-d)==5)
    iz=levels[0]
    loc=[]
    for i,(r,other) in enumerate([('R402.2','TP401.1'),('R501.1','AE501.1')]):
        a,b=P[r]; iy,ix=idx(y,b),idx(x,a)
        group,_=label(m[iz]==2+i)
        a1,b1=P[other]
        assert group[iy,ix]>0 and group[iy,ix]==group[idx(y,b1),idx(x,a1)],(r,other)
        assert m[levels[1],iy,ix]==1
        loc.append((levels[1],iy,ix))
    # Rise 0.60 mm above the grounded rim, then extend along +Y. Length includes the rise.
    ix=idx(x,wxy[0]); iy=idx(y,wxy[1]); iy2=idx(y,wxy[1]+length-.60); lift=idx(z,.60)
    assert m[iz,iy,ix]==2 and not m[lift,iy:iy2+1,ix].any()
    metal[2,iz:lift,iy,ix]=True
    metal[1,lift,iy:iy2,ix]=True
    # Check conductor connectivity, including the feed, two returns, ground terminal and via stitching.
    parent={}
    def root(i):
        while parent.setdefault(i,i)!=i:
            parent[i]=parent[parent[i]];i=parent[i]
        return i
    for d,s in enumerate([1,nx,nx*ny]):
        for p in np.flatnonzero(metal[d]):parent[root(p)]=root(p+s)
    def key(k):return root(int(np.ravel_multi_index(k,er.shape)))
    assert key(loc[0])==key(loc[1])
    assert len({key(loc[0]),*[key((iz,j,i)) for _,j,i in loc]})==3
    assert key((lift,iy2,ix))==key((iz,*loc[0][1:]))
    assert key((iz,idx(y,-12.8),idx(x,1.575)))==key(loc[0])
    # Quantify retained ground nodes and remove undersampled isolated ground shards.
    ref=key(loc[0]); keep=np.zeros_like(m,dtype=bool)
    for k in np.argwhere(m==1):
        if key(tuple(k))==ref:keep[tuple(k)]=True
    for d in range(3):
        metal[d]&=~((m==1)&~keep)
    for p in loc:assert not metal[2][p]
    coeff=[];src=[];loss_probes=[]
    if absorption:
        assert load
        volume=np.prod(np.broadcast_arrays(*points(h)),axis=0)

    for d in range(3):
        e,s=er,sig
        for j in range(3):
            if d==j:continue
            a=shape(j,h[j]);b=np.roll(a,1,axis=2-j)
            e=(e*a+np.roll(e,1,axis=2-j)*b)/(a+b)
            s=(s*a+np.roll(s,1,axis=2-j)*b)/(a+b)
        if absorption:
            # Allocate the four parallel electric edges one quarter of each
            # conductive cell volume. Use only the artificial lossy block.
            w=np.where(body,sig*volume,0.)
            for j in range(3):
                if j!=d:w=.5*(w+np.roll(w,1,axis=2-j))
            ids=np.flatnonzero((w>0)&~metal[d])
            loss_probes.append((ids,w.ravel()[ids]))
        beta=dt*Z0*s/2000
        if d==2:
            for p in loc:
                k,j,i=p
                area=.25*(x[i+1]-x[i-1])*(y[j+1]-y[j-1])
                beta[p]+=dt*Z0*h[2][k]/(100*area)
                src.append(dt*Z0/(50*area*(e[p]+beta[p])))
        coeff.append([np.where(metal[d],0.,a).astype('f') for a in [(e-beta)/(e+beta),dt/(e+beta)]])
    m[(m==1)&~keep]=0
    return dict(grid=grid,h=h,dt=dt,src=src,coeff=coeff,ports=[np.ravel_multi_index(p,er.shape) for p in loc],
        dz=[h[2][k] for k,j,i in loc],via_count=len(via),retained_ground_nodes=int(keep.sum()),
        metal=m[levels], wire_x=ix,loss=loss_probes)
def solve(name,end=9.,drive=0,**kwargs):
    g=model(**kwargs);x,y,z=g['grid'];dt=g['dt'];dims=[len(x),len(y),len(z)]
    nt=round(end*C/dt); t=(np.arange(nt)+.5)*dt/C
    a=(t-1.1)/.12;pulse=a*np.exp(-.5*a*a)
    f=io.BytesIO()
    def wr(a,ty='<f4'):f.write(np.asarray(a,dtype=ty).tobytes())
    wr(dims+[nt,g['ports'][drive],g['ports'][1-drive]],'<i4');wr([dt,g['src'][drive]])
    for h,ab in zip(g['h'],g['coeff']):wr(h);wr(ab[0]);wr(ab[1])
    wr(pulse)
    ids=np.arange(np.prod(dims),dtype=int).reshape(dims[::-1])
    above=ids[idx(z,.95)]; side=ids[:,:,g['wire_x']]
    picks=np.r_[above.ravel(),side.ravel()]
    probes=g['loss'] or [(np.empty(0,int),None)]*3
    wr([len(q[0])+(len(picks) if i==2 else 0) for i,q in enumerate(probes)],'<i4')
    for entries,wt in probes:wr(entries,'<i4')
    wr(picks,'<i4')
    f0=[915.,1575.42][drive];ph=kernel(t,[f0])[0];cen=.5*(ph+np.r_[ph[1:],0j])
    wr(cen.real,'<f8');wr(cen.imag,'<f8')
    print(name,dims,nt,round(1000*dt/C,4),'ps',g['via_count'],'GND sites',g['retained_ground_nodes'],'ground nodes',flush=True)
    start=time.monotonic()
    out=subprocess.run([os.environ['ROGI_YEE']],input=f.getvalue(),stdout=subprocess.PIPE,check=True).stdout
    v=np.frombuffer(out,'<f4',count=2*nt).reshape(nt,2)*np.roll(g['dz'],-drive)
    assert np.isfinite(v).all()
    cursor=8*nt;dissipation=0.
    for i,(entries,wt) in enumerate(probes):
        count=len(entries)+(len(picks) if i==2 else 0)
        re,im=np.frombuffer(out,'<f8',count=2*count,offset=cursor).reshape(2,count)
        cursor+=16*count
        if wt is not None:
            dissipation+=float(wt@(re[:len(entries)]**2+im[:len(entries)]**2))
    assert cursor==len(out)
    re,im=re[-len(picks):],im[-len(picks):]
    E=(re+1j*im)/(ph@pulse)
    freq=np.unique(np.r_[np.arange(650.,1901.,5.),902.,915.,928.,1575.42])
    s=spectrum(t,pulse,v,freq);p=t<.75*end
    s0=spectrum(t[p],pulse[p],v[p],freq)
    Z=50*(1+s[:,0])/(1-s[:,0]);j=np.argmin(abs(freq-f0))
    print('Elapsed s',round(time.monotonic()-start,2),'Ohm',Z[j],'dB',20*np.log10(abs(s[j])),'dS',abs(s[j]-s0[j]),'peak/tail',abs(v).max(),abs(v[t>end-1]).max(),flush=True)
    info=dict(board_sha256=meta['board_sha256'],name=name,options=kwargs,port=drive,f0_MHz=f0,
        mesh=dims,steps=nt,dt_ps=1000*dt/C,time_ns=end,ground_via_sites=g['via_count'],retained_ground_nodes=g['retained_ground_nodes'],
        peak_V=float(abs(v).max()),last_ns_max_V=float(abs(v[t>end-1]).max()),z_ohm=[Z[j].real,Z[j].imag],
        db_own_through=(20*np.log10(abs(s[j]))).tolist(),dS_75pct=abs(s[j]-s0[j]).tolist())
    if g['loss']:
        # sigma E^2/2 with E in V/mm and volume in mm^3, divided by Vs^2/(8R).
        available=0.2*dissipation/abs(ph@pulse)**2
        efficiency=available/(1-abs(s[j,0])**2)
        info['block_fraction_of_accepted']=float(efficiency)
        info['block_fraction_of_available']=float(available)
        info['loss_edges']=sum(len(q[0]) for q in probes)
        print('Block loss relative to accepted',efficiency,flush=True)
    (D/(name+'.json')).write_text(json.dumps(info,indent=2)+'\n')
    np.savez_compressed(D/(name+'.npz'),x=x,y=y,z=z,time_ns=t,drive_V=pulse,measured_V=v,
         MHz=freq,S=s,S_short=s0,Z_ohm=Z,above_Ez=E[:above.size].reshape(above.shape),side_Ez=E[above.size:].reshape(side.shape),metal=g['metal'])
if __name__=='__main__':
    cases={'long87':dict(end=22.,length=87),'long87_load':dict(end=22.,length=87,load=True),'loss82':dict(end=22.,load=True,absorption=True),'strap82':dict(thin=True),'gps':dict(drive=1,thin=True),'nominal':{},'strap100':dict(length=100),'reverse':dict(drive=1),'loaded':dict(load=True),
           'finer':dict(refine=True),'far':dict(far=193),'free':dict(can=False),'long':dict(end=22.),'long_reverse':dict(end=22.,drive=1),
           'long100':dict(end=22.,length=100),'long_load':dict(end=22.,load=True),
           'long_fine':dict(end=22.,refine=True),'fine92':dict(end=16.,refine=True,length=92),'long_far':dict(end=22.,far=193),
           'long_free':dict(end=22.,can=False),'long92':dict(end=22.,length=92),
           'long92_load':dict(end=22.,length=92,load=True),'long100_load':dict(end=22.,length=100,load=True)}
    for arg in sys.argv[1:]:solve(arg,**cases[arg])
