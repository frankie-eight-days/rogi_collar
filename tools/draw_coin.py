"""Draw dimensionally scaled placement views from the independently checked geometry."""
from coin_fit import *
from html import escape
import subprocess
ink='#122f35';sub='#445f64';paper='#fafaf7';green='#006b61';amber='#b55b28';linec='#c5d1ce'
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1640" height="1130" viewBox="0 0 1640 1130">']
def t(x,y,st,size=20,c=ink,wt=450,a='start'):
    s.append(f'<text x="{x}" y="{y}" fill="{c}" font-family="Helvetica Neue,Arial,sans-serif" font-weight="{wt}" font-size="{size}" text-anchor="{a}">{escape(st)}</text>')
def r(x,y,w,d,c,rad=0,sc='none',sw=1):
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{d}" rx="{rad}" fill="{c}" stroke="{sc}" stroke-width="{sw}"/>')
def line(x,y,u,v,c=ink,w=1.6,dash='none'):
    s.append(f'<path d="M{x},{y} L{u},{v}" stroke="{c}" stroke-width="{w}" fill="none" stroke-dasharray="{dash}"/>')
def xy(x,y):return cx+flip*x*k,cy-y*k
def draw(obj,col,sc='none',sw=1,dash='none',alpha=1):
    for poly in [obj] if obj.geom_type=='Polygon' else obj.geoms:
        path=''
        for ring in (poly.exterior,*poly.interiors):
            # A tenth pixel simplification only affects the illustration.
            path+='M'+' L'.join('%.2f %.2f'%xy(*q) for q in ring.simplify(.004).coords)+'Z '
        s.append(f'<path d="{path}" stroke="{sc}" stroke-width="{sw}" stroke-dasharray="{dash}" fill-rule="evenodd" fill="{col}" opacity="{alpha}"/>')
def lab(x,y,st,size=17,c=ink,wt=600):
    t(*xy(x,y),st,size,c,wt,'middle')
r(0,0,1640,1130,paper)
t(48,49,'ROGI    /    COLLAR PLACEMENT STUDY',18,green,700)
t(1592,49,'REMOVABLE LIR2032     •     DIMENSIONS IN mm',17,sub,600,'end')
t(46,111,'All electronics on top, one coin cell underneath',48,ink,700)
t(48,154,'A 29.1 mm board fits inside the 31.6 mm pod. The GPS module sets the thickness.',25,sub)
line(48,185,1592,185,linec)
a=layout()
for x,st in [(48,'01    TOP   /   MAX-M10S'),(605,'02    UNDERSIDE   /   MY-2032-12'),(1162,'03    THICKNESS')]:t(x,226,st,19,green,700)
cx,cy,k,flip=300,512,16.7,1
def base():
    draw(disc(0,0,15.8),'#e8ece7','#b3beba',1.7)
    draw(a['actual'],'#d4e4db','#244641',2)
    draw(gps,'#aed6e8','#45879f',1.5)
    for h in a['holes']:draw(disc(*h),paper,ink,1.1)
base()
colors={'radio':'#12695c','sensor':'#c46f38','gnss':'#466c84','antenna':'#295066','rf':'#c28240','power':'#806ba1','wire':'#ac552a','clock':'#756951'}
for q in a['info']:
    key=q['ref']; g=q['group']; c=colors.get(g,green)
    if key=='TC2030':
        draw(a['plug'],'none',green,1.4,'5 4')
        draw(a['geom'][key],'none',green,1)
    elif q['basis']=='0402':draw(a['physical'][key],c)
    else:draw(a['physical'][key],c,ink,1)
    for l in a['land'][key]:
        draw(l,'#efd08c' if q['basis']!='0402' else '#f3dfac','#6d5833',.65)
