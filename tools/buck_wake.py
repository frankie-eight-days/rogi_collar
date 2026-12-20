"""Rev C. Run a power-conserving averaged stage and a passive output-network AC sweep.
Requires ngspice, NumPy and Matplotlib. No proprietary macromodel. See docs/power-c/README.md.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import product
import csv, json, math, subprocess
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/power-c'
RPATH=.10
def check():
    pins=json.loads((ROOT/'hardware/collar/verification/connectivity.json').read_text())
    for j in ['U202.10 C202.1 BT201.1 U202.1','U202.6 C203.1 C603.1 U204.1',
              'U202.8 U202.11 U202.2 U202.3 C203.2 C603.2 R205.2 R206.2',
              'U202.9 L201.1','U202.7 L201.2','U202.4 R205.1','U202.5 R206.1']:
        assert any(set(j.split())<=set(a) for a in pins.values()),j
    with (ROOT/'docs/collar-bom.csv').open() as f:
        bom={ref:row['lcsc_code'] for row in csv.DictReader(f) for ref in row['references'].split()}
    assert [bom[k] for k in 'U202 L201 R205 R206 C202 C203 C603'.split()]==[
        'C1518762','C337893','C25124','C122547','C2762594','C2762594','C19702']

def solve(d,src):
    (d/'run.cir').write_text(src)
    (d/'data').unlink(missing_ok=True)
    r=subprocess.run(['ngspice','-b','run.cir'],cwd=d,capture_output=True,text=True)
    if r.returncode or 'aborted' in r.stderr or not (d/'data').exists():
        raise ValueError(r.stderr+r.stdout[-400:])
    a=np.loadtxt(d/'data')
    assert np.isfinite(a).all()
    return a

def transient(v,r,eta,lag,radio,limit,co):
    # A hypothetical closed-loop response, NOT a fit to TI silicon.
    # The same delivered current is used for input and output power.
    idle_pin=.015/eta
    vin0=.5*(v+math.sqrt(v*v-4*(r+RPATH)*idle_pin))
    return f'''Rev C GNSS enable. Lag in us, current in A.
.param tau={lag}u cap={co}u efficiency={eta} ilim={limit}m
Vcell oc 0 {v}
Rcell oc cell {r}
Rseries cell vin {RPATH}
C202 vin 0 6.62u
Brequest demand 0 V=max(0,min(.25,i(Vsense)+(3-v(sys))*cap/tau))
Rresponse demand ctrl 1k
Cresponse ctrl 0 {{tau/1000}}
Binput vin 0 I=min(ilim,max(0,v(ctrl))*max(v(sys),.5)/max(v(vin),1)/efficiency)
Boutput 0 sys I=min(max(0,v(ctrl)),ilim*efficiency*max(v(vin),1)/max(v(sys),.5))
Cout sys 0 {{cap}}
Vsense sys bus 0
Ihost bus 0 5m
Ven ramp 0 PWL(0 0 .60m 0 1.85m 3)
Bswitch bus gps I=max(0,min(.30,min((v(bus)-v(gps))/.25,(v(ramp)-v(gps))/.02)))
Cgps gps 0 1.1u
Rbleed gps 0 100meg
Igps gps 0 PWL(0 0 2.05m 0 2.051m 67m 12.051m 67m 12.052m 28m)
Iradio bus 0 PWL(0 0 2.05m 0 2.051m {radio}m 12.051m {radio}m 12.052m 0)
.ic v(vin)={vin0} v(ctrl)=.005 v(sys)=3 v(gps)=0
.options method=gear maxord=1 reltol=.00005
.control
set wr_singlescale
tran 1u 13m 0 1u uic
wrdata data v(cell) v(vin) v(sys) v(gps) i(Vcell)
quit
.endc
.end
'''

def ac(l):
    return f'''Passive V_SYS driving-point screen. Current injection 1 A.
Itest 0 sys DC 0 AC 1
Rleak sys 0 1G
R203esr sys a 12m
L203esl a b .65n
C203 b 0 9.21u
R603esr sys c 28m
L603esl c d {l}n
C603 d 0 4.39u
.control
set wr_singlescale
ac dec 80 1k 100meg
wrdata data mag(v(sys)) ph(v(sys))
quit
.endc
.end
'''

def sweep(d):
    rows=[];traces={}; curves=[]
    for l in (1,3,8):
        a=solve(d,ac(l))
        assert a.shape==(401,3)
        curves.append(a)
    np.savetxt(OUT/'passive-ac.csv',np.c_[curves[0][:,0],*[a[:,1:] for a in curves]],
               delimiter=',',header='Hz,'+','.join(f'ohm_{l}nH,phase_rad_{l}nH' for l in (1,3,8)),comments='',fmt='%.8g')
    (OUT/'passive.cir').write_text(ac(3))
    for v,r,eta,lag,radio in product([3.,3.2,3.4,3.7,4.2],[.5,2,4],[.8,.9],[2,10,40],[0,45.5]):
        for limit,co in ([(100,13.60),(100,9.21),(50,13.60)] if not radio else [(100,13.60)]):
            src=transient(v,r,eta,lag,radio,limit,co)
            a=solve(d,src)
            t,cell,vin,sys,gps,ib=a.T
            assert t[-1]>=.01299
            ib=-ib*1000; pulse=(t>=.002051)&(t<=.012051)
            assert max(ib)<=limit+.05 and min(sys[t<.00205])>2.94 and min(vin)>2.5, (v,r,eta,lag,limit,max(ib),min(sys[t<.00205]))
            plateau=(t>=.011)&(t<.012)
            load=.072+radio/1000
            power=3*load/eta
            disc=v**2-4*(r+RPATH)*power
            i=2*power/(v+math.sqrt(disc)) if disc>0 else float('nan')
            cell_required=v-r*i
            sustain=min(i,limit/1000)
            output=eta*(v-(r+RPATH)*sustain)*sustain/load
            # Cross-check SPICE with the independently solved high-voltage branch.
            assert abs(np.mean(sys[plateau])-output)<.002,(v,r,limit,output,np.mean(sys[plateau]))
            row=dict(ocv_V=v,r_ohm=r,eta=eta,response_us=lag,tx_mA=radio,limit_mA=limit,effective_uF=co,
                required_mA=i*1000,required_cell_V=cell_required,cell_min_V=min(cell),vin_min_V=min(vin),
                cell_peak_mA=max(ib),cell_plateau_mA=np.mean(ib[plateau]),cell_plateau_V=np.mean(cell[plateau]),
                sys_ramp_min_V=min(sys[t<.00205]),sys_min_V=min(sys[pulse]),sys_max_V=max(sys),gps_min_V=min(gps[pulse]),
                gps_plateau_V=np.mean(gps[plateau]),sys_plateau_V=np.mean(sys[plateau]),
                below_2V70_us=np.diff(t)[(gps[:-1]<2.7)&pulse[:-1]].sum()*1e6)
            rows.append({k:round(float(vv),6) for k,vv in row.items()})
            if lag==10 and eta==.9 and co==13.60 and limit==100 and (v,r,radio) in [(3,4,0),(3.7,2,0),(3.2,4,45.5)]:
                key=f'{v:g}V_{r:g}ohm_{radio:g}mA_TX'
                traces[key]=a
                if v==3:(OUT/'weak-cell.cir').write_text(src)
    with (OUT/'wake.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n'); w.writeheader(); w.writerows(rows)
    with (OUT/'traces.csv').open('w') as f:
        f.write('case,t_ms,cell_V,input_V,sys_V,gnss_V,cell_mA\n')
        for key,a in traces.items():
            for t,cell,vin,sys,gps,ib in a[(a[:,0]>.00192)&(a[:,0]<.00244)]:
                f.write(key+','+','.join(f'{x:.7g}' for x in [t*1e3,cell,vin,sys,gps,-ib*1e3])+'\n')
    print(len(rows),'transient cases and',len(curves),'AC sweeps')
    return rows,traces,curves

if __name__=='__main__':
    check()
    with TemporaryDirectory() as work:
        rows,traces,curves=sweep(Path(work))
