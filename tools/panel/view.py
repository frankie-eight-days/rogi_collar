"""Inspect both closed archives using Gerbonara 1.5.0 and librsvg. All layers viewed from top."""
from pathlib import Path
import sys
import subprocess
import json
import gerbonara as g

def inspect(folder,out):
    source=next(folder.glob('*.zip'))
    board=g.LayerStack.open(source)
    many=folder.name=='six-up'
    assert len(board.graphic_layers)==11
    assert len(board.drill_pth.objects)==(1050 if many else 175)
    assert len(board.drill_npth.objects)==(100 if many else 4)
    layers={k:layer for k,layer in board.graphic_layers.items()}
    layers.update(PTH=board.drill_pth,NPTH=board.drill_npth)
    stats={str(k):len(v.objects) for k,v in layers.items()}
    print(folder.name,stats)
    assert all(stats.values())
    bg='#0d212f'
    colors=dict(copper='#287477',mask='#e7b251',silk='#f5fcff',paste='#fef4ba',outline='#c6dce4',
                PTH='#101824',NPTH='#ff7370')
    items=['<svg viewBox="0 0 2160 2304" xmlns="http://www.w3.org/2000/svg">',
           f'<rect width="2160" height="2304" fill="{bg}"/>']
    def label(x,y,value,size,color='#eef7f9'):
        items.append(f'<text x="{x}" y="{y}" fill="{color}" font-family="Helvetica, sans-serif" font-size="{size}">{value}</text>')
    label(40,62,('ROGI    /    D1     +     SIX-UP' if many else 'ROGI    /    D1     +     SINGLE')+'     •     GERBER AND DRILL REVIEW',36)
    label(40,111,'Top view throughout     /     Teal copper     /     Amber openings     /     Cream paste     /     White silk     /     Dark vias     /     Red NPTH',29,'#9ecbd1')
    for i,(side,name) in enumerate([('top','01    Front'),('bottom','02    Rear through board'),('inner_1','03    In1    /    Ground'),('inner_2','04    In2    /    Power')]):
        x,y=40+1080*(i%2),212+1080*(i//2)
        label(x,y-24,name,32)
        zoom=10 if many else 33
        items.append(f'<g transform="translate({x+500},{y+500}) scale({zoom},-{zoom}) translate(-100,100)">')
        for kind in ('copper','mask','paste','silk','PTH','NPTH','outline'):
            key=kind if kind in ('PTH','NPTH') else ('mechanical' if kind=='outline' else side,kind)
            if key not in layers: continue
            items.extend(map(str,layers[key].svg_objects(fg=colors[kind], bg=bg)))
        items.append('</g>')
    items.append('</svg>')
    subprocess.run(['rsvg-convert','-o',str(out/(folder.name+'-cam.png'))],input='\n'.join(items).encode(),check=True)
    return stats

if __name__=='__main__':
    src,dest=map(Path,sys.argv[1:3])
    (dest/'viewer.json').write_text(json.dumps({n:inspect(src/n,dest) for n in ('six-up','single')},indent=2)+'\n')
