"""Check a wire-fed collar variant and draw the bench arrangement.
Use the Shapely environment in docs/pcb-feasibility.md.
"""
import json, math, subprocess, itertools
from pathlib import Path
from shapely import LineString, union_all
import pcb_feasibility as p

D=Path(__file__).resolve().parents[1]/'docs'
# Same board and legacy microphone cut for the area comparison. Moving a
# receiver and rechecking existing copper is different from routing the board.
board=p.BOARD
gps=p.WINDOWS['GPS']
old=p.WINDOWS['915']
x,y=-6.95,.25
lands=p.at(p.LAND,x,y)
paste=p.at(p.PASTE,x,y)
body=p.rect(x,y,11.3,9.8)
area=union_all([body,p.rect(x,y,11.1,10.1),*lands.values(),*paste.values()])
# Feed and wire tie-down trial envelope. Not a component courtyard.
feed=p.rect(-3.5,-10.25,4.,5.8)
pad=p.rect(-3.5,-12.45,1.25,1.25)
# TC2030-IDC-NL Rev B sheets 1-2, TC2030-CTX target pinout. Local
# KiCad coords (+Y down) rotated 90 deg CCW in our top view (+Y up).
tx,ty=1.95,-8.65
def tc(u,v):
    return (round(tx+v,4),round(ty+u,4))
signals=['VTref','SWDIO','NRST','SWCLK','GND','SWO']
points=[tc(u,v) for u in (-1.27,0,1.27) for v in (.635,-.635)]
guides=[tc(-2.54,0),tc(2.54,-1.016),tc(2.54,1.016)]
probes=[p.disk(a,b,.7874/2) for a,b in points]
holes=[p.disk(a,b,.9906/2) for a,b in guides]
swd=p.rect(tx,ty,4.,7.)  # installed KiCad front courtyard, rotated
plug=p.rect(tx,ty,6.096,9.906)  # centered projection of widest housing
no_route=p.rect(tx,ty,1.27,2.54)
# Trial only. Lead each contact horizontally to its own side of the
# courtyard. Check copper outside the source pad, including end caps.
escapes=[LineString([(a,b),(tx+math.copysign(2.,a-tx),b)]).buffer(.05)-pad_i
         for (a,b),pad_i in zip(points,probes)]
track_pad=min(t.distance(b) for i,t in enumerate(escapes)
              for j,b in enumerate(probes) if i!=j)
track_hole=min(t.distance(b) for t in escapes for b in holes)
assert track_pad>=.508 and track_hole>=.20
assert all(t.disjoint(no_route) and board.covers(t) for t in escapes)
assert all(a.distance(b)>=.10 for a,b in itertools.combinations(escapes,2))
# Mic body shifted for its off-center port.
mic=p.rect(7.292,-6.70,3.65,2.80)
floor=[p.rect(sign*14.1,0,2.2,7.4) for sign in (-1,1)]
floor+=[p.spin(p.rect(14.35,0,1.5,2.),a) for a in (180,315,62)]
keys=[p.spin(p.rect(14.06,0,1.04,1.70),a) for a in (180,315,62)]
top=[v for k,v in p.PART.items() if p.ITEMS[k]['side']=='top']+[p.CONTACT]+keys
for a in (area,feed,swd):
    assert board.covers(a) and a.disjoint(gps)
for a,b in itertools.combinations((area,feed,swd,mic),2):assert a.disjoint(b)
for obj in (feed,swd,plug):
    assert all(obj.disjoint(b) for b in top)
