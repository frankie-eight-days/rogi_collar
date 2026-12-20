"""Rev D estimates, not a qualified maximum. Inputs and use in docs/rev-d/sleep.md."""
import csv
from pathlib import Path

out = Path(__file__).resolve().parents[1]/'docs/rev-d/sleep.csv'
# Microamps. Both TXU quiescent supply currents flow through the 3 V
# source, including the 1.8 V portions passed through the linear regulator.
oe = (3.0+1.8)/5
mic = 20.
ldo = .01*(mic+1.8/5)
base = 1. + 1. + mic + ldo + 15. + .002 + oe
with out.open('w') as f:
    w = csv.writer(f,lineterminator='\n')
    w.writerow(['case','cell_V','efficiency_total','TXU_supply_allowance_uA','V_SYS_uA','cell_uA','idle_mAh_24h'])
    for case, txu, extra in [('reference excluding TXU ICC',0.,0.),
                             ('25 C TXU limit allowance',5.,.05),
                             ('85 C MCU typical + TXU limit allowance',6.,8.7+.06)]:
        rail = base+txu+extra
        for cell in (3.,3.6,4.2):
            for efficiency in (.8,.9):
                current = rail*3./(cell*efficiency)+2.8+.002
                w.writerow([case,cell,efficiency,txu,round(rail,5),round(current,4),round(current*.024,4)])
for khz in (29.5,31.04,32,32.96,34):
    ticks = round(300*khz/32)
    print(khz, 'kHz', 'raw seconds',round(300*32/khz,3),'WUTR',ticks-1,
          'corrected seconds', round(ticks*32/khz,3))
