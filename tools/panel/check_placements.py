"""Check one exact D1 single-board quote against two read-only KiCad exports."""

import argparse
import csv
import hashlib
import json
import math
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[2]
SINGLE = ROOT / "hardware/panel/jlcpcb/single"
REVIEW = ROOT / "docs/panel/placement-review"
EXCLUDE = set("J801 TP401 TP501 C407 C408 C413 C502 C503".split())
NO_MODEL = {"C404", "C406", "C410"}
ANGLE = dict(U201=270, U202=180, U203=180, U204=180, U301=270, U401=180,
             U501=0, U601=0, U701=270, U702=0, U703=90, MK701=180,
             Y301=0, Y501=0, AE501=180, BT201=180)


def check(ok, why):
    if not ok:
        raise ValueError(why)


def rows(path, key="Designator"):
    with path.open(encoding="utf-8-sig", newline="") as f:
        lines = list(csv.DictReader(f))
    result = {r[key]: r for r in lines}
    check(len(result) == len(lines), f"Duplicate {key} in {path}")
    return result


def xy(node):
    return complex(float(node.get("x")), float(node.get("y")))


def center(row):
    return complex(float(row["Mid X"]), float(row["Mid Y"]))


def extract(board, schematic, cpl):
    tree = ET.parse(board)
    for node in tree.iter():
        node.tag = node.tag.rsplit("}", 1)[-1]
    parts = {e.get("refDes"): e for e in tree.findall(".//Component")}
    check(parts.keys() == cpl.keys() | EXCLUDE, "Unexpected IPC-2581 population")
    pads = defaultdict(lambda: defaultdict(list))
    nets = {}
    for layer in ("F.Cu", "B.Cu"):
        for group in tree.findall(f'.//LayerFeature[@layerRef="{layer}"]/Set'):
            for pad in group.findall("Pad"):
                pin = pad.find("PinRef")
                if pin is None or pin.get("componentRef") not in cpl:
                    continue
                ref, number = pin.get("componentRef"), pin.get("pin")
                key = ref, number
                check(layer == parts[ref].get("layerRef"), f"{ref} side")
                check(nets.setdefault(key, group.get("net")) == group.get("net"), f"{key} split net")
                pads[ref][number].append(xy(pad.find("Location")) - center(cpl[ref]))
    expected = {(p.get("ref"), p.get("pin")): n.get("name")
                for n in ET.parse(schematic).findall("nets/net") for p in n.findall("node")
                if p.get("ref") in cpl}
    check(len(nets) == 311 and nets == expected, "Schematic and IPC fitted pin nets disagree")
    for ref, row in cpl.items():
        layer = "B.Cu" if row["Layer"] == "bottom" else "F.Cu"
        check(parts[ref].get("layerRef") == layer, f"{ref} face")
        check(abs(xy(parts[ref].find("Location")) - center(row)) < 0.000005, f"{ref} center")
    holes = [h for h in tree.findall(".//Hole") if h.get("platingStatus") == "NONPLATED"]
    port = center(cpl["MK701"]) - 0.708
    check(len(holes) == 4 and any(abs(xy(h)-port) < 1e-6 and float(h.get("diameter")) == 0.5
                                  for h in holes), "Acoustic bore missing or displaced")
    check(len(pads["AE501"]["1"]) == 2 and all(v.real < 0 for v in pads["AE501"]["1"])
          and pads["AE501"]["2"][0].real > 0 and nets["AE501", "2"] == "GND"
          and nets["AE501", "1"] == "Net-(AE501-FEED)", "Check antenna feed and ground")
    check(nets["BT201", "1"].endswith("/PACK_P") and nets["BT201", "2"].endswith("/CELL_N")
          and len(pads["BT201"]["1"]) == 2 and pads["BT201"]["2"] == [0j], "Clip polarity")
    return {r: {n: sum(v)/len(v) for n, v in pins.items()} for r, pins in pads.items()}


def check_artwork():
    with ZipFile(SINGLE / "Rogi-D1-single-Gerbers.zip") as z:
        check(len(z.namelist()) == 13 and z.testzip() is None, "Artwork package")
        front = z.read("rogi-collar-F_Paste.gtp").decode()
        rear = z.read("rogi-collar-B_Paste.gbp").decode()
        mask = z.read("rogi-collar-F_Mask.gts").decode()
    for ref, count in dict(MK701=15, U301=64, U202=12, U401=6, U601=12, BT201=2).items():
        plot = rear if ref == "BT201" else front
        blocks = plot.split(f"%TO.C,{ref}*%")[1:]
        region = "".join(b.split("%TD*%")[0] for b in blocks)
        check(region.count("D03*") + region.count("G36*") == count, f"{ref} paste")
    check(rear.count("D03*") == 2 and "G36*" not in rear and
          all(f"X{x}Y-102700000D03*" in rear for x in (88650000, 111350000)), "Rear paste")
    check("D46*\n%TO.C,U401*%" in mask and "%ADD46RoundRect,0.050000X0.125000" in mask,
          "Recheck U401 mask web on the new plot")


