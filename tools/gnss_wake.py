"""Rogi Rev B. Bounded examples for GNSS switch-on, sustained load and recovery.
Needs ngspice, matplotlib and numpy. No hardware I/O. See docs/gnss-wake.md.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import math, json, csv, subprocess
import numpy as np
from power_rev_b import DOCS, OPERATING, R_PASS, C_GPS
def wake(work,volts,ohms,load,radio,rise,phase,save):
    # U202 is already enabled and the host is powered. Apply EN to U204 at t=0.
    # Ramp the switch's open-circuit target after an illustrative delay. Both
    # current paths withdraw charge from the upstream capacitors explicitly.
    start=.60
    end=start+rise
    edge=end+(.20 if phase=='late' else -rise*.10)
    stop=edge+10
    setup=end-.03
    measures=max(end+.05,edge)
    transient='' if not save else f'''
.control
run
set wr_singlescale
set wr_vecnames
wrdata {work}/wave.dat v(cell) v(vin) v(sys) v(gps) i(Vsource)
quit
.endc'''
    # Single 1 us load edge after a no-load precharge. No radio load until then.
    circuit=f'''Rev B GNSS enable sensitivity
Vsource raw 0 {volts}
Rcell raw cell {ohms}
Rpath cell vin .10
C202 vin 0 1u
Bldo vin sys I=max(0,min(.300,min((v(vin)-v(sys))/{R_PASS},(3-v(sys))/.02)))
Csys sys 0 18u
Ihost sys 0 5m
Vref target 0 PWL(0 0 {start}m 0 {end}m 3)
Bswitch sys gps I=max(0,min(.30,min((v(sys)-v(gps))/.25,(v(target)-v(gps))/.02)))
Rbleed gps 0 100meg
Cgps gps 0 {C_GPS}u
Igps gps 0 PWL(0 0 {edge}m 0 {edge+.001}m {load}m {stop}m {load}m {stop+.001}m 28m)
Iradio sys 0 PWL(0 0 {edge}m 0 {edge+.001}m {radio}m {stop}m {radio}m {stop+.001}m 0)
.ic v(vin)={volts-(ohms+.1)*.005} v(sys)={min(2.9999,volts-(ohms+.1+R_PASS)*.005)} v(gps)=0
.tran 2u {stop+1.0}m 0 2u uic
.meas tran inputmin MIN v(vin) FROM=0.4m TO={stop}m
.meas tran sysmin MIN v(sys) FROM=0.4m TO={stop}m
.meas tran gpsmin MIN v(gps) FROM={measures}m TO={stop}m
.meas tran cellmin MIN v(cell) FROM=0.4m TO={stop}m
.meas tran peak MIN i(Vsource) FROM=0.4m TO={stop}m
.meas tran chargepeak MIN i(Vsource) FROM=0.4m TO={min(edge,setup)-.01}m
.meas tran prehost MIN v(sys) FROM=0.4m TO={min(edge,setup)-.01}m
.meas tran recovery FIND v(gps) AT={stop+.95}m
{transient}
.end
'''
    # Replays save full waveforms. The low voltage during the initial ramp
    # is intentional and is excluded from post-enable minima.
    if not save:
        import re
        (work/'run.cir').write_text(circuit)
        run=subprocess.run(['ngspice','-b','run.cir'],cwd=work,capture_output=True,text=True,check=True)
        assert not re.search('aborted|failed|fatal',run.stdout+run.stderr,re.I),run.stderr
        r={k:float(x) for k,x in re.findall(r'(?m)^([a-z]+)\s+=\s+([-+0-9.eE]+)',run.stdout)}
    else:
        (work/'trace.cir').write_text(circuit)
        (work/'wave.dat').unlink(missing_ok=True)
        subprocess.run(['ngspice','-b','trace.cir'],cwd=work,capture_output=True,text=True,check=True)
        a=np.loadtxt(work/'wave.dat',skiprows=1)
        assert a[-1,0]>(stop+.99)*.001 and np.all(np.isfinite(a))
        return a
    amps=(5+load+radio)/1000
    dc=min(3-amps*.02,volts-(ohms+.1+R_PASS)*amps)-.25*load/1000
    assert abs(r['gpsmin']-dc)<.0003,(r,dc)
    # Constant-power comparison. The lower-current stable Thevenin solution,
    # no startup or undervoltage behavior is attributed to a switching IC.
    pin=3*amps/.9
    disc=volts**2-4*(ohms+.1)*pin
    assert disc>0
    ib=2*pin/(volts+math.sqrt(disc))
    assert abs(ib*(volts-ib*(ohms+.1))-pin)<1e-9
    return dict(ocv_V=volts,source_ohm=ohms,gnss_mA=load,tx_mA=radio,rise_0_100_ms=rise,load_phase=phase,
                charge_only_cell_peak_mA=round(-1000*r['chargepeak'],4),charge_only_sys_min_V=r['prehost'],
                cell_min_V=r['cellmin'],ldo_in_min_V=r['inputmin'],sys_min_V=r['sysmin'],gps_after_ramp_min_V=r['gpsmin'],
                gps_after_recovery_V=r['recovery'],cell_peak_mA=round(-1000*r['peak'],4),
                gps_below_min=r['gpsmin']<2.7,vin_outside_accuracy_test=r['inputmin']<3.30,
                possible_bor4=r['sysmin']<2.86,possible_protector_uv=r['cellmin']<2.90,
                buck90_input_mA=round(ib*1000,3),buck90_cell_V=round(volts-ib*ohms,5))
def main():
    assert json.loads((DOCS/'power-rev-b-check.json').read_text())['values']==OPERATING
    assert abs(C_GPS-1.1)<1e-8
    rows=[];tagged={}
    with TemporaryDirectory() as tmp:
        for v in (4.2,3.7,3.4,3.2,3.0):
            for r in (.5,2,4):
                for load,tx in [(67,0),(100,0),(67,45.5)]:
                    for rise in (.9,1.25,1.7):
                        for phase in ['early','late']:
                            args=Path(tmp),v,r,load,tx,rise,phase
                            row=wake(*args,False)
                            rows.append(row)
                            if rise==1.25 and phase=='late' and load==67 and not tx and (v,r) in ((3.7,2),(3.,2),(3.,4)):
                                a=wake(*args,True)
                                t=a[:,0]*1000
                                assert abs(a[(t>2.05)&(t<12.05),4].min()-row['gps_after_ramp_min_V'])<.0002
                                tagged[v,r]=a
                                print(row,flush=True)
    assert len(rows)==270
    assert sum(r['gps_below_min'] for r in rows)==36
    assert all(r['ldo_in_min_V']>1.55 for r in rows)
    # Archive samples at the actual adaptive solver times, including the enable
    # ramp and recovery. Vsource uses the negative of discharge current.
    with (DOCS/'gnss-wake-traces.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['ocv_V','source_ohm','time_ms','cell_V','ldo_in_V','sys_V','gnss_V','source_mA'])
        for (v,r),m in tagged.items():
            for t,cell,vin,sys,gps,current in m:
                w.writerow([v,r,round(t*1000,10),cell,vin,sys,gps,round(-current*1000,7)])
    with (DOCS/'gnss-wake.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader();w.writerows(rows)
    plot(tagged)
def plot(data):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    ink='#143044';grey='#496375'; red='#bb4523';teal='#047c74';blue='#226ab0'
    plt.rcParams.update({'font.size':10,'text.color':ink,'axes.labelcolor':grey,'xtick.color':grey,'ytick.color':grey,
                        'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#bfcbcf'})
    fig=plt.figure(figsize=(12,6.5),facecolor='white')
    fig.text(.066,.93,'ROGI   /   REV B       •       POWER INTEGRITY',color=teal,weight='bold',size=10)
    fig.text(.066,.86,'Can the GPS rail hold 2.70 V after switch-on?',size=21,weight='bold')
    fig.text(.066,.81,'ngspice   /   5 mA host, 67 mA receiver, radio quiet. The receiver load starts after the simulated soft ramp.',color=grey,size=11)
    a,b=fig.subplots(1,2,gridspec_kw={'width_ratios':[1,1.2]})
    fig.subplots_adjust(left=.07,right=.964,bottom=.24,top=.68,wspace=.27)
    for ax in (a,b):
        ax.grid(axis='y',color='#e2e9ec');ax.set_axisbelow(True)
        ax.axhline(2.7,color=red,ls='--',lw=1);ax.set_xlabel('Time after enable (ms)')
    a.set_title('Switch-on and receiver load',loc='left',pad=14,weight='bold',color=ink)
    a.set(xlim=(0,3.3),ylim=(0,3.25),ylabel='Receiver supply (V)')
    for (v,r),m in data.items():
        col=teal if v>3 else (blue if r==2 else red)
        a.plot(m[:,0]*1000,m[:,4],lw=2,c=col,label=f'{v:.1f} V, {r} Ω')
    a.axvline(2.05,ls=':',c=grey);a.text(2.12,1.02,'Receiver\nload begins',color=grey)
    a.legend(loc='upper left',bbox_to_anchor=(-.04,-.225),frameon=False,ncol=3,fontsize=9)
    b.set_title('Where the voltage goes  /  3.0 V, 4 Ω',loc='left',pad=14,weight='bold',color=ink)
    b.set(xlim=(1.97,2.68),ylim=(2.62,3.03),ylabel='Voltage (V)')
    b.axhspan(2.62,2.70,color='#fdf2ec')
    m=data[3.,4]
    for i,name,col,off in [(2,'LDO input',grey,.018),(3,'System',blue,.002),(4,'GPS',red,-.017)]:
        b.plot(m[:,0]*1000,m[:,i],lw=2,c=col)
        val=m[(m[:,0]>.00205)&(m[:,0]<.01205),i].min()
        b.text(2.38,val+off,f'{name}   {val:.3f} V',va='center',color=col,weight='bold',bbox=dict(fc='white',ec='none',pad=.6))
    b.text(2.22,2.945,'GPS minimum  2.70 V',color=red)
    b.annotate('',xy=(2.30,2.70),xytext=(2.30,2.93),arrowprops=dict(arrowstyle='->',color=red))
    fig.text(.066,.042,'Behavioral supply model. Startup current, source resistance and regulator dynamics need measurement. The initial ramp is intentional.',size=9,color=grey)
    fig.savefig(DOCS/'gnss-wake.png',dpi=180)
if __name__=='__main__':main()
