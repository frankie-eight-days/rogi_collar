"""Run from the repository root with python3 -B -m unittest tools.test_power_budget."""

import math
import unittest
from dataclasses import replace

from tools.power_budget import CASES, estimate, peaks


class PowerBudgetTest(unittest.TestCase):
    def test_cold_start_and_hot_attempts(self):
        b = estimate(12, CASES[0], events_per_hour=0)
        self.assertEqual(b.scheduled, 144)
        self.assertEqual(b.acquisition_s, 30 + 143 * 5)
        self.assertEqual(b.failed_fixes, 0)
        self.assertAlmostEqual(b.mwh["GNSS acquisition"], 3 * 13.8 * 745 / 3600 / 0.85)
        self.assertAlmostEqual(b.tx_s, 144 * 0.071936)
        self.assertAlmostEqual(b.rx_s, 144 * 0.6)
        self.assertEqual(b.mwh["Sensor capture"], 0)

    def test_total_gnss_loss_stops_after_one_retry_but_reports(self):
        b = estimate(16, replace(CASES[2], timeout_fraction=1), events_per_hour=0)
        self.assertEqual(b.failed_fixes, 192)
        self.assertEqual(b.acquisition_s, 192 * 2 * 45)
        self.assertEqual(b.mwh["GNSS tracking"], 0)
        self.assertAlmostEqual(b.mwh["GNSS startup"], 192 * 2 * 0.01 * 3 * 100 / 3600 / 0.85)
        self.assertAlmostEqual(b.tx_s, 192 * 2 * 0.452608)

    def test_break_even_holds_remaining_loads_fixed(self):
        case = CASES[1]
        b = estimate(16, case)
        self.assertAlmostEqual(b.failed_fixes, 1.92)
        self.assertAlmostEqual(b.acquisition_s / b.scheduled, 19.8703125)
        extra_s = b.max_mean_acquisition(40) * b.scheduled - b.acquisition_s
        # Only successful non-cold attempts gain seconds in this experiment.
        extra_per_fix = extra_s / (b.scheduled - b.failed_fixes - 0.9)
        at_limit = estimate(16, replace(case, fix_s=case.fix_s + extra_per_fix))
        self.assertAlmostEqual(at_limit.margin(40), 0)
        self.assertAlmostEqual(at_limit.nominal_mah, 40)

    def test_listening_and_replacement_find_slot(self):
        base, listen, active = (estimate(16, CASES[1], mode) for mode in ("off", "listen", "active"))
        self.assertAlmostEqual(listen.rx_s - base.rx_s, 192 * 9 * 0.6)
        self.assertAlmostEqual(listen.energy - base.energy,
                               192 * 9 * 0.6 * 3.3 * (4.82 + 5) / 0.85 / 3600)
        self.assertEqual(active.scheduled, 191)
        self.assertAlmostEqual(active.tx_s - base.tx_s, 17 * 1.1 * 0.071936)
        self.assertGreater(active.energy, listen.energy)

    def test_screen_and_peak_boundaries(self):
        expected = {12: [7, 19, 49], 16: [9, 25, 66], 24: [14, 37, 98]}
        for hours, row in expected.items():
            self.assertEqual([math.ceil(estimate(hours, s).nominal_mah) for s in CASES], row)
        p = peaks()
        self.assertGreater(p["GNSS startup"], 98)
        self.assertLess(p["GNSS startup"], 147)
        self.assertGreater(p["Fault overlap, startup + TX"], 147)
        self.assertGreater(peaks(2.7)["GNSS startup"], p["GNSS startup"])

    def test_high_power_path(self):
        low = estimate(16, CASES[1])
        high = estimate(16, CASES[1], path="hp14")
        self.assertAlmostEqual(high.energy - low.energy,
                               (92 - 23.5) * 3.3 * low.tx_s / 3600 / 0.85)
        self.assertGreater(peaks(path="hp22")["Report TX"], 147)

    def test_paired_1v8_rails_change_gnss_only(self):
        base = estimate(16, CASES[1])
        low = estimate(16, CASES[1], gnss_v=1.8)
        for key in base.mwh:
            if key not in {"GNSS acquisition", "GNSS tracking", "GNSS startup"}:
                self.assertEqual(low.mwh[key], base.mwh[key])
        self.assertAlmostEqual(low.mwh["GNSS acquisition"],
                               1.8 * (16.5 + 2.2) * low.acquisition_s / 3600 / 0.85)
        self.assertAlmostEqual(low.mwh["GNSS tracking"],
                               1.8 * (13 + 2.2) * (192 - 1.92) * 0.5 / 3600 / 0.85)
        self.assertAlmostEqual(low.mwh["GNSS startup"], base.mwh["GNSS startup"] * 1.8 / 3)
        self.assertEqual(round(low.energy, 2), 52.94)
        self.assertEqual(round(low.max_mean_acquisition(40), 1), 43.0)

    def test_1v8_startup_and_radio_paths_are_independent(self):
        for path in ("lp14", "hp14", "hp22"):
            low, base = peaks(path=path, gnss_v=1.8), peaks(path=path)
            self.assertAlmostEqual(base["GNSS startup"] - low["GNSS startup"], 50)
            self.assertEqual(low["Report TX"], base["Report TX"])
            self.assertAlmostEqual(low["GNSS startup"], 82.091, places=3)
            self.assertGreater(low["Fault overlap, startup + TX"], 110)

    def test_invalid_inputs(self):
        for invalid in (dict(events_per_hour=-1), dict(find="always"), dict(start_s=1e4)):
            with self.assertRaises(ValueError):
                estimate(12, CASES[1], **invalid)


if __name__ == "__main__":
    unittest.main()
