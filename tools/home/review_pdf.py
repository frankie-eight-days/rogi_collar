"""Rebuild the illustrated Rev G station review from the saved CAD renders."""
from pathlib import Path
from reportlab import rl_config
rl_config.useA85 = 0
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.utils import simpleSplit
from PIL import Image
import subprocess
import json, hashlib, csv, re

ROOT=Path(__file__).resolve().parents[2]
doc=ROOT/'docs/home'
img=doc/'views'
layout=json.loads((doc/'layout.json').read_text())
fit=json.loads((ROOT/'mechanical/home/fit.json').read_text())
assert layout['board_sha256']==hashlib.sha256((ROOT/'hardware/home/rogi-home.kicad_pcb').read_bytes()).hexdigest()
assert not fit['interferences'] and fit['components']==layout['fitted']==84
assert layout['revision']==fit['revision']=='G'
summary=json.loads((doc/'layout-check.json').read_text())
assert summary['after_pcb_sha256']==layout['board_sha256']
assert summary['before_pcb_sha256']=='0d63db9fc84fb347d6b674f1c648d92f8b8706156b500c6cef395bb4ea9f5eef'
old,new=summary['rev_F'],summary['rev_G']
assert old['track_mm']==1226.733 and new['vias']==layout['vias']
drc=json.loads((doc/'drc.json').read_text())
assert not any(drc[k] for k in ('violations','unconnected_items','schematic_parity'))
assert not any(s['violations'] for s in json.loads((doc/'erc.json').read_text())['sheets'])
def table(name):
    with (doc/name).open() as f:
        return list(csv.DictReader(f))
tiles=table('tiles.csv')
areas=[float(t['substrate_mm2']) for t in tiles]
def coverage(field):
    return sum(a*float(t[field]) for a,t in zip(areas,tiles))/sum(areas)
outer_delta=abs(coverage('F.Cu_pct')-coverage('B.Cu_pct'))
worst=max(tiles,key=lambda r:abs(float(r['F.Cu_pct'])-float(r['B.Cu_pct'])))
usb_lengths=list(layout['main_usb_length_mm'].values())
assert len(usb_lengths)==2 and abs(usb_lengths[0]-usb_lengths[1])<.01
ties=layout['usb_connector_ties']
assert ties['/Radio/USB_DM']['via_barrels']==2 and not ties['/Radio/USB_DP']['via_barrels']
assert len(layout['filled_capped_vias_required']['U5.17'])==4
qty=table('assembly.csv')
assert sum(int(r['quantity_per_station'])for r in qty)==layout['fitted']
parts_usd=sum(float(r['line_usd'])for r in qty)
plate,=json.loads((ROOT/'mechanical/home/plates.json').read_text())
estimates=' '.join(plate['estimates'])
weight=re.search(r'total filament used .g. = ([0-9.]+)',estimates)[1]
hours,minutes,seconds=re.search(r'= (\d+)h (\d+)m (\d+)s',estimates).groups()
positions={r['reference']: r for r in table('placement.csv')}
assert len(positions)==layout['positions']
assert {positions[r]['value'] for r in ('C25','C26')}=={'100n'}
assert {positions[r]['value'] for r in ('R12','R13')}=={'27k'}
assert abs(float(positions['J2']['y_mm_from_top'])-2.30)<.001
W,H=960,608
c=canvas.Canvas(str(doc/'review.pdf'),pagesize=(W,H),pageCompression=1,invariant=1)
c.setTitle('Rogi Home | Station G design review')
c.setAuthor('Rogi')
ink='#122D36';teal='#006D69';gray='#38525B';gold='#E9AC46';fog='#F5F5EF';line='#CCD9D7'
regular='Helvetica';bold='Helvetica-Bold'
def box(x,y,w,h,col):
    c.setFillColor(colors.HexColor(col));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def txt(x,y,s,size=14,col=ink,font=regular,right=False):
    c.setFillColor(colors.HexColor(col));c.setFont(font,size)
    (c.drawRightString if right else c.drawString)(x,H-y,s)
def para(x,y,s,w=256,sz=13.4,lead=18,col=gray):
    for z in simpleSplit(s,regular,sz,w):
        txt(x,y,z,sz,col);y+=lead
    return y
