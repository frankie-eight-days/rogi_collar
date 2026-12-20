"""Build or normalize the collar's clip, removable cell, GPS antenna and microphone.

Run with FreeCAD's Python bindings. No GUI, native KiCad writes or network needed
if --catalog points to a directory containing the two verified catalog downloads.
All dimensions are mm. See docs/models-mechanical.md for sources and datums.
"""

import argparse
from decimal import Decimal
from hashlib import sha256
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

scratch = tempfile.TemporaryDirectory(prefix='rogi-parts-')
os.environ['FREECAD_USER_HOME'] = scratch.name
import FreeCAD as App
import Part

ROOT = Path(__file__).resolve().parents[2]
CATALOG = {  # JLCEDA/EasyEDA Official Library, https://lceda.cn/ and https://easyeda.com
    'C964833': ('b962eb0cc23e4f85beb1df3a50f31402',
                '40e016dcedf0fe9f8bd2ad71871233f0e91248697726fc1c5317e777f089b881'),
    'C5561910': ('f02f8ac1899a404d894126cef0ac11dd',
                 '13b7a25074fbfca04086a5512b61e5fce9053045db74a91b349a7f714e082521'),
}
V = App.Vector
NICKEL = (.76, .79, .83)
FERRULE = (.45, .50, .56)
LAMINATE = (.105, .145, .165)
GOLD = (.89, .647, .262)
INK = (.13, .15, .16)


def download(code, catalog):
    """Accept only the inspected AP214 revision with known placement and units."""
    uid, expected = CATALOG[code]
    path = (catalog or Path(scratch.name)) / (code + '.step')
    if not catalog:
        url = 'https://modules.easyeda.com/qAxj6KHrDKw4blvCG8QJPs7Y/' + uid
        subprocess.run(['curl', '--fail', '--silent', '--show-error', '--location',
                        '--max-time', '60', url, '-o', str(path)], check=True)
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise RuntimeError(f'{code} changed. Recheck its dimensions, placement and terms.')
    return path


def named_step(parts, name, path):
    """Export FreeCAD solids with AP214 presentation styles in headless mode."""
    pieces = []
    for label, shape, rgb in parts:
        assert shape.isValid() and shape.Volume > 0, label
        pieces.extend((label, solid, rgb) for solid in shape.Solids)
    compound = Part.makeCompound([s for _, s, _ in pieces])
    target = Path(scratch.name) / f'{name}.step'
    compound.exportStep(str(target))
    data = target.read_text()
    # Headless Part.exportStep omits view properties. Add one color style per
    # solid, using the geometric representation context emitted by OpenCascade.
    context = re.search(r'#(\d+)\s*=\s*\(\s*GEOMETRIC_REPRESENTATION_CONTEXT\(3\)', data)[1]
    ids = re.findall(r'#(\d+)\s*=\s*MANIFOLD_SOLID_BREP\(', data)
    assert len(ids) == len(pieces), (name, len(ids), len(pieces))
    next_id = max(map(int, re.findall(r'#(\d+)\s*=', data))) + 1
    style = []
    def put(item):
        ref = '#' + str(next_id + len(style))
        style.append(f'{ref} = {item};')
        return ref
    for sid, (label, _, rgb) in zip(ids, pieces):
        color = put("COLOUR_RGB(''," + ','.join(f'{c:.5f}' for c in rgb) + ')')
        fill = put(f"FILL_AREA_STYLE_COLOUR('',{color})")
        area = put(f"FILL_AREA_STYLE('',({fill}))")
        surf = put(f"SURFACE_STYLE_FILL_AREA({area})")
        side = put(f"SURFACE_SIDE_STYLE('',({surf}))")
        usage = put(f"SURFACE_STYLE_USAGE(.BOTH.,{side})")
        assign = put(f"PRESENTATION_STYLE_ASSIGNMENT(({usage}))")
        item = put(f"STYLED_ITEM('{label}',({assign}),#{sid})")
        put(f"MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',({item}),#{context})")
    data = re.sub(r'Open CASCADE STEP translator [\d.]+ 1\x27', name + "'", data)
    data = re.sub(r"FILE_NAME\('Open CASCADE Shape Model','[^']+'",
                  f"FILE_NAME('{name}.step','2026-12-20T00:00:00'", data)
    data = data.rstrip().removesuffix('END-ISO-10303-21;').rstrip().removesuffix('ENDSEC;')
    target.write_text(data + '\n'.join(style) + '\nENDSEC;\nEND-ISO-10303-21;\n')
    saved = read_model(target)
    assert len(saved.Solids) == len(pieces)
    for s, (_, original, _) in zip(saved.Solids, pieces):
        assert abs(s.Volume - original.Volume) < 1e-5
        assert (s.CenterOfMass - original.CenterOfMass).Length < 1e-5
    for idx, s in enumerate(saved.Solids):
        for t in saved.Solids[:idx]:
            if s.BoundBox.intersect(t.BoundBox):
                assert s.common(t).Volume < 1e-6
    shutil.copyfile(target, path)
    return saved


