#!/usr/bin/env bash
# Rebuild the F and G electrical review from the two saved boards. Run at repo root.
set -euo pipefail
: "${KP:=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3}"
: "${NUMERIC_PYTHON:=python3}"
: "${REPORT_PYTHON:=python3}"
export MPLBACKEND=Agg
old=f0019762077c63e3f25a7bdbcbf4c6c913c74eef
work=$(mktemp -d)
echo "Read-only KiCad exports and baseline run in $work"
mkdir -p "$work/base"
git archive "$old" -- docs/home/{physics,layout.html,layout.json} tools/home/{physics,usb.py} \
    em/stack-b/femcheck.py hardware/home/rogi-home.kicad_pcb mechanical/home/interfaces.json |
    tar -x -C "$work/base"
s=tools/home/physics
o=docs/home/physics
run() {
    local script="$1"
    shift
    "$NUMERIC_PYTHON" -B "$s/$script.py" "$@"
}
simulate() {
    local q="$1"
    "$KP" -B "$s/export.py" "$q"
    run plane "$q"
    run parallel "$q"
    run transitions "$q/board.json" "$o/transitions.csv" 50
    run modes
    run figures "$q"
    run radio_map "$q" "$o/radio.png"
    run power "$q/board.json" "$o/power.png"
    run debug "$q" "$o"
}
(
    cd "$work/base"
    simulate "$work/f"
    run shunt "$work/f/board.json" "$o"
)
for file in reference.csv parallel.csv transitions.csv modes.csv contacts.csv usb-sections.json shunt.json; do
    cmp "$work/base/$o/$file" "docs/home/rev-f/physics/$file"
done
simulate "$work/g"
run clock_field "$work/f/board.json" "$work/g/board.json" "$o"
run spreading "$work/base" "$work/f/board.json" "$work/g/board.json"
run shunt "$work/f/board.json" "$o" "$work/g/board.json"
"$REPORT_PYTHON" -B "$s/review.py"
echo "Rebuilt $o/review.pdf"