def pic(name,x,y,w,h):
    f=img/name
    with Image.open(f) as im:iw,ih=im.size
    r=min(w/iw,h/ih);sw=iw*r;sh=ih*r
    c.drawImage(str(f),x+(w-sw)/2,H-y-h+(h-sh)/2,sw,sh,mask='auto')
def link(x,y,label,url):
    txt(x,y,label,12,teal,bold)
    l=c.stringWidth(label,bold,12);box(x,y+3,l,.8,teal)
    c.linkURL(url,(x,H-y-6,x+l,H-y+14),relative=0,thickness=0)
def frame(num,name,title):
    box(0,0,W,H,fog);box(0,0,W,5,teal)
    txt(31,30,'ROGI    /    STATION G',11,teal,bold)
    txt(930,30,f'{num:02}   /   {name.upper()}',11,teal,bold,True)
    if title:txt(30,74,title,31,ink,bold)
    box(31,569,898,.7,line)
    txt(31,590,'ROGI HOME     /     ENGINEERING DRAFT     /     DEC 2026',9,gray,bold)
    txt(929,590,'915 MHz       +       US',9,gray,bold,True)
def notes(items,x=650,y=122,w=273):
    for label,s in items:
        txt(x,y,label,16,ink,bold)
        y=para(x,y+23,s,w)+20
    assert y<606,y
    return y
def end():c.showPage()

box(0,0,W,H,'#10232F')
pic('station.jpg',326,17,634,543)
txt(34,46,'ROGI    /    STATION G',11,'#88D9CE',bold)
txt(33,175,'Rogi Home',48,'#FFFFFF',bold)
txt(35,216,'Gateway and field relay',21,'#FFFFFF')
para(35,265,'The station will send Pierogi’s GPS fixes to the Mac mini at home. With relay firmware, the same board can forward LoRa packets and record local weather outdoors.',265,15.5,22,'#D3E3E5')
box(35,411,52,3,gold)
txt(35,451,'66 × 93 × 43 mm',22,'#FFFFFF',bold)
txt(35,476,'Case body with the cover fitted',13,'#CFDFDF')
txt(35,497,'About 268 mm tall with the whip',13,'#CFDFDF')
txt(35,579,'REV G    /    DECEMBER 2026',10,'#88D9CE',bold)
txt(925,579,'CAD RENDER    /    PROTOTYPE DESIGN',10,'#88D9CE',bold,True)
end()

frame(2,'Assembly','Inside the station')
pic('open.jpg',31,92,592,460)
notes([('Radio and power','The board sits on a removable deck above the battery. The black coax loops to the threaded jack in the roof. A three-wire lead brings pack voltage and temperature to J4.'),
       ('Field wiring','The battery fits behind the deck. The optional lead from a regulated solar source enters from below. USB takes priority when both sources are available.'),
       ('Weather and status','The hood shelters the humidity and pressure sensors at the top of the board. Clear rods carry the RX and TX LEDs to the front cover.')])
end()

frame(3,'Service access','How the layers come apart')
pic('exploded.jpg',30,92,578,462)
notes([('01    Cover','Undo the four cover screws. Leave the antenna on the tray while removing the hood and light pipes with the lid.'),
       ('02    Electronics','Disconnect power and lift the coax plug by its metal cap. Remove the board and deck to reach the protected cell. The pack is offset to the left in this view.'),
       ('03    Mounting','Fit both curved rails for pole use. Install four magnets down the center and bond the retainers before fitting the pack. The two ties stay in place during service.')],634,117,285)
end()

frame(4,'Antenna','The part to check before ordering')
pic('pigtail.jpg',31,96,395,301);pic('bulkhead.jpg',437,96,492,301)
txt(31,422,'100 mm lead',16,ink,bold)
para(31,445,'The small plug snaps onto the radio. Verify the exact E77 socket and RF selector on a sample. The gold end is standard SMA female, with a recessed center socket.',380,13,17)
txt(437,422,'2.4 mm roof section',16,ink,bold)
para(437,445,'From inside to outside, fit the shoulder, wall, gasket, washer and nut. The whip screws onto the stud. Hold the inside flats while tightening. The nut retains the fitting. Keep sealant off all mating faces.',482,13,17)
link(31,542,'View the Slinkdsco two-pack on Amazon US','https://www.amazon.com/dp/B0DPSB5F8R')
txt(437,542,'CAD illustrations. Barrel length, threads and gasket fit need a sample.',11.5,gray)
end()

