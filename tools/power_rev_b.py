"""Rev B saved-design checks, ngspice scenarios and figure. See docs/power-rev-b.md."""

import argparse
import csv
import json
import math
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

from power_rev_a import ROOT, HALF_LSB, spice, divider, board
from power_budget import CASES

DOCS = ROOT / "docs"
ARCHIVE = DOCS / "power-rev-b.csv"
CHECK = DOCS / "power-rev-b-check.json"
OPERATING = {"U201":"XB6166IS", "U202":"TPS7A2030PDBVR", "U203":"TPS22919DCKR",
             "U204":"TPS22919DCKR", "U701":"TPS7A0218PDBVR", "R201":"1k",
             "R203":"100k", "R204":"47k", "C201":"100n", "C204":"10n", "C603":"10u"}
# Behavioral tests apply to this component set. Stop on unrelated or stale exports.
CAPS = {"100n": .1, "10n": .01, "1u": 1, "4u7": 4.7, "10u": 10}
R_PASS = .145 / .300  # DBV 3.0 V, TI table 5.5, explanatory ohmic extrapolation only
C_DIRECT = 26.91
C_GPS = 1.10


def xml(path):
    root = ET.parse(path).getroot()
    for e in root.iter():
        e.tag = e.tag.split("}")[-1]
    return root


def verify(folder, design, netlist=None, ipc=None):
    import contextlib
    from io import StringIO

    def export(kind, args):
        out = folder / (kind + ".xml")
        src = design.with_suffix(".kicad_" + kind)
        cmd = ["kicad-cli", kind, "export", *args, "-o", str(out), str(src)]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(result.stderr)
        return xml(out)

    sch = xml(netlist) if netlist else export("sch", ["netlist", "--format", "kicadxml"])
    parts = {c.get("ref"): c.findtext("value") for c in sch.findall("components/comp")}
    nets = {n.get("name").split("/")[-1]: {f"{p.get('ref')}.{p.get('pin')}"
             for p in n.findall("node")} for n in sch.findall("nets/net")}
    for ref, val in OPERATING.items():
        assert parts[ref] == val, (ref, parts[ref], val)
    stock = {item["code"]: item for item in
             map(json.loads,(DOCS/"protection-stock-b.jsonl").read_text().splitlines())}
    supplier = {"U201":"C94310","U202":"C963429","R201":"C11702","R203":"C25741","R204":"C25792"}
    for ref, code in supplier.items():
        part = sch.find(f"components/comp[@ref='{ref}']")
        fields = {field.get("name"): field.text for field in part.findall("fields/field")}
        assert fields.get("LCSC") == code and fields.get("MPN") == stock[code]["lcsc"]["mpn"], (ref,fields)
        assert stock[code]["identity"] == "match" and stock[code]["jlcpcb"]["screen_quantity"] > 0, code
    requirements = {
        "CELL_N": "BT201.2 C201.2 U201.2 U201.3 U201.7",
        "PACK_P": "BT201.1 C202.1 R201.1 U202.1 U202.3 U203.1",
        "GND": "U201.4 U201.5 U201.6 U202.2 U203.2 U204.2 U701.2 J801.5 R204.2 C204.2",
        "V_SYS": "C203.1 U202.5 U204.1 U701.1 U701.3 C603.1 R202.1 J801.1",
        "V_BCKP": "R202.2 U501.H9",
        "V_GNSS": "U501.J1 U501.J2 U204.5 U204.6 C205.1 C501.1",
        "BAT_MON": "R203.2 R204.1 C204.1 U301.31",
        "BAT_MEAS_EN": "U203.3 U301.7", "GNSS_EN": "U204.3 U301.8",
    }
    for endpoints in ("C201.1 R201.2 U201.1", "U203.5 U203.6 R203.1"):
        name, = [n for n, pins in nets.items() if set(endpoints.split()) == pins]
        requirements[name] = endpoints
    for name, ends in requirements.items():
        if name in ("GND", "V_SYS"):
            assert set(ends.split()) <= nets[name], (name, ends, nets[name])
        else:
            assert set(ends.split()) == nets[name], (name, ends, nets[name])
    for isolated in ("U202.4", "U203.4", "U204.4", "U701.4"):
        assert {isolated} in nets.values(), isolated
    bypass = {}
    for name, target in (("PACK_P", 1), ("V_SYS", C_DIRECT), ("V_GNSS", C_GPS), ("V_MIC", 1.3)):
        caps = {pin[:-2]: parts[pin[:-2]] for pin in sorted(nets[name])
                if pin.startswith("C") and pin.endswith(".1") and pin[:-1]+"2" in nets["GND"]}
        total = sum(CAPS[v] for v in caps.values())
        assert abs(total - target) < 1e-6, (name, total)
        bypass[name] = {"nominal_uF": round(total, 3), "parts": caps}
    print("Schematic passed", len(OPERATING), "value checks and", sum(len(c.split()) for c in requirements.values()), "targeted power pin checks.")
    if netlist and ipc is None:
        return
    pcb = xml(ipc) if ipc else export("pcb", ["ipc2581"])
    physical = {}
    for layer in pcb.iter("LayerFeature"):
        if layer.get("layerRef") not in ("F.Cu", "B.Cu"):
            continue
        for group in layer.findall("Set"):
            for pin in group.iter("PinRef"):
                key = f"{pin.get('componentRef')}.{pin.get('pin')}"
                physical[key] = group.get("net","").split("/")[-1]
    for name, ends in requirements.items():
        for pin in ends.split():
            assert physical.get(pin) == name, (name, pin, physical.get(pin))
    footprints = {c.get("refDes"): c.get("part") for c in pcb.iter("Component")
                  if c.get("refDes") in OPERATING}
    for ref, val in OPERATING.items():
        assert footprints[ref].endswith("_"+val), (ref, footprints[ref], val)
    report = StringIO()
    with contextlib.redirect_stdout(report):
        board(pcb)
    checked = {"kicad": subprocess.check_output(["kicad-cli", "version"], text=True).strip(),
               "project": design.stem, "values": OPERATING, "stock_codes": supplier, "ipc_components": footprints,
               "power_connections_checked": {n: sorted(c.split()) for n, c in requirements.items()},
               "bypass": bypass, "ipc_trace_screen": report.getvalue().splitlines()}
    CHECK.write_text(json.dumps(checked, indent=2, ensure_ascii=False)+"\n")
    print("Matched saved schematic and IPC pins", sum(len(c.split()) for c in requirements.values()))
    print(report.getvalue())