assert plug.disjoint(feed) and plug.covers(swd)
assert all(swd.disjoint(b) for b in floor)
assert all(area.disjoint(b) and mic.disjoint(b) for b in floor)
assert feed.covers(pad) and min(pad.distance(board.boundary),union_all(list(lands.values())).distance(board.boundary))>=.20
assert all(swd.covers(a) for a in probes+holes)
assert all(a.disjoint(b) for a,b in itertools.combinations(probes+holes,2))
assert all(swd.covers(a.buffer(.508)) for a in probes)
assert abs(min(a.distance(b) for a,b in itertools.combinations(probes,2))-.4826)<1e-5
assert points[0][0]>tx and points[0][1]<ty and guides[0][1]<points[0][1]
assert all(a.disjoint(b) for a in holes for b in [area,mic,*floor,*top,feed])
assert all(a.disjoint(p.disk(p.BX,p.BY,p.BR)) for a in (plug,swd))
assert min(plug.distance(b) for b in [feed,*top])>=.40
values={'old_window_mm2':old.area,'feed_allowance_mm2':feed.area,
        'feed_inside_old_window_mm2':feed.intersection(old).area,
        'swd_allowance_mm2':swd.area,'receiver_to_gps_mm':area.distance(gps),
        'receiver_to_feed_mm':area.distance(feed),'receiver_to_cut_mm':area.distance(board.boundary),
        'receiver_to_cradle_mm':min(area.distance(b) for b in floor),
        'swd_to_support_mm':min(swd.distance(b) for b in top),
        'swd_to_feed_mm':swd.distance(feed),'wire_pad_to_cut_mm':pad.distance(board.boundary),
        'courtyard_to_cut_mm':swd.distance(board.boundary),
        'guide_edge_to_cut_mm':min(a.distance(board.boundary) for a in holes),
        'guide_edge_to_rear_parts_mm':min(a.distance(b) for a in holes for b in (area,mic)),
        'escape_to_other_contact_mm':track_pad,'escape_to_guide_edge_mm':track_hole,
        'plug_to_feed_mm':plug.distance(feed),'plug_to_top_blocks_mm':min(plug.distance(b) for b in top),
        'plug_past_lower_flat_mm':max(0,board.bounds[1]-plug.bounds[1]),
        'board_after_guide_drills_mm2':(board-union_all(holes)).area}
summary={'receiver_mm':[x,y],'measurements':{k:round(v,4) for k,v in values.items()},
         'tag_connect':{'cable':'TC2030-CTX-NL-STDC14','view':'outward, +Y up, mm',
          'center':[tx,ty],'rotation_ccw_deg':90,'courtyard_wh':[4,7],'housing_projection_wh':[6.096,9.906],
          'npth_centers':guides,'npth_diameter':.9906,'contact_diameter':.7874,'pitch':1.27,
          'trial_escape_width':.10,
          'top_no_tracks_or_vias_xyxy':[round(v,4) for v in no_route.bounds],
          'contacts':[{'pin':i,'net':sig,'xy':pt} for i,(sig,pt) in enumerate(zip(signals,points),1)]}}
(D/'strap-fit.json').write_text(json.dumps(summary,indent=2)+'\n')
print(summary)
ink='#183337';gray='#49656a';teal='#007b71';gold='#b95d14';paper='#f9faf7'
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="880" viewBox="0 0 1440 880">']
def t(x,y,txt,sz=20,c=ink,weight=400,align='start'):
    s.append(f'<text x="{x}" y="{y}" font-family="Helvetica Neue,Arial,sans-serif" font-size="{sz}" font-weight="{weight}" text-anchor="{align}" fill="{c}">{txt}</text>')
def r(x,y,w,h,col,r=0,stroke="none",sw=1):
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}" rx="{r}" stroke="{stroke}" stroke-width="{sw}"/>')
def circ(x,y,a,col,edge='none',sw=1):
    s.append(f'<circle cx="{x}" cy="{y}" r="{a}" fill="{col}" stroke="{edge}" stroke-width="{sw}"/>')
def line(x,y,x2,y2,c,w=2,dash='none'):
    s.append(f'<path d="M{x} {y} L{x2} {y2}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash}" fill="none"/>')
