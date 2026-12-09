"""Check counter access, resolution, idle power, noise floor and wrap period, and write one run record."""

import argparse
import statistics
import time
from pathlib import Path

from pinn_energy_break_even import measure


def resolution(m, seconds):
    """Per counter: smallest positive step in J and mean time between changes in s, from reads over seconds."""
    steps, changes = {}, {}
    last = m.read()
    end_s = time.perf_counter() + seconds
    while time.perf_counter() < end_s:
        now = m.read()
        for name, energy in now.items():
            step = energy - last[name]
            if step > 0:
                steps[name] = min(step, steps.get(name, step))
                changes[name] = changes.get(name, 0) + 1
        last = now
    missing = set(last) - set(steps)
    if missing:
        raise RuntimeError(f"counters {sorted(missing)} did not change in {seconds} s")
    return {name: {"resolution_j": steps[name], "update_interval_s": seconds / changes[name]} for name in last}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True, help="TOML file with [run], [measure] and [check]")
    parser.add_argument("--root", type=Path, required=True, help="repository root; outputs and records go under it")
    args = parser.parse_args()
    with measure.recorded_run(args.config, "check-counters", args.root) as (cfg, _, _, record):
        c = measure.counters(cfg)
        with measure.Meter(c) as m:
            found = resolution(m, cfg["check"]["resolution_s"])
        idle = [measure.idle_power(c, cfg["measure"]["idle_s"]) for _ in range(cfg["check"]["idle_windows"])]
        for name, steps in found.items():
            power_w = [window[name] for window in idle]
            idle_w = statistics.fmean(power_w)
            # NVML and the Windows Energy Meter give 64-bit totals, so only powercap zones have a wrap range.
            range_uj = c["zones"][name]["range_uj"] if name in c["zones"] else None
            range_j = range_uj / 1e6 if range_uj is not None else None
            record["measurement"]["counters"].append({
                "name": name,
                "source_kind": "counter",
                **steps,
                "idle_power_w": idle_w,
                "noise_floor_w": statistics.stdev(power_w),
                "range_j": range_j,
                "wrap_period_at_idle_s": range_j / idle_w if range_j else None,
            })


if __name__ == "__main__":
    main()
