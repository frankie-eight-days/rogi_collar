"""Build the printable review after regenerating the measurements and diagrams."""
from reportlab import rl_config
rl_config.useA85 = 0
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from pathlib import Path
from PIL import Image
import json, hashlib
out=Path('docs/home/physics')
sha=hashlib.sha256(Path('hardware/home/rogi-home.kicad_pcb').read_bytes()).hexdigest()
assert sha==json.load(open(out/'shunt.json'))['board_sha256']==json.load(open(out.parent/'layout.json'))['board_sha256']
# The narrative and rounded labels cover these exact two cuts only.
assert sha=='951de689048ad2742de5f2379d81c1152e23e6e29a1077d44962597fdd67ea86'
import csv
for key,field in [('clock-field','board_sha256'),('spreading','pcb_sha256')]:
    rows=list(csv.DictReader((out/(key+'.csv')).open()))
    assert set(r[field] for r in rows)=={sha,json.load(open(out/'shunt.json'))['before_sha256']}
W,H=980,726
c=canvas.Canvas(str(out/'review.pdf'),pagesize=(W,H),pageCompression=1,invariant=1)
c.setTitle('Rogi Home Rev F to G  |  Electrical layout comparison')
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
    txt(889,705,f'{num:02}   /   09',11,gray,True)
    c.showPage()
page('review','Rev F to G')
box(0,0,W,6,teal)
txt(42,47,'ROGI HOME     /     BASE STATION                                  38 × 54 mm    /    FOUR LAYERS',11,teal,True)
txt(42,101,'Rev F to G    /    Electrical layout',34,ink,True)
txt(42,137,'The same 38 × 54 mm footprint with shorter return paths and a clearer radio area.',17,gray)
cols=[55,395,594,801]
box(42,165,896,36,ink)
for x,label in zip(cols,['MEASURE','REV F','REV G','EVIDENCE']):txt(x,188,label,11,'#ffffff',True)
rows=[
('Flash clock distance from RF socket','0.20 mm','3.36 mm','radio','Geometry'),
('Clock field near RF socket at 1 mm','31.26 nT/mA','5.72 nT/mA','clock-field','Field model'),
('Main UART layer changes, TX + RX','2','0','returns','Geometry'),
('USB main line, each conductor','9.894 mm','9.608 mm','usb','Geometry'),
('USB clamp to nearest VBUS capacitor','21.29 mm','1.98 mm','usb','Geometry'),
('R12 and R13 to ADC, each','100 kOhm','27 kOhm','power','Schematic'),
('Ground vias inside U5 thermal pad','0','4','power','Geometry'),
('U5 pad to ideal L2 plane','60.09 K/W','3.07 K/W','spreading','Heat model'),
('R29 trace error at 593 mA','4.69-5.95 mA','0-0.024 mA','shunt','DC model'),
('J2 minimum contact clearance','0.159 mm','0.561 mm','contacts','Geometry')]
for i,(key,v0,v1,link,kind) in enumerate(rows):
    y=201+i*33
    box(42,y,896,33,'#e7f0ef' if i%2==0 else '#f3f5f4')
    for j,(x,label) in enumerate(zip(cols,[key,v0,v1,kind])):
        txt(x,y+21,label,13 if j<3 else 11,teal if j==2 else (ink if j==0 else gray),j==2)
    c.linkRect('',link,(42,H-y-33,938,H-y),relative=0,thickness=0)