def gnss(tmp, voltage, resistance, gps_ma, extra_ma=0):
    """Regulator already on. Repeat the Rev A step with the DBV dropout slope."""
    host = 5 + extra_ma
    i0, i1 = (28 + host)/1000, (gps_ma + host)/1000
    initial = min(3-.02*i0, voltage-(resistance+.1+R_PASS)*i0)
    m = spice(tmp, f"""
Vcell raw 0 {voltage}
.ic v(sys)={initial} v(gps)={initial-.25*.028} v(pos)={voltage-resistance*i0} v(vin)={voltage-(resistance+.1)*i0}
Rcell raw pos {resistance}
Rpath pos vin .10
C202 vin 0 1u
Bpass vin sys I=max(0,min(.3,min((v(vin)-v(sys))/{R_PASS},(3-v(sys))/.02)))
Csys sys 0 18u
Rbias sys 0 1g
Icpu sys 0 {host}m
Rswitch sys gps .25
Cgps gps 0 {C_GPS}u
Igps gps 0 PWL(0 28m 1m 28m 1.001m {gps_ma}m 11m {gps_ma}m 11.001m 28m)
.tran 2u 12m uic
.meas tran base FIND v(gps) AT=900u
.meas tran rail MIN v(gps) FROM=1m TO=11m
.meas tran cell MIN v(pos) FROM=1m TO=11m
.meas tran peak MIN i(Vcell) FROM=1m TO=11m
""")
    dc = min(3-.02*i1, voltage-(resistance+.1+R_PASS)*i1)-.00025*gps_ma
    assert abs(m["rail"]-dc) < .0002, (m, dc)
    return dict(test="GNSS_step", ocv_V=voltage, source_ohm=resistance, receiver_mA=gps_ma,
                radio_mA=extra_ma, cell_min_V=m["cell"], initial_V=m["base"], min_gnss_V=m["rail"],
                headroom_mV=round(1000*(m["rail"]-2.70), 3), peak_mA=round(-m["peak"]*1000, 4))


