"""Verify the original RGB crops in the collar or station schematic PDF.

Requires Pillow and Poppler pdfimages. A pixel check is independent of compression
and color profile metadata. Neither thumbnails nor OCR can pass in place of a crop.
"""
import argparse, hashlib, subprocess, tempfile
from pathlib import Path
from PIL import Image

BASE=Path(__file__).resolve().parents[1]
ORDER=('overview','power','controller','radio','gnss','motion','audio','debug')
STATION=('mux-block','charge-input','ina-registers','ebyte-fig-3-1','pinout')

def fingerprint(file):
    with Image.open(file) as im:
        return im.size,hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()

def check(pdf, *, station=False):
    station = station or Path(pdf).resolve() == BASE/'docs/home/schematic.pdf'
    order, directory = ((STATION, BASE/'docs/home/sheets') if station
                        else (ORDER, BASE/'docs/datasheet-excerpts'))
    with tempfile.TemporaryDirectory() as tmp:
        prefix=Path(tmp)/'crop'
        subprocess.run(['pdfimages','-png',str(pdf),str(prefix)],check=True)
        files=sorted(prefix.parent.glob('crop-*.png'))
        info=subprocess.check_output(['pdfimages','-list',str(pdf)],text=True)
        pages=[int(l.split()[0]) for l in info.splitlines()[2:] if l.strip()]
        if len(files)!=len(order) or pages!=list(range(1,len(order)+1)):
            raise ValueError(f'Expected one raster on each of {len(order)} sheets. Found {pages}.')
        for page,(name,png) in enumerate(zip(order,files),1):
            src=directory/(name+'.png')
            dimensions,digest=fingerprint(src)
            if (dimensions,digest)!=fingerprint(png):
                raise ValueError(f'Page {page} differs from {src}')
            print(f'{page:02} {name:12} {dimensions[0]} × {dimensions[1]}    RGB match    {digest[:16]}')

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('pdf',type=Path,nargs='?')
    a.add_argument('--station',action='store_true',help='Check a station PDF exported to a different path')
    args=a.parse_args()
    default=BASE/('docs/home/schematic.pdf' if args.station else 'docs/collar-hierarchy.pdf')
    check(args.pdf or default,station=args.station)