txt(42,565,'84 fitted parts. Zero ERC, refilled DRC, parity or unrouted findings.',15,teal,True)
txt(42,594,'Specify filled and copper-capped vias under U5. Check USB in both orientations, particularly the D+ link.',14,ink)
txt(42,618,'Validate charger temperature, current permission and radio reception on a current-limited bench setup.',14,ink)
box(42,644,896,1,'#c4d4d2')
txt(42,670,'Select a row to see the evidence. The models compare layouts. They do not establish operating limits.',12,gray)
txt(42,705,'Rev G SHA-256    '+sha,10.4,gray)
foot(1)
items=[
('returns','Returns and reference changes','Rev F used 11.46 mm on L4 for the main receive path. Rev G leaves only the probe branches on L4. The longest UART via-to-bypass distance fell from 12.59 to 1.99 mm. C26 connects the reference planes nearby. Keep EXT_IO slow and disable SWO when unused.',[('TI  /  Reference changes, p. 8','https://www.ti.com/lit/an/slla414a/slla414a.pdf#page=8')]),
('usb','USB data pair','D+ and D- ties fell to 4.270 and 3.465 mm between pad centers. D- adds two barrels. D+ still exceeds 3.5 mm by this measure. Outside the lands the planar lengths are 2.820 and 2.015 mm. C25 sits 1.98 mm from D2.5. Test both plug orientations and hot plug.',[('USB-IF  /  Type-C 2.5, Table 3-5 note 2','https://www.usb.org/document-library/usb-type-cr-cable-and-connector-specification-release-25'),('ST  /  USBLC6, Fig. 17','https://www.st.com/resource/en/datasheet/usblc6-2.pdf#page=11')]),
('clock-field','Magnetic field comparison','The field per mA fell 82% in the marked region at 1 mm. At 0.5 and 2 mm the reductions were 93% and 51%. The model assumes a thin conductor above ideal ground. These data cannot predict receiver sensitivity or packet loss.',[]),
('radio','Flash and receiver','The four SPI routes now run around the module, retaining the L2 return. Clock length rose from 10.59 to 12.29 mm. SYS_RAW passes under U1 on L4 with two planes between. Verify the IPEX selector and compare weak-signal reception with flash idle and busy.',[('Ebyte  /  E77-900M22S, section 4.1','https://www.cdebyte.com/Uploadfiles/Files/2022-6-28/20226281011337736.pdf#page=8')]),
('power','Thermal pad and converter','U5 can dissipate 1.13 W before system load. Confirm via fill, capping and stencil coverage. C13 and C14 ground walks were both 6.42 mm. R12 and R13 now bound the ADC source at 32.42 kOhm initially. Use 160.5 cycles at 35 MHz. Check leakage with power off.',[('TI  /  Charger, pp. 40-42 and 53','https://www.ti.com/lit/ds/symlink/bq24074.pdf#page=42'),('TI  /  Converter, p. 31','https://www.ti.com/lit/ds/symlink/tps63900.pdf#page=31'),('ST  /  ADC, Table 79','https://www.st.com/resource/en/datasheet/stm32wle5cc.pdf#page=117')]),
('spreading','Thermal conduction model','The model holds L2 at a fixed temperature. It isolates heat flow through top ground copper, dielectric and plated barrels. The plane itself will warm in service. Measure case and pack temperatures with the lid closed before qualifying charging.',[('JLCPCB  /  Via covering','https://jlcpcb.com/help/article/pcb-via-covering')]),
('shunt','Battery shunt','U9.2 now reaches R29.1 independently. Trace error falls from 4.69-5.95 mA to 0-0.024 mA at 593 mA in two contact cases. The model omits shunt tolerance, solder and monitor error. Verify charge and discharge against a calibrated meter.',[('TI  /  INA3221 layout','https://www.ti.com/lit/ds/symlink/ina3221.pdf#page=39')]),
('contacts','Tag-Connect clearance','The minimum gap increased from 0.159 to 0.561 mm against a 0.508 mm requirement. The deck slot follows the connector. CAD leaves 0.856 mm from the plug to C6. Check the physical guide pins, rear access, battery clearance and repeated attachment.',[('Tag-Connect  /  TC2030-IDC-NL, note 2','https://www.tag-connect.com/wp-content/uploads/bsk-pdf-manager/2019/12/TC2030-IDC-NL-Datasheet-Rev-B.pdf#page=1')])]
for j,(k,t,s,links) in enumerate(items,2):
    page(k,t);image(out/(k+'.png'),4,0,972,586)
    box(0,590,W,136,'#e8f1ef')
    txt(42,617,'WHAT CHANGED    /    WHAT TO CHECK',11,teal,True)
    assert para(42,643,s,895,14.3,18.5,ink)<701
    x=42
    for label,dst in links:x=url(x,705,label,dst)
    assert x<888
    foot(j)
c.save()