frame(5,'RF connection','From the E77 to the 915 MHz whip')
pic('cable.jpg',30,93,599,458)
notes([('Cable support','Fit the bulkhead before snapping the plug straight down. The model reserves 100 mm of free cable with a 7 mm minimum bend radius. Check the length between terminations.'),
       ('Sealing','The trial bore is 6.6 mm. A compressible gasket seals the exterior face. A small bead of electronics-safe, neutral-cure RTV can seal the stationary joint. Keep the threads clean.'),
       ('Radio check','The whip needs a center pin and an internally threaded nut. Check the installed antenna across 902–928 MHz with the lid and pole in place.')])
end()

frame(6,'Electronics','The routed 38 × 54 mm board')
pic('board.jpg',29,88,583,472)
notes([('84 fitted components','All parts sit on the front. C25 adds a local bypass at the USB protection device. C26 connects the 3.3 V and ground planes near the serial interface.'),
       ('Probe access','Three rows at 2.54 mm pitch expose UART on the right, I²C at upper left and power at lower left. Each row starts with ground. All four mounting holes expose ground on both faces.'),
       ('Verification','KiCad reports no ERC, DRC, parity or routing errors. Confirm filling and capping of all four U5 thermal vias. Measure radio reception and charger temperature on hardware.')],636,118,286)
end()

frame(7,'Copper','')
pic('../copper.png',12,38,936,441)
para(33,500,f'L2 carries ground and L3 carries 3.3 V. The outer layers differ by {outer_delta:.2f} percentage points overall. The largest local difference starts at ({worst["x_mm"]}, {worst["y_mm"]}) mm from the upper left.' ,420,13.1,17)
para(493,500,f'USB data paths run {usb_lengths[0]:.2f} mm from the A contacts to U2. The opposite contacts add {ties["/Radio/USB_DP"]["planar_mm"]:.2f} mm on D+ and {ties["/Radio/USB_DM"]["planar_mm"]:.2f} mm plus two vias on D-. Check both orientations.',420,13.1,17)
end()

frame(8,'Field use','Where the energy goes')
pic('solar.jpg',32,96,551,399)
para(32,519,'Use a regulated 5 V panel output. Keep the station shaded, mount the whip upright and route the cable with a drip loop. Solar contribution is excluded from the estimates.',550,12.5,16)
txt(615,119,'Estimated days on a 3 Ah pack',18,ink,bold)
txt(615,143,'No solar input, 80% usable capacity',12.5,gray)
for j,(label,val) in enumerate([('Receive only',6.96),('1% transmit time',6.45),('5% transmit time',4.99)]):
    y=183+58*j
    txt(615,y,label,13,ink);txt(921,y,f'{val:.2f}',13,teal,bold,True)
    box(615,y+9,306,8,line);box(615,y+9,306*val/6.96,8,teal if j!=2 else '#CD7823')
txt(615,387,'When to collect the relays',16,ink,bold)
para(615,412,'Plan on less than a week between charges at 1% transmit time. A 14-day interval would take about 6.52 Ah at this load. Measure the first unit through a full discharge before setting alerts.',302,13.2,18)
end()

frame(9,'Wiring','Which leads do I need?')
pic('../board.png',315,75,330,490)
txt(31,125,'USB gateway',17,ink,bold)
para(31,148,'Leave all three white sockets empty. Connect USB-C for power and data, and fit the antenna and coax.',261,13.3,18)
for y,x1,x2 in [(305,299,392.3),(428.5,299,373),(367.5,640,434.3)]:
    c.setLineWidth(1.35)
    c.setStrokeColor(colors.HexColor(teal))
    c.line(x1,H-y,x2,H-y)
    c.setFillColor(colors.HexColor(gold))
    c.circle(x2,H-y,4.2,stroke=1,fill=1)
def socket(x,y,head,housing,order,pin):
    txt(x,y,head,17,ink,bold)
    txt(x,y+22,housing,12.2,teal,bold)
    txt(x,y+47,order,13.1,gray)
    txt(x,y+67,pin,12,gray,bold)
