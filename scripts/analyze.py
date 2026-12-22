"""N* in J and in s, side by side, per accuracy target and placement pair, from the run records named in the config.

Tuning and training records are charged to S_P whatever their status. A training record passes when a completed PINN
gate record at its target holds its model_sha256 and passes. Trial records give e_P, e_C and S_C only when completed.
Gate records are not charged. A target that a method missed at the gate has no trials for it, so its cell names the
method in gate_missed and quotes no N*. Failed and stopped records are listed in analysis.json.
"""

import argparse
import hashlib
import itertools
import json
import statistics
import tomllib
from pathlib import Path

from pinn_energy_break_even import measure

HASHES = ("parameter_set_sha256", "output_grid_sha256", "problem_sha256")
UNITS = ("J", "s")


def agreed(name, values):
    """The one value all records hold for name; raises when one differs or is missing."""
    if None in values or len(set(values)) != 1:
        raise ValueError(f"records must share one {name}, found {sorted(set(map(str, values)))}")
    return values[0]


def cost(record, window, unit, counters):
    """Cost of one record window in J, summed over the boundary counters only, or in s."""
    energy = window["energy_j"] or {}
    missing = [c for c in counters if c not in energy]
    if missing or window["elapsed_s"] is None:
        raise ValueError(f"record {record['run_id']}: a window lacks elapsed_s or the counters {missing}")
    return window["elapsed_s"] if unit == "s" else sum(energy[c] for c in counters)


def per_query(record, unit, counters):
    """Cost per query of each query block of a trial record in J or s, shape (blocks,)."""
    return [cost(record, b, unit, counters) / b["query_count"] for b in record["measurement"]["query_blocks"]]


def break_even(tuning, attempts, p_pass, pinn, classical, unit, a):
    """Point N*, interval and outcome in one unit for one cell; N* is not quoted when a trial drifts."""
    counters = a["counters"]
    run = [cost(r, r["measurement"]["run"], unit, counters) for r in attempts]
    t_tune = sum(cost(r, r["measurement"]["run"], unit, counters) for r in tuning)
    samples = {
        "s_p": [crossover.expected_setup(t_tune, c, p_pass) for c in run],
        "e_p": [q for r in pinn for q in per_query(r, unit, counters)],
        "s_c": [cost(r, r["measurement"]["setup"], unit, counters) for r in classical],
        "e_c": [q for r in classical for q in per_query(r, unit, counters)],
    }
    drifts = {
        r["run_id"]: crossover.drift(per_query(r, unit, counters), [b["index"] for b in r["measurement"]["query_blocks"]])
        for r in pinn + classical
    }
    out = {"t_tune": t_tune, "p_pass": p_pass, **{k: statistics.fmean(v) for k, v in samples.items()}, "drift": drifts}
    out["linear_model_ok"] = all(abs(d) <= a["drift_max"] for d in drifts.values())
    if not out["linear_model_ok"]:
        return out
    # The measured range ends where the shorter of the two methods' trial records ends.
    n_max = min(max(sum(b["query_count"] for b in r["measurement"]["query_blocks"]) for r in g) for g in (pinn, classical))
    point = crossover.n_star(*(out[k] for k in crossover.KEYS))
    ci = crossover.interval(samples, a["n_resamples"], a["confidence"], a["seed"])
    reverse = crossover.n_star(out["s_c"], out["e_c"], out["s_p"], out["e_p"]) if point is None else None
    return {
        **out,
        "n_measured_max": n_max,
        "n_star": point,
        **ci,
        "outcome": crossover.outcome(point, ci["lo"], ci["hi"], ci["frac_none"], n_max, a["confidence"]),
        # PINN cheaper first and classical cheaper after this many queries.
        "reverse_crossing": reverse if reverse is not None and reverse > 0 else None,
    }


def target(record):
    return record["accuracy"]["target_relative_l2"]


