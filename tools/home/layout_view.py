"""Rogi Home component and routing views. Use KiCad's Python, on a saved board.

Run after check_layout.py and compare_routes.py. Copper and silk are KiCad CLI SVG plots. The
annotated placement and routing drawings are read-only overlays derived
from the same PCB, in mm as viewed through the front of the board.
"""
import csv, json, subprocess, gc, re, html, hashlib, tempfile, sys, os
from pathlib import Path
import pcbnew as pcb
gc.disable()
repo=Path(__file__).resolve().parents[2]
root=Path(os.environ.get('ROGI_LAYOUT_ROOT',repo)).resolve()
src=root/'hardware/home/rogi-home.kicad_pcb'
out=root/'docs/home'
cfg=json.loads((out/'layout.json').read_text())
assert hashlib.sha256(src.read_bytes()).hexdigest()==cfg['board_sha256']
model=pcb.LoadBoard(str(src))
parts={p.GetReference():p for p in model.GetFootprints()}
positions={p['reference']:p for p in csv.DictReader((out/'placement.csv').open())}
assert parts.keys()==positions.keys()
assert cfg['revision']==model.GetTitleBlock().GetRevision()=='G'
assert len(parts)==cfg['positions']==101 and cfg['fitted']==84
def pt(q):return [round(i-100,5) for i in pcb.ToMM(q)]
def s(q):return html.escape(str(q),quote=True)
def label(x,y,text,sz,fg='#152f3a',w=550,anchor='start'):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{fg}" font-size="{sz}" font-weight="{w}">{s(text)}</text>'
def box(x,y,w,h,fill,r=0):
    return f'<rect x="{x:.5f}" y="{y:.5f}" width="{w:.5f}" height="{h:.5f}" fill="{fill}" rx="{r}"/>'
def dot(x,y,r,fill):
    return f'<circle cx="{x}" cy="{y}" r="{r:.5f}" fill="{fill}"/>'
def group(content,attr=''):return '<g '+attr+'>'+content+'</g>'
def tag(name,content,net='',ref=''):
    attrs=f'class="{name}"'
    if net:attrs+=f' data-net="{s(net)}"'
    if ref:attrs+=f' data-ref="{s(ref)}"'
    return group(content,attrs)
ink='#112938';teal='#00695e';gold='#ffce7b';white='#fbfbf6'
front='#ff8769';bottom='#67bfea';ground='#78b8a9';board='#102b3a'
fills={'F.Cu':front,'B.Cu':bottom,'In1.Cu':'#44bfa3','In2.Cu':'#cca5f5','F.Silkscreen':'#fbf3c8','B.Silkscreen':'#fbf3c8'}
blocks={'Radio':['U1','J2'],'Weather':['U11','U12','J5'],'Storage':['U13'],'Power':['U5','U6','U7','U8','L1','J3','J4','Q1','Q2','Q3'],'Metering':['U9','U10','R27','R28','R29'],'USB':['U2','U3','U4','J1','D2'],'Status':['D1','D3'],'Test points':['TP'+str(i) for i in range(1,13)]}
part_names=dict(U1='STM32 + LoRa',U2='USB to UART',U3='USB supply',U4='UART interface',U5='Charger',U6='Buck-boost',U7='USB current limit',U8='Source selection',U9='Current monitor',U10='Fuel gauge',U11='Temperature and humidity',U12='Barometer',U13='16 MiB flash',J1='USB-C',J2='Tag-Connect',J3='Solar',J4='Battery',J5='Expansion',D1='RX',D3='TX',D2='USB protection',L1='Inductor')
blocks['Radio'].append('C26')
blocks['Power'].extend(['C13','C14','C15'])
blocks['USB'].extend(['C25','R12','R13'])
part_names.update(C25='ESD rail bypass',C26='UART return bypass',R12='CC1 to ADC',R13='CC2 to ADC')
inks=['#1d635f','#685490','#1d635f','#905020','#2a6489','#325186','#923f5b','#974719']
colors={r:inks[i] for i,k in enumerate(blocks) for r in blocks[k]}
routes={'F.Cu':[],'B.Cu':[]};holes=[];pads=[];labels=[];atlas=[];nets={};refs={};via_metals=[]
def netinfo(n):return nets.setdefault(n,{'pins':[],'vias':0,'mm':0})
for t in model.GetTracks():
    name=t.GetNetname()
    n=netinfo(name)
    if t.GetClass()=='PCB_VIA':
        x,y=pt(t.GetPosition());r=pcb.ToMM(t.GetWidth(pcb.F_Cu))/2
        n['vias']+=1
        via_metals.append(tag('via',dot(x,y,r,'#88b3b5' if name=='GND' else '#f8da9d'),name))
        holes.append(dot(x,y,pcb.ToMM(t.GetDrill())/2,'#06151f'))
    else:
        layer=model.GetLayerName(t.GetLayer())
        x,y=pt(t.GetStart());a,b=pt(t.GetEnd());w=pcb.ToMM(t.GetWidth())
        n['mm']+=pcb.ToMM(t.GetLength())
        routes[layer].append(tag('track',f'<path d="M{x},{y}L{a},{b}" stroke="{fills[layer]}" stroke-width="{w:g}" stroke-linecap="round"/>',name))
