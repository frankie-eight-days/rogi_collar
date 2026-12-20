"""Confirm that all eight KiCad PDF pages contain the original, full-resolution RGB crops.

Requires Pillow and Poppler pdfimages. A pixel check is independent of compression
and color profile metadata. Neither thumbnails nor OCR can pass in place of a crop.
"""
import argparse, hashlib, subprocess, tempfile
from pathlib import Path
from PIL import Image

BASE=Path(__file__).resolve().parents[1]
ORDER=('overview','power','controller','radio','gnss','motion','audio','debug')

def fingerprint(file):
    with Image.open(file) as im:
        return im.size,hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()

def check(pdf):
    with tempfile.TemporaryDirectory() as tmp:
        prefix=Path(tmp)/'crop'
        subprocess.run(['pdfimages','-png',str(pdf),str(prefix)],check=True)
        files=sorted(prefix.parent.glob('crop-*.png'))
        info=subprocess.check_output(['pdfimages','-list',str(pdf)],text=True)
        pages=[int(l.split()[0]) for l in info.splitlines()[2:] if l.strip()]
        if len(files)!=8 or pages!=list(range(1,9)):
            raise ValueError(f'Expected one raster on each of eight sheets. Found {pages}.')
        for page,(name,png) in enumerate(zip(ORDER,files),1):
            src=BASE/'docs'/'datasheet-excerpts'/(name+'.png')
            dimensions,digest=fingerprint(src)
            if (dimensions,digest)!=fingerprint(png):
                raise ValueError(f'Page {page} differs from {src}')
            print(f'{page:02} {name:12} {dimensions[0]} × {dimensions[1]}    RGB match    {digest[:16]}')

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('pdf',type=Path,nargs='?',default=BASE/'docs/collar-hierarchy.pdf')
    check(a.parse_args().pdf)
