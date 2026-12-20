"""Archive compact waveforms and full complex spectra, then check the archive.

Usage: archive.py --pack DIR for new solves, archive.py to check saved records.
The legacy empty-footprint reverse run is produced by the unchanged two-port
path in em/revc/simulate.py. Use empty2.npz as its input filename.
"""
import argparse
import csv
import json
from pathlib import Path
import numpy as np

from run import HERE, FREQ, VIA, rev, prepare
from scipy.ndimage import label

JOBS = ['air1','air2','air3','fine1','far1','case1','worn1','nocell1','cut1',
        'infill1','stitches1','raw1','raw2','raw3','rawfine1']
OUT = HERE/'records'
DIGEST = rev.meta['board_sha256']


def decimate(data):
    # Same boxcar and time origin for source, reflected and transmitted waves.
    # Retain 32 full-resolution phasor bins alongside these smaller traces.
    return data[:len(data)//32*32].reshape((-1,32)+data.shape[1:]).mean(axis=1)


def pack(folder, job):
    OUT.mkdir(exist_ok=True)
    a = np.load(folder/(job+'.npz'))
    record = {k:a[k] for k in ('S','short','via','via_short','metadata','MHz','x','y','z','metal')}
    meta = json.loads(str(record['metadata']))
    assert meta['case']+str(meta['drive'])==job
    for key in ('voltage','pulse'):
        record[key] = decimate(a[key].astype(float)).astype('<f4')
    np.savez_compressed(OUT/(job+'.npz'),**record)


def pack_empty(folder):
    OUT.mkdir(exist_ok=True)
    arr = np.load(folder/'empty2.npz')
    info = json.loads((folder/'empty2.json').read_text())
    assert info['board_sha256']==DIGEST and info['port']==1 and info['options']==dict(length=92)
    assert info['time_ns']==22
    np.savez_compressed(OUT/'empty2.npz', reverses=arr['S'], MHz=arr['MHz'],
                        voltage=decimate(arr['measured_V']).astype('<f4'),
                        pulse=decimate(arr['drive_V']).astype('<f4'),sha256=DIGEST)


def db(z):
    return 20*np.log10(np.abs(z))


def verify(geometry=False):
    rec = {j:np.load(OUT/(j+'.npz')) for j in JOBS}
    checks = {}
    waves, vias, summary = [], [], []
    for job,a in rec.items():
        meta = json.loads(str(a['metadata']))
        drive = int(job[-1])-1
        assert meta['case']+str(drive+1)==job and meta['drive']==drive+1
        assert meta['board_sha256']==DIGEST and meta['duration_ns']==22
        assert tuple(meta['mesh'])==tuple(len(a[k]) for k in 'xyz')
        assert np.array_equal(FREQ,a['MHz']) and np.isfinite(a['S']).all()
        case = meta['case']
        if drive:
            first = rec[case+'1']
            assert all(np.array_equal(a[k],first[k]) for k in ('x','y','z','metal','pulse'))
            assert meta['bridge']==json.loads(str(first['metadata']))['bridge']
        elif geometry:
            g = prepare(case)
            assert all(np.array_equal(a[k],v) for k,v in zip('xyz',g['grid']))
            assert np.array_equal(a['metal'],g['metal'])
            assert np.array_equal(meta['bridge'],g['bridge'])
            assert meta['edits']==json.loads(json.dumps(g['edits']))
            assert meta['steps']==round(meta['duration_ns']*rev.C/g['dt'])
            del g
        islands = [label(a['metal'][0]==k)[1] for k in (2,3)]
        assert islands[0]==1 and (islands[1]==1 or case.startswith('raw'))
        meta['launch_components']=islands
        t = (np.arange(len(a['pulse']))+.5)*meta['dt_ps']*32/1000
        wave = rev.kernel(t,FREQ)
        s = 2*(wave@a['voltage'])/(wave@a['pulse'])[:,None]
        s[:,drive] -= 1
        delta = float(np.max(abs(s-a['S'])))
        assert delta<1e-5, (job,delta)
        meta.update(max_dS_replay=delta, max_dS_75pct=float(abs(a['S']-a['short']).max()),
                    domain_mm=[[float(a[k][0]),float(a[k][-1])] for k in 'xyz'])
        checks[job] = meta
        for n,f in enumerate(FREQ):
            sig = a['S'][n]
            ii = sig[drive]
            z = 50*(1+ii)/(1-ii)
            waves.append([job,f,drive+1,*[v for value in sig for v in (value.real,value.imag)]])
            if f not in (902,915,928,1575.42):
                continue
            summary.append([job,f,z.real,z.imag,*db(sig),*abs(sig-a['short'][n]),
                            *db(a['short'][n])])
            for i,xy in enumerate(VIA):
                if job=='stitches1' and i==0:
                    continue  # the removed barrel segment is now dielectric
                r = a['via'][n,i]/(1-ii)
                vias.append([job,f,*xy,abs(r),np.angle(r,deg=True),
                             abs(a['via_short'][n,i]/(1-a['short'][n,drive])-r)])
    diag = {}
    def validate(mat):
        residual = float(abs(mat-mat.swapaxes(1,2)).max())
        norm = float(np.linalg.svd(mat,compute_uv=False).max())
        assert norm<=1.0001 and residual<1e-5, (residual,norm)
        return dict(max_complex_reciprocity_error=residual,max_singular_value=norm)
    for name in ('air','raw'):
        mat = np.stack([rec[name+str(i)]['S'] for i in (1,2,3)],axis=2)
        diag[name]=validate(mat)
    old = np.load(HERE.parent/'revc/long92.npz')
    rev2 = np.load(OUT/'empty2.npz')
    assert str(rev2['sha256'])==DIGEST and np.array_equal(rev2['MHz'],old['MHz'])
    s2 = np.stack((old['S'],rev2['reverses'][:,::-1]),axis=2)
    diag['empty'] = validate(s2)
    t = decimate(old['time_ns'])
    reverse = rev.spectrum(t,rev2['pulse'],rev2['voltage'],old['MHz'])
    diag['empty']['max_dS_replay']=float(abs(reverse-rev2['reverses']).max())
    assert diag['empty']['max_dS_replay']<1e-5
    diag['empty']['checkpoints'] = {str(f):[float(v) for v in db(s2[n,:,0])]
                                    for n,f in enumerate(old['MHz']) if f in (902,915,928,1575.42)}
    # Eliminate the *test gap* for hypothetical loads, retaining the bridge.
    # Positive feedback here is the wave reflected from the load, not an LNA.
    mat = np.stack([rec['air'+str(i)]['S'] for i in (1,2,3)],axis=2)
    sweep = []
    for freq,m in zip(FREQ,mat):
        def reduce(gamma):
            return m[:2,:2]+np.outer(m[:2,2],m[2,:2])*gamma/(1-m[2,2]*gamma)
        assert np.array_equal(reduce(0),m[:2,:2])
        cases = [reduce(g) for g in np.exp(1j*np.deg2rad(np.arange(360)))]
        assert np.linalg.svd(np.array(cases),compute_uv=False).max()<1.0001
        transfer = db(np.array(cases)[:,1,0])
        sweep.append([freq,db(m[1,0]),transfer[0],transfer[180],transfer.min(),transfer.max(),
                      int(transfer.argmin()),int(transfer.argmax())])
    def write(name,header,rows):
        with (HERE/name).open('w',newline='') as f:
            writer=csv.writer(f,lineterminator='\n')
            writer.writerow(header.split())
            for row in rows:
                writer.writerow([f'{v:.10g}' if isinstance(v,float) else v for v in row])
    write('waves.csv','job MHz drive S1_re S1_im S2_re S2_im S3_re S3_im',waves)
    write('results.csv','job MHz R_ohm X_ohm P1_dB P2_dB P3_dB dS1 dS2 dS3 P1short_dB P2short_dB P3short_dB',summary)
    write('via.csv','job MHz x_mm y_mm magnitude_over_input angle_deg dRatio_75pct',vias)
    write('gap.csv','MHz matched_dB open_dB short_dB min_dB max_dB min_angle_deg max_angle_deg',sweep)
    (HERE/'checks.json').write_text(json.dumps(dict(matrices=diag,jobs=checks),indent=2)+'\n')
    print(json.dumps(diag,indent=2))
    for r in summary:
        if r[1] in (915,1575.42):
            print(r[0],r[1],np.round(r[2:7],3),np.round(r[7:10],6))


if __name__=='__main__':
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--pack',type=Path)
    arg.add_argument('--geometry',action='store_true',help='also rebuild the grids and copper masks')
    args = arg.parse_args()
    if args.pack:
        for job in JOBS:
            pack(args.pack,job)
        pack_empty(args.pack)
    verify(args.geometry)
