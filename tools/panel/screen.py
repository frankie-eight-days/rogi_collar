"""Refresh the public exact-code screen. No login, uploads or cart operations."""
import csv
import json
from pathlib import Path
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import time

root = Path.cwd()
sys.path.insert(0, str(root/'tools'))
import check_stock

def collect(code):
    row = check_stock.lookup(code)
    for attempt in range(3):
        try:
            detail = json.loads(check_stock.read(
                'https://cart.jlcpcb.com/shoppingCart/smtGood/getComponentDetail?componentCode='+code))['data']
            detail = detail.get('data', detail)
            assert detail['componentCode'] == code and detail['componentModelEn'] == row['jlcpcb']['mpn']
            prices = [{k:p[k] for k in ('startNumber','endNumber','productPrice')} for p in detail['prices']]
            assert prices and all(p['productPrice'] > 0 for p in prices)
            row['jlcpcb'].update(manufacturer=detail['componentBrandEn'],price_breaks_usd=prices)
            row['price_utc']=datetime.now(timezone.utc).isoformat(timespec='seconds')
            break
        except (OSError, KeyError, ValueError, TypeError, AssertionError) as exc:
            if attempt == 2:
                row['price_error']=str(exc)
            time.sleep(.6)
    return row

if __name__=='__main__':
    rows = [r for r in csv.DictReader(Path(sys.argv[1]).open()) if r['lcsc_code']]
    codes = {r['lcsc_code']:r for r in rows}
    assert len(codes)==len(rows)==46 and sum(int(r['qty_sites']) for r in rows)==77
    with ThreadPoolExecutor(max_workers=3) as pool:
        for item in pool.map(collect, codes):
            print(json.dumps(item,ensure_ascii=False),flush=True)