def insertion(tmp, voltage, resistance, cap, ramp):
    """Charge of U202 bank after C202 has settled. No physical connector model."""
    # Smooth fast target with a slope near 20 V/ms, then two linear alternatives.
    profile = (" ".join(f"{300+t}u {3*(1-math.exp(-t/150)):.10f}" for t in range(0, 2101, 10))
               if ramp == "fast" else f"300u 0 {300+int(ramp)}u 3")
    m = spice(tmp, f"""
Vcell raw 0 {voltage}
.ic v(vin)={voltage} v(pos)={voltage} v(sys)=0 v(mic)=0
Rcell raw pos {resistance}
Rpath pos vin .10
C202 vin 0 1u
Vgoal ref 0 PWL(0 0 {profile})
Bpass vin sys I=max(0,min(.3,min((v(vin)-v(sys))/{R_PASS},(v(ref)-v(sys))/.02)))
Csys sys 0 {cap}u
Rbias sys 0 1g
Bcpu sys 0 I=0.005*min(1,max(0,(v(sys)-1.6)/.2))
Bmic sys mic I=max(0,min(.02,min((v(sys)-v(mic))/2,(1.8-v(mic))/.2)))
Cmic mic 0 1.3u
Rmic mic 0 90k
Bdraw draw 0 V=-i(Vcell)
Bover over 0 V=v(draw)>0.070?1:0
.tran .5u 4m uic
.meas tran peak MAX v(draw) FROM=250u TO=4m
.meas tran cell MIN v(pos) FROM=250u TO=4m
.meas tran duration INTEG v(over) FROM=250u TO=4m
.meas tran output FIND v(sys) AT=3.99m
""")
    assert 2.9 <= m["output"] <= 3.001, m
    return dict(test="U202_ramp", ocv_V=voltage, source_ohm=resistance, bank_uF=round(cap,4),
                target_ramp_us=ramp, peak_mA=round(m["peak"]*1000,4),
                over_70mA_us=round(m["duration"]*1e6,4), cell_min_V=m["cell"])


def adc_sample(tmp, previous, leak_na, rt, rb, cap):
    """Idealized single acquisition from an independently precharged 5 pF capacitor."""
    m = spice(tmp, f"""
Vsw sw 0 PWL(0 0 510u 0 2110u 4.2)
R203 sw adc {rt}k
R204 adc 0 {rb}k
C204 adc 0 {cap}n
Ileak adc 0 {leak_na}n
Vpre pre 0 {previous}
Vgate gate 0 PWL(0 0 10m 0 10.00001m 1 10.004596m 1 10.004606m 0)
Breset reset 0 V=1-v(gate)
Spre pre sample reset 0 swpre
Ssample adc sample gate 0 swadc
.model swpre sw(ron=100 roff=1e13 vt=.7 vh=.01)
.model swadc sw(ron=1000 roff=1e13 vt=.7 vh=.01)
Chold sample 0 5p
.tran 200n 10.006m
.meas tran before FIND v(adc) AT=9.999m
.meas tran sample FIND v(sample) AT=10.00459m
""")
    return dict(test="ADC_sample", ocv_V=4.2, top_kohm=rt, bottom_kohm=rb, cap_nF=cap,
                prior_V=previous, leakage_nA=leak_na, before_V=m["before"], sampled_V=m["sample"],
                cell_error_mV=round(1000*(m["sample"]*147/47-4.2),3))


def undervoltage(tmp, duration, threshold):
    # Raw cell step, rails intentionally disconnected from this sense-only check.
    m = spice(tmp, f"""
Vcell pos 0 PWL(0 3.3 1m 3.3 1.001m 2.6 {1+duration}m 2.6 {1.001+duration}m 3.3)
R201 pos vdd 1k
C201 vdd 0 100n
I201 vdd 0 2.8u
.tran 2u {duration+2}m
.meas tran down WHEN v(vdd)={threshold} FALL=1
.meas tran up WHEN v(vdd)={threshold} RISE=1
""")
    return dict(test="UV_sense", pulse_ms=duration, uv_threshold_V=threshold,
                sense_delay_us=round((m["down"]-.001)*1e6,3), below_threshold_ms=round(1000*(m["up"]-m["down"]),4))


def fault(tmp, resistance):
    m = spice(tmp, f"""
Vcell raw 0 3.7
Rcell raw pos 2
Rpath pos pack .10
R201 pos sense 1k
C201 sense 0 100n
I201 sense 0 2.8u
Sfault pack load gate 0 fault
Vgate gate 0 PWL(0 0 1m 0 1.001m 1)
.model fault sw(ron=.001 roff=1e12 vt=.5)
Rfault load 0 {resistance}
.tran 5u 70m
.meas tran draw FIND i(Vcell) AT=69m
.meas tran droop FIND v(sense) AT=69m
""")
    return dict(test="fault_probe", ocv_V=3.7, source_ohm=2, fault_ohm=resistance,
                steady_mA=round(-m["draw"]*1000,4), sensed_V=m["droop"])


