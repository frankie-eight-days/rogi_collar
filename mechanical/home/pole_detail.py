"""Export the mounting parts and draw true sections of the saved FreeCAD assembly."""
import os, sys, json, tempfile, hashlib
from pathlib import Path
tmp=tempfile.TemporaryDirectory()
os.environ['FREECAD_USER_HOME']=tmp.name
os.environ['QT_QPA_PLATFORM']='offscreen'
import FreeCAD as App, Part
from xml.sax.saxutils import escape

out=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).parent).resolve()
cad=out/'rogi-home-mounted.FCStd'
data=json.loads((out/'fit.json').read_text())
assert hashlib.sha256(cad.read_bytes()).hexdigest()==data['mounted_fcstd_sha256']
doc=App.openDocument(str(cad))
names=['Tray','Saddle1','Saddle2','Pole','Band1','Band2']+[k+str(i) for k in ('Disc','Keeper') for i in range(1,5)]
solids={k:doc.getObject(k).Shape for k in names}
assert all(s.isValid() and len(s.Solids)==1 for s in solids.values())
step=out/'rogi-home-mount.step'
Part.makeCompound(list(solids.values())).exportStep(str(step))
check=Part.read(str(step))
assert check.isValid() and len(check.Solids)==len(names)
assert abs(check.Volume-sum(s.Volume for s in solids.values()))<.01

ink='#102d36'
teal='#026d67'
grey='#425968'
gold='#f4b345'
lines=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1640 796" width="1640" height="796">',
       '<title>Rogi Home G · pole mount cross sections</title>',
       '<desc>Two curved rails fit the pole with a row of captive magnets between them. At the lower tie the strap passes straight through the closed tray wall and around the pole.</desc>',
       '<rect width="1640" height="796" fill="#f8f9f5"/>',
       '<path d="M0 4H1640" stroke="#006d69" stroke-width="8"/>',
       '<path d="M1050 118V744" stroke="#c7d7d8" stroke-width="2"/>']
def label(x,y,t,sz,c=ink,weight=500,anchor="start"):
    lines.append(f'<text x="{x}" y="{y}" font-family="Helvetica Neue, Arial, sans-serif" fill="{c}" text-anchor="{anchor}" font-weight="{weight}" font-size="{sz}">{escape(t)}</text>')
def link(path,x,y):
    lines.extend([f'<path d="{path}" fill="none" stroke="{ink}" stroke-width="2.4" stroke-linejoin="round"/>',
                  f'<circle cx="{x}" cy="{y}" r="5.8" fill="{ink}" stroke="white" stroke-width="2"/>'])
def section(keys,y,origin,scale,window):
    cut=Part.makePlane(140,140,App.Vector(-37,y,43),App.Vector(0,1,0),App.Vector(1,0,0))
    x0,z0=origin
    x,z,w,h=window
    tag='cut-'+keys[-1][0]
    lines.append(f'<clipPath id="{tag}"><rect x="{x}" y="{z}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#{tag})">')
    for key,colour in keys:
        faces=solids[key].common(cut).Faces
        assert faces,key
        for f in faces:
            d=''
            for wire in f.Wires:
                pts=wire.discretize(Deflection=.007)
                d+='M'+' '.join(f'{x0+(v.x-33)*scale:.2f},{z0-v.z*scale:.2f}' for v in pts)+'Z'
            lines.append(f'<path fill="{colour}" fill-rule="evenodd" stroke="#113d49" stroke-width="1.1" d="{d}"/>')
    lines.append('</g>')
label(52,60,'ROGI    /    STATION G    ·    MOUNTING SECTIONS',21,teal,700)
label(1584,60,'FREECAD     /     mm',21,teal,700,'end')
label(51,143,'The rails follow the pole',43,ink,700)
label(52,184,'Across the third magnet, 54.2 mm above the USB end',25,grey)
label(1090,143,'The ties carry the load',38,ink,700)
label(1091,184,'Across the lower tie at 10.2 mm',24,grey)
section([('Tray','#1e5761'),('Saddle1','#1da99c'),('Saddle2','#1da99c'),('Keeper3','#98d6c6'),('Disc3',gold),('Pole','#d4dfe3')],data['magnet_centers_mm'][2][1],(519,400),13.6,(42,320,954,264))
label(65,268,'Keyed rail',26,teal,700)
link('M 197 260 H 248 L 276 342 V 437',276,437)
label(519,254,'Ø12 × 3 magnet',26,ink,700,'middle')
link('M519 269 V368',519,368)
label(799,268,'Closed tray',26,teal,700)
link('M788 260 H749 L696 354',696,354)
label(519,513,'Ø76.2 pole',32,ink,700,'middle')
label(519,551,'38.1 mm radius',23,grey,500,'middle')
label(51,649,'1.0 mm nominal gap at each disc center',28,ink,700)
label(51,698,'0.8 mm of printed skin and 0.2 mm of clearance separate the magnet',24,grey)
label(51,732,'from the pole. Verify the actual gap, steel and coating on a sample.',24,grey)
section([('Tray','#1e5761'),('Pole','#d4dfe3'),('Band1','#26343f')],data['slot_centers_y_mm'][0],(1326,268),5.15,(1080,236,508,451))
label(1326,440,'Two zip ties',29,ink,700,'middle')
label(1326,481,'72 mm apart',24,grey,500,'middle')
label(1326,520,'6 × 2.2 mm slots',24,grey,500,'middle')
label(1335,733,'Check slip and fit before field use.',23,grey,500,'middle')
lines.append('</svg>')
(out/'pole-section.svg').write_text('\n'.join(lines)+'\n')
App.closeDocument(doc.Name)
print('Mount STEP solids',len(check.Solids),'section faces checked')
