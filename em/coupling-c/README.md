# Rev C collar | GNSS and 915 MHz ground coupling

**Keep In1 continuous under both feeds and leave the 5 × 6 mm GNSS opening clear.** A slot under the wire feed increased simulated L1 pickup by 9.2 dB. Filling the opening more than doubled feed capacitance. Before ordering, check the Pulse land pattern and try more clearance at C503. Installed isolation and GPS performance remain unverified.

[Layout handoff](../../docs/collar-rf-handoff.md) · [Saved PCB a224740](../../hardware/collar/rogi-collar.kicad_pcb) · [Methods, sources and reproduction](METHODS.md) · [Measurements](layout.json) · [Field results](results.csv) · [Checks](checks.json)

## What is actually on the board

The STM32WLE5CCU6 low-power path goes through discrete matching, a BGS12SN6 switch and R402 to TP401. Its radiator is a hand-attached, insulated, open-ended strap wire. The nominal antenna center at AE501 lies 25.74 mm from TP401. GNSS uses a passive Pulse ANT3216LL15R1575A, R501 and ZOE-M8Q-0 input A4. Both series links are 0 Ω. C407/C408 and C502/C503 are empty tuning sites.

![RF copper from the Rev C IPC export, with the GNSS opening, grounded wire launch and microphone data proximity](layout.png)

