"""Recompute the comparisons from immutable A and refreshed B extraction snapshots."""
from copy import deepcopy
from itertools import product
import csv
import json
import sys
import numpy as np
from network import HERE, OLD, CENTER, network, mismatch, gain
from trials import CASES, F_TUNE, JLC, values
from section import section
from scipy.constants import c
sys.path.append(str(HERE.parent/'revb'))
from provenance import validate_run

FREQ=np.arange(902.,928.01,.25)
CORNERS={
    'TX':{'L401':.1,'L402':.1,'L403':.182,'L406':.94,'C401':.05,'C402':.1,'C403':.05,'C404':1.36,
          'C405':.05,'C406':1.36,'C409':4700.,'C410':1.36},
    'RX':{'L405':.2,'C411':.05,'C412':.05,'C406':1.36}}
EXTRA={'gap_160':dict(gap=.16),'thin':dict(height=.08946),'thick':dict(height=.10934),
       'etch_minus':dict(etch=-.015),'etch_plus':dict(etch=.015)}
HARMONICS=np.concatenate([FREQ*i for i in [1,2,3]])


def write(path,header,rows):
    with (HERE/path).open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(header.split())
        for row in rows:
            writer.writerow([f'{x:.9g}' if isinstance(x,(np.floating,float)) else x for x in row])


def comparisons(data):
    before=deepcopy(data)
    before['parts']=OLD['parts']
    return {'A_archived':(OLD,{}),'A_on_JLC':(OLD,JLC),'B_old_parts':(before,JLC),'B':(data,JLC)}


def comparison(data):
    detail,metrics=[],[]
    for name,(board,stack) in comparisons(data).items():
        for port in ['TX','RX','GNSS']:
            f = HARMONICS if port=='TX' else FREQ if port=='RX' else np.unique(np.r_[np.arange(1559.,1606.1,.5),1575.42])
            for case,options in {**CASES,**(EXTRA if name=='B' else {})}.items():
                spec={**stack,**options}
                z,v = network(board,port,f,**spec)
                g=mismatch(port,z)
                gt=gain(z,v)
                assert np.all(np.isfinite(g)) and g.max()<=1.000001
                if port=='TX' and not spec.get('parasitic'):
                    # Lossless network input power must leave through the load.
                    assert np.max(np.abs(z.real-abs(v)**2/50))<1.e-5
                i=np.flatnonzero(f==CENTER[port])[0]
                for harmonic in range(1,4 if port=='TX' else 2):
                    take = (f>=902*harmonic)&(f<=928*harmonic) if port!='GNSS' else np.ones(len(f),bool)
                    for fr,zin,err,transfer in zip(f[take],z[take],g[take],gt[take]):
                        if case in ('centres','edges','loaded','stress'):
                            detail.append([name,port,case,harmonic,fr,zin.real,zin.imag,
                                           err if harmonic==1 else '',transfer if port=='TX' else ''])
                    metrics.append([name,port,case,harmonic,z[i].real if harmonic==1 else '',
                                    z[i].imag if harmonic==1 else '',g[i] if harmonic==1 else '',
                                    g[take].max() if harmonic==1 else '',gt[take].max() if port=='TX' else ''])
    write('sweeps.csv','revision port case harmonic MHz R_ohm X_ohm error transducer_dB',detail)
    write('metrics.csv','revision port case harmonic center_R center_X center_error max_error max_transducer_dB',metrics)


