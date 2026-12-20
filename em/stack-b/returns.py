"""Audit four RF returns and their three through vias from KiCad's filled IPC-2581 plot."""

import argparse
import csv
import hashlib
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

from shapely import LineString, Point, union_all

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'ac'))
from extract import copper_pad, extract, lines, xy, zones  # noqa: E402

PINS = ('C401.2', 'C409.2', 'C410.2', 'U401.2')
LAYERS = ('F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu')


def measure(board_xml, schematic_xml):
    data, drawing = extract(board_xml, schematic_xml)
    plane, front, *_ = drawing
    tree = ET.parse(board_xml)
    for item in tree.iter():
        item.tag = item.tag.split('}')[-1]
    primitives = {p.get('id'): p[0] for p in tree.findall('.//EntryStandard')}
    via_sizes, pads = {}, []
    other = {}
    for layer in LAYERS:
        shapes = []
        for region in tree.find(f'.//LayerFeature[@layerRef="{layer}"]').findall('Set'):
            gnd = region.get('net') == 'GND'
            if not gnd:
                shapes.extend(zones([region]))
                shapes.extend(line.buffer(width / 2) for line, width in lines([region]))
            for pad in region.findall('Pad'):
                shape = copper_pad(pad, primitives)
                if not gnd:
                    shapes.append(shape)
                if pad.find('PinRef') is not None:
                    pads.append(shape)
                elif gnd and layer == 'F.Cu':
                    ref = pad.get('padstackDefRef')
                    drill = tree.find(f'.//PadStackDef[@name="{ref}"]/PadstackHoleDef')
                    land = primitives[pad.find('StandardPrimitiveRef').get('id')]
                    via_sizes[xy(pad.find('Location'))] = (
                        float(land.get('diameter')), float(drill.get('diameter')))
        other[layer] = union_all(shapes)

    sites = set()
    for pin in PINS:
        info = data['return_pads'][pin]
        x, y = info['same_island_via']
        sites.add((x, y))
        pad = Point(info['xy'])
        via = Point(x, y)
        land, drill = via_sizes[x, y]
        assert (land, drill) == (.4, .2)
        # A complete disk in the raw plane excludes thermal-only connections.
        assert plane.covers(via.buffer(land / 2))
        assert front.covers(LineString([pad, via]))
        pad_gap = min(via.distance(shape) for shape in pads) - drill / 2
        gaps = [via.distance(other[layer]) - drill / 2 for layer in LAYERS]
        assert pad_gap > 0 and min(gaps) >= .25 - 1e-5
        yield [pin, x, -y, pad.distance(via), pad_gap, plane.boundary.distance(via), *gaps]
    assert len(sites) == 3


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project_dir', type=Path, nargs='?',
                        default=HERE.parents[1] / 'hardware/collar')
    args = parser.parse_args()
    pcb = args.project_dir / 'rogi-collar.kicad_pcb'
    print('Board SHA-256', hashlib.sha256(pcb.read_bytes()).hexdigest())
    with TemporaryDirectory() as temp:
        b, s = Path(temp) / 'pcb.xml', Path(temp) / 'schematic.xml'
        subprocess.run(['kicad-cli', 'pcb', 'export', 'ipc2581', '-o', b, pcb], check=True)
        subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '--format', 'kicadxml',
                        '-o', s, pcb.with_suffix('.kicad_sch')], check=True)
        rows = list(measure(b, s))
    with Path(__file__).with_suffix('.csv').open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['pin', 'via_x_mm', 'via_y_mm', 'center_distance_mm',
                         'drill_to_nearest_pad_mm', 'plane_radius_mm',
                         *[f'drill_to_other_{layer}_mm' for layer in LAYERS]])
        for pin, *values in rows:
            writer.writerow([pin, *[f'{v:.5f}' for v in values]])


if __name__ == '__main__':
    main()
