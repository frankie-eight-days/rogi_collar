# Rev C · Passive antenna checks after the power change

The [Rev C ground coupling study](../coupling-c/README.md) extends these runs with matched geometry in both directions, a test port across the GNSS lands, local field solves and controlled changes to the ground, cell and strap.

The 92 mm wire gives **−17.04 dB S11 in air** at 915 MHz and **−5.08 dB beside a lossy block**. Both are within 0.02 dB of the earlier [Rev B study](../revb/README.md) on the same mesh strategy. Loading dominates the small difference between these board revisions. Neither result qualifies range or switching noise.

![Simulated 915 MHz reflection and electric fields over the board](comparison.png)

| Excitation and environment | Feed impedance | Reflection | Coupling to other port |
|---|---:|---:|---:|
| [915 MHz, 92 mm wire in air](long92.json) | 42.45 − j10.69 Ω | −17.04 dB | −34.85 dB |
| [915 MHz, 92 mm wire by block](long92_load.json) | 166.52 + j37.89 Ω | −5.08 dB | −40.21 dB |
| [1575.42 MHz, empty GNSS footprint, 82 mm strap wire](long_reverse.json) | 1.34 − j144.25 Ω | −0.05 dB | −50.77 dB |

The GNSS run excites the launch at R501 pad 1 **without the ceramic resonator**. The near-total reflection is expected for an open feed. The LoRa reference plane is R402 pad 2, after the matching circuit. Both ports use 50 Ω. The reverse test has a different wire length and frequency. Do not use it as a reciprocity check.

## What changed in the model

The [KiCad extractor](extract.py) read [all four copper layers and 175 via locations](board.json) from the routed Rev C PCB. The solver retains grounded artwork, the main supply plane, both antenna-side launches and a simplified cell can. At the sampled resolution 77 ground via sites connect through all four maps. Each of the three time-domain runs advances 82,703 steps over 22 ns on a nonuniform Yee grid. The comparison uses an uncurved wire and a block with relative permittivity 40 and conductivity 0.9 S/m, 6.6 mm below the top plane. The block is a sensitivity test, not a model of Pierogi.

These solves do not include the active converter, detailed component internals, the two LX traces as driven radiators, potting, strap or antenna dielectric. A clean passive comparison cannot demonstrate GNSS immunity to the switcher. Compare conducted noise and receiver carrier-to-noise on a clean external supply and on U202. Tune the assembled wire before potting and verify range with the collar near the ground.

[Results](results.csv) · [Solver](../yee.cpp) · [Wave postprocessing](plot.py) · Raw fields for [air](long92.npz), [block](long92_load.npz) and [GNSS launch](long_reverse.npz)

## Reproduce

Run at the repository root with the KiCad 10 Python interpreter, kicad-cli, rsvg-convert, a C++17 compiler and Python with NumPy, SciPy, Pillow and Matplotlib. The last command independently recomputes the three port results from the saved voltages and checks the PCB hash.

```sh
"$KICAD_PYTHON" em/revc/extract.py
export ROGI_YEE="$TMPDIR/yee-revc"
c++ -std=c++17 -O3 -ffast-math em/yee.cpp -o "$ROGI_YEE"
python3 em/revc/simulate.py long92 long92_load long_reverse
python3 em/revc/plot.py
```