def tolerances(data):
    corners,individual=[],[]
    for rev,(board,stack) in comparisons(data).items():
        if rev not in ('B_old_parts','B'):
            continue
        for port,limits in CORNERS.items():
            names=list(limits)
            parts=values(board,names)
            deviations=np.array(list(limits.values()))
            if port=='RX' and rev=='B_old_parts':
                deviations[0]=.22
            choices=np.array(list(product([-1.,1.],repeat=len(parts))))
            groups=parts+choices*deviations
            one=np.vstack([parts+np.eye(len(parts))*deviations,parts-np.eye(len(parts))*deviations])
            freq=F_TUNE if port=='TX' else F_TUNE[:3]
            for case in ['centres','edges','loaded','stress']:
                spec={**stack,**CASES[case]}
                fn=network(board,port,freq,names,**spec)
                z0,v0=network(board,port,freq,**spec)
                # Check every limiting update against a full, non-reduced solve.
                for i in [0,-1]:
                    verify=network(board,port,freq,scale=dict(zip(names,groups[i]/parts)),**spec)
                    assert np.max(np.abs(np.array(fn(groups[i]))[:,0,:]-np.array(verify)))<1.e-6
                assert np.max(np.abs(np.array(fn(parts))[:,0,:]-np.array([z0,v0])))<1.e-6
                z,v=fn(one)
                for k,ref in enumerate(names*2):
                    individual.append([rev,port,case,ref,parts[k%len(parts)],one[k,k%len(parts)],
                                       mismatch(port,z[k,:3]).max(),abs(z[k,1]-z0[1])])
                blocks=[fn(chunk) for chunk in np.array_split(groups,max(1,len(groups)//128))]
                z,v=(np.vstack(col) for col in zip(*blocks))
                worst=mismatch(port,z[:,:3]).max(axis=1)
                assert np.max(worst)<1.
                score=worst.argmax()
                gt=gain(z,v)
                extreme=' '.join(f'{r}={u:g}' for r,u in zip(names,groups[score]))
                corners.append([rev,port,case,len(groups),mismatch(port,z0[:3]).max(),worst.min(),worst.max(),
                                gt[:,3:6].max() if port=='TX' else '',gt[:,6:].max() if port=='TX' else '',extreme])
    write('corners.csv','revision port case count nominal_max_error min_of_max_error max_of_max_error H2_max_dB H3_max_dB worst_error_corner_pF_nH',corners)
    write('perturbations.csv','revision port case ref nominal_pF_nH trial_pF_nH max_error delta_Z_915_abs_ohm',individual)


def sections():
    rows=[]
    for width in [.14,.15,.16,.17,.22,.23]:
        for gap in [None,.16,.20]:
            for t,shrink in [(.035,0.),(.04064,.00889)]:
                for step in [.006,.003]:
                    z,e=section(width-shrink,.0994,4.1,t,.01524,3.8,gap=gap,substrate_mask=.03048,step=step)
                    rows.append([width,gap or 'open',t,shrink,step,z,e])
    write('sections.csv','width_mm gap_mm height_Cu_mm mean_width_reduction_mm mesh_mm Z0_ohm eps_eff',rows)


def validate_feed_cut(data):
    """Compare the intact 50 Ω fixture with an analytical replacement at R402.2."""
    st=data['stack']
    z0,eps=section(.15,JLC['height'],JLC['er'],st['copper'],JLC['trace_mask'],
                   JLC['mask_er'],substrate_mask=JLC['substrate_mask'])
    k=2*np.pi*FREQ*1.e6*np.sqrt(eps)*.001/c
    # The two ANTB arms are a 50 ohm terminated line and the open C408 stub.
    # These independent dimensions are specific to the Rev B export.
    for mode,through,stub in [('centres',1.73+.03*np.sqrt(2),1.13+.07*np.sqrt(2)),
                              ('edges',.69,.67)]:
        t=1j*np.tan(k*through)
        transformed=z0*(50+z0*t)/(z0+50*t)
        load=1/(1/transformed+1j*np.tan(k*stub)/z0)
        for port in ('TX','RX'):
            intact=network(data,port,FREQ,mode=mode,**JLC)[0]
            cut=network(data,port,FREQ,mode=mode,**JLC,wire=True,load=load)[0]
            assert np.max(abs(intact-cut))<1.e-6


def wire(data,include_100=False):
    cases=[]
    lengths=[82,87,92]
    if include_100:
        lengths.append(100)
    for length in lengths:
        for suffix in ['','_load']:
            name='long'+('' if length==82 else str(length))+suffix
            path=HERE.parent/'revb'/(name+'.json')
            run=json.loads(path.read_text())
            validate_run(run['board_sha256'],data['board_sha256'])
            assert run['port']==0 and run['f0_MHz']==915. and run['time_ns']==22.
            assert run['options'].get('length',82)==length
            assert bool(run['options'].get('load',False))==bool(suffix)
            with np.load(path.with_suffix('.npz'),allow_pickle=False) as archive:
                freq=archive['MHz']
                take=(freq>=902)&(freq<=928)
                freqs=freq[take]
                zload=archive['Z_ohm'][take]
                s11=archive['S'][take,0]
                short=archive['S_short'][take,0]
                zshort=50*(1+short)/(1-short)
                assert np.max(abs((zload-50)/(zload+50)-s11))<1.e-6
                assert np.all(zload.real>0) and all(f in freqs for f in [902,915,928])
                assert abs(complex(*run['z_ohm'])-zload[freqs==915][0])<1.e-5
            for port in ['TX','RX']:
                for case in ['centres','edges','loaded','stress']:
                    z=network(data,port,freqs,**JLC,**CASES[case],wire=True,load=zload)[0]
                    z75=network(data,port,freqs,**JLC,**CASES[case],wire=True,load=zshort)[0]
                    for f,ZL,Zin,Z75,delta,L75 in zip(freqs,zload,z,z75,abs(short-s11),zshort):
                        cases.append([name,length,int(bool(suffix)),port,case,f,ZL.real,ZL.imag,Zin.real,Zin.imag,
                                      mismatch(port,Zin),delta,mismatch(port,Z75),L75.real,L75.imag])
    write('wire.csv','run mm loading port case MHz feed_R feed_X pin_R pin_X error S11_change_75pct error_75pct feed_R_75pct feed_X_75pct',cases)


if __name__=='__main__':
    import sys
    data=json.loads((HERE/'layout.json').read_text())
    validate_feed_cut(data)
    comparison(data)
    tolerances(data)
    sections()
    if '--wire' in sys.argv:
        wire(data,include_100='--include-100' in sys.argv)
