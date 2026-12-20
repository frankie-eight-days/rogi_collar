"""Package the separately verified Konnect artwork and split CLI drills. No network use."""
from pathlib import Path
from collections import Counter
import csv, json, re, hashlib, shutil, sys, zipfile, math
from geometry import SHA, POSITIONS

def mapped(ref, n):
    match = re.fullmatch(r'([A-Z]+)([0-9]+)', ref)
    return match[1]+str(int(match[2])+1000*n)

def rows(p):
    return list(csv.DictReader(p.open()))

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def clean(s):
    return [l for l in s.splitlines() if 'CreationDate' not in l and 'Created by KiCad' not in l]

def package(T, out):
    root=Path.cwd()
    audit=json.loads((T/'cam-check.json').read_text())
    assert sha(root/'hardware/collar/rogi-collar.kicad_pcb')==SHA==audit['source']
    assert sha(root/'hardware/panel/rogi-6up.kicad_pcb')==audit['panel']
    assert not any(json.loads((T/'run/drc.json').read_text())[k] for k in ['violations','unconnected_items'])
    assert not any(json.loads((T/'source-drc.json').read_text())[k] for k in ['violations','unconnected_items','schematic_parity'])
    assert 'Errors 0  Warnings 0' in (T/'source-erc.rpt').read_text()
    parts=rows(root/'docs/collar-bom.csv')
    by={i:r for r in parts for i in r['references'].split()}
    inventory={r['code']:r for r in map(json.loads,(T/'stock.jsonl').read_text().splitlines())}
    sch={r['Refs']:r for r in rows(T/'single/raw.csv')}
    excluded={i for i in by if not by[i]['lcsc_code']}
    assert excluded=={'C407','C408','C413','C502','C503','J801','TP401','TP501'}
    assert len(sch)==85 and set(sch)==set(by)
    for i in sch:
        assert sch[i]['Footprint']==by[i]['kicad_footprint']
    for r in rows(T/'konnect-single/BOM-rogi-collar.csv'):
        if r['LCSC Part #']:
            assert all(by[i]['lcsc_code']==r['LCSC Part #'] for i in r['Designator'].split(','))
    original={r['Ref']:r for r in rows(T/'single/pos.csv')}
    assert set(original)==set(by)-excluded
    assert original=={r['Ref']:r for r in rows(root/'hardware/collar/verification/revd/placements.csv')}
    stats={}
    for job,folder,tag,indices in [('panel','six-up','Rogi-D1-6up',range(1,7)),('single','single','Rogi-D1-single',[0])]:
        dest=out/folder
        dest.mkdir(parents=True,exist_ok=False)
        art=T/job/'art'
        plots=T/'run/prints' if job=='panel' else art
        ext={'.gtl','.g1','.g2','.gbl','.gts','.gbs','.gtp','.gbp','.gto','.gbo','.gm1'}
        plots_by_ext={f.suffix:f for f in art.iterdir() if f.suffix in ext}
        assert set(plots_by_ext)==ext
        files=list(plots_by_ext.values())+sorted(plots.glob('*.drl'))
        assert len(files)==13
        with zipfile.ZipFile(dest/(tag+'-Gerbers.zip'),'x',zipfile.ZIP_DEFLATED) as z:
            for f in files:
                assert f.stat().st_size>0
                assert clean(f.read_text())==clean((plots/f.name).read_text()),f.name
                z.write(f,f.name)
        with zipfile.ZipFile(dest/(tag+'-Gerbers.zip')) as z:
            assert z.testzip() is None and all(z.read(f.name)==f.read_bytes() for f in files)
        designators=[]
        with (dest/(tag+'-BOM.csv')).open('w',newline='') as outcsv:
            wr=csv.writer(outcsv,lineterminator='\n')
            wr.writerow(['Comment','Designator','Footprint','LCSC Part #'])
            for r in parts:
                code=r['lcsc_code']
                if not code:continue
                assert r['proposed_mpn']==inventory[code]['jlcpcb']['mpn']==inventory[code]['lcsc']['mpn']
                names=[mapped(i,n) for n in indices for i in r['references'].split()]
                assert len(names)<=200
                designators+=names
                wr.writerow([r['proposed_mpn'],','.join(names),r['kicad_footprint'].split(':')[-1],code])
        raw={r['Ref']:r for r in rows(T/job/'pos.csv')}
        if job=='panel':
            assert raw=={r['Ref']:r for r in rows(plots/'placement.csv')}
        cpl=next((T/('konnect-'+job)).glob('CPL-*.csv'))
        sites=rows(cpl)
        placed={r['Designator']:r for r in sites}
        assert set(placed)==set(raw)==set(designators) and len(sites)==len(designators)==len(placed)==77*len(indices)
        min_dist=min(math.dist((float(a['Mid X']),float(a['Mid Y'])),(float(b['Mid X']),float(b['Mid Y'])))
                     for j,a in enumerate(sites) for b in sites[j+1:])
        assert min_dist>.2
        for n in indices:
            cx,cy=POSITIONS[n-1] if n else (50,50)
            for i,r in original.items():
                ref=mapped(i,n)
                v,p=raw[ref],placed[ref]
                assert v['Package']==r['Package']==by[i]['kicad_footprint'].split(':')[-1]
                assert v['Side']==r['Side']==p['Layer']=={'F':'top','B':'bottom'}[by[i]['side']]
                assert math.dist((float(v['PosX']),float(v['PosY'])),
                                 (float(r['PosX'])+cx-50,float(r['PosY'])-cy+50))<.000002
                assert v['PosX']==p['Mid X'] and v['PosY']==p['Mid Y']
                assert v['Rot']==r['Rot']
                angle=180 if i=='BT201' else float(v['Rot'])
                assert abs((float(p['Rotation'])-angle+180)%360-180)<1e-6,(i,p,angle)
        shutil.copyfile(cpl,dest/(tag+'-CPL.csv'))
        report=json.loads((T/job/'validate_for_manufacturing.json').read_text())
        stats[job]=dict(preflight=report['verdict'],issues=[k['issue'].split(' for /')[0] for k in report['issues']],
            population=len(sites),sides=Counter(p['Layer'] for p in sites),codes=len(inventory),
            min_center_spacing_mm=round(min_dist,5),raw_source_exclusions=sorted(excluded),
            raw_package_complete=False,orientation='PREVIEW_REQUIRED',correction_policy='konnect-jlcpcb-cpl-v1',
            vendor_specific_corrections=0,unmatched_orientations=len(sites),
            artwork={p.name:sha(p) for p in files})
    (T/'assembly-check.json').write_text(json.dumps(stats,indent=2)+'\n')
    print('Matched both populations. Artwork, drills, BOM and CPL verified.')

if __name__=='__main__':
    package(Path(sys.argv[1]),Path(sys.argv[2]))
