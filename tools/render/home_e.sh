#!/usr/bin/env bash
# Run from the project root. Optional arguments select individual views.
# Set FREECAD_PYTHON to a Python interpreter that can import FreeCAD and Part.
set -euo pipefail
work=$(mktemp -d)
root="$(pwd)"
dest="$root/docs/home/views"
mkdir -p "$dest"
if [[ -z "${BLENDER:-}" ]]; then
    BLENDER=$(command -v blender || printf '%s' /Applications/Blender.app/Contents/MacOS/Blender)
fi
if [[ -z "${FREECAD_PYTHON:-}" ]]; then
    FREECAD_PYTHON=$(command -v python3.11 || command -v python3)
fi
if [[ -d /Applications/FreeCAD.app/Contents/Resources/lib ]]; then
    export PYTHONPATH="/Applications/FreeCAD.app/Contents/Resources/lib${PYTHONPATH:+:$PYTHONPATH}"
fi
export QT_QPA_PLATFORM=offscreen
pcb="$root/hardware/home/rogi-home.kicad_pcb"
if [[ $# -eq 0 ]]; then
    set -- board open closed exploded field cable lead stack pole pole_full pole_side
fi
for mode in "$@"; do
    case "$mode" in
        lead|stack) continue ;;
    esac
    "$FREECAD_PYTHON" mechanical/home/build.py --fast --meshes "$work/meshes"
    kicad-cli pcb export glb --force --no-dnp --user-origin 100x100mm \
        --include-tracks --include-pads --include-zones --include-silkscreen \
        --include-soldermask --cut-vias-in-body -o "$work/home.glb" "$pcb"
    kicad-cli pcb export svg --layers F.Cu --mode-single --page-size-mode 2 \
        --drill-shape-opt 0 --black-and-white --exclude-drawing-sheet \
        -o "$work/cu.svg" "$pcb"
    rsvg-convert -w 3100 -b white -o "$work/cu.png" "$work/cu.svg"
    break
done
for mode in "$@"; do
    case "$mode" in
        lead) file=pigtail; width=2060; samples=44 ;;
        stack) file=bulkhead; width=2000; samples=42 ;;
        pole) file=pole; width=1880; samples=32 ;;
        pole_full) file=pole-full; width=1260; samples=30 ;;
        pole_side) file=pole-side; width=1630; samples=28 ;;
        closed) file=station; width=1910; samples=36 ;;
        open) file=open; width=2100; samples=40 ;;
        board) file=board; width=2150; samples=42 ;;
        exploded) file=exploded; width=1900; samples=32 ;;
        field) file=solar; width=1900; samples=31 ;;
        cable) file=cable; width=1820; samples=32 ;;
        *) echo "Unknown view $mode" >&2; exit 1 ;;
    esac
    "$BLENDER" -b --factory-startup --python-exit-code 1 \
        --python tools/render/home_e.py -- "$work" "$dest/$file.jpg" "$mode" "$width" "$samples"
done
printf 'Render sources retained in %s\n' "$work"
if [[ -f "$dest/pigtail.jpg" && -f "$dest/bulkhead.jpg" && -f "$dest/cable.jpg" ]]; then
    rsvg-convert "$dest/antenna-guide.svg" -o "$dest/antenna-guide.png"
fi
if [[ -f "$dest/pole.jpg" && -f "$dest/pole-full.jpg" ]]; then
    rsvg-convert "$dest/pole-pair.svg" -o "$dest/pole-pair.png"
fi
