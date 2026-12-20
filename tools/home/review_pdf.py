"""Rebuild the illustrated Rev E station review from the saved CAD renders."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.utils import simpleSplit
from PIL import Image
import subprocess
import json, hashlib

ROOT=Path(__file__).resolve().parents[2]
doc=ROOT/'docs/home'
img=doc/'views'
layout=json.loads((doc/'layout.json').read_text())
fit=json.loads((ROOT/'mechanical/home/fit.json').read_text())
assert layout['board_sha256']==hashlib.sha256((ROOT/'hardware/home/rogi-home.kicad_pcb').read_bytes()).hexdigest()
assert not fit['interferences'] and fit['components']==layout['fitted']==82
W,H=960,608
c=canvas.Canvas(str(doc/'review.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Rogi Home | Station E design review')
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
    txt(31,30,'ROGI    /    STATION E',11,teal,bold)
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
txt(34,46,'ROGI    /    STATION E',11,'#88D9CE',bold)
txt(33,175,'Rogi Home',48,'#FFFFFF',bold)
txt(35,216,'Gateway and field relay',21,'#FFFFFF')
para(35,265,'The station will send Pierogi’s GPS fixes to the Mac mini at home. With relay firmware, the same board can forward LoRa packets and record local weather outdoors.',265,15.5,22,'#D3E3E5')
box(35,411,52,3,gold)
txt(35,451,'66 × 93 × 43 mm',22,'#FFFFFF',bold)
txt(35,476,'Case body with the cover fitted',13,'#CFDFDF')
txt(35,497,'About 268 mm tall with the whip',13,'#CFDFDF')
txt(35,579,'REV E    /    DECEMBER 2026',10,'#88D9CE',bold)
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
       ('03    Mounting','Install four magnets and bond their caps before fitting the battery. Two cable ties pass through the back of the tray. The cover comes off with the ties in place.')],634,117,285)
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

frame(6,'Electronics','The routed 40 × 60 mm board')
pic('board.jpg',29,88,583,472)
notes([('82 fitted components','All packages sit on the front. The six gold contacts accept the no-legs Tag-Connect cable. The inductor now sits alongside the converter. Each switch trace measures 2.16 mm.'),
       ('Local history','The E77 has 256 KiB of flash shared with firmware. A separate 16 MiB SPI flash holds about 32 days at the proposed mixed logging rate. Live collar fixes take priority.'),
       ('Verification','KiCad reports zero ERC and DRC violations, zero missing connections and a clean schematic comparison. Test the charger temperature, radio and USB power transitions before deployment.')],636,118,286)
end()

frame(7,'Copper','')
pic('../copper.png',12,38,936,441)
para(33,500,'The inner layers provide continuous ground and 3.3 V references. The outer pours differ by 5.03 percentage points overall. The most uneven local area is under the radio.',420,13.1,17)
para(493,500,'Both primary USB traces measure 11.49 mm. A field model gives about 91–93 ohms differential for the close parallel section. The connector and ESD transitions need measurement.',420,13.1,17)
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
for y,x1,x2 in [(275,299,358),(414,299,358),(190,640,590)]:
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
socket(31,245,'J4    Battery','3-pin JST SH    /    SHR-03V-S-B','1  Pack +     2  10k NTC     3  Pack -','Pin 1 is on the left.')
socket(31,384,'J3    Solar input','2-pin JST SH    /    SHR-02V-S-B','1  Regulated 5 V     2  GND','Pin 1 is on the right.')
socket(652,160,'J5    Optional expansion','5-pin JST SH    /    SHR-05V-S-B','1  3V3    2  GND    3  SCL    4  SDA    5  PA9','Pin 1 is on the right.')
txt(652,290,'Pre-crimped leads',17,ink,bold)
para(652,313,'JLC installs the headers. Supply your own 1.0 mm SH leads. Pre-crimped wires let you skip the crimp tool.',270,13.2,17)
link(652,381,'Amazon US  /  elechawk bench kit','https://www.amazon.com/dp/B0D2MQ85LK')
txt(652,430,'Check the battery plug',17,ink,bold)
para(652,453,'The reference pack has a 1.25 mm Molex plug. Specify the J4 lead on the pack or use an insulated adapter. Verify polarity and the thermistor before charging.',272,13.2,17)
txt(31,518,'View from the component side',12,teal,bold)
para(31,538,'USB-C faces down. Match each wire to its numbered pad before applying power.',280,11.8,15)
end()

frame(10,'Placement','The two layouts at the same scale')
for name,width,cx,caption in [('rev-d/board.png',48,184,'Rev D     /     48 × 66 mm'),('board.png',40,484,'Rev E     /     40 × 60 mm')]:
    path=doc/name
    with Image.open(path) as im:
        iw,ih=im.size
        left,top,right,bottom=im.getbbox()
    scale=width*5.88/(right-left)
    c.drawImage(str(path),cx-(left+right)*scale/2,H-500-(ih-bottom)*scale,iw*scale,ih*scale,mask='auto')
    txt(cx-c.stringWidth(caption,bold,14)/2,537,caption,14,teal,bold)
notes([('24.2% less board area','Removing the particle sensor also freed the space used by its power supply, connector and interface. The board now carries 82 parts, down from 93.'),
       ('Shorter switch traces','U6 and L1 moved closer together. Each switching trace went from 5.18 mm to 2.16 mm. The bypass capacitors sit directly above and below U6.'),
       ('Functional groups','The flash sits below J5. The solar and pack circuits follow their headers. The RX and TX LEDs sit above the charge controls. USB-C, ESD protection and the serial bridge line up vertically.')],641,131,279)
end()

frame(11,'Fit and bring-up','What the draft establishes')
pic('../board.png',29,92,362,460)
x=420
for j,(head,body) in enumerate([
    ('Nominal fit',f'The assembly passed {fit["tests"]:,} modeled clearance and insertion checks. The envelope with the hood and mounting ears is 69.4 × 102 × 49.4 mm. Verify screw fit, cable routing and drip paths on a print.'),
    ('One fit plate','The Adventurer 5M Pro slice estimates 113 g of PLA and 3 h 1 min for the case parts and fit gauges. Outdoor service requires a qualified material and a weather test.'),
    ('Power checks','Start with a battery simulator. Check the thermistor, independent pack protection, charge temperature limits and source transitions. The charger can dissipate over 1 W in a closed case.'),
    ('Parts budget','Board components are estimated at $35.36 per station, down $18.01 including the removed sensor. Add fabrication, assembly, hardware, cables, battery, solar, freight and tax. No order or print was sent.')]):
    y=121+111*j
    txt(x,y,head,17,ink,bold);para(x,y+23,body,495,13.4,17.5)
end()
frame(12,'Mounting','Two ties secure the tray to the pole')
pic('pole-full.jpg',31,96,286,453)
pic('pole-side.jpg',332,96,295,263)
txt(332,389,'Side entry',16,ink,bold)
para(332,412,'Thread a tie through each tunnel before putting the station against the pole. Guide both tips around the pole, latch the heads to one side and trim the tails.',287,13.1,17.5)
notes([('93 mm body','The two 6 × 2.2 mm channels sit 72 mm apart. They run through the solid back, clear of the battery and the four Ø12 × 3 mm magnets.'),
       ('76.2 mm example pole','The modeled path takes 270 mm per tie. Start with two outdoor ties about 350 mm long, with a strap up to 4.8 mm wide and 1.3 mm thick. Verify the actual length and tip fit.'),
       ('Before field use','Keep the whip upright. Use the tether holes for an independent restraint. Check for sliding, rotation, water entry and RF performance on the intended mount. The render shows a nominal fit.')],654,119,267)
end()
c.save()

# The two printable guides use the same artwork and labels as the review.
for page,name in [(9,'connectors'),(10,'placement')]:
    subprocess.run(['pdftocairo','-f',str(page),'-l',str(page),'-scale-to','1800','-png',
                    '-singlefile',str(doc/'review.pdf'),str(img/name)],check=True)
