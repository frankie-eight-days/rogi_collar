"""Build the printable review after regenerating the measurements and diagrams."""
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from pathlib import Path
from PIL import Image
import json, hashlib
out=Path('docs/home/physics')
sha=hashlib.sha256(Path('hardware/home/rogi-home.kicad_pcb').read_bytes()).hexdigest()
assert sha==json.load(open(out/'shunt.json'))['board_sha256']==json.load(open(out.parent/'layout.json'))['board_sha256']
W,H=980,726
c=canvas.Canvas(str(out/'review.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Rogi Home Rev F  |  Electrical layout review')
c.setAuthor('Rogi')
ink='#102e38';gray='#425963';teal='#00716e';red='#ad361c';paper='#fbfbf9'
def box(x,y,w,h,color):
    c.setFillColor(HexColor(color)); c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def txt(x,y,s,sz=13,color=ink,b=False):
    c.setFont('Helvetica-Bold' if b else 'Helvetica',sz)
    c.setFillColor(HexColor(color));c.drawString(x,H-y,s)
def para(x,y,s,width,sz=13.5,leading=18,color=gray):
    for part in simpleSplit(s,'Helvetica',sz,width):
        txt(x,y,part,sz,color)
        y+=leading
    return y
def url(x,y,label,dest):
    txt(x,y,label,11,teal,True)
    size=c.stringWidth(label,'Helvetica-Bold',11)
    c.linkURL(dest,(x,H-y-2,x+size,H-y+11),relative=0,thickness=0)
    return x+size+20
def image(path,x,y,w,h):
    with Image.open(path) as im:
        r=min(w/im.width,h/im.height);sw=im.width*r;sh=im.height*r
    c.drawImage(str(path),x+(w-sw)/2,H-y-(h+sh)/2,sw,sh,mask='auto')
def page(name,title):
    c.bookmarkPage(name);c.addOutlineEntry(title,name)
    box(0,0,W,H,paper)
def foot(num):
    txt(889,705,f'{num:02}   /   07',11,gray,True)
    c.showPage()
page('review','Action list')
box(0,0,W,6,teal)
txt(42,48,'ROGI HOME     /     REV F                                      38 × 54 mm    /    FOUR LAYERS',11,teal,True)
txt(42,102,'Electrical layout review',36,ink,True)
txt(42,140,'Keep the floorplan. Resolve the local issues before ordering.',19,ink,True)
image(out.parent/'board.png',30,161,309,461)
for j,(head,body,link) in enumerate([
    ('01    Charger heat and USB current permission','Provide a heat path under U5. R12 and R13 are each 100 kOhm against a 50 kOhm ADC limit. Keep charging disabled until the current decision and temperature rise are verified.','power'),
    ('02    Programming clearance','SWCLK comes within 0.159 mm of J2 pin 2. The cable drawing requires 0.508 mm. Shift the plug footprint inward and reroute the clock.','contacts'),
    ('03    Radio and measurement accuracy','The flash clock passes under the modeled IPEX location. R29 has an early sense tap that adds roughly 1% to measured battery current.','radio'),
    ('04    USB and reference changes','Keep the main data pair on top. Shorten the reversible links and improve the local ESD return. Check UART RX before adding any stitching.','returns')]):
    y=206+108*j
    txt(368,y,head,16.5,red if j<2 else teal,True)
    assert para(368,y+25,body,560,14,18.5)<y+108
    c.linkRect('',link,(368,H-y-5,933,H-y+18),relative=0,thickness=0)
box(41,628,897,1,'#c4d4d2')
txt(42,655,'Rechecked the saved design',13,teal,True)
txt(245,655,'Zero ERC, refilled DRC, schematic parity or unrouted findings. No hardware edits.',13,ink)
txt(42,682,'The checks cover geometry, 2-D fields and DC copper. RF sensitivity, ESD, waveforms and temperatures require hardware.',12,gray)
txt(42,705,'Board SHA-256    '+sha,10.4,gray)
foot(1)
items=[
('returns','Returns and reference changes','No unrelated plane gaps crossed the screened centerlines. Prioritize UART RX over slower control lines. The USB D- hop spans only 1.17 mm, so the distant bypass alone cannot establish its loop area. Keep PA9 slow and disable SWO when unused.',[('TI  /  Reference changes, p. 8','https://www.ti.com/lit/an/slla414a/slla414a.pdf#page=8')]),
('usb','USB data pair','D+ and D- tie the duplicate contacts over 5.04 and 4.03 mm of planar routing between pad centers. D- adds two barrels. Shorten the links toward the 3.5 mm recommendation. Add a local 100 nF bypass at D2.5 and test enumeration in both orientations.',[('USB-IF  /  Type-C 2.5, Table 3-5 note 2','https://www.usb.org/document-library/usb-type-cr-cable-and-connector-specification-release-25'),('ST  /  USBLC6, Fig. 17','https://www.st.com/resource/en/datasheet/usblc6-2.pdf#page=11')]),
('radio','Flash and receiver','Start by moving SCK outside the lower pad row. Keep an uninterrupted L2 return and preserve both adjacent module grounds. Compare weak-signal reception with flash logging idle and active. The IPEX coordinate is a CAD estimate.',[('Ebyte  /  E77-900M22S, section 4.1','https://www.cdebyte.com/Uploadfiles/Files/2022-6-28/20226281011337736.pdf#page=8')]),
('power','Thermal pad and converter','U5 can dissipate 1.13 W at 5.0 V in, 3.1 V at BAT and 593 mA before system load. Add multiple thermal vias with an approved paste and fill process. Bring C13 and C14 grounds closer to U6. Verify both CC paths before enabling elevated current.',[('TI  /  Charger, pp. 40-42 and 53','https://www.ti.com/lit/ds/symlink/bq24074.pdf#page=42'),('TI  /  Converter, p. 31','https://www.ti.com/lit/ds/symlink/tps63900.pdf#page=31'),('ST  /  ADC, Table 78','https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=116')]),
('shunt','Battery shunt','Run U9 pin 2 independently to the pack-side land of R29. The left layout adds about 4.7 to 5.9 mA at 593 mA in the two modeled contact cases. The right layout is a numerical study. Check charge and discharge against a calibrated current meter.',[('TI  /  INA3221 layout','https://www.ti.com/lit/ds/symlink/ina3221.pdf#page=39')]),
('contacts','Tag-Connect clearance','Shifting the clock toward the board edge alone leaves at most 0.471 mm at this trace width. Move J2 inward, route SWCLK straight out before turning and recheck the six contact clearances, rear slot and cable fit. The required clearance applies to the mating face.',[('Tag-Connect  /  TC2030-IDC-NL, note 2','https://www.tag-connect.com/wp-content/uploads/bsk-pdf-manager/2019/12/TC2030-IDC-NL-Datasheet-Rev-B.pdf#page=1')])]
for j,(k,t,s,links) in enumerate(items,2):
    page(k,t);image(out/(k+'.png'),4,0,972,586)
    box(0,590,W,136,'#e8f1ef')
    txt(42,617,'REVIEW ACTION',11,teal,True)
    assert para(42,643,s,895,14.3,18.5,ink)<701
    x=42
    for label,dst in links:x=url(x,705,label,dst)
    assert x<888
    foot(j)
c.save()
