"""Recheck the Home G cart files and saved JLCPCB readbacks. No network or board edits."""
import csv
import hashlib
import json
from decimal import Decimal as D
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
HOME = ROOT / "docs/home"
JOB = HOME / "jlcpcb"


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def indexed(data, key):
    out = {r[key]: r for r in data}
    assert len(out) == len(data), f"duplicate {key}"
    return out


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify():
    baseline = json.loads((HOME / "handoff-checks.json").read_text())
    assert digest(ROOT / baseline["pcb"]) == baseline["pcb_sha256"]
    for f in baseline["candidate_files"]:
        assert digest(ROOT / f["path"]) == f["sha256"], f["path"]
    for line in (JOB / "cart.sha256").read_text().splitlines():
        expected, name = line.split(maxsplit=1)
        assert digest(JOB / name) == expected, name
    with ZipFile(JOB / "Rogi-Home-G-Gerbers.zip") as z:
        assert len(z.namelist()) == len(baseline["archive_members"]) == 13
        for f in baseline["archive_members"]:
            assert hashlib.sha256(z.read(f["name"])).hexdigest() == f["sha256"]

    source = indexed(rows(HOME / "assembly.csv"), "code")
    bom = indexed(rows(JOB / "Rogi-Home-G-BOM.csv"), "LCSC Part #")
    board = indexed(rows(HOME / "placement.csv"), "reference")
    cpl = indexed(rows(JOB / "Rogi-Home-G-CPL-r2.csv"), "Designator")
    old = indexed(rows(JOB / "Rogi-Home-G-CPL.csv"), "Designator")
    view = indexed(rows(JOB / "preview-top.csv"), "designator")
    policy = json.loads((JOB / "placement-policy-r2.json").read_text())
    fixes = indexed(policy["component_overrides"], "designator")
    assert not policy["footprint_rules"] and len(fixes) == 16
    assert {r: f["rotation_degrees"] for r, f in fixes.items() if f["rotation_degrees"]} == baseline["assembly"]["rotation_delta_deg"]
    assert len(bom) == 40 and source.keys() == bom.keys()
    fitted = {r for r, p in board.items() if p["fitted"] == "1"}
    assert set(board) - fitted == {"J2"} | {f"H{i}" for i in range(1, 5)} | {f"TP{i}" for i in range(1, 13)}
    assert len(fitted) == 84 and view.keys() == old.keys() == cpl.keys() == fitted
    refs = []
    for code, p in bom.items():
        group = p["Designator"].split(",")
        assert sorted(group) == sorted(source[code]["references"].split())
        assert p["Comment"] == source[code]["mpn"]
        assert all(board[r]["footprint"] == p["Footprint"] for r in group), code
        refs.extend(group)
    assert sorted(refs) == sorted(fitted)
    for r, p in cpl.items():
        b, v, f = board[r], view[r], fixes.get(r, {})
        assert p["Layer"] == "top"
        assert not f.get("offset_x_mm") and f.get("offset_y_mm", 0) == (1.41 if r == "J1" else 0)
        assert p == (dict(old[r], **{"Mid Y": "-149.840000"}) if r == "J1" else old[r])
        assert D(p["Mid X"]) - 100 == D(v["x_mm_from_left"]) == D(b["x_mm_from_left"]), r
        assert -D(p["Mid Y"]) - 100 == D(v["y_mm_from_top"]) == D(b["y_mm_from_top"]) - D(str(f.get("offset_y_mm", 0))), r
        angle = (D(b["angle_deg"]) + f.get("rotation_degrees", 0) + 360) % 360
        assert angle == D(p["Rotation"]) == D(v["angle_deg"]), r
    print("84 top placements and 40 codes matched. Only J1 Mid Y differs from the handoff.")
    for n, pieces, amount in [(2, 504, "80.8639"), (5, 696, "180.3350")]:
        price = indexed(rows(JOB / f"parts-{n}.csv"), "code")
        assert price.keys() == source.keys()
        for code, p in price.items():
            s = source[code]
            assert (p["references"], p["mpn"]) == (s["references"], s["mpn"])
            fitted_count = n * len(p["references"].split())
            assert fitted_count == int(p[f"fitted_{n}"])
            qty = int(p["quoted_qty"])
            assert qty - fitted_count == int(p["excess"]) >= 0
            assert qty * D(s["unit_usd"]) == D(p["line_usd"]), code
        assert sum(int(p["quoted_qty"]) for p in price.values()) == pieces
        assert sum(D(p["line_usd"]) for p in price.values()) == D(amount)
        print(f"{n} stations, {84*n} fitted, {pieces} quoted, USD {amount} in parts")


if __name__ == "__main__":
    verify()
