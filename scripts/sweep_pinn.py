"""Sweep of how a trained PINN answers a query, on the validation set only: the counterpart of sweep_classical.py.

The classical solver may use any grid that meets the target and fills G from it, so the PINN may too. For each target,
[sweep] models names the trained model that is deployed there. Every grid of [sweep] query_cells is tried with every
fill, and a setting passes when its worst validation error is within [sweep] safety times the target. The errors come
first and are not timed. Then, for each fill_on, the n_timed smallest passing grids are timed: on one device a query
with more points is not cheaper, so the larger ones need no timing, and each second here is charged to the PINN.

sweep.json has the keys of the classical sweep. Every setting is listed, with per_query null if it was not timed, and
the cheapest one per target is chosen once by energy, over the counters in energy_counters, and once by runtime.
"""

import argparse
import hashlib
import io
import itertools
import json
import time
import tomllib
from pathlib import Path

from pinn_energy_break_even import measure


def to_time(candidates, n_timed):
    """Indices of the settings worth timing: per target and fill_on, the n_timed passing grids with the fewest points.

    Fills cost the same, so a grid is timed once, with the fill that has the lower error.
    """
    chosen = []
    for key in sorted({(c["target"], c["fill_on"]) for c in candidates}):
        best = {}
        for i, c in enumerate(candidates):
            if (c["target"], c["fill_on"]) == key and c["passes"]:
                grid = tuple(c["query_cells"])
                if grid not in best or max(c["errors"]) < max(candidates[best[grid]]["errors"]):
                    best[grid] = i
        chosen += [best[grid] for grid in sorted(best, key=lambda g: (g[0] * g[1] * g[2], g))[:n_timed]]
    return chosen


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", type=Path, required=True, help="TOML file with [sweep] and [gate]")
    parser.add_argument("--root", type=Path, required=True, help="repository root; references, outputs and records")
    args = parser.parse_args()
    first = tomllib.loads(args.config.read_text(encoding="utf-8"))["sweep"]
    device, threads = first["device"], first["threads"]
    measure.fix_threads(threads)
    measure.fix_device(device)
    import numpy as np
    import torch

    measure.fix_threads(threads)
    from pinn_energy_break_even import evaluate, pinn, problems

    with measure.recorded_run(args.config, "sweep-pinn", args.root) as (cfg, _, run_dir, record):
        s, g = cfg["sweep"], cfg["gate"]
        problem = problems.load_problem(cfg)
        G = problems.output_grid(cfg, problem)
        with np.load(args.root / s["references"]) as f:
            val_h, val_rise_k, coords_m = f["val_h"], f["val_rise_k"], f["coords_m"]
        if not (np.array_equal(coords_m, G) and np.array_equal(val_h, problems.parameter_sets(cfg)["val"])):
            raise ValueError(f"{s['references']} does not hold the G and validation set of this config")
        record.update(problems.record_hashes(cfg), workload_id=problem["workload"], method="pinn", device_placement=device)
        record["environment"].update(thread_count=threads, device=device)
        record["accuracy"].update(
            reference_path=s["references"], acceptance_rule=evaluate.rule_label(g["rule"], g.get("quantile")))
        counters = measure.counters(cfg)

        def build(candidate):
            """The query of this setting, f(h) -> rise on G in host memory."""
            m = next(m for m in s["models"] if m["target"] == candidate["target"])
            data = (args.root / m["path"]).read_bytes()
            if hashlib.sha256(data).hexdigest() != m["sha256"]:
                raise ValueError(f"{m['path']} does not match its sha256")
            table = {**m["pinn"], "device": device, **{k: candidate[k] for k in ("query_cells", "query_fill", "fill_on")}}
            sp = pinn.scaled(problem, table)
            model = pinn.Model(table, sp, 0)
            model.load_state_dict(torch.load(io.BytesIO(data), map_location=sp["bounds"].device, weights_only=True))
            return pinn.answer(model, sp, G, table)

        # Where the fill runs changes the cost and not the answer, so each error is computed once.
        candidates = []
        for m, cells, fill in itertools.product(s["models"], s["query_cells"], s["query_fill"]):
            one = {"target": m["target"], "query_cells": cells, "query_fill": fill, "fill_on": s["fill_on"][0]}
            errors = evaluate.errors(build(one), val_h, val_rise_k)
            passes = evaluate.passes(errors, s["safety"] * m["target"], g["rule"], g.get("quantile"))
            candidates += [
                {**one, "fill_on": where, "errors": errors.tolist(), "passes": passes, "per_query": None}
                for where in s["fill_on"]
            ]
        for i in to_time(candidates, s["n_timed"]):
            query = build(candidates[i])
            # One pass pays for one-time costs that are not per query, and lets a GPU clock up.
            for h in val_h:
                query(h)
            n = 0
            with measure.Meter(counters, f"setting {i} queries") as window:
                begin = time.perf_counter()
                while n == 0 or time.perf_counter() - begin < s["min_window_s"]:
                    for h in val_h:
                        query(h)
                    n += len(val_h)
            candidates[i]["per_query"] = {
                "energy_j": {k: e / n for k, e in window.energy_j.items()}, "elapsed_s": window.elapsed_s / n}
        costs = {"by_energy": lambda w: sum(w["energy_j"][k] for k in s["energy_counters"]),
                 "by_runtime": lambda w: w["elapsed_s"]}
        chosen = {}
        for m in s["models"]:
            timed = [i for i, c in enumerate(candidates) if c["target"] == m["target"] and c["per_query"]]
            chosen[repr(m["target"])] = {
                by: min(timed, key=lambda i: cost(candidates[i]["per_query"]), default=None) for by, cost in costs.items()}
        data = (json.dumps({"device": device, "candidates": candidates, "chosen": chosen}, indent=2, allow_nan=False)
                + "\n").encode()
        path = run_dir / "sweep.json"
        path.write_bytes(data)
        relative = path.relative_to(args.root).as_posix()
        record["raw_artifacts"].append({"path": relative, "sha256": hashlib.sha256(data).hexdigest()})
        record["accuracy"]["errors_path"] = relative
        record["notes"] = "chosen candidate index per target: " + "; ".join(
            f"{t}: by energy {pick['by_energy']}, by runtime {pick['by_runtime']}" for t, pick in chosen.items())


if __name__ == "__main__":
    main()
