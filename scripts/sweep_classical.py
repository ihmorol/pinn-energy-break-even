"""Error-matching sweep of the classical solver over grids, methods and tolerances, on the validation set only.

Every setting is listed, failing ones included, with its errors, pass or fail per target, setup cost S_C, per-query
cost, phase times and CG iterations. A setting whose CG solve reaches maxiter is listed as failing every target,
with the error in "failure". Per target, the cheapest passing setting is chosen once by energy and once by
runtime: lowest per-query cost, then lowest setup cost, then the first in sweep order. Only the validation arrays of
the references file are read.
"""

import argparse
import hashlib
import itertools
import json
import time
import tomllib
from pathlib import Path

from pinn_energy_break_even import measure


def settings(s):
    """(n_cells, method, amg_reuse, rtol) for every setting of the [sweep] table s; None where one does not apply."""
    for n, method in itertools.product(s["n_cells"], s["methods"]):
        reuses = s["amg_reuse"] if method == "cg_amg" else [None]
        yield from itertools.product([n], [method], reuses, [None] if method == "lu" else s["rtol"])


def choose(candidates, target, cost):
    """Index of the cheapest candidate passing target (a repr key) by cost(window), or None when none passes."""
    passing = [i for i, cand in enumerate(candidates) if cand["passes"][target]]
    return min(passing, key=lambda i: (cost(candidates[i]["per_query"]), cost(candidates[i]["setup"]), i), default=None)


def timed(phases, name, f, *args):
    """f(*args), adding its wall time in s to phases[name]."""
    start = time.perf_counter()
    out = f(*args)
    phases[name] += time.perf_counter() - start
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True, help="TOML file with [sweep], [classical] and [gate]")
    parser.add_argument("--root", type=Path, required=True, help="repository root; references, outputs and records")
    args = parser.parse_args()
    threads = tomllib.loads(args.config.read_text(encoding="utf-8"))["classical"]["threads"]
    measure.fix_threads(threads)
    import numpy as np
    # Loaded before the windows, so the first AMG setting does not pay for the import.
    import pyamg

    from pinn_energy_break_even import classical, evaluate, problems

    with measure.recorded_run(args.config, "sweep-classical", args.root) as (cfg, _, run_dir, record):
        s, c, g = cfg["sweep"], cfg["classical"], cfg["gate"]
        problem = problems.load_problem(cfg)
        G = problems.output_grid(cfg, problem)
        with np.load(args.root / s["references"]) as f:
            val_h, val_rise_k, coords_m = f["val_h"], f["val_rise_k"], f["coords_m"]
        if not (np.array_equal(coords_m, G) and np.array_equal(val_h, problems.parameter_sets(cfg)["val"])):
            raise ValueError(f"{s['references']} does not hold the G and validation set of this config")
        record.update(problems.record_hashes(cfg), workload_id=problem["workload"])
        record["environment"]["thread_count"] = threads
        record["accuracy"].update(reference_path=s["references"], acceptance_rule=g["rule"])
        counters = measure.counters(cfg)
        candidates = []
        for n, method, reuse, rtol in settings(s):
            phases = dict.fromkeys(("assembly", "setup", "system", "solve", "interpolation"), 0.0)
            with measure.Meter(counters) as setup_window:
                grid = classical.make_grid(problem, n)
                parts = timed(phases, "assembly", classical.assemble_parts, problem, grid)
                setup = timed(phases, "setup", classical.prepare, parts, method, {**c, "amg_reuse": reuse})
            rises, iterations, failure = [], [], None
            with measure.Meter(counters) as query_window:
                for h in val_h:
                    A = timed(phases, "system", classical.system, parts, h)
                    try:
                        x, iters = timed(
                            phases, "solve", classical.solve, A, parts["b"], method, setup, rtol, c["maxiter"]
                        )
                    except RuntimeError as error:
                        # CG at its iteration cap makes this setting fail; any other error fails the run.
                        if "at its cap" not in str(error):
                            raise
                        failure = str(error)
                        iterations.append(c["maxiter"])
                        break
                    rises.append(timed(phases, "interpolation", classical.on_grid, x, grid, G))
                    iterations.append(iters)
            if failure:
                errors, passes = None, {repr(t): False for t in g["targets"]}
            else:
                # Errors are computed after the window, so the query cost holds only what a query needs.
                rise = iter(rises)
                errors = evaluate.errors(lambda _: next(rise), val_h, val_rise_k)
                passes = {repr(t): evaluate.passes(errors, t, g["rule"], g.get("quantile")) for t in g["targets"]}
                errors = errors.tolist()
            # Queries attempted; a failed setting stops at its first capped solve.
            q = len(iterations)
            candidates.append({
                "n_cells": n,
                "method": method,
                "amg_reuse": reuse,
                "rtol": rtol,
                "errors": errors,
                "passes": passes,
                "failure": failure,
                "setup": {"energy_j": setup_window.energy_j, "elapsed_s": setup_window.elapsed_s},
                "per_query": {
                    "energy_j": {k: e / q for k, e in query_window.energy_j.items()},
                    "elapsed_s": query_window.elapsed_s / q,
                },
                "phases_s": phases,
                "iterations": iterations,
            })
        # One named counter ranks by energy, because counters can nest and are never summed here.
        costs = {"by_energy": lambda w: w["energy_j"][s["energy_counter"]], "by_runtime": lambda w: w["elapsed_s"]}
        chosen = {repr(t): {k: choose(candidates, repr(t), cost) for k, cost in costs.items()} for t in g["targets"]}
        data = (json.dumps({"candidates": candidates, "chosen": chosen}, indent=2, allow_nan=False) + "\n").encode()
        path = run_dir / "sweep.json"
        path.write_bytes(data)
        relative = path.relative_to(args.root).as_posix()
        record["raw_artifacts"].append({"path": relative, "sha256": hashlib.sha256(data).hexdigest()})
        record["accuracy"]["errors_path"] = relative
        record["notes"] = f"chosen candidate index per target (energy counter {s['energy_counter']}): " + "; ".join(
            f"{t}: by energy {pick['by_energy']}, by runtime {pick['by_runtime']}" for t, pick in chosen.items()
        )


if __name__ == "__main__":
    main()
