#!/bin/sh
# Rebuild the product image without opening KiCad or Blender's UI.
set -eu
cd "$(dirname "$0")/../.."
p=hardware/collar/rogi-collar.kicad_pcb
d=$(mktemp -d "${TMPDIR:-/tmp}/rogi-hero.XXXXXXXX")
trap 'rm -rf "$d"' EXIT
if [ -z "${BLENDER:-}" ]; then
    if command -v blender >/dev/null; then
        BLENDER=blender
    else
        BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
    fi
fi
kicad-cli pcb export glb --force --no-dnp --user-origin 100x100mm \
    --include-tracks --include-pads --include-zones --include-silkscreen \
    --include-soldermask --cut-vias-in-body -o "$d/rogi.glb" "$p"
for layer in F.Cu B.Cu F.Silkscreen B.Silkscreen F.Paste B.Paste; do
    kicad-cli pcb export svg --layers "$layer" --mode-single --page-size-mode 2 \
        --drill-shape-opt 0 --black-and-white --exclude-drawing-sheet \
        -o "$d/$layer.svg" "$p"
    rsvg-convert -w 4096 -b white -o "$d/$layer.png" "$d/$layer.svg"
done
"$BLENDER" -b --factory-startup --python-exit-code 1 --python tools/render/hero.py -- \
    "$d" "${1:-docs/rogi-hero.jpg}" "${2:-2400}" "${3:-128}"