socket(652,321,'J4    Battery','3-pin JST SH    /    SHR-03V-S-B','1  Pack +     2  10k NTC     3  Pack -','Pin 1 is on the left.')
socket(31,384,'J3    Solar input','2-pin JST SH    /    SHR-02V-S-B','1  Regulated 5 V     2  GND','Pin 1 is on the right.')
socket(31,252,'J5    Optional expansion','5-pin JST SH    /    SHR-05V-S-B','1  3V3    2  GND    3  SCL    4  SDA    5  PA9','Pin 1 is on the right.')
txt(652,146,'Pre-crimped leads',17,ink,bold)
para(652,169,'JLC installs the headers. Supply your own 1.0 mm SH leads. Pre-crimped wires let you skip the crimp tool.',270,13.2,17)
link(652,239,'Amazon US  /  elechawk bench kit','https://www.amazon.com/dp/B0D2MQ85LK')
txt(652,430,'Check the battery plug',17,ink,bold)
para(652,453,'The reference pack has a 1.25 mm Molex plug. Specify the J4 lead on the pack or use an insulated adapter. Verify polarity and the thermistor before charging.',272,13.2,17)
txt(31,518,'View from the component side',12,teal,bold)
para(31,538,'USB-C faces down. Gold dots mark pin 1. Check each wire before applying power.',280,11.8,15)
end()

frame(10,'Placement','What changed on the same 38 × 54 mm board')
for name,width,cx,caption in [('views/board-f.png',38,169,'Rev F     /     82 parts'),('board.png',38,456,'Rev G     /     84 parts')]:
    path=doc/name
    with Image.open(path) as im:
        iw,ih=im.size
        left,top,right,bottom=im.getbbox()
    scale=width*5.88/(right-left)
    c.drawImage(str(path),cx-(left+right)*scale/2,H-500-(ih-bottom)*scale,iw*scale,ih*scale,mask='auto')
    txt(cx-c.stringWidth(caption,bold,14)/2,537,caption,14,teal,bold)
    if name=='board.png':
        # KiCad top-view pixel registration from the four 3 mm plated bores.
        assert abs(iw/ih-1568/2296)<.012
        for ref,label,rad in [('J2','1',14),('C26','2',8),('C25','3',8)]:
            r=positions[ref]
            px=(249+(float(r['x_mm_from_left'])-3.65)*1069/30.70)*iw/1568
            py=(335+(float(r['y_mm_from_top'])-3.65)*1626/46.70)*ih/2296
            x=cx+(px-(left+right)/2)*scale
            y=500+(py-bottom)*scale
            for color,lw in [(ink,3.7),(gold,1.9)]:
                c.setStrokeColor(colors.HexColor(color))
                c.setLineWidth(lw)
                c.circle(x,H-y,rad,stroke=1,fill=0)
                c.line(x+rad,H-y,590,H-y)
            c.setFillColor(colors.HexColor(ink))
            c.circle(600,H-y,11,fill=1,stroke=1)
            txt(596.4,y+4.5,label,13,'#FFFFFF',bold)
notes([('1    Programming access','J2 moved inward by 0.14 mm. Its new clock route clears the adjacent contact. Check cable access through the deck slot on the first print.'),
       ('2    Serial return path','Both main UART lines stay on top. C26 gives the bottom probe branches an AC return path near U4. Check the waveform with TP3 open and probed.'),
       ('3    USB protection','C25 sits beside D2. We reduced R12 and R13 on the CC sense lines from 100 to 27 kilohms. Verify current detection before allowing faster charging.')],645,147,278)
txt(42,559,f'All branches included     /     Track length {old["track_mm"]:,.1f} to {new["track_mm"]:,.1f} mm     /     Total vias {old["vias"]} to {new["vias"]}     /     Ground vias {layout["ground_vias"]} on Rev G',11.5,gray,bold)
end()

frame(11,'Fit and bring-up','What the draft establishes')
pic('../board.png',29,92,362,460)
x=420
for j,(head,body) in enumerate([
    ('Nominal fit',f'The assembly passed {fit["tests"]:,} CAD checks. {fit["nearest_parts"][0]} and {fit["nearest_parts"][1]} are {fit["minimum_component_gap_mm"]:.2f} mm apart. Including the hood and ears, the case is 69.4 × 102 × 49.4 mm. The pole rails increase depth to 58.4 mm.'),
    ('One fit plate',f'The Adventurer 5M Pro slice estimates {weight} g of PLA and {hours} h {minutes} min {seconds} s for the case parts and fit gauges. Outdoor service requires a qualified material and a weather test.'),
    ('Power checks','Start with a battery simulator. Check the thermistor, independent pack protection, charge temperature limits and source transitions. The charger can dissipate over 1 W in a closed case.'),
    ('Parts budget',f'The parts list estimates ${parts_usd:.2f} per station for 84 parts. Add fabrication, filled vias, assembly, hardware, cables, pack, solar, freight and tax. Confirm stock and the final quote.')]):
    y=121+111*j
    txt(x,y,head,17,ink,bold);para(x,y+23,body,495,13.4,17.5)
