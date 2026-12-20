"""Dated scenario, not a quote. See docs/panel for fee conditions and exclusions."""
from pathlib import Path
from decimal import Decimal as D
import json
import csv
import math
import sys

def price(part, quantity):
    tier, = [b for b in part['price_breaks_usd'] if b['startNumber'] <= quantity and
             (b['endNumber'] < 0 or b['endNumber'] >= quantity)]
    return D(str(tier['productPrice']))

def screen(folder):
    stock = {r['code']:r for r in map(json.loads,(folder/'stock.jsonl').read_text().splitlines())}
    parts = {r['lcsc_code']:r for r in csv.DictReader(open('docs/collar-bom.csv')) if r['lcsc_code']}
    assert len(parts)==46 and set(parts)==set(stock)
    refs = {ref for r in parts.values() for ref in r['references'].split()}
    groups = json.load(open('hardware/collar/verification/connectivity.json'))
    joints = sum(p.split('.')[0] in refs for g in groups.values() for p in g)
    assert len(refs)==77 and joints==311
    with (folder/'cost.csv').open('w',newline='') as f, (folder/'orders.csv').open('w',newline='') as detail:
        wr=csv.writer(f,lineterminator='\n')
        lines=csv.writer(detail,lineterminator='\n')
        wr.writerow('units placements parts_only_usd after_catalog_min_qty_usd fixed_loss_parts_usd fractional_spare_sensitivity_usd insufficient_stock setup stencil feeders smt packing_estimate xray_pooled xray_per_code confirm_placement optional_fixture subtotal_low_usd subtotal_with_fixture_and_spares_usd'.split())
        lines.writerow('units code manufacturer mpn references fitted min_purchase min_placement fixed_loss ratio public_jlc limit_field limit screened lcsc_retail buy_fixed price_fixed total_fixed_usd buy_spares stock_gap_fixed library tier process xray review checked_utc'.split())
        for count in (1,2,5,6,12,30):
            bare=minimum=fixed=extra=D(0)
            limits=[]
            xray=[]
            for code,row in parts.items():
                data=stock[code]
                s=data['jlcpcb']
                assert s['mpn']==data['lcsc']['mpn']==row['proposed_mpn'] and s['listed']=='yes'
                n=count*int(row['qty_sites'])
                floor=max(n,s['minimum'],s['min_placement'])
                qty=max(floor,n+s['loss_qty'])
                spares=max(qty,n+math.ceil(n*s['loss_ratio']))
                bare+=n*price(s,n)
                minimum+=floor*price(s,floor)
                fixed+=qty*price(s,qty)
                extra+=spares*price(s,spares)
                if qty>s['screen_quantity']:
                    limits.append(code)
                if s['xray']:
                    xray.append(n)
                lines.writerow([count,code,s['manufacturer'],s['mpn'],row['references'],n,s['minimum'],
                    s['min_placement'],s['loss_qty'],s['loss_ratio'],s['displayed'],s['limit_field'],s['limit'],
                    s['screen_quantity'],data['lcsc']['stock'],qty,price(s,qty),qty*price(s,qty),spares,
                    max(0,qty-s['screen_quantity']),s['library'],s['tier'],s['process'],s['xray'],s['review'],data['checked_utc']])
            def inspection(n):
                return n*D('1.64' if n<=10 else '0.82' if n<=50 else '0.49')
            # One unique design and both faces. Treat each C-code as a distinct feeder.
            pieces = count//6 if count%6==0 else count
            area = D(100) if count%6==0 else D('8.3808')
            fees=[D('51.12'),D('16.42'),D('1.53')*len(parts),D('.0016')*count*joints,
                  D('.50')+D('.00003')*pieces*area]
            pooled=inspection(sum(xray))
            per_code=sum(map(inspection,xray))
            preview=D('.45')
            fixture=D('16.42')
            low=fixed+sum(fees)+min(pooled,per_code)+preview
            high=extra+sum(fees)+max(pooled,per_code)+preview+fixture
            row=[count,77*count,*[round(v,2) for v in (bare,minimum,fixed,extra)],' '.join(limits),
                 *[round(v,2) for v in (*fees,pooled,per_code,preview,fixture,low,high)]]
            wr.writerow(row)
            print(count,round(low,2),round(high,2),limits)

if __name__=='__main__':
    screen(Path(sys.argv[1]) if len(sys.argv)>1 else Path('docs/panel'))
