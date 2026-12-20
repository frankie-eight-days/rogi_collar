"""Print Rev A power checks from KiCad exports and ngspice. See docs/power-rev-a.md."""

from collections import defaultdict
from heapq import heappop, heappush
from pathlib import Path
from tempfile import TemporaryDirectory
import math
import re
import subprocess
import xml.etree.ElementTree as ET

from power_budget import CASES

ROOT = Path(__file__).resolve().parents[1]
DESIGN = ROOT / "hardware" / "collar" / "rogi-collar"
HALF_LSB = 3 / 8192


def export(work, kind, filetype):
    xml = work / (kind + ".xml")
    args = ["kicad-cli", kind, "export", filetype]
    if kind == "sch":
        args += ["--format", "kicadxml"]
    subprocess.run(args + ["-o", str(xml), str(DESIGN.with_suffix(".kicad_" + kind))],
                   capture_output=True, check=True)
    root = ET.parse(xml).getroot()
    for element in root.iter():
        element.tag = element.tag.split("}")[-1]
    return root


def schematic(sch):
    nets = {n.get("name").split("/")[-1]:
            {f"{p.get('ref')}.{p.get('pin')}" for p in n.findall("node")}
            for n in sch.findall("nets/net")}
    parts = {c.get("ref"): c.findtext("value") for c in sch.findall("components/comp")}
    print("Exported values:", " ".join(ref + "=" + parts[ref] for ref in
          ("U201", "R201", "U202", "U203", "U204", "R203", "R204", "C204")))
    assert nets["CELL_N"] == set("BT201.2 C201.2 U201.2 U201.3 U201.7".split())
    assert set("U201.4 U201.5 U201.6 J801.5 U202.2".split()) <= nets["GND"]
    assert set("BT201.1 R201.1 U202.1 U202.3 U203.1".split()) <= nets["PACK_P"]
    assert set("U501.J1 U501.J2 U204.5 U204.6".split()) <= nets["V_GNSS"]
    assert nets["V_BCKP"] == {"R202.2", "U501.H9"}
    assert nets["BAT_MON"] == set("U301.31 C204.1 R203.2 R204.1".split())
    for name in ("PACK_P", "V_SYS", "V_GNSS", "V_MIC"):
        caps = sorted(p.split(".")[0] for p in nets[name] if p.startswith("C")
                      and p.endswith(".1") and p[:-1] + "2" in nets["GND"])
        uf = sum({"100n": .1, "10n": .01, "1u": 1, "4u7": 4.7, "10u": 10}[parts[c]]
                 for c in caps)
        print(f"{name}: {uf:.2f} uF nominal, " + " ".join(caps))


def xy(loc, prefix=""):
    return tuple(float(loc.get(prefix + key)) for key in ("XY" if prefix else "xy"))


def route(lines, vias, source, target):
    """Trace-only path, snapping pad centers to line ends within 0.10 mm."""
    graph = defaultdict(list)
    for layer, a, b in lines:
        x, y = (layer, a), (layer, b)
        graph[x].append(y)
        graph[y].append(x)
    for pos in vias:
        hits = [k for k in graph if k[1] == pos]
        for key in hits:
            graph[key] += [p for p in hits if p != key]

    def snap(p):
        pts = [k for k in graph if k[0] == "F.Cu" and math.dist(k[1], p) <= .1]
        return pts

    start, finish = snap(source), snap(target)
    if not start or not finish:
        return None
    todo, done = [], set()
    for pt in start:
        heappush(todo, (0, 0, pt))
    while todo:
        length, changes, vertex = heappop(todo)
        if vertex in finish:
            return length, changes
        if vertex in done:
            continue
        done.add(vertex)
        for nxt in graph[vertex]:
            heappush(todo, (length + math.dist(vertex[1], nxt[1]),
                            changes + int(vertex[0] != nxt[0]), nxt))
    return None


def board(pcb):
    pads, wires, vias = {}, defaultdict(list), defaultdict(set)
    sizes = {p.get("id"): p[0].attrib for p in pcb.iter("EntryStandard")}
    for f in pcb.iter("LayerFeature"):
        layer = f.get("layerRef")
        if layer not in ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu", "F.Paste", "F.Mask"):
            continue
        for group in f.findall("Set"):
            name = group.get("net", "").split("/")[-1]
            if layer.endswith(".Cu"):
                for line in group.iter("Line"):
                    wires[name].append((layer, xy(line, "start"), xy(line, "end")))
            for pad in group.findall("Pad"):
                pin = pad.find("PinRef")
                loc = xy(pad.find("Location"))
                if pin is None:
                    if group.get("padUsage") == "VIA":
                        vias[name].add(loc)
                    continue
                key = pin.get("componentRef") + "." + pin.get("pin")
                if layer == "F.Cu":
                    pads[key] = (name, loc)
                if key in ("U201.1", "U201.7"):
                    print(layer, key, loc, sizes[pad.find("StandardPrimitiveRef").get("id")])
    for src, dst in [("U201.1", "C201.1"), ("U201.7", "C201.2"),
                     ("U202.1", "C202.1"), ("U202.5", "C203.1"),
                     ("U203.1", "C202.1"), ("U204.6", "C205.1"),
                     ("U204.6", "U501.J1"), ("U501.J2", "C501.1"),
                     ("U501.G1", "C504.1"), ("U701.1", "C701.1"),
                     ("U701.5", "C702.1"), ("U703.1", "C703.1"), ("MK701.7", "C707.1")]:
        name, a = pads[src]
        net, b = pads[dst]
        assert name == net
        path = route(wires[name], vias[name], a, b)
        traced = f"{path[0]:.3f} mm, {path[1]} layer changes" if path else "not resolved"
        print(f"{src} -> {dst}: centers {math.dist(a,b):.3f} mm, trace {traced}")


