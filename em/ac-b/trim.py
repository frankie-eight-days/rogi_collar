"""Minimax bench-trim comparison from Rev B field archives and both AC pad models."""
import csv
import json
import numpy as np
from network import HERE, network, mismatch
from trials import JLC
from analyze import write

F=np.array([902.,915.,928.])
GRID=[('fitted',0.)]
for label,selection in {
    'C407_shunt_pF':[.1,.2,.3,.4,.5,.6,.7,.8,.9,1.,1.2,1.5,1.8,2.2,2.7,3.3,3.9,4.7,5.6,6.8,8.2,10.,12.,15.,18.,22.],
    'C407_shunt_nH':[2.7,3.3,3.9,4.7,5.6,6.8,8.2,10.,12.,15.,18.,22.,27.,33.,39.,47.,56.,68.,82.,100.],
    'R402_series_pF':[1.,1.2,1.5,1.8,2.2,2.7,3.3,3.9,4.7,5.6,6.8,8.2,10.,12.,15.,18.,22.,27.,33.,39.,47.,56.,68.,82.,100.],
    'R402_series_nH':[.3,.5,.7,.9,1.,1.2,1.5,1.8,2.,2.2,2.4,2.7,3.,3.3,3.6,3.9,4.3,4.7,5.1,5.6,6.2,6.8,7.5,8.2,9.1,10.,12.,15.,18.,22.]
}.items():
    GRID.extend((label,x) for x in selection)


def bench(data):
    with (HERE/'wire.csv').open() as f:
        loads=list(csv.DictReader(f))
    lengths=sorted({int(row['mm']) for row in loads})
    results,details=[],[]
    for mm in lengths:
        table=np.empty((len(GRID),2,2,2,len(F)))
        short=np.empty_like(table)
        for j,env in enumerate(['0','1']):
            for k,port in enumerate(['TX','RX']):
                for m,mode in enumerate(['centres','edges']):
                    entries={float(row['MHz']):row for row in loads if int(row['mm'])==mm
                             and row['loading']==env and row['port']==port and row['case']==mode}
                    zload=np.array([complex(float(entries[f]['feed_R']),float(entries[f]['feed_X'])) for f in F])
                    zshort=np.array([complex(float(entries[f]['feed_R_75pct']),float(entries[f]['feed_X_75pct'])) for f in F])
                    freq=np.tile(F,len(GRID))
                    series,shunt=np.zeros_like(freq,complex),np.zeros_like(freq,complex)
                    for i,(label,x) in enumerate(GRID):
                        if label=='fitted':
                            continue
                        omega=2j*np.pi*F*1.e6
                        zp=omega*x*1.e-9 if label.endswith('nH') else 1/(omega*x*1.e-12)
                        if label.startswith('C407'):
                            shunt[3*i:3*i+3]=1/zp
                        else:
                            series[3*i:3*i+3]=zp
                    # With an ideal jumper and no pad shunt at the feed cut, adding the
                    # R402 series impedance to the FDTD input is the same series branch.
                    z=network(data,port,freq,mode=mode,wire=True,load=np.tile(zload,len(GRID))+series,
                              extra_shunt=shunt,**JLC)[0]
                    z75=network(data,port,freq,mode=mode,wire=True,load=np.tile(zshort,len(GRID))+series,
                              extra_shunt=shunt,**JLC)[0]
                    short[:,j,k,m]=mismatch(port,z75).reshape(-1,3)
                    table[:,j,k,m]=mismatch(port,z).reshape(-1,3)
                    assert np.max(abs(table[0,j,k,m]-[float(entries[f]['error']) for f in F]))<1e-6
        worst=table.max(axis=(1,2,3,4))
        best=worst.argmin()
        for i,(label,x) in enumerate(GRID):
            j,k,m,f=np.unravel_index(table[i].argmax(),table[i].shape)
            results.append([mm,label,x,table[i,0].max(),table[i,1].max(),worst[i],
                            ('air','block')[j],('TX','RX')[k],('centres','edges')[m],F[f],short[i].max()])
        for i in sorted({0,best}):
            label,x=GRID[i]
            for j,k,m,f in np.ndindex(table[i].shape):
                details.append([mm,label,x,('air','block')[j],('TX','RX')[k],('centres','edges')[m],F[f],table[i,j,k,m,f]])
        print(mm,'baseline',round(worst[0],4),'best',GRID[best],round(worst[best],4))
    robust=[]
    for label,x in GRID:
        grouped=[row for row in results if row[1:3]==[label,x]]
        worst=max(grouped,key=lambda row:row[5])
        robust.append([label,x,worst[5],worst[0],*worst[6:10],max(row[-1] for row in grouped)])
    write('all_lengths.csv','change value max_error worst_length_mm worst_load worst_port worst_pad worst_MHz max_error_75pct',
          sorted(robust,key=lambda r:r[2]))
    write('trim.csv','length_mm change value air_max block_max max_error worst_load worst_port worst_pad worst_MHz max_error_75pct',results)
    write('trim_details.csv','length_mm change value load port pad MHz error',details)


if __name__=='__main__':
    bench(json.loads((HERE/'layout.json').read_text()))
