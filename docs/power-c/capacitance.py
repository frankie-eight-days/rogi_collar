"""Evaluate Samsung's DCBias curves for Rogi Rev C. Reads saved Samsung HTML or downloads it."""
import argparse, json
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

def samsung(part, cache):
    url='https://product.samsungsem.com/mlcc/'+part+'.do'
    path=cache/(part+'.html')
    raw=path.read_bytes() if path.exists() else urlopen(url,timeout=30).read()
    txt=raw.decode('utf-8')
    i=txt.index('"graphType" : "DCBias"')
    ch=json.JSONDecoder().raw_decode(txt[txt.rfind('{',0,i):])[0]['selectPartsList'][0]
    assert ch['partsName']==part and ch['degC']==25
    cur=ch['chartList'][0]
    assert cur['asixYOption']=='DeltaC'
    x,y=np.array([(float(pt['x']),float(pt['y'])) for pt in cur['data']]).T
    assert x[0]==0 and x[-1]>=4.2 and np.all(np.diff(x)>0)
    return (x,y),{'url':url,'temperature_C':ch['degC'],'signal_Vrms':ch['dsDcSign'],'frequency_Hz':ch['dsDcFre']}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--xml',type=Path,help='Optional KiCad XML netlist to verify physical pin connectivity.')
    ap.add_argument('--out',type=Path,default=Path(__file__).resolve().parent)
    ap.add_argument('--cache',type=Path,default=Path(__file__).resolve().parent)
    args=ap.parse_args()
    if args.xml:
        xml=ElementTree.parse(args.xml)
        pins={(n.get('ref'),n.get('pin')):net.get('name') for net in xml.findall('nets/net') for n in net.findall('node')}
        for ref,rail,cap in [('C202','/Power and protection/PACK_P','22u'),('C203','/V_SYS','22u'),('C603','/V_SYS','10u')]:
            assert pins[(ref,'1')]==rail and pins[(ref,'2')]=='GND'
            assert xml.find("components/comp[@ref='%s']"%ref).findtext('value')==cap
    ca,srca=samsung('CL10A226MO7JZN',args.cache)
    cb,srcb=samsung('CL10A106KP8NNN',args.cache)
    def cap22(v):return 22*(1+np.interp(v,*ca)/100)
    def cap10(v):return 10*(1+np.interp(v,*cb)/100)
    summary={'22uF':srca,'10uF':srcb,'description':'Linear interpolation of typical DC-bias curves, scaled separately to illustrate initial tolerance. No combined temperature or aging guarantee.','data':[]}
    for v in [2.5,2.7,3.,3.3,3.6,3.7,4.,4.2]:
        a,b=cap22(v),cap10(v)
        summary['data'].append({'V':v,'22uF_typ':a,'22uF_scaled_0.80':.8*a,'10uF_typ':b,'10uF_scaled_0.90':.9*b,'V_SYS_pair_typ':a+b,'V_SYS_pair_scaled':.8*a+.9*b})
    args.out.mkdir(exist_ok=True,parents=True)
    (args.out/'capacitance.json').write_text(json.dumps(summary,indent=2)+'\n')
    x=np.linspace(2.5,4.2,205)
    a,b=cap22(x),cap10(x)
    ink='#173744'; muted='#4e6471'; green='#007e73'; gold='#b7532a'; blue='#3b6296'
    plt.rcParams.update({'font.size':10,'font.family':'DejaVu Sans','text.color':ink,'axes.labelcolor':muted,'xtick.color':muted,'ytick.color':muted,'axes.edgecolor':'#ccd9dc'})
    fig,ax=plt.subplots(1,2,figsize=(12.5,5.4),dpi=160,facecolor='white')
    fig.subplots_adjust(left=.074,right=.966,bottom=.235,top=.746,wspace=.25)
    fig.text(.035,.92,'Rogi Rev C    /    Effective capacitance under DC bias',size=19,weight='bold')
    fig.text(.035,.856,'Samsung typical curves at 25 °C. Shading shows a conservative initial-tolerance estimate.',size=11,color=muted)
    for i,t in enumerate(['C202    /    Input at the cell voltage','C203 and C603    /    Shared 3 V rail']):
        g=ax[i];g.set_title(t,fontweight='bold',loc='left',color=ink,pad=11,size=12)
        g.set_xlim(2.5,4.2);g.set_xticks([2.5,3,3.5,4,4.2]);g.set_xlabel('DC bias (V)')
        g.set_ylabel('Effective capacitance (µF)')
        g.set_ylim(0,16 if i==0 else 22);g.set_axisbelow(True);g.grid(axis='y',color='#dee6e8',lw=.85)
        g.spines[['right','top']].set_visible(False)
        low=5 if i==0 else 10
        g.axhline(low,ls='--',color=muted,lw=1.2)
        if i==0:
            g.plot(x,a,color=green,lw=2.6)
            g.fill_between(x,.80*a,a,color=green,alpha=.15,lw=0)
            g.plot(x,b,color=gold,lw=2.1)
            g.text(2.54,14.1,'22 µF selected',color=green,weight='bold')
            g.text(3.56,10.85,f'{cap22(4.2):.2f} µF at 4.2 V',color=green,weight='bold')
            g.text(2.55,2.3,'10 µF candidate',color=gold,weight='bold')
            g.text(3.52,1.05,f'{cap10(4.2):.2f} µF at 4.2 V',color=gold,weight='bold')
            g.text(3.38,5.46,'TI input target  ·  5 µF',color=muted,size=9)
            g.scatter([4.2,4.2],[cap22(4.2),cap10(4.2)],clip_on=False,c=[green,gold],s=32,zorder=6)
        else:
            g.plot(x,a+b,color=green,lw=2.6)
            g.fill_between(x,.80*a+.9*b,a+b,color=green,alpha=.15,lw=0)
            g.plot(x,a,color=blue,lw=2.0)
            g.fill_between(x,.8*a,a,color=blue,alpha=.12,lw=0)
            g.axvline(3,ymin=.43,ymax=.92,color=muted,lw=1,ls=':')
            g.scatter([3,3],[cap22(3)+cap10(3),cap22(3)],c=[green,blue],s=32,zorder=6)
            g.text(3.04,17.7,f'Pair  ·  {cap22(3)+cap10(3):.2f} µF',color=green,weight='bold')
            g.text(3.04,12.05,f'C203  ·  {cap22(3):.2f} µF',color=blue,weight='bold')
            g.text(2.55,6.45,'TI output target  ·  10 µF',color=muted,size=9)
            g.text(2.55,2.9,'C603 connects through the plane.',color=muted,size=9)
    fig.text(.035,.083,'Sources    Samsung Electro-Mechanics CL10A226MO7JZNC and CL10A106KP8NNNC    /    TI TPS63900, SLVSET3D §6.3',size=9,color=muted)
    fig.text(.035,.041,'TI specifies its reference minima at 3.3 V output and 0.4 A. Verify local capacitance and transient response on hardware.',size=9,color=muted)
    fig.savefig(args.out/'capacitance.png')
if __name__=='__main__':main()