def limit_hold(tmp, limit, load, cap):
    # Isolated, lossless test capacitor. Measure only to first receiver-floor crossing.
    m = spice(tmp, f"""
Cout sys 0 {cap}u IC=3
Iavailable 0 sys {limit}m
Iload sys 0 {load}m
.tran .5u 2.8m uic
.meas tran cross WHEN v(sys)=2.7 FALL=1
""")
    hold = 1000*m["cross"]
    assert abs(hold-.3*cap/(load-limit))<1e-4, (hold, cap, limit)
    return dict(test="limited_supply", bank_uF=cap, limit_mA=limit, load_mA=load,
                hold_ms=round(hold,5), required_10ms_uF=round(10*(load-limit)/.3,3))


def runtime(hours, case):
    total, slots, events = 3600*hours, 12*hours, 6*hours
    p = case.timeout_fraction
    attempts = slots * (1+p)
    acq = attempts*((1-p)*case.fix_s+p*45)+(1-p)*(30-case.fix_s)
    track, start = .5*slots*(1-p*p), .01*attempts
    packets = (slots+events)*(1+case.radio_retry_fraction)
    tx, rx, cap = packets*case.tx_s, packets*.6, events*2
    on = acq+track+start
    gnss = 28*acq + 25*track + 67*start + .015*(total-on) + .008*on
    cpu = .00107*total+.4*(acq+track)+5*(start+.12*attempts+.08*packets+cap)
    sensors = 1.01*(.020*(total-cap)+.310*cap) + .001*(total-cap)+.09*cap
    radio = (45.5+5)*tx + (8.9+5)*rx
    main = gnss + cpu + sensors + radio + .020*total
    battery = (1.01*main + (.0065+.0028)*total + (.008+4.2/147)*.010*slots)/3600
    return dict(test="outing", hours=hours, case=case.name, demand_mAh=round(battery,3),
                margin_mAh=round(65*.7-battery,3), mean_acq_s=round(acq/slots,3),
                maximum_mean_acq_s=round((acq+(65*.7-battery)*3600/(1.01*(28+.4+.008-.015)))/slots,3))


def simulate(tmp):
    rows = []
    for v in (3.0, 3.2, 3.7):
        for i in range(1,33):
            rows.append(gnss(tmp,v,i/4,67))
    for v in (3.0,3.2,3.7):
        for r in (.5,2,4):
            rows.extend((gnss(tmp,v,r,100), gnss(tmp,v,r,67,45.5)))
    for cap in (C_DIRECT*.5, C_DIRECT, C_DIRECT*1.265):
        for r in (.5, 2, 4):
            for ramp in ("fast", "750", "2000"):
                rows.append(insertion(tmp,3.7,r,cap,ramp))
    for prior in (0,3):
        for leak in (-100,0,100):
            for rt,rb in ((99,47.47),(100,47),(101,46.53)):
                for cap in (9,11):
                    rows.append(adc_sample(tmp,prior,leak,rt,rb,cap))
    for rt,rb in ((200,100),(100,47)):
        t = [i/20 for i in range(1,211)]
        m = divider(tmp,rt,rb,1.01,t)
        for i, sample in enumerate(t):
            rows.append(dict(test="ADC_settle", top_kohm=rt*1.01, bottom_kohm=rb*1.01, cap_nF=11,
                             ocv_V=4.2, time_ms=sample, residual_mV=round(m[f"err{i}"]*1000,10),
                             crossing_ms=round(1000*m["ready"],5)))
    for ms in (20,80):
        for v in (2.7,2.8,2.9):
            rows.append(undervoltage(tmp,ms,v))
    rows.extend(fault(tmp,r) for r in (100,47,20,10,5))
    rows.extend(limit_hold(tmp,limit,load,cap) for cap in (19.1,28.01,35.43)
                for limit in (60,65) for load in (72,105))
    rows.extend(runtime(h,case) for h in (12,16,24) for case in CASES)
    with ARCHIVE.open("w", newline="") as f:
        w=csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for row in rows for k in row)), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"Archived {len(rows)} simulation and runtime rows")