end()
frame(12,'Mounting','Two ties and four magnets on a curved back')
pic('saddle.jpg',31,98,427,354)
pic('pole-side.jpg',469,98,460,354)
txt(31,482,'Rear cutaway',16,ink,bold)
para(31,506,'The pole is hidden and the plastic over the magnets is transparent here. The printed back stays closed. Bond the keyed rails into the two recesses.',421,13,17)
txt(471,482,'76.2 mm outside diameter',16,ink,bold)
para(471,506,'Thread both ties through the tray. Seat the rails, tighten evenly and add an independent tether. Check slipping and rotation on the actual pole.',443,13,17)
end()
frame(13,'Bench reference','Probe the station with USB-C facing down')
pic('../board.png',315,75,330,490)
# 1:1 board-local mapping from the four plated hole centers on the KiCad render.
with Image.open(doc/'board.png') as im:
    assert abs(im.width/im.height - 1568/2296)<.012
sx,sy=(592.39-367.40)/(34.35-3.65),(491.10-148.90)/(50.35-3.65)
for first,heading,left in [(5,'Sensor bus',True),(9,'Power path',True),(1,'UART at the MCU',False)]:
    for i in range(4):
        ref='TP'+str(first+i)
        row=positions[ref]
        x=367.40+(float(row['x_mm_from_left'])-3.65)*sx
        y=148.90+(float(row['y_mm_from_top'])-3.65)*sy
        if not i:txt(32 if left else 668,y-26,heading,17,ink,bold)
        color='#9D401C' if ref=='TP11' else teal
        txt(33 if left else 668,y+4.7,ref,12.7,color,bold)
        txt(92 if left else 723,y+4.7,row['value'],13.2,ink,bold)
        c.setLineWidth(.95)
        c.setStrokeColor(colors.HexColor(color))
        c.line(190 if left else 654,H-y,x+(-8 if left else 8),H-y)
        c.setFillColor(colors.HexColor(color))
        c.circle(x+(-8 if left else 8),H-y,1.65,stroke=0,fill=1)
txt(32,442,'Treat TP11 as live',16,'#9D401C',bold)
para(32,465,'PACK connects directly to J4 before the shunt. Keep loose clips clear. Start with a current-limited battery simulator. Use all three rows for measurements only.',265,13,17.4)
txt(668,127,'Three rows at 2.54 mm pitch',16,ink,bold)
para(668,150,'Each row starts with ground. The 1.8 mm pads have 1.0 mm plated holes. Both faces are exposed.',252,13,17.4)
para(668,349,'Use high-impedance probes. The USB bridge can drive RX. Keep the harness short on the shared sensor bus.',250,13,17.4)
txt(668,453,'Four ground connections',16,ink,bold)
para(668,476,'H1 to H4 have 6 mm exposed lands on both sides of each 3 mm hole. Conductive screws can ground attached hardware.',253,13,17.4)
end()
frame(14,'Mounting','Pole fit and restraint')
subprocess.run(['rsvg-convert',str(ROOT/'mechanical/home/pole-section.svg'),'-o',str(img/'pole-section.png')],check=True)
pic('pole-section.png',30,88,900,413)
para(35,526,'Fit two outdoor ties, nominally 350 × 4.8 × 1.3 mm. Each closed path is 270.1 mm. Check the locks, tether, weather exposure and radio link on a sample. Magnetic holding force and tie capacity are unverified.',884,13.5,17)
end()
c.save()

# The printable guides use the same artwork and labels as the review.
for page,name in [(9,'connectors'),(10,'placement'),(13,'probes')]:
    subprocess.run(['pdftocairo','-f',str(page),'-l',str(page),'-scale-to','1800','-png',
                    '-singlefile',str(doc/'review.pdf'),str(img/name)],check=True)
