"""Collar energy screen, Python 3.9+. Assumptions and references in docs/power.md."""

import argparse
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    name: str
    fix_s: float
    timeout_fraction: float
    radio_retry_fraction: float
    tx_s: float


CASES = (
    Scenario("Good", 5, 0, 0, 0.071936),
    Scenario("Typical", 15, 0.10, 0.10, 0.071936),
    Scenario("Poor", 30, 0.50, 1, 0.452608),
)
PACKS = (40, 50)  # mAh comparisons, not approved batteries
CELL_V = 3.7
USABLE = 0.70
MAIN_V, SENSOR_V = 3.3, 1.8
# Paired MAX-M10S VCC and V_IO, default constellation. Values are summed
# acquisition and tracking currents in mA (UBX-20035208 R08 tables 15–16).
GNSS_CURRENTS = {3.0: (11.5 + 2.3, 9.5 + 2.3), 1.8: (16.5 + 2.2, 13 + 2.2)}
INRUSH_MA = 100
CPU_MA, WAIT_MA, RX_MA = 5, 0.4, 4.82
TX_MA = {"lp14": 23.5, "hp14": 92, "hp22": 120}  # DS13105 table 29
MIC_IDLE_MA, ACC_IDLE_MA = 0.020, 0.001
MIC_ACTIVE_MA, ACC_ACTIVE_MA = 0.120, 0.090
LEAK_MA = 0.020  # directly from the battery
RX_S = 0.6
TIMEOUT_S = 45
START_S = 0.010  # hypothetical inrush duration, not a manufacturer limit


@dataclass(frozen=True)
class Budget:
    mwh: dict
    scheduled: int
    acquisition_s: float
    failed_fixes: float
    tx_s: float
    rx_s: float
    gnss_v: float

    @property
    def energy(self):
        return sum(self.mwh.values())

    @property
    def nominal_mah(self):
        return self.energy / (CELL_V * USABLE)

    def margin(self, pack_mah):
        return pack_mah * CELL_V * USABLE - self.energy

    def max_mean_acquisition(self, pack_mah):
        """Seconds per regular report with all other loads and counts fixed."""
        # One extra acquisition second replaces a second of GNSS backup.
        extra_mw = (self.gnss_v * GNSS_CURRENTS[self.gnss_v][0] / 0.85 + MAIN_V * WAIT_MA / 0.85
                    - MAIN_V * (0.028 - 0.003) / 0.70)
        return (self.acquisition_s + self.margin(pack_mah) * 3600 / extra_mw) / self.scheduled


def estimate(hours, case, find="off", events_per_hour=6, start_s=START_S, path="lp14", gnss_v=3.0):
    """Expected loads. 'listen' adds windows, 'active' also replaces one slot."""
    acquire_ma, track_ma = GNSS_CURRENTS[gnss_v]
    if hours <= 0 or not float(hours * 12).is_integer():
        raise ValueError("Use a positive whole number of five-minute intervals")
    if find not in ("off", "listen", "active") or events_per_hour < 0 or start_s < 0:
        raise ValueError("Invalid Find mode, event rate or startup time")
    active = int(find == "active")
    n = int(hours * 12) - active
    if n < 1:
        raise ValueError("Need a regular slot before Find")
    total_s = hours * 3600
    p = case.timeout_fraction
    # One cold start. A timed-out attempt may retry once in the same slot.
    # Conditional retry timeout probability is p again, not a measured rate.
    attempts = n * (1 + p)
    failures = n * p**2
    acquire = (attempts * ((1 - p) * case.fix_s + p * TIMEOUT_S)
               + (1 - p) * (30 - case.fix_s))
    tracking = 0.5 * (n - failures) + 270 * active
    startup = (attempts + active) * start_s
    waiting = acquire + 30 * active + tracking
    backup = total_s - waiting - startup
    events = events_per_hour * hours
    capture = events * 2
    packets = (n + events + 18 * active) * (1 + case.radio_retry_fraction)
    tx = packets * case.tx_s
    rx = RX_S * (packets + (9 * n if find != "off" else 0))
    if min(backup, total_s - capture, total_s - tx - rx) < 0:
        raise ValueError("Work exceeds available time")

    # Rail output in mW·s, converted to battery-side mWh. Standby loads
    # run throughout except where explicitly displaced by another state.
    def rail(volts, ma_seconds, eta):
        return volts * ma_seconds / (3600 * eta)

    energy = {
        "GNSS acquisition": rail(gnss_v, acquire_ma * (acquire + 30 * active), 0.85),
        "GNSS startup": rail(gnss_v, INRUSH_MA * startup, 0.85),
        "GNSS tracking": rail(gnss_v, track_ma * tracking, 0.85),
        "GNSS backup pin": rail(MAIN_V, 0.028 * backup + 0.003 * (waiting + startup), 0.70),
        "MCU sleep": rail(MAIN_V, 0.00107 * total_s, 0.70),
        "MCU GNSS service": rail(MAIN_V, WAIT_MA * waiting
                                 + CPU_MA * (startup + 0.12 * (attempts + active)), 0.85),
        "MCU packet and event work": rail(MAIN_V, CPU_MA * (0.08 * packets + capture), 0.85),
        "TX with MCU": rail(MAIN_V, (TX_MA[path] + CPU_MA) * tx, 0.85),
        "RX with MCU": rail(MAIN_V, (RX_MA + CPU_MA) * rx, 0.85),
        "Sensor standby": rail(SENSOR_V, (MIC_IDLE_MA + ACC_IDLE_MA) * (total_s - capture), 0.60),
        "Sensor capture": rail(SENSOR_V, (MIC_ACTIVE_MA + ACC_ACTIVE_MA) * capture, 0.80),
        "Board leakage": CELL_V * LEAK_MA * hours,
    }
    return Budget(energy, n, acquire, failures, tx, rx, gnss_v)


