"""Build the optional Rev D1 partial assembly quote from verified full-panel CSVs.

Run from the project root. An alternate export directory is optional.
No PCB, Gerber, drill, stencil or full-panel assembly file is modified.
"""

import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/panel-options"
PREFIX = "Rogi-D1-6up"
FIT = "ADE"
BLANK = "BCF"
PANEL = "5ce283a0b037c74875f70e55736546b263186b6e2d86cd26678b53eb1c684cf3"
CENTERS = [(26.625 + (i % 2) * 46.75, 19.05 + (i // 2) * 30.8) for i in range(6)]


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(name, data):
    path = OUT / name
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)
    assert rows(path) == [{k: str(v) for k, v in rec.items()} for rec in data]
    return path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def decode(ref):
    match = re.fullmatch(r"([A-Z]+)([1-6])([0-9]{3})", ref)
    assert match, ref
    return "ABCDEF"[int(match[2]) - 1], match[1] + match[3]


def drawing(path):
    width, height = landscape(A4)
    teal, dark, soft, grey = "#006556", "#122e42", "#e6f4f0", "#435d6b"
    c = Canvas(str(path), pagesize=(width, height), invariant=1)
    c.setTitle("Rogi D1 | Optional assembly on A, D and E")
    c.setAuthor("Rogi Collar")

    def label(x, y, value, size=11, color=dark, bold=False, center=False):
        font = "Helvetica-Bold" if bold else "Helvetica"
        c.setFont(font, size)
        c.setFillColor(HexColor(color))
        span = c.stringWidth(value, font, size)
        assert x + span / (2 if center else 1) <= width - 20, value
        (c.drawCentredString if center else c.drawString)(x, height - y, value)

    label(
        32,
        34,
        "ROGI    /    COLLAR    +    D1     /     OPTIONAL ASSEMBLY",
        11,
        teal,
        True,
    )
    label(32, 68, "Three assembled collars per panel", 25, dark, True)
    label(628, 34, "FOR QUOTATION ONLY", 12, "#983714", True)
    label(628, 58, "20 DEC 2026   /   A4   /   1 OF 1", 10, grey)
    c.setStrokeColor(HexColor(dark))
    c.line(32, height - 85, width - 32, height - 85)
    label(32, 112, "TOP VIEW    /    POSITION KEY", 11, teal, True)
    c.setFillColor(HexColor("#f2f5f6"))
    c.rect(32, height - 490, 360, 360, stroke=1, fill=1)
    for i, (x, y) in enumerate(CENTERS):
        letter = "ABCDEF"[i]
        fill = letter in FIT
        px, py = 32 + x * 3.6, 130 + y * 3.6
        c.setStrokeColor(HexColor(teal if fill else grey))
        c.setFillColor(HexColor(soft if fill else "#ffffff"))
        c.setLineWidth(1.4 if fill else 1)
        c.setDash([] if fill else [3, 3])
        c.circle(px, height - py, 14.55 * 3.6, stroke=1, fill=1)
        label(px, py - 4, letter, 24, teal if fill else grey, True, True)
        label(
            px,
            py + 16,
            "ASSEMBLE" if fill else "BARE",
            10,
            teal if fill else grey,
            True,
            True,
        )
    c.setDash([])
    label(32, 511, "100 x 100 mm panel. Position key only. Do not scale.", 10, grey)
    label(32, 528, "Use top-view unit letters on both faces.", 10, grey)
    for top, title, lines in [
        (
            112,
            "01    TWO IDENTICAL CUSTOMER PANELS",
            [
                "Each panel has 231 placements across 46 part numbers.",
                "Fit A, D and E on both sides. Leave B, C and F completely bare.",
                "Use the ADE BOM and CPL once per panel, without step-repeat.",
                "Two panels give six fitted and six bare circuits. Deliver intact.",
            ],
        ),
        (
            220,
            "02    STENCIL EXCEPTION FOR THIS VARIANT",
            [
                "This note supersedes the full-panel paste instruction only.",
                "No paste or components on B, C or F. Keep solder mask intact.",
                "On A, D and E retain the specified accelerometer apertures.",
                "Print only the two clip feet on each underside. Keep the",
                "battery contact, microphone port and SWD contacts clear.",
            ],
        ),
        (
            350,
            "03    FABRICATION UNCHANGED ON ALL SIX",
            [
                "See Rogi-D1-6up-FAB.pdf. Use Epoxy-Filled & Capped,",
                "IPC-4761 Type VII, on all 1,050 plated 0.20 mm vias per panel.",
                "Leave all 100 nonplated holes open, including on bare units.",
            ],
        ),
        (
            444,
            "04    CONFIRM BEFORE PRODUCTION",
            [
                "Per panel, verify 228 top placements and three bottom clips.",
                "Confirm three ZOE-M8Q-0 modules and zero paste on bare units.",
                "Hold for approval of both stencil faces and placement previews.",
                "If partial assembly is unavailable, request clarification.",
            ],
        ),
    ]:
        label(420, top, title, 11, teal, True)
        for j, line in enumerate(lines):
            label(420, top + 22 + j * 17, line, 11)
    c.setStrokeColor(HexColor(grey))
    c.line(32, height - 550, width - 32, height - 550)
    label(32, 570, "ROGI-D1-6UP-ADE     /     ASSEMBLY ADDENDUM", 9, teal, True)
    label(305, 570, "Panel SHA-256    " + PANEL, 8, grey)
    c.save()


def make(full):
    if not __debug__:
        raise RuntimeError("Run without -O so all assembly checks are enabled")
    brd = ROOT / "hardware/panel/rogi-6up.kicad_pcb"
    checks = json.loads((ROOT / "docs/panel/verification.json").read_text())
    assert digest(brd) == PANEL == checks["sha256"]
    assert (
        digest(ROOT / "hardware/collar/rogi-collar.kicad_pcb")
        == checks["source_sha256"]
    )
    inputs = [
        full / (PREFIX + suffix) for suffix in ("-BOM.csv", "-CPL.csv", "-Gerbers.zip")
    ]
    # Never carry the wrong panel variant, orientation or artwork into this job.
    canonical = ROOT / "hardware/panel/jlcpcb/six-up"
    for path in inputs:
        assert digest(path) == digest(canonical / path.name), path.name
    audit = json.loads((ROOT / "docs/panel/assembly-check.json").read_text())["panel"]
    bom, cpl = map(rows, inputs[:2])
    with ZipFile(inputs[2]) as z:
        assert len(z.namelist()) == 13 and z.testzip() is None
        assert {
            p: hashlib.sha256(z.read(p)).hexdigest() for p in z.namelist()
        } == audit["artwork"]
    source = {
        r["lcsc_code"]: r for r in rows(ROOT / "docs/collar-bom.csv") if r["lcsc_code"]
    }
    assert len(bom) == len(source) == 46
    assert set(source) == {r["LCSC Part #"] for r in bom}
    assert source["C7398634"]["proposed_mpn"] == "ZOE-M8Q-0"
    partial, shopping, all_refs, placed = [], [], set(), set()
    for row in bom:
        code = row["LCSC Part #"]
        part = source[code]
        assert row["Comment"] == part["proposed_mpn"]
        refs = row["Designator"].split(",")
        expected = {(u, r) for u in FIT + BLANK for r in part["references"].split()}
        assert {decode(r) for r in refs} == expected and len(refs) == len(expected)
        assert all_refs.isdisjoint(refs)
        all_refs.update(refs)
        keep = [r for r in refs if decode(r)[0] in FIT]
        partial.append({**row, "Designator": ",".join(keep)})
        placed.update(keep)
        shopping.append(
            {
                "Manufacturer Part Number": row["Comment"],
                "Manufacturer": part["manufacturer"],
                "Quantity": 6 * int(part["qty_sites"]),
                "Per collar": part["qty_sites"],
                "Unit references": part["references"],
                "LCSC": code,
                "Package": row["Footprint"],
                "Sourcing note": "Obsolete. Confirm ZOE-M8Q-0-10 before sourcing any kits."
                if code == "C7398634"
                else part["engineering_notes"],
            }
        )
    assert (
        len(cpl) == len(all_refs) == 462 and {r["Designator"] for r in cpl} == all_refs
    )
    for r in cpl:
        letter, _ = decode(r["Designator"])
        cx, cy = CENTERS["ABCDEF".index(letter)]
        dx, dy = float(r["Mid X"]) - 50 - cx, -float(r["Mid Y"]) - 50 - cy
        assert dx * dx + dy * dy <= 14.55**2
    sites = [r for r in cpl if r["Designator"] in placed]
    assert Counter((decode(r["Designator"])[0], r["Layer"]) for r in sites) == {
        (u, side): n for u in FIT for side, n in [("top", 76), ("bottom", 1)]
    }
    assert len(placed) == 231 and sum(r["Quantity"] for r in shopping) == 462
    assert {r for r in placed if decode(r)[1] == "U501"} == {"U1501", "U4501", "U5501"}
    OUT.mkdir(parents=True, exist_ok=True)
    outputs = [
        write_csv(PREFIX + "-ADE-BOM.csv", partial),
        write_csv(PREFIX + "-ADE-CPL.csv", sites),
        write_csv("Later-six-bare-collars.csv", shopping),
    ]
    outputs.append(OUT / (PREFIX + "-ADE-Assembly.pdf"))
    drawing(outputs[-1])
    records = {
        "panel_sha256": PANEL,
        "quote_only": True,
        "fit_per_panel": FIT,
        "bare_per_panel": BLANK,
        "placements_per_panel": len(sites),
        "inputs": {p.name: digest(p) for p in inputs},
        "outputs": {p.name: digest(p) for p in outputs},
    }
    (OUT / "checks.json").write_text(json.dumps(records, indent=2) + "\n")


if __name__ == "__main__":
    make(
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else ROOT / "hardware/panel/jlcpcb/six-up"
    )