- **Ground reference.** All 12 selected radio nets and the 3.940 mm GNSS receiver-side tree are fully over the In1 ground zone. Of the 7.691 mm antenna-side GNSS tree, 4.957 mm leaves it, entirely within the intended 5 × 6 mm window. In1, In2 and B.Cu have zero copper area inside. F.Cu contains only the feed and the S2 return. The nearest ground via center is 0.400 mm outside. The nominal coin clears the window by 0.95 mm in projection, falling to 0.44 mm for the [loaded rear gauge](../../mechanical/revc/fit.json).
- **Feed geometry.** Four sampled 0.150 mm lines have 0.1605 mm side gaps and 0.0994 mm to In1. The [2D solves](line.csv) give 48.36 Ω with nominal rectangular foil, 48.83 Ω with modeled etch, and 51.13 Ω etched with no side ground. In the nominal foil solve, In1 receives 78% of return charge, 90% of that within ±0.176 mm of center. This explains why removing In1 changes the line. The wider 0.75 mm GNSS feature belongs to the antenna launch. A hypothetical uniform line of that width over In1 gives only 18.5 Ω.
- **Ground connections.** AE501 S2 has a straight 1.325 mm path to its via. A3 and A5 beside RF_IN have 1.079 and 1.142 mm in-copper paths, respectively. A5 bends. C502 and C503 share those vias if populated. C407, C408 and the switch ground have 0.460–0.483 mm paths. Preserve these returns. [ST AN5407 Rev 4, pp. 12–17](https://www.st.com/resource/en/application_note/an5407-how-to-optimize-the-rf-board-layout-for-stm32wl5xex-mcus-stmicroelectronics.pdf#page=12) addresses stitching and interrupted returns. [u-blox UBX-16030136 R10, p. 19](https://content.u-blox.com/sites/default/files/ZOE-M8_HIM_UBX-16030136.pdf#page=19) calls for grounded surroundings and coplanar treatment at these gaps.
- **Pattern discrepancy.** [Pulse pp. 2–4, drawing YNH0049_1](https://yageogroup.com/content/datasheet/asset/file/DATASHEET_ANT3216LL15R1575A#page=3) shows 0.30 mm edge setback. Rev C measures **0.55 mm**. It preserves the 0.74 / 0.32 / 0.74 split within 1.80 mm, but joins the two S1 lands with a 0.14 mm trace. Confirm the split-land connection, ground tongue, marking and setback with Pulse before release. The 90 × 40 mm fixture and its tuning do not transfer directly to this 29.1 mm board.

## What changed under simulation

The new field runs compare 50 Ω ports at R402.2 and R501.1. A third port forms a small test bridge between the chip lands. It allows the ground terminal to carry current without inventing a model for the ceramic. The table uses a 50 Ω termination there. **S21 measures transfer at the same frequency.** Its L1 column tests an L1 stimulus at the wire port. A linear passive model cannot generate L1 interference from a 915 MHz tone.

| 92 mm wire and test bridge | 915 MHz S11 | 915 MHz S21 | 1575.42 MHz S21 |
|---|---:|---:|---:|
| Saved ground, floating cell in air | −17.1 dB | −40.3 dB | −61.3 dB |
| Cell removed in air | −14.5 | −38.9 | −62.0 |
| Open nearest S2 via at front | −17.1 | −40.2 | −61.3 |
| Cut In1 under LoRa launch | −27.6 | −40.1 | −52.1 |
| Fill In1 under GNSS antenna | −17.2 | −52.9 | −76.9 |
| Shell and strap in air | −2.9 | −44.2 | −55.5 |
| Shell, strap and lossy block | −1.3 | −52.8 | −52.0 |

![LoRa reflection sweep and comparison of two-frequency coupling under changes to the ground, cell and surroundings](compare.png)

The slot improves the apparent center match while increasing L1 pickup by 9.2 dB. It raises the modeled 915 MHz current at the C408 return via from 0.59% to 3.73% of input-current magnitude. With R501.1 driven at L1, [current at the S2 via](via.csv) reaches 0.98 times the input-current magnitude. These are phasor magnitudes and can include circulating current. Opening that via leaves alternate paths and changes transfer by less than 0.04 dB at both centers, below numerical sensitivity. Keep the via and the continuous plane.

The fill reduces transfer but loads the very copper needed for GNSS. A separate [four-layer electrostatic solve](window.csv) gives **0.867 pF** for the bare antenna-side tree, **1.021 pF (+18%)** for 0.5 mm of In1 intrusion at the feed edge, 0.779 pF for 0.5 mm retreat and **2.285 pF (2.64×)** for fill. Moving the lands to the drawing's 0.30 mm setback gives 0.877 pF. That small change cannot resolve the pattern discrepancy because the model omits the ceramic and continues the dielectric past the edge. Preserve the window and keep metalwork out of it.

The 915 MHz port accepts 98% of incident power in air, 49% in the shell and strap trial, and 27% with the lossy block added. The rest is reflected. Loss and radiation divide the accepted power. [TI SWRA046A, pp. 13–15](https://www.ti.com/lit/an/swra046a/swra046a.pdf#page=13) explains the counterpoise and wire-length dependence. Measure with the wire in the actual strap before trimming, starting at 92 mm. No wire may bridge the breakaway or be treated as fitting inside the pod.

## Confidence in the numbers

- **Port loading matters.** Sweeping [360 lossless loads](gap.csv) at the test gap gives −52.7 to −35.6 dB at 915 MHz and −67.5 to −59.9 dB at L1. These trials omit the ceramic's fields and cannot bound its performance. Adding the [routed matching sections](cascade.csv) with a 14.25 Ω trial source and 50 Ω receiver gives −41.4 to −40.0 dB across 902–928 MHz with the gap matched, or −57.9 to −35.1 dB across all five gap loads. The receiver's actual impedance, filtering, overload and recovery remain unknown.
- **The prior study used different wires in the two directions.** Repeating the empty-footprint reverse test at 92 mm gives −59.0 dB at L1, versus −50.8 dB at 82 mm. Both directions now agree at 92 mm, including −34.85 dB at 915 MHz. The new three-port matrix has maximum complex reciprocity error below 10⁻⁷ and maximum singular value 0.99970. These checks establish internal consistency.
- **The mesh matters.** Sampling the exported artwork disconnected the C502 branch and, on the finer grid, the S1 bridge. Restoring continuity on the exported paths leaves one connected tree per feed. Refining from 87 × 116 × 51 to 112 × 153 × 51 then changes S21 by +0.39 dB at 915 MHz and −0.23 dB at L1. The 915 MHz S11 shifts from −17.1 to −14.0 dB. The C408 current ratio moves from 0.59% to 0.93%. Only the nominal air case was refined. Treat the cuts, fills and enclosure as sensitivity tests. Absolute match and local currents have not converged.
- **Numerical sensitivity matters.** Increasing the absorbing boundary distance from 124 to 184 mm changes S21 by 0.06 dB at 915 MHz and 0.83 dB at L1, but S11 at 915 MHz moves by 2.54 dB, comparable to removing the floating cell. Shortening the record from 22 to 16.5 ns moves nominal S21 by 0.22 and 0.17 dB, respectively, and by 1.18 dB at L1 for the slot. The local window calculation moves 1.5% on refinement from 50 to 25 µm, 0.2% with a larger domain and 17% with the lower dielectric assumption.

## A possible microphone interference path

**MK701 data passes 0.110 mm from C503.1** near KiCad (94.3, 91.4). No front ground intervenes. The land remains on RF_IN when C503 is unpopulated. A [separate 5 µm electric-field solve](fringe.csv) gives 7.73 fF of local mutual capacitance, versus 0.82 fF when the pad and branch are removed in the model. The 10 µm solve gives 7.86 fF, with 4.56–8.65 fF across dielectric and adjacent-metal controls. This ranks a possible path. It cannot predict the microphone's RF spectrum or lost fixes.

**Try a 0.31 mm gap while keeping C503.** Moving the microphone-side copper group 0.20 mm away in the local model lowers the 5 µm result to **2.52 fF, down 67%**. The 10 µm result is 2.46 fF. Treat this as a routing target. The exercise did not check whole-board routability, microphone alignment or clearances after refill. Compare quiet audio clocks against continuous capture on the bench.

## Bench gates

1. Measure complex S11, S22 and S21 with calibrated, de-embedded launches at the two series links. Disconnect the ICs, retain each matching network only once, suppress coax common-mode current and repeat with altered cable routing. Sweep 902–928 MHz and around 1575.42 MHz, then repeat with the fitted chip, battery, closed case, straight and bent strap, dry and damp material, and several spacings to a lossy phantom.
2. With a protected analyzer or dummy input in place of U501, measure carrier leakage and actual L1-band emissions at the receiver plane. [u-blox UBX-16008094 R10, Table 8, p. 20](https://content.u-blox.com/sites/default/files/ZOE-M8_DataSheet_UBX-16008094.pdf#page=20) gives absolute maxima of 0 dBm at 1525–1650 MHz and +15 dBm at 777–915 MHz. Obtain limits above 915 MHz and for unpowered states. Damage limits cannot establish usable reception.
3. After protection is verified, measure C/N₀, cold-start time, fix success and recovery with TX idle and in bursts, audio off and active, clean supply and U202. Keep normal acquisition and TX serialized. Check packet delivery and fresh-fix latency at collar height in several orientations. Verify the external wire, retention, seal, fit and breakaway off the animal.
