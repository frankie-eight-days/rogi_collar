"""Read-only LCSC and JLCPCB screening by exact C-number. Python 3.9+, no keys.

Adapted from mechKeyboard/electronics/check-stock.py. These storefront fields
can change. Missing, inconsistent, or invalid data must not turn into a pass.
"""

import argparse
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from http.client import IncompleteRead
from urllib.request import Request, urlopen


def read(url):
    request = Request(url, headers={"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"})
    with urlopen(request, timeout=12) as response:
        return response.read().decode("utf-8")


def quantity(item, key):
    value = item[key]
    if type(value) is not int or value < 0:
        raise ValueError(f"Invalid quantity for {key}")
    return value


def lcsc(code):
    page = read(f"https://www.lcsc.com/product-image/{code}.html?whichImg=0&obs={time.time_ns()}")
    for attrs, body in re.findall(r"<script\b([^>]*)>(.*?)</script>", page, re.DOTALL):
        if 'id="__NEXT_DATA__"' in attrs:
            part = json.loads(body)["props"]["pageProps"].get("detail")
            if part and part.get("productCode") == code:
                return {"mpn": part["productModel"], "stock": quantity(part, "stockNumber")}
    raise ValueError("No exact LCSC record")


def jlcpcb(code):
    url = "https://cart.jlcpcb.com/shoppingCart/smtGood/getComponentDetail"
    data = json.loads(read(f"{url}?componentCode={code}"))["data"]
    part = data.get("data", data)
    if part.get("componentCode") != code:
        raise ValueError("No exact JLCPCB record")
    # Preserve both published counts. This estimate is not a BOM allocation.
    key = "canPresaleNumber"
    if part.get("isBuyComponent") == "0" and part.get("allowPostFlag") is True:
        key = "overseasStockCount"
    stock = quantity(part, "stockCount")
    limit = quantity(part, key)
    return {
        "mpn": part["componentModelEn"],
        "package": part["componentSpecificationEn"],
        "displayed": stock,
        "limit_field": key,
        "limit": limit,
        "screen_quantity": min(stock, limit),
        "tier": {0: "Economic + Standard", 1: "Economic", 2: "Standard"}.get(
            part["componentProductType"], "unknown"
        ),
        "process": part["assemblyProcess"],
        "prototype": part["assemblyMode"],
        "library": part["componentLibraryType"],
        "listed": part["componentStatus"],
        "xray": part["xrayFlag"],
        "review": part["needAuditFlag"],
        "minimum": quantity(part, "leastNumber"),
        "min_placement": quantity(part, "leastPatchNumber"),
        "loss_qty": quantity(part, "lossNumber"),
        "loss_ratio": part["largeUsageLossRatio"],
    }


def lookup(code):
    row = {"code": code, "checked_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    for key, fetch in (("lcsc", lcsc), ("jlcpcb", jlcpcb)):
        for attempt in range(2):
            try:
                row[key] = fetch(code)
                break
            except (IncompleteRead, OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
                row[key] = {"error": str(exc)}
                if attempt == 0:
                    time.sleep(0.5)
    a, b = row["lcsc"].get("mpn"), row["jlcpcb"].get("mpn")
    row["identity"] = ("match" if a == b else "mismatch") if a and b else "unknown"
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("codes", nargs="+", metavar="CNUMBER")
    args = parser.parse_args()
    if any(not re.fullmatch(r"C[1-9][0-9]{0,11}", code) for code in args.codes):
        parser.error("Expected LCSC part numbers such as C189624")
    incomplete = False
    with ThreadPoolExecutor(max_workers=3) as pool:
        for row in pool.map(lookup, dict.fromkeys(args.codes)):
            print(json.dumps(row, ensure_ascii=False))
            incomplete |= row["identity"] != "match"
    return int(incomplete)


if __name__ == "__main__":
    sys.exit(main())