for h in a['holes']:draw(disc(*h),paper,ink,1.1)
lab(-5.85,1.03,'MAX-M10S',23,'white',700);lab(-5.85,-.55,'GPS receiver',17,'white',500)
lab(5.20,-.57,'STM32',17,ink,700);lab(5.20,-1.90,'WLE5',16,ink)
lab(-7.45,10.60,'Mic',16);lab(-4.05,7.36,'Accel',14)
lab(6.28,10.96,'SWD',17);lab(0,10.42,'GPS',16)
lab(5.16,-13.73,'Wire',15)
lab(-3.35,-7.15,'',13)
# Reverse the view left to right so the antenna is still on top.
cx,flip=856,-1
base()
draw(cell.buffer(.50),'none','#7d929b',1.4,'6 4')
draw(cell,'#bccbd1','#4a6067',2)
draw(disc(0,BY,9.34),'none','#869da5',1.6)
for ob in feet:draw(ob,'#f4ce7c','#956424',1.5)
draw(rim,'#f2d29b','#805821',2,alpha=.8)
for x in (-5.6,5.6):
    draw(disc(x,BY+1.7,2.13),'#c1d0d3','#896e3e',1.1)
    draw(rect(x,BY-.85,2.55,5.65),'#e5b872','#886631',1.3)
draw(neg,'none','#6f4a1b',1.4,'5 4')
lab(0,BY-.45,'+',28)
lab(0,6.09,'Ø20 cell',18)
lab(0,-8.75,'MY-2032-12',19)
lab(0,-11.4,'LIR2032H',17)
lab(0,10.73,'RF',15)
for x in (-12.55,12.55):line(*xy(x,-6.10),*xy(x,-11.35),sub,1,'3 3')
line(*xy(-12.55,-10.9),*xy(-4.0,-10.9),sub,1.3);line(*xy(12.55,-10.9),*xy(4.0,-10.9),sub,1.3)
for x in (-12.55,12.55):line(*xy(x,-11.20),*xy(x,-10.60),sub,2)
lab(0,-14.2,'25.1 pad span',16)
line(1137,215,1137,832,linec)
t(1165,274,'31.6 × 9.5',42,ink,700)
t(1166,304,'with the current MAX-M10S',20,sub,500)
# Height comparison bar includes the residual 0.01 mm rounding at the top.
for xx,h,ht in [(1172,9.5,2.8),(1281,8.1,1.40)]:
    top=657
    for d,c in [(.72,'#9baaa6'),(.15,'#f8faf8'),(4.05,'#e9bf7a'),(.90,'#186a61'),(ht,'#476d85'),(.16,'#f8faf8'),(.72,'#9baaa6')]:
        top-=d*31
        r(xx,top,85,d*31,c,1)
    t(xx+42.5,top-12,str(h),21,ink,650,'middle')
    t(xx+42.5,687,'MAX' if ht>2 else 'ZOE',17,ink,650,'middle')
for i,(c,st) in enumerate([('#476d85','Top parts'),('#186a61','PCB  0.90'),('#e9bf7a','Clip + cell  4.05'),('#9baaa6','Shell  1.44'),('#f8faf8','Gaps  0.31')]):
    y=425+43*i;r(1391,y-15,17,17,c,2,'#c1ccca');t(1418,y,st,19)
t(1165,739,'The 8.1 mm option uses a discontinued',18,sub)
t(1165,766,'receiver. Both need a loaded clip test.',18,sub)
for x,txt in [(48,'Six SWD contacts and three guide holes.'),(605,'The clip is offset 2.7 mm to clear the GPS area.')]:
    t(x,815,txt,19,sub)
line(48,844,1592,844,linec)
for x,st in [(48,'BOARD WIDTH'),(604,'WHAT FITS'),(1162,'WHAT REMAINS')]:t(x,887,st,17,green,700)
for x,ss in [(48,['A 20 mm board cannot carry the two tabs.','The first underside fit was 28.3 mm with','the antenna window and assumed cell play.']),
             (604,['48 individual 0402 sites in the MAX trial.','The microphone port clears the clip and cell.','The strap wire attaches near the lower edge.']),
             (1162,['Verify insulated vias under the cell,','peak current and the closure. The','PCB has no production routing yet.'])]:
    for i,st in enumerate(ss):t(x,930+32*i,st,20,ink,450)
line(48,1045,1592,1045,linec)
t(48,1087,'Scaled plan views   /   Clip contour and support parts are allowances   /   Stack bars include the selected clearance budget',18,sub)
t(1592,1087,'BENCH STUDY',17,green,700,'end')
s.append('</svg>')
(D/'coin-fit.svg').write_text('\n'.join(s))
subprocess.run(['rsvg-convert','-o',str(D/'coin-fit.png'),str(D/'coin-fit.svg')],check=True)
