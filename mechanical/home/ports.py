"""Make the dimensional port key from the Rev F enclosure datums. Python 3."""
from pathlib import Path
import json, math, html
D=Path(__file__).resolve().parent
P=json.loads((D/'interfaces.json').read_text())
W,H,Z=P['body']
sx,sz=P['solar_entry_xz']
ux,uz=P['pcb_origin'][0]+P['usb_center_pcb'][0],P['usb_center_z']
s=8.5;mx0=131.;mz0=577.
X=lambda x:mx0+s*x
Y=lambda y:mz0-s*y
ink='#14393d';teal='#0a7076';accent='#d69b43';sky='#e6f1ef';white='#ffffff'
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="835" viewBox="0 0 1400 835">','<rect width="1400" height="835" fill="#f8faf8"/>']
def text(x,y,string,size=18,weight=400,color=ink,align='start',spacing=0):
    svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-family="Helvetica Neue,Arial,sans-serif" font-weight="{weight}" text-anchor="{align}" letter-spacing="{spacing}">{html.escape(string)}</text>')
def rect(x,y,w,h,r,fill,stroke='none',thick=1):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{thick}"/>')
def circle(x,y,r,fill,stroke='none',thick=1):
    svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{thick}"/>')
def line(x,y,u,v,color=ink,width=1.7):
    svg.append(f'<path d="M{x},{y} L{u},{v}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>')
def center(x,y):
    for dx,dy in ((1,0),(0,1)):line(x-dx*8,y-dy*8,x+dx*8,y+dy*8,teal,1.35)
def horizontal(x1,x2,y,y0,mark):
    for x in (x1,x2):line(x,y0,x,y+6,'#8aaba7',1);line(x-4,y+4,x+4,y-4,ink,1.4)
    line(x1,y,x2,y,ink,1.3);text((x1+x2)/2,y-10,mark,18,600,ink,'middle')
text(70,49,'ROGI   /   HOME + FIELD',16,700,teal,spacing=2.2)
text(1320,49,'MECHANICAL DRAFT    /    F',16,600,teal,'end',2.)
text(70,110,'Bottom edge and airflow',43,650)
text(1320,107,'Looking up from below    •    Dimensions in mm',19,400,ink,'end')
line(70,136,1326,136,'#bbd2cf',1)
rect(X(0),Y(Z),s*W,s*Z,7,sky,teal,2.2)
rect(X(-1.7),Y(Z),s*(W+3.4),s*5.4,6,'#fcfcf8',ink,2.3)
rect(X(8.92),Y(Z+6.4),s*14.4,s*6.4,5,teal)
rect(X(10.86),Y(Z+4.4),s*10.52,s*4.4,3,ink)
circle(X(sx),Y(sz),2.5*s,white,ink,2.5)
w,h=P['usb_opening']
rect(X(ux-w/2),Y(uz+h/2),s*w,s*h,s*1.8,white,ink,2.5)
for j,(x,z,t) in enumerate([(sx,sz,'01'),(ux,uz,'02')]):
    center(X(x),Y(z))
    line(X(x),Y(z)+[27,47][j],X(x),518,teal,1.2)
    circle(X(x),536,16,teal)
    text(X(x),542,t,15,600,white,'middle')
horizontal(X(0),X(W),631,581,str(W))
for y in (Y(Z),Y(0)):
    line(62,y,110,y,'#8aaba7',1);line(67,y+4,75,y-4)
line(71,Y(Z),71,Y(0),ink,1.2);text(80,Y(Z/2)+6,str(Z),15,600)
for j,(label,call,coord) in enumerate([
    ('Solar cable','Ø5.0 opening for a Ø4 cord',f'{sx:g}, {sz:g}'),('USB-C','16.4 × 9.2 opening with R1.8 corners',f'{ux:g}, {uz:g}')]):
    x=805;y=247+j*183
    text(x,y,'0'+str(j+1),18,700,teal);text(x+47,y,label,27,650)
    text(x,y+44,call,21);text(x,y+80,'Centre  '+coord,18,400,'#466966')
line(70,685,1326,685,'#bbd2cf',1)
text(70,730,'Measure centres from the left and back faces of the tray. The shaded hood opens downward.',22,500)
text(70,774,'Seal the solar entry or install a blanking plug. Check the actual USB cable overmould before printing a batch.',19,400)
svg.append('</svg>');(D/'ports.svg').write_text('\n'.join(svg)+'\n')
