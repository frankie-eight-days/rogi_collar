"""Make the engineering plate from the checked dimensions and the Blender view."""
import base64, json, math, subprocess
from pathlib import Path
D=Path(__file__).resolve().parent
data=json.loads((D/'fit.json').read_text())
W,H=1600,1080
s=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
ink='#183038';grey='#526871'; light='#CAD6D6';teal='#096D65'; coral='#B94426';gold='#EFBA5F';white='#FCFDF9'
def r(x,y,w,h,col,at=''):
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}" {at}/>')
def ln(x,y,x2,y2,col=ink,wt=1.5,extra=''):
    s.append(f'<path d="M{x} {y} L{x2} {y2}" stroke="{col}" stroke-width="{wt}" {extra}/>')
def t(x,y,txt,n=19,c=ink,b=400,align='start',font='Helvetica Neue,Arial,sans-serif',spacing=0):
    s.append(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{n}" fill="{c}" text-anchor="{align}" font-weight="{b}" letter-spacing="{spacing}">{txt}</text>')
def circle(x,y,rad,fill,stroke='none',w=1):
    s.append(f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>')
def label(x,y,txt,c=teal):
    t(x,y,txt,16,c,700,spacing=2.1)
def poly(points,col=grey):
    s.append('<polyline points="'+' '.join(str(x)+','+str(y) for x,y in points)+'" fill="none" stroke="'+col+'" stroke-width="1.6"/>')
    circle(*points[0],3.5,col)
def dash(x,y,x2,y2):
    ln(x,y,x2,y2,grey,1.2,'stroke-dasharray="5 6"')
r(0,0,W,H,'#F6F7F3')
label(55,46,'ROGI COLLAR     /     MECHANICAL STUDY                                       01')
t(55,110,'The battery sits in a PCB opening',49,ink,700)
t(1542,49,'REV A     /     19 DEC 2026',17,grey,600,'end')
t(1542,101,'Ø31.60 × 7.92 mm',29,teal,700,'end')
ln(55,139,1545,139,ink,2)
label(55,180,'01    EXPLODED VIEW')
label(787,180,'02    PCB PLAN')
t(1540,180,'OUTWARD FACE     /     mm',15,grey,600,'end',spacing=1.3)
ln(743,160,743,1008,light)
pic=base64.b64encode((D/'exploded.png').read_bytes()).decode()
s.append(f'<image x="70" y="210" width="590" height="758" xlink:href="data:image/png;base64,{pic}"/>')
# Leader lines are tied to the current orthographic view.
poly([(227,295),(143,248),(53,248)])
t(53,236,'Loose lid',21,ink,600)
poly([(416,485),(286,456),(53,456)])
t(53,439,'Cell allowance',21,ink,600)
t(53,485,'Ø13.00 × 4.72',19,grey)
poly([(458,652),(560,602),(707,602)])
t(706,587,'PCB opening',20,ink,600,'end')
t(706,629,'Ø13.40',18,grey,400,'end')
poly([(322,897),(230,932),(53,932)])
t(53,961,'Cradle with two stitch tunnels',19,ink,600)
t(53,996,'Blocks show reserved volumes. Terminals are unresolved.',17,grey)
# Plan of both flat references, with underside GNSS as an outline.
x0,y0,k=1017,429,14.7
def point(x,y):return x0+x*k,y0-y*k
def rect(x,y,w,d,col,a=0,at=''):
    s.append(f'<g transform="translate({x0} {y0}) rotate({-a})">')
    r((x-w/2)*k,(-y-d/2)*k,w*k,d*k,col,at)
    s.append('</g>')
s.append(f'<defs><clipPath id="disc"><circle cx="{x0}" cy="{y0}" r="{14.55*k}"/></clipPath><clipPath id="north"><rect x="{x0-20*k}" y="{y0-14.25*k}" width="{40*k}" height="{40*k}" transform="rotate(-14 {x0} {y0})"/></clipPath><pattern id="loss" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(37)"><rect width="8" height="8" fill="#F5E7C8"/><line x1="0" x2="0" y1="0" y2="8" stroke="#B7904F" stroke-width="3"/></pattern></defs>')
s.append('<g clip-path="url(#disc)"><g clip-path="url(#north)">')
r(x0-k*16,y0-k*16,k*32,k*(16+13.45),'#CDE2DB')
rect(0,-8.45,10,10,'#E9A089')
rect(0,11.25,5,6,'#62B9B3',14)
for name,o in data['items'].items():
    if o['side']=='bottom' and name!='GNSS': continue
    edge='stroke="#17383C" stroke-width="1.7" stroke-dasharray="5 4"' if name=='GNSS' else 'rx="2"'
    rect(o['x'],o['y'],o['w'],o['d'],'none' if name=='GNSS' else '#'+data['colors'][name],o['angle'],edge)
for x,y in data['contacts']:circle(*point(x,y),.68*k,'#D79A3B')
circle(*point(8,-6.7),.5*k,ink)
cx,cy=point(6.1,3.55)
circle(cx,cy,6.7*k,'#FAFBF8',ink,1.5)
circle(cx,cy,6.5*k,gold)
for offset in [-.46,.46]:
    a=math.atan2(-5.8,-6.1)
    def route(d):
        return point(6.10+d*math.cos(a)-offset*math.sin(a),3.55+d*math.sin(a)+offset*math.cos(a))
    ln(*route(6.45),*route(math.hypot(5.8,6.1)),'#945E39',k*.60)
t(cx,cy-4,'CELL',20,ink,700,'middle')
t(cx,cy+22,'Ø13 mm',17,ink,500,'middle')
t(*point(-6.95,2.18),'LoRa',17,white,600,'middle')
t(*point(-6.95,.75),'MCU',15,white,600,'middle')
t(*point(0,-8.1),'915 MHz',18,ink,700,'middle')
t(*point(0,-9.65),'10 × 10',16,ink,500,'middle')
s.append('</g></g>')
for yy,txt,sub,col in [(263,'GPS antenna','5 × 6 clearance','#459E99'),(351,'MAX-M10S','Below the MCU',ink),(439,'Cell opening','0.20 radial gap','#CD9137'),(527,'LoRa antenna','Copper trial area','#D6795E')]:
    if col==ink:r(1260,yy-15,17,17,'none','stroke="#183038" stroke-width="2" stroke-dasharray="4 3"')
    else:r(1260,yy-15,17,17,col)
    t(1290,yy,txt,20,ink,600)
    t(1290,yy+25,sub,17,grey)
t(1260,612,'0.79 mm minimum',18,ink,600)
t(1260,636,'web beside the cell',17,grey)
ln(787,667,1545,667,light)
label(787,705,'03    CROSS-SECTION THROUGH CELL')
t(1540,705,'Y = +3.55 mm',16,grey,500,'end')
# Chord at y=3.55 crosses both solid stitch bosses beyond the tunnels.
x0=1154;k=21.5;base=934
def slice_box(x1,x2,z1,z2,col):
    r(x0+x1*k,base-z2*k,(x2-x1)*k,(z2-z1)*k,col)
def chord(r):return math.sqrt(r**2-3.55**2)
edge=chord(15.8);inner=chord(14.8);board=chord(14.55)
slice_box(-edge,edge,0,7.92,'#9BAFB7')
slice_box(-inner,inner,.72,7.20,'#FDFEFB')
slice_box(-inner,-13,0,2.88,'#9BAFB7');slice_box(13,inner,0,2.88,'#9BAFB7')
slice_box(-board,-.60,3.96,4.76,teal);slice_box(12.8,board,3.96,4.76,teal)
slice_box(-12.60,-1.30,1.16,3.96,'#ABBCC8')
slice_box(-10.45,-3.45,4.76,5.76,ink)
slice_box(-.40,12.60,2.32,7.04,gold)
slice_box(-.40,12.60,.82,2.32,'url(#loss)')
t(x0-6.95*k,base-2.3*k,'GPS receiver',18,ink,600,'middle')
t(x0+6.1*k,base-4.8*k,'4.72 mm body',19,ink,600,'middle')
t(x0+6.1*k,base-3.62*k,'0.16 mm above',16,ink,400,'middle')
t(x0-6.95*k,base-4.99*k,'MCU',13,white,600,'middle')
x=1516;ln(x,base-7.92*k,x,base,grey)
for y in [base-7.92*k,base]:ln(x-6,y,x+6,y,grey)
t(x+23,base-3.7*k,'7.92',15,ink,500,'middle')
r(790,967,26,16,'url(#loss)')
t(828,981,'1.50 mm reserved for vent travel',18,ink,500)
r(1198,967,24,15,teal);t(1233,981,'0.80 mm PCB',18,ink,500)
ln(55,1018,1545,1018,light)
t(55,1055,'BENCH STUDY ONLY',16,coral,700,spacing=1.5)
t(294,1055,'The housing and component envelopes fit in CAD. Battery termination, sealing and radio performance remain unverified.',18,ink)
s.append('</svg>')
subprocess.run(['rsvg-convert','-o',str(D/'fit-study.png')],input=''.join(s).encode(),check=True)