def spice(work, circuit):
    net = work / "test.cir"
    net.write_text("Rev A sensitivity\n" + circuit + "\n.end\n")
    run = subprocess.run(["ngspice", "-b", str(net)], text=True, capture_output=True)
    log = run.stdout + run.stderr
    if run.returncode or re.search("failed|error|aborted", log, re.I):
        raise RuntimeError(log)
    return {key: float(v) for key, v in re.findall(
        r"(?m)^([a-z][a-z0-9]*)\s+=\s+([-+0-9.eE]+)", log)}


def divider(work, top_k, bottom_k, tol, times_ms=()):
    # tON measured at 90%, tR at 10-90%. Use the 5 V timing proxy at 4.2 V.
    voltage = 4.2 * bottom_k / (top_k + bottom_k)
    samples = "\n".join(f".meas tran err{i} find v(err) at={t}m"
                        for i, t in enumerate(times_ms))
    result = spice(work, f"""
Vsw sw 0 PWL(0 0 510u 0 2110u 4.2)
R203 sw adc {top_k * tol}k
R204 adc 0 {bottom_k * tol}k
C204 adc 0 {10 if tol == 1 else 11}n
Bdiff err 0 V={voltage}-v(adc)
{samples}
.tran 1u 12m
.meas tran ready when v(adc)={voltage - HALF_LSB} rise=1
.meas tran five find v(err) at=5m
.meas tran ten find v(err) at=10m
.meas tran final find v(adc) at=12m
""")
    assert abs(result["final"] - voltage) < .00001
    assert 0 <= result["ten"] < HALF_LSB
    if times_ms:
        return result
    print(f"{top_k}/{bottom_k}k x{tol}, settle {result['ready']*1000:.3f} ms, "
          f"PB2 error at 5/10 ms {result['five']*1000:.4g}/{result['ten']*1000:.4g} mV")


def load_step(work, ocv, resistance, quiet=False):
    # U202 illustrative, already on. LDO sources current only. Model the
    # pass element and feedback as two limits, omitting loop compensation.
    init = min(3 - .02 * .033, ocv - (resistance + .1 + 1.55) * .033)
    result = spice(work, f"""
Vcell raw 0 {ocv}
.ic v(sys)={init} v(gps)={init-.25*.028} v(vin)={ocv-(resistance+.1)*.033} v(pos)={ocv-resistance*.033}
Rcell raw pos {resistance}
Rpath pos vin 0.10
C202 vin 0 1u
Bpass vin sys I=max(0,min(0.2,min((v(vin)-v(sys))/1.55,(3-v(sys))/0.02)))
Csys sys 0 18u
Rbias sys 0 1g
Icpu sys 0 5m
Rswitch sys gps 0.25
Cgps gps 0 1.1u
Igps gps 0 PWL(0 28m 1m 28m 1.001m 67m 11m 67m 11.001m 28m)
.tran 1u 12m uic
.meas tran vstart find v(gps) at=900u
.meas tran vlow min v(gps) from=1m to=11m
.meas tran loaded min v(pos) from=1m to=11m
.meas tran current min i(Vcell) from=1m to=11m
""")
    steady = min(3 - .02 * .072, ocv - (resistance + .1 + 1.55) * .072) - .25 * .067
    assert abs(result["vlow"] - steady) < .0001
    if quiet:
        return result
    print(f"{ocv:.1f} V, {resistance:g} ohm: cell min {result['loaded']:.4f} V, "
          f"GNSS {result['vstart']:.4f} -> {result['vlow']:.4f} V, "
          f"current {-result['current']*1e3:.2f} mA")


def budget(hours, case):
    # Time integrals in mA*s. Separate 1.8 V load passes through both LDOs.
    seconds = hours * 3600
    n, events = hours * 12, hours * 6
    p = case.timeout_fraction
    attempts = n * (1+p)
    acq = attempts * ((1-p)*case.fix_s + p*45) + (1-p)*(30-case.fix_s)
    track = .5 * n * (1-p*p)
    start = .010 * attempts
    on = acq + track + start
    packets = (n+events) * (1+case.radio_retry_fraction)
    tx, rx, cap = packets * case.tx_s, packets * .6, 2 * events
    mic = .020 * (seconds-cap) + .310 * cap
    acc = .001 * (seconds-cap) + .09 * cap
    gnss = 28*acq + 25*track + 67*start + .015*(seconds-on) + .008*on
    cpu = .00107*seconds + .4*(acq+track) + 5*(start+.12*attempts+.08*packets+cap)
    radio = (45.5+5)*tx + (8.90+5)*rx
    # 20 uA overhead incl. translators, off leakage, RF control and board reserve.
    main = 1.01*mic + acc + gnss + cpu + radio + .020*seconds
    total = (1.01*main + .0028*seconds + (.014+.008)*.010*n) / 3600
    print(f"{hours}h {case.name}: {acq/n:.2f} s/slot, {total:.2f} mAh, "
          f"minimum {math.ceil(total/.7)} mAh, margin {65*.7-total:+.2f} mAh, "
          f"mean acquisition ceiling {(acq+(65*.7-total)*3600/(1.01*(28+.4+.008-.015)))/n:.2f} s")


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        schematic(export(folder, "sch", "netlist"))
        board(export(folder, "pcb", "ipc2581"))
        for values in [(200, 100), (100, 49.9), (100, 47)]:
            for multiplier in (1, 1.01):
                divider(folder, *values, multiplier)
        for volts in (3.7, 3.2, 3.0):
            for ohms in (.5, 2, 4, 8):
                load_step(folder, volts, ohms)
        for h in (12, 16, 24):
            for scenario in CASES:
                budget(h, scenario)
