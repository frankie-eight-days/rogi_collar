"""Generate A3 fabrication drawings from reviewed profiles and production Excellon files."""
from pathlib import Path
import json
import math
import sys
import hashlib
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# verify.py reads its argument as the panel review scratch directory.
T,output=map(Path,sys.argv[1:3])
sys.argv[1]=str(T/'run')
from verify import gerber
from accept import holelist

for font,filename in [('Body','Arial.ttf'),('Bold','Arial Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(font,str(Path('/System/Library/Fonts/Supplemental')/filename)))
ink='#172e43'
muted='#416272'
teal='#00645e'
salmon='#993913'
pale='#e5f4ef'
light='#e5edf0'
W,H=landscape(A3)

def draw(panel):
    out='Rogi-D1-'+('6up' if panel else 'single')+'-FAB'
    file=output/(out+'.pdf')
    c=Canvas(str(file),pagesize=(W,H),pageCompression=1,invariant=1)
    c.setTitle(out+'   |   PCB fabrication drawing')
    c.setAuthor('Rogi Collar')
    def text(x,y,s,size=12,color=ink,bold=False,center=False,limit=None):
        font='Bold' if bold else 'Body'
        width=pdfmetrics.stringWidth(s,font,size)
        assert width<=(limit or (W-x-27)), (s,width)
        c.setFillColor(HexColor(color))
        c.setFont(font,size)
        (c.drawCentredString if center else c.drawString)(x,H-y,s)
    def line(x,y,a,b,width=.8,color=muted):
        c.setStrokeColor(HexColor(color))
        c.setLineWidth(width)
        c.line(x,H-y,a,H-b)
    def rect(x,y,w,h,color):
        c.setFillColor(HexColor(color))
        c.rect(x,H-y-h,w,h,fill=1,stroke=0)
    def circle(x,y,r,via):
        c.setLineWidth(.75)
        c.setStrokeColor(HexColor(salmon))
        c.setFillColor(HexColor(teal if via else '#ffffff'))
        c.circle(x,H-y,r,stroke=int(not via),fill=1)
    size=2 if panel else 7
    unit=size*mm
    right=684
    k='panel' if panel else 'source'
    report=json.loads((T/'cam-check.json').read_text())
    plots=T/'run/prints' if panel else T/'single/art'
    f=next(plots.glob('*-PTH.drl'))
    pth=holelist(f)
    npth=holelist(next(plots.glob('*-NPTH.drl')))
    qty=1050 if panel else 175
    assert len(pth)==qty and len(npth)==(100 if panel else 4)
    assert all(d==.2 for d,p in pth)
    text(40,40,'ROGI    /    COLLAR     +     ENGINEERING PROTOTYPE',13,teal,True)
    text(40,79,'PCB fabrication drawing',32,ink,True)
    text(right,42,'D1    /    '+('CUSTOMER PANEL     A–F' if panel else 'SINGLE BOARD     1 UP'),16,ink,True)
    text(right,74,'20 DEC 2026      /      A3      /      mm      /      TOP VIEW      /      '+str(size)+':1      /      1 OF 1',12,muted,True)
    line(40,96,W-40,96,1.6,ink)
    cx,cy=351,432
    def loc(x,y):
        return cx+(x-100)*unit,cy+(y-100)*unit
    if panel:
        shape,_=gerber()
        rings=[[(x+50,y+50) for x,y in ring.coords] for ring in (shape.exterior,*shape.interiors)]
    else:
        edge=next(plots.glob('*.gm1')).read_text()
        assert 'X102939387Y-85750000I-2939387J-14250000D01*' not in edge
        assert 'X97060612Y-85750000I-2939387J-14250000D01*' in edge
        a=math.acos(14.25/14.55)
        angles=[a+(2*math.pi-2*a)*j/1440 for j in range(1441)]
        rings=[[(100+14.55*math.sin(t),100-14.55*math.cos(t)) for t in angles]]
    path=c.beginPath()
    for ring in rings:
        path.moveTo(*[(u if j==0 else H-u) for j,u in enumerate(loc(*ring[0]))])
        for p in ring[1:]:
            x,y=loc(*p)
            path.lineTo(x,H-y)
        path.close()
    c.setFillColor(HexColor('#eff4f6'))
    c.setStrokeColor(HexColor(ink))
    c.setLineWidth(.82)
    c.drawPath(path,fill=1,stroke=1,fillMode=0)
    for via,hits in [(True,pth),(False,npth)]:
        for d,p in hits:
            circle(*loc(*p),d*unit/2,via)
    if panel:
        for i,y in enumerate((19.05,49.85,80.65)):
            text(cx,loc(100,y+50)[1]+4,'ABCDEF'[2*i]+'   '+'ABCDEF'[2*i+1],11,ink,True,True)
    x0,top=loc(50,50) if panel else loc(85.45,85.75)
    x1,bot=loc(150,150) if panel else loc(114.55,114.55)
    for x in (x0,x1):
        line(x,top-4,x,114)
        line(x-4,127,x+4,119,1.4)
    line(x0,123,x1,123)
    rect(cx-36,109,72,25,'#ffffff')
    text(cx,128,'100.00' if panel else '29.10',13,ink,True,True)
    for y in (top,bot):
        line(35,y,x0-4,y)
        line(40,y+4,48,y-4,1.4)
    line(44,top,44,bot)
    c.saveState()
    c.translate(44,H-(top+bot)/2)
    c.rotate(90)
    c.setFillColor(HexColor('#ffffff'))
    c.rect(-36,-12,72,24,fill=1,stroke=0)
    c.setFont('Bold',13)
    c.setFillColor(HexColor(ink))
    c.drawCentredString(0,-4,'100.00' if panel else '28.80')
    c.restoreState()
    text(67,753,'Profile and drill locations from the fabrication plots. Use digital coordinates for machining.',12,muted)
    text(67,774,'Drill symbols to scale. Plated diameter is the nominal tool callout before fill and cap.',12,muted)
    rect(right,116,466,175,pale)
    text(right+16,142,'01    /    REQUIRED VIA TREATMENT',13,teal,True)
    text(right+16,173,'Epoxy-Filled & Capped / POFV',22,ink,True)
    text(right+16,198,'IPC-4761 Type VII   •   ALL '+f'{qty:,}'+' × Ø0.20 mm PTH vias',15,ink,True)
    text(right+16,221,'Fill with nonconductive epoxy resin. Planarize and copper',13)
    text(right+16,240,'plate over both faces for flat, solderable lands. Keep all',13)
    text(right+16,259,'supplied mask and paste openings. Leave every NPTH open.',13)
    text(right+16,280,'No solder-mask plugging or tenting-only substitution.',12,salmon,True)
    text(right,321,'02    /    DRILL SCHEDULE     •     THROUGH L1–L4',13,teal,True)
    xs=[right+30,right+105,right+180,right+236]
    rect(right,335,466,24,light)
    for x,title in zip(xs,['FILE','Ø mm','QTY','FUNCTION  /  PROCESS']):
        text(x,352,title,11,muted,True)
    rows=[('PTH','0.200',qty,'All vias  /  fill and cap'),
          ('NPTH','0.500',6 if panel else 1,'Mic ports  /  open'),
          ('NPTH','0.991',18 if panel else 3,'Tag-Connect guides  /  open')]
    if panel:
        rows.extend([('NPTH','0.800',72,'Mouse bites  /  open'),('NPTH','2.000',4,'Tooling  /  open')])
    for j,(kind,d,n,desc) in enumerate(rows):
        y=379+26*j
        assert sum(a==float(d) for a,p in (pth if j==0 else npth))==n
        circle(right+13,y-4,4.3,j==0)
        for x,value in zip(xs,[kind,d,f'{n:,}',desc]):
            text(x,y,value,12,teal if j==0 else ink,j==0)
        line(right,y+7,1150,y+7,.55,'#b2c7cf')
    text(right,521,'03    /    LAMINATE AND FINISH',13,teal,True)
    for j,note in enumerate(['JLC04081H-3313    /    FR-4    /    0.80 mm finished    /    ENIG',
            'L1 signal  ·  L2 ground  ·  L3 power  ·  L4 signal',
            'Outer 1 oz, inner 0.5 oz. Green LDI mask and white silk.',
            'Preserve RF geometry and antenna windows. No CAM resizing.']):
        text(right,546+j*19,note,12.5,ink,j==0)
    text(right,641,'04    /    ROUTING AND ASSEMBLY',13,teal,True)
    notes=(['Route eight internal cutouts and the outer perimeter. No V-score.',
            'Retain 12 straight tabs, each 5.02 mm wide with six Ø0.80 holes.',
            'Pitch 1.10, nominal web 0.30. Open ends at slots are intentional.',
            'Deliver intact. Support each board during separation after reflow.']
            if panel else ['Route R14.55 with a 0.30 flat at the antenna end.',
            'Keep break tabs away from antenna, microphone and test access.',
            'Confirm the service frame and separation with CAM before build.',
            'Support the assembly during separation. Verify the finished rim.'])
    notes+=['Assemble both sides. No cell, strap wire or programming plug.',
            'Hold for clarification if plot data and these requirements conflict.']
    for j,note in enumerate(notes):
        text(right,667+j*20,note,12.5)
    line(40,794,W-40,794,1.3,ink)
    text(40,818,out,12,ink,True)
    text(290,818,'Board SHA-256    '+report[k],10,muted)
    text(885,818,'CONTROLLED BY DIGITAL ARTWORK',11,teal,True)
    c.showPage()
    c.save()

draw(True)
draw(False)