def peaks(loaded_v=3.0, eta=0.80, path="lp14", gnss_v=3.0):
    """Conservative current screen in mA, no credit for capacitor buffering."""
    acquire_ma, track_ma = GNSS_CURRENTS[gnss_v]

    def draw(gnss_ma, radio_ma):
        mw = (gnss_v * gnss_ma + MAIN_V * (CPU_MA + radio_ma + 0.028)
              + SENSOR_V * (MIC_ACTIVE_MA + ACC_ACTIVE_MA))
        return mw / (loaded_v * eta) + LEAK_MA

    return {
        "GNSS startup": draw(INRUSH_MA, 0),
        "GNSS acquisition": draw(acquire_ma, 0),
        "Report TX": draw(0, TX_MA[path]),
        "Find tracking + TX": draw(track_ma, TX_MA[path]),
        "Fault overlap, startup + TX": draw(INRUSH_MA, TX_MA[path]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--find", choices=("off", "listen", "active"), default="off")
    parser.add_argument("--path", choices=TX_MA, default="lp14", help="PA path and dBm setting")
    parser.add_argument("--gnss-v", type=float, choices=GNSS_CURRENTS, default=3.0,
                        help="MAX-M10S VCC and V_IO only, leaving battery and backup unchanged")
    parser.add_argument("--detail", action="store_true", help="Print battery-side mWh by load")
    parser.add_argument("--events", type=float, default=6, help="Two-second sensor events per hour")
    parser.add_argument("--startup-ms", type=float, default=START_S * 1000)
    args = parser.parse_args()
    print("GNSS:", args.gnss_v, "V  TX:", args.path, " Find:", args.find,
          "  Pack columns: energy margin (mWh) / mean acquisition limit (s)")
    print("h   case     acq_s/slot missed   TX_s   RX_s  bat_mWh  bat_mAh  min_mAh  "
          + "    ".join(f"{p}mAh" for p in PACKS))
    for hours in (12, 16, 24):
        for case in CASES:
            b = estimate(hours, case, args.find, args.events, args.startup_ms / 1000,
                         args.path, args.gnss_v)
            limits = " ".join(f"{b.margin(p):+6.1f}/{b.max_mean_acquisition(p):4.1f}" for p in PACKS)
            print(f"{hours}  {case.name:7} {b.acquisition_s / b.scheduled:9.2f} "
                  f"{b.failed_fixes:6.2f} {b.tx_s:6.1f} {b.rx_s:6.1f} {b.energy:8.2f} "
                  f"{b.energy / CELL_V:8.2f} {math.ceil(b.nominal_mah):8d}  {limits}")
            if args.detail:
                for label, value in b.mwh.items():
                    print(f"    {label:28} {value:8.3f} mWh")
    print("Peak screen at 3.0 V loaded and 80% conversion")
    for label, ma in peaks(path=args.path, gnss_v=args.gnss_v).items():
        print(f"    {label:28} {ma:8.2f} mA")


if __name__ == "__main__":
    main()
