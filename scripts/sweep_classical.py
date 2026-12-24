"""Error-matching sweep of the classical solver over grids, methods and tolerances, on the validation set only.

Every setting is listed, failing ones included, with its errors, pass or fail per target, setup cost S_C, per-query
cost, phase times and CG iterations. A setting whose CG solve reaches maxiter is listed as failing every target,
with the error in "failure". Per target, the cheapest passing setting is chosen once by energy and once by
runtime: lowest per-query cost, then lowest setup cost, then the first in sweep order. Only the validation arrays of
the references file are read.

With [sweep] min_window_s, the query window repeats whole passes over the validation set until it lasts that long.
The per-query cost and the phase times then cover every pass, while the errors and CG iterations come from the first.

With [sweep] max_cells (a table of cell counts by method), a setting whose grid has more cells than its method's cap is
not run: it goes into "skipped" in sweep.json with the reason, and never into "candidates", so it cannot be chosen.
A method without a cap runs on every grid. Without max_cells, sweep.json has no "skipped" list.

With [sweep] safety, a setting passes only when its error is within safety times the target, so that a setting which just
meets the target on the validation set is not sent to the held-out gate. [sweep] energy_counters ranks by the sum of
several counters instead of the one named energy_counter.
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
        min_window_s = s.get("min_window_s", 0.0)
        if not min_window_s >= 0:
            raise ValueError(f"[sweep] min_window_s = {min_window_s}, expected 0 or more")
        method_q = g.get("quantile_method", "linear")
        safety, energy_counters = s.get("safety", 1.0), s.get("energy_counters") or [s["energy_counter"]]
        max_cells = s.get("max_cells")
        if max_cells is not None:
            bad = {m: v for m, v in max_cells.items() if m not in s["methods"] or not (isinstance(v, int) and not isinstance(v, bool) and v > 0)}
            if bad:
                raise ValueError(f"[sweep] max_cells {bad}: each key must be one of methods, each value a positive int")
        problem = problems.load_problem(cfg)
        G = problems.output_grid(cfg, problem)
        with np.load(args.root / s["references"]) as f:
            val_h, val_rise_k, coords_m = f["val_h"], f["val_rise_k"], f["coords_m"]
        if not (np.array_equal(coords_m, G) and np.array_equal(val_h, problems.parameter_sets(cfg)["val"])):
            raise ValueError(f"{s['references']} does not hold the G and validation set of this config")
        record.update(problems.record_hashes(cfg), workload_id=problem["workload"])
        record["environment"]["thread_count"] = threads
        record["accuracy"].update(
            reference_path=s["references"], acceptance_rule=evaluate.rule_label(g["rule"], g.get("quantile"), method_q)
        )
        counters = measure.counters(cfg)
        candidates, skipped = [], []
        for n, method, reuse, rtol in settings(s):
            cap = (max_cells or {}).get(method)
            if cap is not None and int(np.prod(n)) > cap:
                reason = f"{int(np.prod(n))} cells is above [sweep] max_cells.{method} = {cap}"
                skipped.append({"n_cells": n, "method": method, "amg_reuse": reuse, "rtol": rtol, "reason": reason})
                continue
            phases = dict.fromkeys(("assembly", "setup", "weights", "system", "solve", "interpolation"), 0.0)
            with measure.Meter(counters, f"setting {len(candidates)} setup") as setup_window:
                grid = classical.make_grid(problem, n)
                parts = timed(phases, "assembly", classical.assemble_parts, problem, grid)
                setup = timed(phases, "setup", classical.prepare, parts, method, {**c, "amg_reuse": reuse})
                cg_start = classical.start(problem, grid, c, parts)
                to_G = timed(phases, "weights", classical.interpolation, grid, G, c.get("output_dtype", "float64"),
                             c.get("fill", "linear"), problem)
            rises, iterations, failure, queries, rounds = [], [], None, 0, 0
            with measure.Meter(counters, f"setting {len(candidates)} queries") as query_window:
                start = time.perf_counter()
                # One round is one pass over the validation set. Rounds repeat until the window lasts min_window_s,
                # so a short window still spans enough counter updates; the first round gives the errors.
                while True:
                    for h in val_h:
                        A = timed(phases, "system", classical.system, parts, h)
                        queries += 1
                        try:
                            x, iters = timed(
                                phases, "solve", classical.solve, A, parts["b"], method, setup, rtol, c["maxiter"],
                                cg_start(h)
                            )
                        except RuntimeError as error:
                            # CG at its iteration cap makes this setting fail; any other error fails the run.
                            if "at its cap" not in str(error):
                                raise
                            failure = str(error)
                            if rounds == 0:
                                iterations.append(c["maxiter"])
                            break
                        rise_k = timed(phases, "interpolation", to_G, x, h)
                        if rounds == 0:
                            rises.append(rise_k)
                            iterations.append(iters)
                    rounds += 1
                    if failure or time.perf_counter() - start >= min_window_s:
                        break
            if failure:
                errors, passes = None, {repr(t): False for t in g["targets"]}
            else:
                # Errors are computed after the window, so the query cost holds only what a query needs.
                rise = iter(rises)
                errors = evaluate.errors(lambda _: next(rise), val_h, val_rise_k)
                passes = {
                    repr(t): evaluate.passes(errors, safety * t, g["rule"], g.get("quantile"), method_q)
                    for t in g["targets"]
                }
                errors = errors.tolist()
            # Queries attempted over every round; a failed setting stops at its first capped solve.
            q = queries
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
                "rounds": rounds,
            })
        # Counters can nest, so only the ones that the config names are summed.
        costs = {"by_energy": lambda w: sum(w["energy_j"][n] for n in energy_counters),
                 "by_runtime": lambda w: w["elapsed_s"]}
        chosen = {repr(t): {k: choose(candidates, repr(t), cost) for k, cost in costs.items()} for t in g["targets"]}
        out = {"candidates": candidates, "chosen": chosen}
        if max_cells is not None:
            out["skipped"] = skipped
        data = (json.dumps(out, indent=2, allow_nan=False) + "\n").encode()
        path = run_dir / "sweep.json"
        path.write_bytes(data)
        relative = path.relative_to(args.root).as_posix()
        record["raw_artifacts"].append({"path": relative, "sha256": hashlib.sha256(data).hexdigest()})
        record["accuracy"]["errors_path"] = relative
        record["notes"] = f"chosen candidate index per target (energy from {' + '.join(energy_counters)}): " + "; ".join(
            f"{t}: by energy {pick['by_energy']}, by runtime {pick['by_runtime']}" for t, pick in chosen.items()
        ) + (f"; {len(skipped)} settings skipped by [sweep] max_cells" if max_cells is not None else "")


if __name__ == "__main__":
    main()