def analyze(recs, a):
    """Cells per target and (PINN placement, classical placement), each with N* in J and in s kept apart."""
    for r in recs:
        if (
            r["schema_version"] != 2
            or r["status"] not in ("completed", "failed", "stopped")
            or r["run_kind"] not in ("tuning", "training", "gate", "trial")
            or (r["run_kind"] in ("gate", "trial") and r["method"] not in ("pinn", "classical"))
        ):
            raise ValueError(f"record {r['run_id']}: schema, status, run kind or method is not one analyze.py reads")
    tuning = [r for r in recs if r["run_kind"] == "tuning"]
    trials = [r for r in recs if r["run_kind"] == "trial" and r["status"] == "completed"]
    passed = {
        (target(r), r["model_sha256"])
        for r in recs
        if r["run_kind"] == "gate" and r["method"] == "pinn" and r["status"] == "completed"
        and r["accuracy"]["passes"] is True and r["model_sha256"] is not None
    }
    gates = [r for r in recs if r["run_kind"] == "gate" and r["status"] == "completed"]
    judged = {(target(r), r["method"]) for r in gates}
    missed = judged - {(target(r), r["method"]) for r in gates if r["accuracy"]["passes"] is True}
    cells = []
    for t in sorted({target(r) for r in trials} | {t for t, _ in missed}):
        attempts = [r for r in recs if r["run_kind"] == "training" and target(r) == t]
        by = {m: [r for r in trials if target(r) == t and r["method"] == m] for m in ("pinn", "classical")}
        gate_missed = [m for m in by if (t, m) in missed and not by[m]]
        if gate_missed:
            cells.append({"target": t, "gate_missed": gate_missed})
            continue
        if not (attempts and by["pinn"] and by["classical"]):
            raise ValueError(f"target {t}: needs training attempts and completed pinn and classical trials")
        # An attempt without a passing gate record, a diverged one included, counts as not passed.
        p_pass = sum((t, r["model_sha256"]) in passed for r in attempts) / len(attempts)
        places = [sorted({r["device_placement"] for r in by[m]}) for m in ("pinn", "classical")]
        for p_place, c_place in itertools.product(*places):
            pinn = [r for r in by["pinn"] if r["device_placement"] == p_place]
            classical = [r for r in by["classical"] if r["device_placement"] == c_place]
            cell = {"target": t, "pinn_placement": p_place, "classical_placement": c_place}
            cells.append(cell | {unit: break_even(tuning, attempts, p_pass, pinn, classical, unit, a) for unit in UNITS})
    return cells


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True, help="TOML file with [run], [measure] and [analysis]")
    parser.add_argument("--root", type=Path, required=True, help="repository root; records and outputs are under it")
    args = parser.parse_args()
    measure.fix_threads(tomllib.loads(args.config.read_text(encoding="utf-8"))["analysis"]["threads"])
    # crossover loads NumPy and SciPy, so it is imported after the thread count is set.
    global crossover
    from pinn_energy_break_even import crossover

    with measure.recorded_run(args.config, "analyze", args.root) as (cfg, _, run_dir, record):
        a = cfg["analysis"]
        recs = [json.loads((args.root / path).read_text(encoding="utf-8")) for path in a["records"]]
        for key in HASHES:
            record[key] = agreed(key, [r[key] for r in recs])
        record["protocol"]["commit"] = agreed("protocol.commit", [r["protocol"]["commit"] for r in recs])
        result = {
            "counters": a["counters"],
            "records": [r["run_id"] for r in recs],
            "failed_or_stopped": [
                {k: r[k] for k in ("run_id", "run_kind", "status", "failure_or_stop_reason")}
                for r in recs
                if r["status"] != "completed"
            ],
            "cells": analyze(recs, a),
        }
        data = (json.dumps(result, indent=2, allow_nan=False) + "\n").encode("utf-8")
        path = run_dir / "analysis.json"
        path.write_bytes(data)
        record["raw_artifacts"].append(
            {"path": path.relative_to(args.root).as_posix(), "sha256": hashlib.sha256(data).hexdigest()}
        )


if __name__ == "__main__":
    main()
