"""Run from the repository root. Odd and even 2-D electrostatic simulations."""
import csv,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from usb import pair
out=Path('docs/home/physics')
with (out/'modes.csv').open('w') as stream:
    w=csv.writer(stream,lineterminator='\n')
    w.writerow('width_mm,gap_mm,side_ground_mm,mesh_um,extent_h,Zdiff_ohm,Zodd_ohm,Zeven_ohm,kZ_pct,odd_eff_Dk,even_eff_Dk'.split(','))
    for gap in (.28,.34,1.11,1.74,1.88):
        for side in (.16,None):
            for step,extent in ((.006,32),(.003,32),(.003,64)):
                zo,eo=pair(.16,gap,side,step,extent)
                ze,ee=pair(.16,gap,side,step,extent,even=True)
                assert ze>=zo>0
                row=[.16,gap,side or 'open',step*1000,extent,*[round(x,5) for x in (zo,zo/2,ze/2,100*(ze-zo)/(ze+zo),eo,ee)]]
                w.writerow(row)
                if extent==64:print(row,flush=True)
