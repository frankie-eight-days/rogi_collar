# 915 MHz collar radiator geometry

**December 19, 2026 · Simulation input.** A seven-run printed monopole fits the reserved 10 × 10 mm area on nominal geometry. Its smallest margin to a board cut is 1.60 mm, just 0.10 mm above the project target. Electrical suitability remains open. See the [solver study](../em/README.md) for the model assumptions and results and the [antenna study](antennas.md) for the radio and GPS requirements.

![Dimensioned M7 strip with its feed, open end and clearance to each board feature](lora-trace.svg)

## Design origin

[Silicon Labs AN847, sections 3.1.7 and 4](https://www.silabs.com/documents/public/application-notes/AN847.pdf#page=8) describes the reference-board files. I could not locate a public manufacturing archive containing a verifiable WES0118-01-APL915S-01 trace. [AN848, pp. 1–2 and 103–105](https://www.silabs.com/documents/public/application-notes/AN848.pdf#page=103) gives the small inverted-L reference, its 10 × 10 mm allocation, the 1.5 mm copper-to-cut clearance and a matching example on 1.55 mm FR4. The photographs do not dimension the trace.

The geometry below is an independent meander for the proposed 0.8 mm collar board. It borrows the area and edge target only. Silicon Labs' matching values, bandwidth and gain apply to a different conductor, substrate and return path.

## Coordinate definition and launch

Use millimeters with the board center at the origin, looking at the outward face. Positive X points right and positive Y points up. Keep the substrate intact over X = −5 to +5 and Y = −13.45 to −3.45. Exclude all unrelated copper, ground planes, vias, parts and metalwork throughout that region on every layer.

1. Start the 0.40 mm wide top strip flush with the window at (−3.50, −3.45). Continue straight down 2.20 mm to (−3.50, −5.65).
2. Traverse to (+3.50, −5.65). Step down one pitch at that end and traverse back. Alternate directions for a total of N horizontal runs. Run j starts at Y = −5.65 − 6j/(N−1), counting j from zero.
3. Leave the final tip open at (+3.50, −11.65). Use square bends and a square-ended tip extending 0.20 mm beyond the endpoint. There is no shorting leg.

The ideal source spans from the reference ground at the window boundary to the top strip. In a physical board, take the signal from the matching network along X = −3.50 into the strip, with continuous ground **beneath the launch up to the boundary**. Clear coplanar ground around the signal. Keep shunt returns on the grounded side. The [mechanical reservation](../mechanical/build_fit.py) ends at Y = −3.095, leaving a nominal 0.355 mm between that box and the window. Actual pads, vias and the transition still require placement checks. Calculate the 50 Ω feed width and gap from the selected stackup. The 0.40 mm strip width applies to the radiator.

## Sweep and checks

| Geometry | Horizontal runs | Pitch (mm) | Smallest copper gap (mm) | Centerline (mm) |
| --- | ---: | ---: | ---: | ---: |
| M5 | 5 | 1.50 | 1.10 | 43.20 |
| M7 | 7 | 1.00 | 0.60 | 57.20 |
| M9 | 9 | 0.75 | 0.35 | 71.20 |

Length is 2.20 + 7N + 6.00 mm, excluding the grounded launch and tip extension. At 915 MHz a free-space quarter wavelength is about 81.9 mm. M7 would require an effective permittivity of about 2.05 in a simple uniform quarter-wave line model. That calculation only motivated the sweep. Adjacent runs carry opposing currents, and both their coupling and the small return conductor can change impedance and radiation substantially. A longer folded trace can still perform poorly.

Run from the repository root with Python 3.9 or later.

```sh
python3 -B tools/lora_trace.py --rows 7 --svg docs/lora-trace.svg
python3 -B tools/lora_trace.py --rows 5
python3 -B tools/lora_trace.py --rows 9
```

[The generator](../tools/lora_trace.py) emits JSON. Use `feed_to_tip_xy` for a wire centerline or the union of `strip_union_xyxy` boxes for planar copper. Each box is ordered xmin, ymin, xmax, ymax. For all three variants it checks overlapping elbow joints, positive separation of nonadjacent strips, window containment and clearance to each profile cut. Distances use the **outer copper edge**. The nominal margins are identical across the sweep.

| Feature in the mechanical model | Minimum gap (mm) |
| --- | ---: |
| Lower flat | 1.600 |
| Circular perimeter | 2.136 |
| Upper angled flat | 16.702 |
| Battery aperture | 2.615 |
| Microphone port | 3.850 |
| Sides of the ground exclusion | 1.300 |

The sides of the exclusion are internal boundaries on the substrate. The 1.50 mm project target applies to physical cuts. Check routing, registration and etch tolerances together before accepting the 0.10 mm surplus at the lower flat. Recompute if the PCB, battery opening or microphone port moves.

For an electrical screen, compare feed resistance with the loss incurred in matching. For example, cancelling a capacitive reactance of magnitude X with a series inductor of quality factor Q adds approximately X/Q ohms. If that loss dwarfs the modeled feed resistance, try a different radiator or ground geometry before committing to a matching network. Verify with enclosure, battery, collar and a representative body load. Input match alone cannot establish useful radiated power or live tracking range.

## Alternative tested with NEC2++ — peripheral spiral

**Reject this layout for the present mechanical model.** A spiral around the lower board perimeter lets adjacent turns carry current in the same direction and brings the wire model's input reactance through zero within the band. However, the spiral directly crosses the microphone hole, and the real part of its feed impedance is far below 50 Ω.

![Spiral over the widened ground exclusion showing the microphone and charging conflicts](lora-spiral.svg)

The alternate retains the same feed and follows a series of clipped arcs joined by straight runs. The first right-hand arc has radius 12.65 mm. Successive turns move inward 0.96 mm. The centerline is 108.60 mm long. A hypothetical 0.40 mm wide strip with rounded joins has a minimum nonadjacent gap of 0.46 mm. Gaps to the lower flat, rim and battery cut are 1.60, 1.70 and 1.95 mm. The original microphone hole overlaps the strip by 0.21 mm.

Clearing the whole cap below Y = −3.45 increases the gross exclusion from 100 to 224.89 mm². This is the integral of the board's chord width between the feed boundary and the bottom flat, before holes. It displaces the charging contacts and at least part of the charger, programming, power, microphone and accelerometer reservations. The simulation assumes those conflicts are resolved by relocation. It omits the corresponding metalwork.

Run `python -B em/alternate.py --svg docs/lora-spiral.svg` from the repository root in the [solver environment](../em/README.md). Add `--json` for all coordinates, parameters, complex S matrices and checks. [The script](../em/alternate.py) keeps the baseline pickup, port positions and battery cage, substitutes the spiral and removes the lower return grid. The nominal run uses a 1.80 mm return-grid pitch, 0.085 mm wire radius and 50 Ω termination on the other port. The wire and grid are approximations in air. No substrate or matching network is present.

| Frequency (MHz) | Input resistance (Ω) | Input reactance (Ω) | Unmatched S11 (dB) |
| ---: | ---: | ---: | ---: |
| 902 | 1.11 | −28.98 | −0.29 |
| 915 | 1.19 | +5.88 | −0.41 |
| 928 | 1.28 | +44.65 | −0.25 |

At 915 MHz, refining the grid to 1.35 mm gives +27.04 Ω reactance. Reducing wire radius to 0.065 mm gives −1.62 Ω. With the illustrative lossy half-space 2 mm from the housing, the input becomes 8.51 + j39.01 Ω. A rise in input resistance can include tissue loss. The nominal 915 MHz reciprocity difference |S21 − S12| is 0.00349 and the maximum singular value is 1.000076, slightly above the passive limit. These sensitivities rule out claiming a precise resonant frequency, component values, efficiency or range from this trial.
