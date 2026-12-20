#!/bin/sh
# Review outputs are intentionally separate from any fabrication package.
set -eu
cd "$(dirname "$0")/../.."
D="${1:?pass an empty scratch directory}"
mkdir -p "$D/prints"
P=hardware/panel/rogi-6up.kicad_pcb
kicad-cli pcb export drill --excellon-separate-th --excellon-units mm --generate-report --report-path "$D/prints/drill.txt" -o "$D/prints/" "$P"
kicad-cli pcb export pos --side both --format csv --exclude-dnp --units mm -o "$D/prints/placement.csv" "$P"
kicad-cli pcb export gerbers --layers F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts -o "$D/prints/" "$P"
kicad-cli pcb drc --severity-all --all-track-errors --refill-zones --format json -o "$D/drc.json" "$P"
for v in top bottom;do
    kicad-cli pcb render --quality high --width 1900 --height 1900 --zoom .95 --side "$v" --background opaque -o "docs/panel/$v.png" "$P"
done