def read_model(path):
    shape = Part.read(str(path))
    assert len(shape.Solids) and shape.isValid() and shape.Volume > 0
    return shape


def exact_antenna(src, dest):
    """Seat the exact catalog BRep without disturbing face colors or print.

    This hash-pinned SolidWorks part uses a single mm frame with no instances.
    Its contacts start 10 microns below zero. Shift all world points together.
    UV parameters, curve directions and colors must remain unchanged.
    """
    data = src.read_bytes()
    assert b'CONTEXT_DEPENDENT_SHAPE_REPRESENTATION' not in data
    points = re.compile(rb"(CARTESIAN_POINT\s*\(\s*'NONE'\s*,\s*\(\s*"
                        rb"[-+.\dEe]+\s*,\s*[-+.\dEe]+\s*,\s*)([-+.\dEe]+)(\s*\)\s*\))")
    def seated(match):
        # The representation frame #2881 owns its own origin #6775.
        if data[match.start()-8:match.start()] == b'#6775 = ':
            return match[0]
        z = Decimal(match[2].decode('ascii')) + Decimal('0.010')
        return match[1] + format(z, 'f').encode('ascii') + match[3]
    output, count = points.subn(seated, data)
    assert count == data.count(b'CARTESIAN_POINT')
    test = Path(scratch.name) / 'ANT3216.step'
    test.write_bytes(output)
    model = read_model(test)
    raw = read_model(src)
    assert len(model.Solids) == len(raw.Solids) == 4
    for a, b in zip(model.Solids, raw.Solids):
        assert abs(a.Volume - b.Volume) < 1e-7
        shift = a.CenterOfMass - b.CenterOfMass
        assert (shift - V(0, 0, .010)).Length < 1e-7, shift
    # Pulse fixture, p.3. Broad left top metal at +Y, S1 on the left.
    pattern = model.Solids[2]
    assert pattern.isInside(V(-1.3, .45, 1.215), 1e-6, True)
    assert not pattern.isInside(V(-1.3, -.45, 1.215), 1e-6, True)
    for x, y in [(-1.2, .53), (-1.2, -.53), (1.2, 0)]:
        assert model.isInside(V(x, y, .005), 1e-6, True)
    shutil.copyfile(test, dest)
    return model


def rect(x, y, w, h, base, depth):
    return Part.makeBox(w, h, depth, V(x-w/2, y-h/2, base))


def cylinder(r, base, depth, x=0, y=0):
    return Part.makeCylinder(r, depth, V(x, y, base))


def lettering(text, font, height, center, base, thickness=.002):
    letters = [Part.makeFace(wires, 'Part::FaceMakerBullseye').extrude(V(0, 0, thickness))
               for wires in Part.makeWireString(text, str(font), height) if wires]
    whole = Part.makeCompound(letters)
    pos = whole.BoundBox.Center
    whole.translate(V(center[0]-pos.x, center[1]-pos.y, base))
    return whole


def cap(w, h, base, top, radius, roll):
    raw = rect(0, 0, w, h, base, top-base)
    body = raw.makeFillet(radius, [e for e in raw.Edges if e.BoundBox.ZLength > .01])
    return body.makeFillet(roll, [e for e in body.Edges if e.BoundBox.ZMin > top-1e-5])


