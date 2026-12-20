"""Compare two air runs against original passive study. See README.md."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('study', type=Path, help='independent Rev C em directory')
parser.add_argument('runs', type=Path, help='directory with new air1 and air2 NPZ files')
args = parser.parse_args()
files = ['coupling-c/run.py','coupling-c/perturb.py','revc/simulate.py','fields.py','yee.cpp','coupling-c/results.csv']
meta = {'inputs_sha256': {f:sha256((args.study/f).read_bytes()).hexdigest() for f in files}}
with (args.study/files[-1]).open() as f:
    baseline = {(row['job'],float(row['MHz'])):row for row in csv.DictReader(f)}
board = json.loads((HERE/'layout-D.json').read_text())['board_sha256']
assert board == sha256((HERE.parents[1]/'hardware/collar/rogi-collar.kicad_pcb').read_bytes()).hexdigest()
with (HERE/'comparison.csv').open('w') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow('drive,receive,MHz,C_dB,D_dB,delta_dB,D_truncated_dB,D_abs_dS,D_real,D_imag'.split(','))
    for drive in (1,2):
        job = f'air{drive}'
        with np.load(args.runs/(job+'.npz')) as data:
            meta[job] = json.loads(str(data['metadata']))
            assert meta[job]['board_sha256'] == board and meta[job]['drive'] == drive
            for freq in (915.,1575.42):
                ix, = np.flatnonzero(data['MHz']==freq)
                for r,(s,short) in enumerate(zip(data['S'][ix],data['short'][ix]),1):
                    c = float(baseline[job,freq][f'P{r}_dB'])
                    d = 20*np.log10(abs(s))
                    out.writerow([drive,r,freq,c,d,d-c,20*np.log10(abs(short)),abs(short-s),s.real,s.imag])
(HERE/'runs.json').write_text(json.dumps(meta,indent=2)+'\n')
