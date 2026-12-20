"""Independent 2D line checks and return charge on the first inner plane."""
import csv
import json
from pathlib import Path
import sys

import numpy as np
from scipy.constants import c, epsilon_0

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / p) for p in ('ac-b','stack-b')]
from section import section  # noqa: E402
from femcheck import solve  # noqa: E402


def calculate():
    geometry = json.loads((HERE/'layout.json').read_text())
    stack = geometry['stack']
    gap = round(geometry['sections']['gnss']['gaps_mm'][0],5)
    width, = geometry['signal']['L1IN']['widths_mm']
    assert gap==.1605 and width==.15
    assert all(np.allclose(line['gaps_mm'],gap) for line in geometry['sections'].values())
    for w,g in ((width,gap),(width,.3),(width,None),(.75,None)):
        for hfac,pitch,extent in [(1,.003,32),(1,.0015,32),(1,.003,64)]+(
                [(.9,.003,32),(1.1,.003,32)] if g==gap else []):
            h = stack['height']*hfac
            args = dict(width=w,height=h,er=stack['er'],copper=stack['copper'],
                        mask=stack['mask'],mask_er=3.8,gap=g,step=pitch,
                        extent=extent,substrate_mask=.03048)
            z,ee = section(**args)
            x,y,v = section(**args,field=True)
            # For 1 V, integrate normal electric displacement at y=0.
            charge = np.diff(x)*(v[1,1:]+v[1,:-1])*epsilon_0*stack['er']/y[1]
            total = np.sqrt(ee)/(c*z)
            ratio = charge.sum()/total
            assert (0 < ratio <= 1+1.e-8) and (g is not None or abs(1-ratio)<1e-6)
            zetch, _ = solve(w,g,pitch,extent,height=h)
            yield [w,g,h,pitch,extent,z,zetch,ee,ratio,
                   np.interp(.90*charge.sum(), np.cumsum(charge), x[1:])]


if __name__=='__main__':
    rows = list(calculate())
    with (HERE/'line.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['width_mm','gap_mm','height_mm','step_mm','extent_h',
                         'foil_ohm','etch_ohm','foil_eeff','foil_In1_charge_fraction',
                         'foil_In1_90pct_halfwidth_mm'])
        writer.writerows(rows)
    print(*rows,sep='\n')