assert len(via_metals)==cfg['vias'] and sum(map(len,routes.values()))==cfg['tracks']
for n in nets.values():n['mm']=round(n['mm'],3)
def reflected_rect(x,y,w,h,r,c,rot):
    return group(box(-w/2,-h/2,w,h,c,r),f'transform="translate({x} {y}) rotate({-rot})"')
for ref,row in positions.items():
    fp=parts[ref]
    x,y=pt(fp.GetPosition());vertical=int(float(row['angle_deg']))%180!=0
    refs[ref]=dict(x=x,y=y,value=row['value'],name=part_names.get(ref,''),pads=[],angle=row['angle_deg'])
    footprint=[]
    for p in fp.Pads():
        net=p.GetNetname();pin=p.GetNumber()
        u,v=pt(p.GetPosition());w,h=pcb.ToMM(p.GetSize());a=p.GetOrientationDegrees()
        if net:
            netinfo(net)['pins'].append(ref+'.'+pin)
            refs[ref]['pads'].append([pin,net])
        if p.GetDrillSize().x:
            dx,dy=pcb.ToMM(p.GetDrillSize())
            holes.append(reflected_rect(u,v,dx,dy,min(dx,dy)/2,'#06151f',a))
        if not pin:
            if ref=='J2':footprint.append(dot(u,v,w/2,'#779199'))
            continue
        r=pcb.ToMM(p.GetRoundRectCornerRadius()) if p.GetShape()==pcb.PAD_SHAPE_ROUNDRECT else (min(w,h)/2 if p.GetShape() in [pcb.PAD_SHAPE_CIRCLE,pcb.PAD_SHAPE_OVAL] else 0)
        elem=reflected_rect(u,v,w,h,r,gold,a)
        pads.append(tag('pad',elem,net,ref))
        footprint.append(reflected_rect(u,v,w,h,r,'#92aeb4',a))
    if ref.startswith('TP'):
        atlas.append(tag('part',dot(x,y,1.07,'#974719')+label(x,y+.16,ref,.50,white,700,'middle'),'',ref))
        continue
    if ref.startswith('H'):
        atlas.append(tag('part',dot(x,y,3.0,'#dbab58')+dot(x,y,1.50,white)+label(x,y+.21,ref,.58,ink,650,'middle'),'',ref))
        continue
    shapes={'U1':(19.4,13.3),'U2':(9.6,3.7),'U3':(1.65,2.75),'U4':(2.1,2.2),'U5':(3,3),'U6':(2.36,1.95),'U7':(1.8,2.6),'U8':(1.7,1.45),'U9':(4,4),'U10':(2.1,2.1),'U11':(1.57,1.55),'U12':(2,2),'U13':(5.36,5.4),'D2':(2.95,1.62),'J1':(8.9,6.55),'J2':(3.24,1.34),'J3':(3.75,2.6),'J4':(4.7,2.6),'J5':(6.42,2.68),'L1':(1.78,2)}
    w,h=shapes.get(ref,(1.62,2.81) if ref[0]=='Q' else (2.24,1.2) if ref[0]=='D' else (2.34,1.19) if '1206' in row['footprint'] else (1.87,1.08) if '0805' in row['footprint'] else (1.55,.85) if '0603' in row['footprint'] else (1.23,.66))
    if vertical and ref not in shapes:w,h=h,w
    cx=x;cy=y+(0 if ref=='J2' else .22 if ref=='J1' else 0)
    color=colors.get(ref,'#425e6c')
    lo=min(w,h);long=max(w,h)
    fsize=min(.63*lo,long/(.7*len(ref)+.15),1.16 if ref.startswith(('U','J')) else .82)
    ang=-90 if h>w*1.4 and w<1.5 else 0
    if ref in ('U10','U11','U12','U13','U7','U8','U6'):fsize=min(.84,w/(len(ref)*.69+.2))
    if ref=='U1':fsize=1.7;cy=y
    body=box(cx-w/2,cy-h/2,w,h,color,min(.19,lo*.18))
    mark=group(label(0,fsize*.355,ref,fsize,white,700,'middle'),f'transform="translate({cx} {cy}) rotate({ang})"')
    if ref in ('U1','U2','J1','U13'):
        caption={'U1':'STM32 + LoRa','U2':'USB to UART','J1':'USB-C','U13':'Flash'}[ref]
        mark+=label(cx,cy+(2.1 if ref=='U1' else 1.28 if ref=='J1' else 1.17),caption,.78 if ref=='U1' else .61,white,500,'middle')
    if ref=='U1':mark+=dot(25.8,17.05,1.16,'#f6cf84')+dot(25.8,17.05,.66,white)+dot(25.8,17.05,.24,ink)
    atlas.append(tag('part',''.join(footprint)+body+mark,'',ref))
    if ref.startswith(('U','J','Q','L','D')):
        labels.append(tag('part',box(cx-w/2,cy-h/2,w,h,'#143747',.13)+mark,'',ref))
