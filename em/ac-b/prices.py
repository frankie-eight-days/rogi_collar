"""Add public JLC price breaks to the local exact-C-code stock screen."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import json
import re
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'tools'))
from check_stock import read


def enrich(row):
    code=row['code']
    assert re.fullmatch('C[0-9]+',code)
    endpoint='https://cart.jlcpcb.com/shoppingCart/smtGood/getComponentDetail'
    data=json.loads(read(f'{endpoint}?componentCode={code}'))['data']
    part=data.get('data',data)
    assert part['componentCode']==code and part['componentModelEn']==row['jlcpcb']['mpn']
    prices=next(v for k,v in part.items() if isinstance(v,list) and v and
                isinstance(v[0],dict) and {'productPrice','startNumber','endNumber'}<=set(v[0]))
    brand=next((part[k] for k in ['componentBrandEn','componentBrand','brandNameEn'] if k in part and part[k]),None)
    if not brand:
        raise ValueError([key for key in part if any(a in key.lower() for a in ('brand','manufact','price'))])
    row['jlcpcb'].update(price_breaks_usd=[{k:s[k] for k in ('startNumber','endNumber','productPrice')}
                                          for s in prices],manufacturer=brand)
    row['price_utc']=datetime.now(timezone.utc).isoformat(timespec='seconds')
    return row


if __name__=='__main__':
    stock=HERE/'stock.jsonl'
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows=list(pool.map(enrich,map(json.loads,stock.read_text().splitlines())))
    stock.write_text(''.join(json.dumps(row,ensure_ascii=False)+'\n' for row in rows))
    for row in rows:
        print(row['code'],row['jlcpcb']['manufacturer'],row['jlcpcb']['price_breaks_usd'][0])