def plot():
    import matplotlib as mpl
    mpl.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import FuncFormatter, NullLocator

    with ARCHIVE.open() as f:
        rows = list(csv.DictReader(f))
    ink, sub, grid = "#142d41", "#466174", "#d9e3e9"
    teal, sky, orange = "#007e70", "#2167b2", "#ce4d26"
    mpl.rcParams.update({"font.family":"DejaVu Sans","font.size":10, "text.color":ink,
                         "axes.labelcolor":sub, "xtick.color":sub, "ytick.color":sub,
                         "xtick.major.size":0, "ytick.major.size":0,"axes.titleweight":"bold",
                         "axes.titlelocation":"left","axes.titlecolor":ink,"axes.titlepad":12,
                         "axes.labelpad":7,"axes.grid":True,"grid.color":grid,"grid.linewidth":.7,
                         "axes.axisbelow":True,"figure.facecolor":"white","legend.frameon":False})
    fig = plt.figure(figsize=(13.2,10.45))
    fig.text(.045,.959, "POWER    /    TRANSIENT ANALYSIS", fontsize=9.5, weight="bold", color=teal)
    fig.text(.955,.959, "ROGI   /   COLLAR   •   REV B", ha="right", fontsize=9, weight="bold", color=sub)
    fig.text(.044,.914, "Where the coin cell runs out of margin", fontsize=20, weight="bold")
    fig.text(.045,.880, "ngspice scenarios   /   The 70 mA reference is the highest published discharge test. Safe pulse current remains unknown.",
             fontsize=10.7, color=sub)
    a, b, c, d = [fig.add_axes([x,y,.387,.265]) for y in (.533,.129) for x in (.081,.565)]
    for ax in (a,b,c,d):
        for spine in ax.spines.values():
            spine.set_visible(False)
    a.set_title("GNSS voltage under a 72 mA system load")
    a.set(xlim=(0,8.12),ylim=(2.31,3.08),xlabel="Assumed cell series resistance (Ω)",
          ylabel="Minimum GNSS supply (V)", xticks=range(9))
    a.axhspan(2.31,2.70,color="#fcefe9",zorder=0)
    a.axhline(2.7,color=orange,ls=(0,(3,2)),lw=1.3)
    a.text(7.95,2.714,"2.70 V floor",ha="right",color=orange,weight="bold",fontsize=9,
           bbox=dict(fc="white",ec="none",pad=1))
    for v,color in ((3.7,teal),(3.2,sky),(3.0,ink)):
        found = [r for r in rows if r["test"]=="GNSS_step" and r["ocv_V"]==str(v)
                 and r["receiver_mA"]=="67" and r["radio_mA"]=="0"]
        assert len(found) == 32
        a.plot([float(r["source_ohm"]) for r in found],[float(r["min_gnss_V"]) for r in found],
               lw=2.4,color=color,label=f"{v:.1f} V")
    a.legend(loc="lower left",fontsize=9.5,title="Cell at rest",title_fontsize=9.3)
    b.set_title("Regulator startup with a 3.7 V, 2 Ω source")
    b.set(xlim=(-.55,2.55),ylim=(0,345),ylabel="Modeled peak input current (mA)",
          xlabel="Effective 3 V bank before GNSS enable (µF)")
    for j,(ramp,col,label) in enumerate((("fast",ink,"Fast"),("750",sky,"0.75 ms"),("2000",teal,"2 ms"))):
        match = [r for r in rows if r["test"]=="U202_ramp" and r["target_ramp_us"]==ramp
                 and r["source_ohm"]=="2"]
        bars = b.bar([k+.24*(j-1) for k in range(3)],[float(r["peak_mA"]) for r in match],
                     color=col,width=.205,label=label)
        for rec in bars:
            if rec.get_height() >= 75:
                b.text(rec.get_x()+rec.get_width()/2,rec.get_height()+5,
                       f"{rec.get_height():.0f}",ha="center",fontsize=8.2,color=col)
    b.set_xticks(range(3),[f"{float(r['bank_uF']):.2f}" for r in match])
    b.axhline(70,color=orange,ls=(0,(3,2)),lw=1.4)
    b.xaxis.grid(False)
    b.legend(loc="upper center",bbox_to_anchor=(.5,1.02),ncol=3,fontsize=8.5,handlelength=1.2,columnspacing=1.5)
    c.set_title("Time for battery measurement to settle")
    c.set(xlim=(0,10.5),ylim=(.003,3000),yscale="log",xlabel="Time after PA0 enable (ms)",
          ylabel="Remaining error at PB2 (mV)", xticks=[0,2,4,6,8,10])
    c.set_yticks([.01,.1,1,10,100,1000])
    c.yaxis.set_major_formatter(FuncFormatter(lambda v,_: f"{v:g}"))
    c.yaxis.set_minor_locator(NullLocator())
    c.axhline(HALF_LSB*1000,color=sub,ls=(0,(3,2)),lw=1.3)
    c.text(.08,.48, "½ LSB", fontsize=9,color=sub,bbox=dict(fc="white",ec="none",pad=1))
    c.axvline(10,color=sub,ls=":",lw=1.2)
    c.text(9.85,2.72,"10 ms",ha="right",color=sub,fontsize=9,weight="bold")
    for rt,col,label,dx,dy in ((202,sky,"Rev A    200 / 100 kΩ",.15,1.1),(101,teal,"Rev B    100 / 47 kΩ",-1.65,.056)):
        data = [r for r in rows if r["test"]=="ADC_settle" and float(r["top_kohm"])==rt]
        assert len(data)==210
        c.plot([float(r["time_ms"]) for r in data],[float(r["residual_mV"]) for r in data],
               color=col,lw=2.4,label=label)
        t = float(data[0]["crossing_ms"])
        c.scatter(t,1000*HALF_LSB,color=col,s=48,edgecolor="white",lw=1.2,zorder=6)
        c.text(t+dx,dy,f"{t:.2f} ms",fontsize=9.4,color=col,weight="bold",
               bbox=dict(fc="white",ec="none",pad=1))
    c.legend(loc="upper right",bbox_to_anchor=(.93, 1),fontsize=9.2,handlelength=1.7,
             frameon=True,framealpha=1,edgecolor="none")
    d.set_title("Faults that can escape current protection")
    d.set(ylim=(0,580),xlabel="Illustrative fault resistance across protected pack (Ω)",
          ylabel="Modeled steady current (mA)")
    d.xaxis.grid(False)
    probe=[r for r in rows if r["test"]=="fault_probe"]
    bars=d.bar(range(len(probe)), [float(r["steady_mA"]) for r in probe],width=.57,
               color=[teal,orange,orange,orange,ink])
    d.set_xticks(range(len(probe)), [r["fault_ohm"] for r in probe])
    for rec in bars:
        d.text(rec.get_x()+rec.get_width()/2,rec.get_height()+10,f"{rec.get_height():.0f}",
               fontsize=9,ha="center",weight="bold",bbox=dict(fc="white",ec="none",pad=.3))
    for limit,col in [(400,ink),(70,orange)]:
        d.axhline(limit,color=col,ls=(0,(3,2)),lw=1.35,zorder=0)
    d.text(-.3,418,"400 mA minimum trip at 3.6 V",fontsize=9,color=ink,weight="bold")
    d.text(1.08,245,"Above cell test current,\nbelow the trip range",fontsize=9.2,color=orange,ha="center",
           bbox=dict(fc="white",ec="none",pad=3))
    fig.add_artist(Line2D([.045,.955],[.062,.062],color=grid,lw=1,transform=fig.transFigure))
    fig.text(.045,.028,"Behavioral models   /   The fast ramp is capped at 300 mA in simulation. The 2 ms ramp would require new hardware. No cell faults were applied.",
             fontsize=9.4,color=sub)
    fig.savefig(ARCHIVE.with_suffix(".png"),dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--project", type=Path, default=ROOT/"hardware"/"collar"/"rogi-collar")
    ap.add_argument("--netlist", type=Path, help="Use an exported KiCad XML netlist")
    ap.add_argument("--ipc", type=Path, help="Optional matching IPC-2581 board XML")
    action = ap.add_mutually_exclusive_group()
    action.add_argument("--check-only", action="store_true", help="Verify saved design without running scenarios")
    action.add_argument("--plot-only", action="store_true", help="Read archived CSV only")
    action.add_argument("--simulate-only", action="store_true", help="Run numerical scenarios without CAD checks")
    args = ap.parse_args()
    with TemporaryDirectory() as tmpdir:
        folder = Path(tmpdir)
        os.environ.setdefault("MPLCONFIGDIR",tmpdir)
        if not args.plot_only and not args.simulate_only:
            verify(folder, args.project, args.netlist, args.ipc)
        if not args.check_only:
            if not args.plot_only:
                simulate(folder)
            plot()
