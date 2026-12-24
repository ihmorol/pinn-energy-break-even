"""N* in J and in s, side by side, per accuracy target and placement pair, from the run records named in the config.

Tuning and training records are charged to S_P whatever their status. A training record passes when a completed PINN
gate record at its target holds its model_sha256 and passes. Trial records give e_P, e_C and S_C only when completed.
Gate records are not charged. A target that a method missed at the gate has no trials for it, so its cell names the
method in gate_missed, gives what the PINN setup cost, and quotes no N*. Failed and stopped records are listed in
analysis.json, and so are the worst, second-largest and mean held-out errors of every gate record.

Optional [analysis] keys, for one target per config:
- attempts: the training attempts of the target. The seed-0 run of the picked recipe is a tuning record and an attempt;
  this list makes it count once, as an attempt.
- other_tuning: tuning records of another problem that this study is charged for (the W0 recipe check). Only their cost
  is read, so their hashes may differ.
- val_references: the reference record whose validation solves are charged to S_P. N* without them is given too.
- setup_sweeps: per method, the sweep records that chose its query setting. They are not in the headline, because a sweep
  times every setting for several seconds, so its cost is mostly the length of our measurement and not work that a user
  has to do. with_sweeps charges them to the setup cost of their method, S_P or S_C.
- earlier_search: trainings of earlier runs that led to this recipe list. They are not in the headline, which holds what
  someone pays who follows the list; with_earlier_search adds their whole cost. Only their cost is read.
- predictions with recipe and agreement_factor: the prediction records, one per PINN device. Each cell then says how
  the prediction for that recipe compares with the measurement. solver names the rows to read when a prediction holds
  several classical solvers.

Beside the headline, each cell has two more readings of the same trials. active_devices leaves out the GPU board for a
method that does not use it (methodology Sec. 6); training still counts every counter. attempts_only leaves out the
search and the references, so it shows how much of N* they make up.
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


def spent(recs, unit, counters):
    """Cost of each whole run in J or s."""
    return [cost(r, r["measurement"]["run"], unit, counters) for r in recs]


def active(record, counters):
    """The counters of the devices that a trial used: a method on the CPU leaves the GPU board idle."""
    return [c for c in counters if record["device_placement"] != "cpu" or not c.startswith("gpu-")]


def break_even(t_tune, attempts, p_pass, pinn, classical, unit, a, s_c_extra=0.0, active_only=False):
    """Point N*, interval and outcome in one unit for one cell; N* is not quoted when a trial drifts.

    s_c_extra is setup cost of the classical solver from outside its trials.
    """
    counters = a["counters"]
    of = {r["run_id"]: active(r, counters) if active_only else counters for r in pinn + classical}
    run = spent(attempts, unit, counters)
    samples = {
        "s_p": [crossover.expected_setup(t_tune, c, p_pass) for c in run],
        "e_p": [q for r in pinn for q in per_query(r, unit, of[r["run_id"]])],
        "s_c": [s_c_extra + cost(r, r["measurement"]["setup"], unit, of[r["run_id"]]) for r in classical],
        "e_c": [q for r in classical for q in per_query(r, unit, of[r["run_id"]])],
    }
    drifts = {
        r["run_id"]: crossover.drift(per_query(r, unit, of[r["run_id"]]),
                                     [b["index"] for b in r["measurement"]["query_blocks"]])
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
    # PINN cheaper first and classical cheaper after this many queries.
    reverse = crossover.n_star(out["s_c"], out["e_c"], out["s_p"], out["e_p"]) if point is None else None
    reverse = reverse if reverse is not None and reverse > 0 else None
    return {
        **out,
        "n_measured_max": n_max,
        "n_star": point,
        **ci,
        "outcome": crossover.outcome(point, ci["lo"], ci["hi"], ci["frac_none"], n_max, a["confidence"], reverse),
        "reverse_crossing": reverse,
    }


def target(record):
    return record["accuracy"]["target_relative_l2"]


def output(record, root):
    """The one JSON output of a record, checked against its SHA-256."""
    [artifact] = record["raw_artifacts"]
    data = (root / artifact["path"]).read_bytes()
    if hashlib.sha256(data).hexdigest() != artifact["sha256"]:
        raise ValueError(f"record {record['run_id']}: {artifact['path']} does not match its SHA-256")
    return json.loads(data)


def add_prediction_checks(cells, predictions, a):
    """Compare each cell with the prediction for its recipe, target and PINN device; None when a trial drifted."""
    rows = {(p["device"], r["target"]): r for p in predictions for r in p["rows"]
            if r["recipe"] == a["recipe"] and r.get("solver") == a.get("solver")}
    for cell in cells:
        if "gate_missed" in cell:
            continue
        row = rows[cell["pinn_placement"], cell["target"]]
        cell["prediction_check"] = {u: crossover.check_prediction(row[u], cell[u], a["agreement_factor"]) for u in UNITS}


def gate_errors(record, root):
    """Worst, second-largest and mean held-out error of a gate record."""
    errors = sorted(output(record, root)["errors"], reverse=True)
    return {
        "run_id": record["run_id"], "target": target(record), "method": record["method"],
        "passes": record["accuracy"]["passes"], "worst": errors[0], "second_largest": errors[1],
        "mean": statistics.fmean(errors),
    }


def analyze(recs, a, attempt_ids=None, other_tuning=(), references=None, sweeps=None, earlier=()):
    """Cells per target and (PINN placement, classical placement), each with N* in J and in s kept apart.

    sweeps, if given, holds the setup sweep records per method, {"pinn": [...], "classical": [...]}, and earlier the
    training records of an earlier search.
    """
    for r in recs:
        if (
            r["schema_version"] != 2
            or r["status"] not in ("completed", "failed", "stopped")
            or r["run_kind"] not in ("tuning", "training", "gate", "trial")
            or (r["run_kind"] in ("gate", "trial") and r["method"] not in ("pinn", "classical"))
        ):
            raise ValueError(f"record {r['run_id']}: schema, status, run kind or method is not one analyze.py reads")
    attempt_ids = set(attempt_ids or ())
    tuning = [r for r in recs if r["run_kind"] == "tuning" and r["run_id"] not in attempt_ids] + list(other_tuning)
    search = {u: sum(spent(tuning, u, a["counters"])) for u in UNITS}
    window = references["phases"]["val_references"] if references else None
    swept = {m: {u: sum(spent((sweeps or {}).get(m, []), u, a["counters"])) for u in UNITS} for m in ("pinn", "classical")}
    t_tune = {u: search[u] + (cost(references, window, u, a["counters"]) if references else 0.0) for u in UNITS}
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
        attempts = [
            r for r in recs
            if (r["run_id"] in attempt_ids if attempt_ids else r["run_kind"] == "training" and target(r) == t)
        ]
        by = {m: [r for r in trials if target(r) == t and r["method"] == m] for m in ("pinn", "classical")}
        gate_missed = [m for m in by if (t, m) in missed and not by[m]]
        if gate_missed:
            setup = {u: t_tune[u] + sum(spent(attempts, u, a["counters"])) for u in UNITS}
            cells.append({"target": t, "gate_missed": gate_missed, "pinn_setup_spent": setup})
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
            args = (attempts, p_pass, pinn, classical)
            cell |= {u: break_even(t_tune[u], *args, u, a) for u in UNITS}
            if references:
                cell["without_val_references"] = {u: break_even(search[u], *args, u, a) for u in UNITS}
            if sweeps:
                cell["with_sweeps"] = {
                    u: break_even(t_tune[u] + swept["pinn"][u], *args, u, a, swept["classical"][u]) for u in UNITS}
            if earlier:
                cell["with_earlier_search"] = {
                    u: break_even(t_tune[u] + sum(spent(earlier, u, a["counters"])), *args, u, a) for u in UNITS}
            cell["attempts_only"] = {u: break_even(0.0, *args, u, a) for u in UNITS}
            # Time has no counters, so this reading exists in J only.
            cell["active_devices"] = {"J": break_even(t_tune["J"], *args, "J", a, active_only=True)}
            cells.append(cell)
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

        def read(path):
            return json.loads((args.root / path).read_text(encoding="utf-8"))

        recs, other_tuning = [read(p) for p in a["records"]], [read(p) for p in a.get("other_tuning", [])]
        references = read(a["val_references"]) if "val_references" in a else None
        attempt_ids = [Path(p).stem for p in a.get("attempts", [])]
        if absent := set(attempt_ids) - {r["run_id"] for r in recs}:
            raise ValueError(f"[analysis] attempts {sorted(absent)} are not in records")
        predicted = [read(p) for p in a.get("predictions", [])]
        sweeps = {m: [read(p) for p in paths] for m, paths in a.get("setup_sweeps", {}).items()}
        shared = recs + ([references] if references else []) + predicted + [r for rs in sweeps.values() for r in rs]
        for key in HASHES:
            record[key] = agreed(key, [r[key] for r in shared])
        record["protocol"]["commit"] = agreed("protocol.commit", [r["protocol"]["commit"] for r in shared])
        earlier = [read(p) for p in a.get("earlier_search", [])]
        cells = analyze(recs, a, attempt_ids, other_tuning, references, sweeps, earlier)
        if predicted:
            add_prediction_checks(cells, [output(p, args.root) for p in predicted], a)
        result = {
            "counters": a["counters"],
            "records": [r["run_id"] for r in recs],
            "failed_or_stopped": [
                {k: r[k] for k in ("run_id", "run_kind", "status", "failure_or_stop_reason")}
                for r in recs
                if r["status"] != "completed"
            ],
            "gates": [
                gate_errors(r, args.root)
                for r in recs
                if r["run_kind"] == "gate" and r["status"] == "completed" and r["raw_artifacts"]
            ],
            "cells": cells,
        }
        data = (json.dumps(result, indent=2, allow_nan=False) + "\n").encode("utf-8")
        path = run_dir / "analysis.json"
        path.write_bytes(data)
        record["raw_artifacts"].append(
            {"path": path.relative_to(args.root).as_posix(), "sha256": hashlib.sha256(data).hexdigest()}
        )


if __name__ == "__main__":
    main()