def run(board, schematic, candidate):
    for path, digest in [
        (ROOT / "hardware/collar/rogi-collar.kicad_pcb",
         "dc681422aecfe2d62eff0cec1709b9fb6206c550518fed93dccbbbf17cd760ac"),
        (SINGLE / "Rogi-D1-single-Gerbers.zip",
         "bdc81987ba794c31abcd0450ba5b5ead8b6d8b3bdea731bc7992738947f7a7f6"),
        (SINGLE / "Rogi-D1-single-BOM.csv",
         "b7456ecc92e7564123f0f15424094b4f2d8d6b46ba7710db6684e091ae91cf51"),
        (SINGLE / "Rogi-D1-single-CPL.csv",
         "780eaa114825d4cbbcbd1a11672970ef4737cc3bac0cd1ccbd3347f717cae095"),
    ]:
        check(hashlib.sha256(path.read_bytes()).hexdigest() == digest, f"Re-review changed input {path}")
    check_artwork()
    cpl = rows(candidate)
    raw = rows(SINGLE / "Rogi-D1-single-CPL.csv")
    bom = rows(SINGLE / "Rogi-D1-single-BOM.csv", "LCSC Part #")
    quote = rows(REVIEW.parent / "five-parts-2026-12-20.csv", "code")
    view = rows(REVIEW / "preview-top.csv")
    catalog = json.loads((REVIEW / "catalog.json").read_text())
    policy = json.loads((REVIEW / "rotation-policy.json").read_text())
    changes = {r["designator"]: r for r in policy["component_overrides"]}
    check(not policy["footprint_rules"] and len(changes) == len(policy["component_overrides"]) == 11
          and changes.keys() <= cpl.keys(), "Review the rotation policy")
    check(len(bom) == 46 and bom.keys() == quote.keys(), "Vendor quote and BOM codes")
    check(catalog.keys() == bom.keys() - {"C964833", "C237510"}, "Catalog coverage")
    codes = {}
    for code, b in bom.items():
        refs = b["Designator"].split(",")
        q = quote[code]
        check(q["mpn"] == b["Comment"] and sorted(refs) == sorted(q["designators_per_board"].split(","))
              and int(q["placed_5_boards"]) == 5*len(refs) <= int(q["quoted_qty"]), code)
        for ref in refs:
            check(ref not in codes and cpl[ref]["Layer"] == q["side"], f"{ref} BOM assignment")
            codes[ref] = code
    check(codes.keys() == raw.keys() == cpl.keys() and len(cpl) == 77, "Population")
    check(view.keys() == cpl.keys() - {"BT201"}, "Preview population")
    pads = extract(board, schematic, cpl)
    scores, horizontal, residual = [], 0, 0
    for ref, row in sorted(cpl.items()):
        original, rule = raw[ref], changes.get(ref, {})
        angle = float(row["Rotation"])
        check(angle in (0, 90, 180, 270), ref)
        check(row["Layer"] == original["Layer"] == ("bottom" if ref == "BT201" else "top")
              and center(row) == center(original), f"{ref} center/side changed")
        check(not rule.get("offset_x_mm") and not rule.get("offset_y_mm") and
              (angle - float(original["Rotation"])) % 360 == rule.get("rotation_degrees", 0)
              and bool(rule) == (angle != float(original["Rotation"])), f"{ref} policy")
        if ref in ANGLE:
            check(angle == ANGLE[ref], f"{ref} drawing review")
        if ref == "BT201":
            continue
        residual = max(residual, abs(center(row) - center(view[ref])))
        check(float(view[ref]["Rotation"]) == angle and residual < 0.00001, f"{ref} JLC preview")
        land = pads[ref]
        if ref[0] in "RLC":
            delta = land["1"] - land["2"]
            horizontal += int(abs(delta.imag) < 1e-5)
            check(abs((delta * 1j**(-int(angle/90))).imag) < 1e-5, f"{ref} passive axis")
        if ref in NO_MODEL:
            check(codes[ref] == "C237510" and angle % 180 == 0, ref)
            continue
        model = catalog[codes[ref]]["xy_mm"]
        check(model.keys() == land.keys(), f"{ref} catalog pins")
        # Compare pad centroids for orientation only. Toe/heel allowances vary by footprint.
        def rms(turn):
            return math.sqrt(sum(abs(complex(*model[p]) * 1j**turn - land[p])**2
                                 for p in land) / len(land))
        best, runner = sorted((rms(k), 90*k) for k in range(4))[:2]
        if ref == "AE501":
            check(best[1] == 0 and angle == 180, "Reconcile AE501 numbering and physical pattern")
        elif ref in ANGLE:
            check(best[1] == angle and best[0] < 0.3 and runner[0] > 4*best[0], ref)
        else:
            check((best[1] - angle) % 180 == 0, f"{ref} catalog axis")
        if ref in ANGLE:
            scores.append((ref, len(model), best[1], round(best[0], 4), round(runner[0], 4)))
    check(horizontal == 35 and len(scores) == 15, "Axis or package count")
    print("Reference,Pin_groups,Catalog_best_deg,RMS_mm,Next_RMS_mm")
    for result in scores:
        print(*result, sep=",")
    print(f"76 top matches, max relative center difference {residual:.6f} mm. 1 rear clip.")
    print("46 codes, 77 placements, 311 fitted pin nets. Passive axes 35 horizontal, 26 vertical.")
    print("HOLD for physical AE501 feed confirmation, U401 mask review and final factory proof.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path, help="KiCad IPC-2581 XML in mm")
    parser.add_argument("schematic", type=Path, help="KiCad kicadxml schematic netlist")
    parser.add_argument("--cpl", type=Path, default=REVIEW / "Rogi-D1-review-CPL.csv")
    args = parser.parse_args()
    run(args.board, args.schematic, args.cpl)
