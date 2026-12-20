"""Attach the two routed matching networks once, at R402.2 and R501.1.

Trial linear 14.25 ohm source and matched 50 ohm receiver. Sweep the LoRa
carriers only. No simulation of PA-generated noise, filtering inside the SiP,
off-state protection or additional direct coupling in the circuit sections.
"""
from copy import deepcopy
import csv
import json
import sys
import numpy as np
from run import HERE, rev, FREQ

sys.path.insert(0, str(HERE.parent/'ac-b'))
from network import network  # noqa: E402

REPORT = json.loads((HERE/'layout.json').read_text())
assert REPORT['board_sha256']==rev.meta['board_sha256']
assert set(REPORT['confirmed_ac_b_fields'])=={'parts','nets','stack','gnss_cut'}
DATA = json.loads((HERE.parent/'ac-b/layout.json').read_text())
F = FREQ[FREQ<=928]


def circuit(branch, mode, parasitic):
    data = deepcopy(DATA)
    if branch=='GNSS':
        # Replace everything on the antenna side by the FDTD port. Its C502
        # branch and R501 antenna-side land are already present in the fields.
        feed = data['nets']['L1FEED']
        data['gnss_cut'] = feed['pins']['R501.1'][0]
        feed['pins'] = {'R501.1':[data['gnss_cut']]}
        feed['segments'] = []
    def test(load):
        return network(data,branch,F,mode=mode,wire=branch=='TX',load=load,
                       mask_er=3.8,trace_mask=.01524,substrate_mask=.03048,
                       gap=.1605,parasitic=parasitic,return_nh=.25 if parasitic else 0.)
    # Reconstruct the reciprocal two-port from two loaded unit-current runs.
    z50,v50 = test(50.)
    _,v100 = test(100.)
    z22 = 100*(v100-v50)/(2*v50-v100)
    z21 = v50*(z22+50)/50
    z11 = z50+z21**2/(z22+50)
    z = np.array([[z11,z21],[z21,z22]]).transpose(2,0,1)
    root = np.diag(1/np.sqrt([14.25 if branch=='TX' else 50.,50.]))
    norm = root @ z @ root
    eye = np.eye(2)
    s = np.linalg.solve(norm+eye,norm-eye)
    # An unused complex load checks all reconstructed Z elements.
    load = 44-19j
    zout,vout = test(load)
    assert np.max(abs(zout-(z11-z21**2/(z22+load)))) < 1e-6
    assert np.max(abs(vout-z21*load/(z22+load))) < 1e-6
    assert np.max(np.linalg.svd(s,compute_uv=False))<1+1e-7
    if not parasitic:
        assert np.max(abs(s.conj().transpose(0,2,1)@s-eye)) < 1e-6
    return s


def link(tx,gnss,launch):
    # b = new forward wave + reflected wave at each interface (incident on launch)
    reflection = np.zeros_like(launch)
    reflection[:,0,0] = tx[:,1,1]
    reflection[:,1,1] = gnss[:,1,1]
    drive = np.zeros((len(F),2,1),complex)
    drive[:,0,0] = tx[:,1,0]
    b = np.linalg.solve(np.eye(2)-reflection@launch,drive)
    a = launch@b
    rx = gnss[:,0,1]*a[:,1,0]
    refl = tx[:,0,0]+tx[:,0,1]*a[:,0,0]
    assert np.max(abs(rx)**2+abs(refl)**2)<1+1e-6
    return 20*np.log10(abs(rx))


def main():
    m = np.stack([np.load(HERE/'records'/f'air{i}.npz')['S'][:len(F)]
                  for i in range(1,4)],axis=2)
    rows = []
    for mode in ('centres','edges'):
        for parasitic in (False,True):
            tx,gnss = [circuit(branch,mode,parasitic) for branch in ('TX','GNSS')]
            for name,g in [('matched',0),('open',1),('short',-1),('plus_j',1j),('minus_j',-1j)]:
                launch = m[:,:2,:2]+m[:,:2,2:3]*m[:,2:3,:2]*(g/(1-m[:,2:,2:]*g))
                gain = link(tx,gnss,launch)
                rows.extend(zip([mode]*len(F),[parasitic]*len(F),[name]*len(F),F,gain))
    with (HERE/'cascade.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['pads','trial_parasitics','test_gap','MHz','available_to_load_dB'])
        writer.writerows(rows)
    for key in ('matched','open','short','plus_j','minus_j'):
        values=[g for _,_,k,_,g in rows if k==key]
        print(key,min(values),max(values))


if __name__=='__main__':
    main()
