"""Render only the three saved Rev C solves. Recheck S and Z from stored port voltages."""
from pathlib import Path
import json, hashlib, sys, csv
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from fields import spectrum
digest=hashlib.sha256((D.parents[1]/'hardware/collar/rogi-collar.kicad_pcb').read_bytes()).hexdigest()
assert digest==json.loads((D/'board.json').read_text())['board_sha256']
ink='#183349';blue='#2255a6';teal='#047568';red='#bc5326';grey='#516576'
plt.rcParams.update({'text.color':ink,'axes.labelcolor':grey,'xtick.color':grey,'ytick.color':grey,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#c2d1d8','font.size':10})
fig=plt.figure(figsize=(14,6.5))
fig.text(.055,.934,'ROGI    /    REV C          •          3D FDTD      /      22 ns',color=teal,weight='bold')
fig.text(.055,.835,'The 92 mm strap wire detunes near a lossy load',size=21,weight='bold')
a=fig.add_axes([.075,.225,.335,.482])
a.set_title('01    Reflection at R402 pad 2',loc='left',size=13,weight='bold',pad=20)
a.set(xlabel='Frequency (MHz)',ylabel='S11 (dB)',xlim=(800,1050),ylim=(-34,0))
a.grid(axis='y',color='#d2dee2')
a.axvspan(902,928,color='#eaf1f5')
values=[]
cases=['long92','long92_load','long_reverse']
for j,n in enumerate(cases):
    meta=json.loads((D/(n+'.json')).read_text());assert meta['board_sha256']==digest
    r=np.load(D/(n+'.npz'))
    f=meta['f0_MHz'];i=np.flatnonzero(r['MHz']==f)[0]
    s=spectrum(r['time_ns'],r['drive_V'],r['measured_V'],np.array([f]))[0]
    assert np.allclose(s,r['S'][i])
    z=50*(1+s[0])/(1-s[0]);db=20*np.log10(abs(s))
    assert np.allclose([z.real,z.imag],meta['z_ohm']) and np.allclose(db,meta['db_own_through'])
    values.append([n,f,round(z.real,4),round(z.imag,4),*db.round(4)])
    if j==2:continue
    col=[teal,red][j]
    a.plot(r['MHz'],20*np.log10(abs(r['S'][:,0])),color=col,lw=2.4,label=['Air','Lossy block'][j])
    a.plot(f,db[0],'o',color=col)
    a.text(f+9,db[0]+(-1.8 if j else 1.2),f'{db[0]:.1f} dB',color=col,weight='bold')
    g=fig.add_axes([.47+.232*j,.24,.205,.467])
    g.set_title(['02    Air','03    Lossy block'][j],loc='left',size=13,weight='bold',pad=20)
    field=20*np.log10(np.maximum(abs(r['above_Ez']),1e-12))
    q=g.pcolormesh(r['x'],r['y'],field,cmap='inferno',vmin=-74,vmax=-14,shading='auto',rasterized=True)
    g.set(xlim=(-23,23),ylim=(27,-20),aspect='equal')
    g.set_xticks([-15,0,15]);g.set_yticks([-15,0,15]);g.tick_params(labelsize=8)
    g.add_patch(plt.Circle((0,0),14.55,fill=False,lw=.8,color='w',alpha=.74))
    g.text(-21,24,'915 MHz    /    mm',color='white',fontsize=8)
a.legend(loc="lower right",frameon=False,ncol=1,fontsize=9)
c=fig.colorbar(q,cax=fig.add_axes([.483,.179,.399,.020]),orientation='horizontal')
c.set_label('Vertical electric field relative to drive (dB re 1/mm)',fontsize=9)
fig.text(.055,.044,'Feed-port simulation only. The block is a loading experiment. Ceramic GNSS resonator, switcher emissions, strap curvature and potting are omitted.',color=grey,fontsize=9.5)
fig.savefig(D/'comparison.png',dpi=170)
with (D/'results.csv').open('w') as stream:
    w=csv.writer(stream,lineterminator='\n');w.writerow(['solve','MHz','R_ohm','X_ohm','reflection_dB','coupling_dB']);w.writerows(values)