r(0,0,1440,880,paper)
t(52,47,'ROGI COLLAR    /    WIRE ANTENNA STUDY',17,teal,700)
t(1388,47,'BENCH CONCEPT     •     915 MHz',17,gray,600,'end')
t(52,103,'A flexible antenna inside the strap',44,ink,700)
t(52,143,'The rigid pod keeps its size. The antenna extends beyond it, fully enclosed on one side of the breakaway.',23,gray)
r(53,231,1334,70,'#cdd9d6',10)
for yy in (241,291):line(56,yy,1386,yy,'#869f99',2,'9 6')
r(298,247,695,38,'#ebeee6',17,teal,2)
r(283,252,95,28,teal,11)
line(255,266,951,266,gold,7)
circ(952,266,7,gold)
circ(226,266,103,'#e0ede8',ink,3)
circ(226,266,91,'#f4faf7','#89afa3',2)
t(226,258,'31.6 mm',25,ink,700,'middle')
t(226,286,'pod',20,gray,500,'middle')
r(1145,218,70,96,ink,13);r(1230,218,77,96,ink,13)
r(1161,235,34,62,'#cdd9d6',4);r(1250,235,38,62,'#cdd9d6',4)
t(408,206,'Soft sleeve on the outward face',20,teal,650)
line(491,214,491,247,teal,1.7)
t(1226,198,'Quick release',20,ink,650,'middle')
t(344,355,'Strain relief',19,ink,600);line(351,284,351,332,ink,1.6)
t(715,355,'Insulated, captive tip',19,ink,600);line(950,281,950,332,ink,1.6)
t(1230,355,'Keep clear',19,teal,600,'middle')
line(52,390,1388,390,'#c1d1cb')
t(52,431,'01   BOARD CLEARANCE',18,teal,700)
t(783,431,'02   PROGRAMMING FIXTURE',18,teal,700)
cx,cy,k=245,629,11.9
def P(x,y):return cx+k*x,cy-k*y
def shape(obj,c,edge='none',sw=1,dash='none'):
    polys=[obj] if obj.geom_type=='Polygon' else list(obj.geoms)
    for poly in polys:
        path=''
        for ring in (poly.exterior,*poly.interiors):
            path+='M'+' L'.join('%.2f %.2f'%P(*pair) for pair in ring.coords)+' Z '
        s.append(f'<path fill="{c}" d="{path}" fill-rule="evenodd" stroke="{edge}" stroke-width="{sw}" stroke-dasharray="{dash}"/>')
shape(board,'#d9e9e3',ink,1.5)
shape(old,'none','#819994',1.7,'6 4')
shape(gps,'#abd7e8','#3a849c')
shape(body,'#afc4bc',ink)
for l in paste.values():shape(l,'#f9faf7','#849b96')
for l in lands.values():shape(l,'#daae55',ink,.6)
shape(plug,'none',teal,1.6,'4 3')
shape(swd,'#edf7f4',teal,1.6)
for l in holes:shape(l,paper,ink,1.1)
for l in probes:shape(l,teal)
shape(feed,'#f3d6bd',gold,1.6);shape(pad,gold)
line(*P(-3.5,-12.45),*P(-3.5,-15.6),gold,4)
t(*P(-6.95,-.2),'GPS receiver',15,ink,600,'middle')
t(*P(6.1,3.1),'Cell opening',16,gray,500,'middle')
for i,(c,a,b) in enumerate([(gold,'Wire attachment','4 × 5.8 mm allowance'),(teal,'Tag-Connect','Teal dashes show plug'),('#4186a0','GPS clearance','Receiver on rear face'),('#819994','Gray dashes','Old 10 × 10 mm zone')]):
    yy=500+i*80
    r(452,yy-14,15,15,c,2);t(481,yy,a,20,ink,650);t(481,yy+28,b,18,gray)
line(743,431,743,812,'#c1d1cb')
t(783,476,'TC2030-CTX-NL-STDC14   /   SWD',24,ink,650)
r(783,497,602,235,'#e3efeb',12)
def inset(a,b):return 946+34*(a-tx),615-34*(b-ty)
for a,b in guides:
    circ(*inset(a,b),34*.9906/2,paper,gray,1.7)
for i,(name,pt) in enumerate(zip(signals,points),1):
    xx,yy=inset(*pt)
    circ(xx,yy,34*.7874/2,'#e9bf66',ink,1.4)
    t(xx,yy+5,str(i),15,ink,700,'middle')
    t(xx+(24 if i%2 else -24),yy+6,name,17,ink,600,'start' if i%2 else 'end')
t(1100,546,'Top view  •  1.27 mm pitch',18,ink,650)
t(1100,586,'6 bare Ø0.787 mm pads',18,gray)
t(1100,618,'3 unplated Ø0.991 mm holes',18,gray)
t(1100,664,'Pin 1 is at lower right.',18,ink,600)
t(1100,696,'Single guide below it.',18,gray)
t(783,765,'Power the board separately. VTref senses the MCU rail.',19,ink)
t(783,797,'Program before enclosure assembly. Keep guide holes clear.',19,ink)
line(52,824,1388,824,'#c1d1cb')
t(52,858,'The strap sketch is schematic. The board view shows only the features under test. Wire length and sealing require bench trials.',18,gray)
s.append('</svg>')
(D/'strap-fit.svg').write_text('\n'.join(s))
subprocess.run(['rsvg-convert','-o',str(D/'strap-fit.png'),str(D/'strap-fit.svg')],check=True)
