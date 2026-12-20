#!/bin/sh
# From repo root. Regenerate review evidence only. All CAM stays in scratch.
set -eu
: "${KICAD_PYTHON:?Set to the KiCad Python with pcbnew}"
python="${ROGI_PYTHON:-python3}"
scratch=$(mktemp -d "${TMPDIR:-/tmp}/rogi-review.XXXXXXXX")
trap 'rm -rf "$scratch"' EXIT
board=hardware/collar/rogi-collar
v=hardware/collar/verification
mkdir -p "$v/revd" "$scratch/cam"
git archive a224740 hardware/collar | tar -x -C "$scratch"
for r in C D; do
    project="$board"
    if [ "$r" = C ]; then project="$scratch/$board"; fi
    kicad-cli sch export netlist --format kicadxml -o "$scratch/$r.xml" "$project.kicad_sch"
    kicad-cli pcb export ipc2581 --precision 6 -o "$scratch/${r}ipc.xml" "$project.kicad_pcb"
done
kicad-cli sch erc --severity-all --exit-code-violations -o "$v/erc.rpt" "$board.kicad_sch"
kicad-cli pcb drc --severity-all --all-track-errors --schematic-parity --refill-zones \
    --exit-code-violations --format json -o "$v/drc.json" "$board.kicad_pcb"
kicad-cli pcb export pos --format csv --units mm --side both -o "$v/revd/placements.csv" "$board.kicad_pcb"
kicad-cli pcb export gerbers --layers F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts \
    -o "$scratch/cam/" "$board.kicad_pcb"
kicad-cli pcb export drill -o "$scratch/cam/" "$board.kicad_pcb"
"$KICAD_PYTHON" -B em/revd/extract.py
"$KICAD_PYTHON" -B tools/buck_layout.py
MPLBACKEND=Agg "$python" -B tools/revd_evidence.py "$scratch"
"$python" -B em/revd/fringe.py "$scratch"
"$python" -B tools/revd_power.py
