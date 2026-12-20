# Can a protected pouch sit beside the GPS module?

**No viable placement found for the VP301020.** On December 19, 2026, 24 searches of the shared under-board space found a best minimum gap of **−0.854 mm**. Even removing the GPS antenna window and its edge flat left a −0.723 mm violation in eight searches. This is numerical evidence against the arrangement, not proof of impossibility.

The [pack specification and electrical screen](battery.md) use a maximum body of 22.5 × 10.5 × 3.2 mm. The 3.24 mm under-board cavity leaves **0.04 mm** for everything else over the pack. There is no verified allowance for adhesive, insulation, tolerances, wires or cell growth. The placement study assumes a revised board without the coin-cell opening and ignores the collar attachment bosses, terminals and all other components. A positive plan-view result would still need a new mechanical and electrical check.

## Results in mm

| Pack body | LoRa window | GPS window | Best minimum gap | Seeds |
| --- | --- | --- | ---: | ---: |
| 22.5 × 10.5 | 10 × 10 | Free | −0.854 | 24 |
| 22.5 × 10.5 | 10 × 10 | Removed for comparison | −0.723 | 8 |
| 22.5 × 10.5 | 10 × 8 | Free | −0.684 | 4 |
| 22.5 × 10.5 | 10 × 6 | Free | +0.061 | 4 |
| 22.5 × 10.5 | 10 × 5 | Free | +0.380 | 5 |
| 20 × 10 | 10 × 10 | Free | −0.345 | 4 |
| 18 × 9 | 10 × 10 | Free | +0.225 | 24 |
| 18 × 8 | 10 × 10 | Free | +0.517 | 5 |
| 16 × 8 | 10 × 10 | Free | +0.740 | 4 |
| 18 × 8 | 10 × 10 | At least 90° from LoRa | +0.160 | 8 |
| 16 × 8 | 10 × 10 | At least 90° from LoRa | +0.391 | 8 |

Only the 10 × 10 LoRa window reflects the [printed reference antenna](antennas.md). Smaller windows would require a different radiator. The smaller battery rectangles are hypothetical search targets. Their capacity, protection, peak current and availability are unknown. In the free 18 × 8 and 16 × 8 cases the two RF windows approach within 0.52 and 0.74 mm along a separating axis. Favor the more widely separated examples for further study, pending isolation measurements.

## Recheck these placements

Coordinates use the board center as origin. The pack length and the 11.3 mm side of the 11.3 × 9.8 receiver rectangle rotate counterclockwise from +X. The GPS flat's outward normal rotates counterclockwise from +Y.

| Pack | Pack center x, y and angle | Receiver center x, y and angle | GPS angle |
| --- | --- | --- | ---: |
| 22.5 × 10.5, failed | −2.821900, 4.366151, 32.875107° | 7.983563, −0.612013, −57.124893° | 134.392357° |
| 18 × 8, antennas separated | 6.452670, 3.112778, −64.247267° | −5.498651, 1.591982, 2.691875° | 22.571019° |
| 16 × 8, antennas separated | 6.393169, 2.722591, −58.782812° | −6.789944, 1.816384, 0.791326° | 17.286932° |

Explicitly projecting all four corners of each rectangle independently confirmed the three worst gaps to 0.001 mm. The failed placement overruns both radial limits and overlaps the pack with the receiver, the receiver with LoRa, the pack with GPS and the two antenna windows with each other. The reported shortfall distributes error across constraints. It is not a required change in enclosure diameter.

## Method and reproduction

[The search](../tools/pouch_fit.py) uses a 14.50 mm pack radius limit inside the housing's 14.80 mm radius and a 14.55 mm receiver radius limit clipped by both board flats. The pack may project beyond a flat under the board. LoRa occupies x = ±5, beginning at y = −13.45 and extending inward by the specified depth. GPS occupies local x′ = ±2.5 and y′ from 8.25 to 14.25. Each window must remain clear of the other flat. The script maximizes the smallest signed gap among all rectangle pairs, circular boundaries and applicable flats. A rectangle pair's gap is the best of the four edge-normal projections. Positive values guarantee at least that separation. Negative values indicate overlap.

Centers search ±8 mm per pack coordinate and ±10 mm per receiver coordinate. Package orientations span 180°. Mirror symmetry allows GPS angles from 0° to 180°. Each seed runs differential evolution with up to 400 generations and local SLSQP refinement. Local optima vary. Record the best actual reevaluated gap, including failed runs. The first four searches missed the positive 18 × 9 case that appeared with more seeds.

Run from the repository root with NumPy 2.5.5 and SciPy 1.18.1. Each case gives pack length, width and LoRa depth.

```sh
python3 tools/pouch_fit.py
python3 tools/pouch_fit.py --seeds 24 --case 22.5 10.5 10 --case 18 9 10
python3 tools/pouch_fit.py --seeds 8 --omit-gps --case 22.5 10.5 10
python3 tools/pouch_fit.py --seeds 5 --case 22.5 10.5 5 --case 18 8 10
python3 tools/pouch_fit.py --seeds 8 --max-angle 90 --case 18 8 10 --case 16 8 10
```
