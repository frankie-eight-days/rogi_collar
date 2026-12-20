"""Nominal NDK EXS00A-CS06465 proxy. See dimension drawing p.1, 2018-03-26.
Use FreeCAD's PythonOCC environment as for radio.py. Local y is up.
"""
import semiconductors  # make the FreeCAD bundle available before radio imports OCC
from radio import box, prism, write

if __name__ == '__main__':
    # Housing split and lid inset illustrative. Terminal envelope 0.65 x 0.55.
    parts = [('Ceramic', box(-1, -.8, .04, 1, .8, .36), (.20, .21, .24)),
             ('Cover', box(-.95, -.75, .36, .95, .75, .45), (.65, .66, .68))]
    for lead, (sx, sy) in enumerate([(-1,-1), (1,-1), (1,1), (-1,1)], 1):
        outline = [(.35,.25), (1,.25), (1,.80), (.35,.80)]
        if lead == 1:
            outline[:1] = [(.35,.45), (.55,.25)]
        pad = prism([(sx*x,sy*y,0) for x,y in outline], (0,0,.04))
        parts.append((f'Terminal {lead}', pad, (.79, .66, .35)))
    write('NX2016SA', parts)