def microphone(font):
    # DS-000479 fig. 35, bottom view mirrored to the assembled top view.
    xport = -.708
    plating, base = .022, .254
    substrate = rect(0, 0, 3.50, 2.65, plating, base-plating)
    substrate = substrate.cut(cylinder(.375/2, 0, .30, xport))
    lid = cap(3.30, 2.45, base, .978, .175, .080)
    cavity = cap(3.14, 2.29, .22, .898, .095, .035)
    yield 'Acoustic substrate', substrate, LAMINATE
    yield 'Shield', lid.cut(cavity), NICKEL
    for pin, x, y in [(1,1.364,.90), (2,.544,.90), (4,-1.475,1.05),
                      (5,-1.475,-1.05), (6,.544,-.90), (7,1.364,-.90), (8,1.364,0)]:
        w,h = (.30,.30) if pin in (4,5) else (.522,.60)
        yield f'LGA {pin}', rect(x, y, w, h, 0, plating), GOLD
    ring = cylinder(1.625/2, 0, plating, xport).cut(cylinder(1.025/2, -.05, .12, xport))
    yield 'LGA 3 seal ring', ring, GOLD
    yield 'Pin one mark', cylinder(.086, .978, .002, 1.20, .795), INK
    yield 'Type', lettering('5848', font, .425, (-.30, .00), .978), INK


def cell(font):
    # EEMB ZJQM-RD-SPC-H0346, p.3. Rolled rim and seal are visual estimates.
    can = cylinder(10.0, .44, 2.758)
    can = can.makeFillet(.30, [e for e in can.Edges if e.BoundBox.ZLength < .01])
    lip = cylinder(9.40, 3.158, .10).cut(cylinder(9.31, 3.10, .25))
    yield 'Positive can', can.cut(lip), NICKEL
    gasket = cylinder(8.47, .20, .24).cut(cylinder(7.94, .12, .45))
    yield 'Insulating seat', gasket, LAMINATE
    button = cylinder(7.94, 0, .44)
    button = button.makeFillet(.25,[e for e in button.Edges if e.BoundBox.ZMax < .001])
    yield 'Negative terminal to board', button, FERRULE
    plus = rect(0, 4.45, 3.5, .44, 3.198, .002).fuse(rect(0, 4.45, .44, 3.5, 3.198, .002))
    yield 'Positive terminal to clip', plus.removeSplitter(), INK
    yield 'Cell type', lettering('LIR2032H', font, 1.78, (0, .25), 3.198), INK
    yield 'Voltage', lettering('3.7 V', font, 1.28, (0, -3.25), 3.198), INK


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--catalog', type=Path, help='Directory containing C964833.step and C5561910.step')
    ap.add_argument('--font', type=Path, default=Path('/System/Library/Fonts/Supplemental/Arial.ttf'))
    args = ap.parse_args()
    parts = ROOT / 'hardware/collar/Rogi.3dshapes'
    parts.mkdir(exist_ok=True)
    src = download('C964833', args.catalog)
    clip = read_model(src)
    feet = [f for f in clip.Faces if f.BoundBox.ZMax < 1e-6]
    assert len(feet) == 4
    for foot in feet:
        box = foot.BoundBox
        assert 10.15 <= abs(box.XMin) <= 12.55 and 10.15 <= abs(box.XMax) <= 12.55
        assert box.YMin >= -3.05 and box.YMax <= 3.05
    shutil.copyfile(src, parts / 'MY_2032_12.step')
    antenna = exact_antenna(download('C5561910', args.catalog), parts / 'ANT3216.step')
    mic = named_step(microphone(args.font), 'T5848', parts / 'T5848.step')
    probe = cylinder(.185, -.01, .30, -.708)
    assert mic.common(probe).Volume < 1e-7
    battery = named_step(cell(args.font), 'LIR2032H', ROOT / 'mechanical/LIR2032H.step')
    for label, model, dims in [('Clip', clip, (24.10,15.69376,3.601)),
                               ('Antenna', antenna, (3.20,1.601,1.220)),
                               ('Microphone', mic, (3.50,2.65,.98)),
                               ('Cell', battery, (20.,20.,3.2))]:
        # Circular edges can make the inexpensive control-point box overshoot.
        b = model.optimalBoundingBox(False, False) if label == "Cell" else model.BoundBox
        assert abs(b.ZMin) < 1e-5
        assert max(abs(a-b) for a,b in zip((b.XLength,b.YLength,b.ZLength),dims)) < .001
        print(label, len(model.Solids), 'solids', b, flush=True)
    print('Free spring overlap with nominal cell, mm^3', clip.common(battery).Volume)


if __name__ == '__main__':
    main()