base=box(0,0,38,54,board,2.5)
place=box(0,0,38,54,'#e2ecec',2.5)+''.join(atlas)
through=''.join(holes)
viewparts=''.join(labels)
both=''.join(routes['B.Cu']+routes['F.Cu']+pads+via_metals)+through
def panel(x,y,contents,scale):
    return group(contents,f'transform="translate({x} {y}) scale({scale})"')
def svg(w,h,body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Helvetica Neue,Arial,sans-serif">'+body+'</svg>'
page=box(0,0,1380,1090,'#f9faf6')+box(0,0,1380,6,teal)
page+=label(44,44,'ROGI    /    HOME STATION     +     FIELD RELAY',16,teal,700)+label(1336,44,'REV G     /     38 × 54 mm     /     FOUR LAYERS',16,teal,700,'end')
page+=label(42,99,'Component placement',35,ink,700)+label(735,99,'Outer-layer routing',35,ink,700)
page+=panel(44,135,place,15.75)+panel(741,135,base+both,15.75)
page+=label(44,1060,'Component side up   ·   USB-C at bottom   ·   84 fitted parts',19,ink,500)
for x,c,t in [(742,'#d74d38','Front'),(852,'#277aad','Back'),(961,'#b4771f','Pads')]:
    page+=dot(x+7,1054,7,c)+label(x+23,1060,t,18,ink,600)
page+=label(1333,1060,'Pours hidden for clarity',18,'#526770',500,'end')
with tempfile.TemporaryDirectory() as tmp:
    tmp=Path(tmp)
    plots=Path(sys.argv[1]) if len(sys.argv)>1 else tmp
    f=tmp/'overview.svg';f.write_text(svg(1380,1090,page))
    for name,flags in [('layout.png',['-w','2208']),('layout.pdf',['-f','pdf'])]:
        subprocess.run(['rsvg-convert',*flags,str(f),'-o',str(out/name)],check=True)
    def get_plot(name):
        dest=plots/(name+'.svg')
        if plots==tmp:
            subprocess.run(['kicad-cli','pcb','export','svg','-l',name,'--mode-single','--page-size-mode','2','--drill-shape-opt','2','--exclude-drawing-sheet','-o',str(dest),str(src)],check=True)
        raw=dest.read_text()
        assert '37.9984 53.9750' in raw and 'Image generated by PCBNEW' in raw
        data=raw[raw.index('<g '):raw.rindex('</svg>')]
        return re.sub('#[A-F0-9]{6}',lambda m:'#071623' if m[0]=='#FFFFFF' else fills[name],data)
    images={k:base+get_plot(k) for k in fills}
print('Plots and layout',len(parts),len(nets),cfg['board_sha256'])
def layer(id,stuff):
    return group(stuff,f'id="{id}"')
layers=[layer("positions",place),layer("routes",base+layer("back",''.join(routes['B.Cu']))+layer("front",''.join(routes['F.Cu']))+layer("pads",''.join(pads))+''.join(via_metals)+through)]
layers.extend(layer(k.replace('.',''),v) for k,v in images.items())
# Bind the route ranking to the exact board used for the plotted layers.
check=json.loads((out/'layout-check.json').read_text())
assert check['after_pcb_sha256']==cfg['board_sha256']
for row in csv.DictReader((out/'routes.csv').open()):
    n=nets[row['net']]
    assert abs(n['mm']-float(row['G_mm']))<.005 and n['vias']==int(row['G_vias'])
    n.update(before=float(row['F_mm']),prior_vias=int(row['F_vias']))
# Reuse the exact Rev F plots, pad membership and placements from the pinned
# checkpoint. Prefix all its SVG IDs. Analysis tools consume the G IDs only.
old=subprocess.check_output(['git','show',check['checkpoint']+':docs/home/layout.html'],cwd=repo,text=True)
assert check['before_pcb_sha256'][:12] in old
prior,_=json.JSONDecoder().raw_decode(old.split('const data=',1)[1])
assert prior['nets'].keys()==nets.keys() and len(prior['parts'])==99
for key,previous in prior['nets'].items():
    if 'before' in nets[key]:
        assert abs(previous['mm']-nets[key]['before'])<.005
        assert previous['vias']==nets[key]['prior_vias']
old_layers=old[old.index('<g id="positions">'):old.index('<circle id="marker"')]
assert re.findall(r' id="([^"]+)"',old_layers)==['positions','routes','back','front','pads',*[k.replace('.','') for k in fills]]
layers.append(old_layers.replace(' id="',' id="prior-'))
meta=dict(parts=refs,nets=nets,blocks=blocks,colors=colors,prior=prior,checkpoint=check['before_pcb_sha256'][:12],
          current=cfg['board_sha256'][:12])
template=Path(__file__).with_name('layout_view.html').read_text()
payload=template.replace('<!--BOARD-->',''.join(layers)).replace('/*DATA*/',json.dumps(meta,separators=(',',':')).replace('<',r'\u003c')).replace('BOARD_ID',cfg['board_sha256'][:12])
(out/'layout.html').write_text('\n'.join(line.rstrip() for line in payload.splitlines())+'\n')
