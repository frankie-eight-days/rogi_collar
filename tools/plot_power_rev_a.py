"""Archive measured ngspice outputs and plot them. Use --plot-only to reuse CSV."""

import argparse
import csv
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from power_rev_a import HALF_LSB, ROOT, divider, load_step

DATA = ROOT / "docs" / "power-rev-a.csv"
IMAGE = DATA.with_suffix(".png")
INK, SUB, GRID = "#142d41", "#466174", "#d9e3e9"
TEAL, SKY, ORANGE = "#007e70", "#2167b2", "#ce4d26"


def simulate(work):
    rows = []
    for v in (3.7, 3.2, 3.0):
        for i in range(1, 33):
            r = i / 4
            m = load_step(work, v, r, quiet=True)
            rows.append(dict(test="GNSS_step", ocv_V=v, source_ohm=r, cell_min_V=m["loaded"],
                             gnss_initial_V=m["vstart"], gnss_min_V=m["vlow"],
                             peak_mA=round(-1000*m["current"], 5)))
    times = [i/20 for i in range(1, 211)]
    for rt, rb in ((200, 100), (100, 47)):
        for tol in (1, 1.01):
            m = divider(work, rt, rb, tol, times)
            for i, t in enumerate(times):
                rows.append(dict(test="ADC_settle", ocv_V=4.2, top_kohm=rt, bottom_kohm=rb,
                                 R_multiplier=tol, cap_nF=10 if tol == 1 else 11, time_ms=t,
                                 adc_residual_mV=round(1000*m[f"err{i}"], 10),
                                 half_lsb_crossing_ms=round(1000*m["ready"], 6)))
    with DATA.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(dict.fromkeys(k for r in rows for k in r)),
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def draw():
    import matplotlib as mpl
    mpl.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import FuncFormatter, NullLocator

    with DATA.open() as f:
        data = [{k: float(v) if v and k != "test" else v for k, v in r.items()}
                for r in csv.DictReader(f)]
    gnss = [r for r in data if r["test"] == "GNSS_step"]
    adc = [r for r in data if r["test"] == "ADC_settle"]
    assert len(gnss) == 96 and len(adc) == 840
    mpl.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                         "text.color": INK, "axes.labelcolor": SUB, "xtick.color": SUB,
                         "ytick.color": SUB, "xtick.major.size": 0, "ytick.major.size": 0,
                         "axes.titleweight": "bold", "axes.titlelocation": "left",
                         "axes.titlecolor": INK, "axes.titlepad": 12, "axes.labelpad": 8,
                         "axes.grid": True, "grid.color": GRID, "grid.linewidth": .7,
                         "axes.axisbelow": True, "figure.facecolor": "white", "legend.frameon": False})
    fig = plt.figure(figsize=(13.2, 7.25))
    fig.text(.045, .941, "POWER    /    TRANSIENT ANALYSIS", fontsize=9.5, weight="bold", color=TEAL)
    fig.text(.955, .941, "ROGI   /   COLLAR   •   REV A", ha="right", fontsize=9, weight="bold", color=SUB)
    fig.text(.044, .876, "Battery sag and voltage measurement timing", fontsize=20, weight="bold")
    fig.text(.045, .831, "ngspice simulation   /   A 67 mA receiver load plus a 5 mA host tests rail margin. The ADC model starts at switch enable.",
             fontsize=10.8, color=SUB)
    a = fig.add_axes([.083, .244, .382, .459])
    b = fig.add_axes([.568, .244, .382, .459])
    for ax in (a, b):
        for spine in ax.spines.values():
            spine.set_visible(False)
    a.set_title("Minimum receiver voltage during a 10 ms step")
    a.set(xlim=(0, 8.12), ylim=(2.22, 3.06), xlabel="Assumed cell series resistance (Ω)",
          ylabel="Minimum GNSS supply (V)", xticks=range(9),
          yticks=[2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9, 3.0])
    a.axhspan(2.22, 2.70, color="#fcefe9", zorder=0)
    a.axhline(2.70, color=ORANGE, ls=(0, (3, 2)), lw=1.3)
    a.text(7.95, 2.713, "2.70 V minimum", ha="right", va="bottom", fontsize=9.3, color=ORANGE,
           bbox=dict(fc="white", ec="none", pad=1))
    for v, color in ((3.7, TEAL), (3.2, SKY), (3.0, INK)):
        series = [r for r in gnss if r["ocv_V"] == v]
        a.plot([r["source_ohm"] for r in series], [r["gnss_min_V"] for r in series], lw=2.4,
               color=color, label=f"{v:.1f} V")
    point = next(r for r in gnss if r["ocv_V"] == 3 and r["source_ohm"] == 2)
    a.scatter(2, point["gnss_min_V"], color=INK, s=50, edgecolor="white", lw=1.2, zorder=6)
    a.annotate(f"{point['gnss_min_V']:.3f} V at 2 Ω", xy=(2, point["gnss_min_V"]), xytext=(.35, 2.55),
               arrowprops=dict(arrowstyle="-", color=INK, lw=1, shrinkB=5), fontsize=9.5, weight="bold",
               bbox=dict(fc="#fcefe9", ec="none", pad=1))
    a.text(.08, -.233, "Cell at rest", transform=a.transAxes, ha="right", color=SUB, fontsize=9)
    a.legend(ncol=3, loc="center", bbox_to_anchor=(.56, -.22), fontsize=9.3, columnspacing=1.6)
    b.set_title("Battery monitor settling at 4.2 V")
    b.set(xlim=(0, 10.5), ylim=(.003, 3000), yscale="log", xlabel="Time after enable (ms)",
          ylabel="Remaining error at PB2 (mV)", xticks=[0, 2, 4, 6, 8, 10])
    b.set_yticks([.01, .1, 1, 10, 100, 1000])
    b.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    b.yaxis.set_minor_locator(NullLocator())
    b.axhline(HALF_LSB*1000, color=SUB, ls=(0, (3, 2)), lw=1.3)
    b.text(.12, .49, "½ LSB   0.366 mV", fontsize=9, color=SUB, bbox=dict(fc="white", ec="none", pad=1))
    b.axvline(10, color=SUB, ls=":", lw=1.2)
    b.text(9.82, 1250, "10 ms trial", ha="right", color=SUB, fontsize=9.3, weight="bold")
    for rt, color, label, offset in ((200, SKY, "200 / 100 kΩ fitted", (.20, 1.45)),
                                      (100, TEAL, "100 / 47 kΩ option", (-1.80, .06))):
        series = [r for r in adc if r["top_kohm"] == rt and r["R_multiplier"] > 1]
        b.plot([r["time_ms"] for r in series], [r["adc_residual_mV"] for r in series],
               color=color, lw=2.4, label=label)
        t = series[0]["half_lsb_crossing_ms"]
        b.scatter(t, 1000*HALF_LSB, color=color, s=50, edgecolor="white", lw=1.2, zorder=6)
        b.text(t+offset[0], offset[1], f"{t:.2f} ms", fontsize=9.4, color=color, weight="bold",
               bbox=dict(fc="white", ec="none", pad=1))
    b.legend(ncol=2, loc="center", bbox_to_anchor=(.5, -.22), fontsize=9.3, columnspacing=1.6)
    fig.add_artist(Line2D([.045, .955], [.074, .074], transform=fig.transFigure, color=GRID, lw=1))
    fig.text(.045, .032, "Behavioral models   /   Fast startup current remains unknown. The settling curves use +1% resistors and 11 nF. Verify both cases on the bench.",
             fontsize=9.4, color=SUB)
    fig.savefig(IMAGE, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plot-only", action="store_true", help="Read archived measurements without rerunning ngspice")
    with TemporaryDirectory() as tmp:
        os.environ.setdefault("MPLCONFIGDIR", tmp)
        if not parser.parse_args().plot_only:
            simulate(Path(tmp))
        draw()
