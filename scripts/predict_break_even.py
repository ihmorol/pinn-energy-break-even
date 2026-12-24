"""The C3 pilot predictor: the break-even point per recipe, target and unit, from measured unit costs, before training.

Nothing about accuracy is guessed. The four parts of N* = (S_P - S_C) / (e_C - e_P) are known early:
- S_C and e_C come from the settings that the classical sweep chose;
- e_P does not depend on the weights, so a block of queries of the untrained network measures it;
- S_P is a sum of counted steps, because every attempt has a fixed budget. A probe trains each recipe for probe_steps
  Adam steps and L-BFGS iterations and gives the cost of one step, one iteration and one validation check.
  A recipe that stops at its target costs less than its full budget, and an attempt that fails has to be repeated, so
  S_P can be off in both directions.
If e_P >= e_C, no number of queries pays the training back, whatever it costs. Otherwise N* holds if the PINN reaches the
target; the gate decides that later.

The probe runs on the training device. A run on another device reads its costs from that run ([predict] probe_record) and
measures only e_P.

[predict] sweep_path names one classical sweep. With sweep_paths, a table of solver name -> path, there is one row per
solver, and all of them use the same measured e_P.
"""

import argparse
import hashlib
import itertools
import json
import time
import tomllib
from pathlib import Path

from pinn_energy_break_even import measure

# The sweep chooses one candidate per target for each unit.
UNITS = {"J": "by_energy", "s": "by_runtime"}


def cost(window, unit, counters):
    """Cost of a window {energy_j: {counter: J}, elapsed_s: s} in J, summed over the given counters only, or in s."""
    if unit == "s":
        return window["elapsed_s"]
    missing = set(counters) - set(window["energy_j"])
    if missing:
        raise ValueError(f"a window lacks the counters {sorted(missing)}")
    return sum(window["energy_j"][c] for c in counters)


def artifact(root, record, name):
    """Bytes of the raw artifact called name in a record, checked against its SHA-256."""
    for a in record["raw_artifacts"]:
        if Path(a["path"]).name == name:
            data = (root / a["path"]).read_bytes()
            if hashlib.sha256(data).hexdigest() != a["sha256"]:
                raise ValueError(f"record {record['run_id']}: {a['path']} does not match its SHA-256")
            return data
    raise ValueError(f"record {record['run_id']} lists no {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", type=Path, required=True, help="TOML file with [pinn] device and [predict]")
    parser.add_argument("--root", type=Path, required=True, help="repository root; inputs and outputs are under it")
    args = parser.parse_args()
    first = tomllib.loads(args.config.read_text(encoding="utf-8"))
    threads, device = first["predict"]["threads"], first["pinn"]["device"]
    measure.fix_threads(threads)
    measure.fix_device(device)
    import numpy as np

    measure.fix_threads(threads)
    from pinn_energy_break_even import crossover, evaluate, pinn, problems

    with measure.recorded_run(args.config, "predict-break-even", args.root) as (cfg, _, run_dir, record):
        pr, root, counters = cfg["predict"], args.root, measure.counters(cfg)
        record.update(problems.record_hashes(cfg), method="pinn", device_placement=device)
        record["environment"].update(thread_count=threads, device=device)
        problem = problems.load_problem(cfg)
        record.update(workload_id=problem["workload"])
        sweep_paths = pr.get("sweep_paths") or {None: pr["sweep_path"]}
        sweeps = {name: json.loads((root / path).read_text(encoding="utf-8")) for name, path in sweep_paths.items()}
        with np.load(root / pr["references_path"]) as refs:
            val = {"h": refs["val_h"], "rise_k": refs["val_rise_k"], "coords_m": refs["coords_m"]}
        p_mm = problems.p_from_h(val["h"], problem) * pinn.MM_PER_M

        def build(recipe):
            table = {**recipe["pinn"], "device": device}
            sp = pinn.scaled(problem, table)
            return sp, pinn.Model(table, sp, pr["seed"])

        def repeated(name, f):
            """Cost of one f() from a window that lasts min_window_s, so a slow energy counter still updates often."""
            f()  # Pays one-time costs that are not per call.
            n = 0
            with measure.Meter(counters, name) as window:
                begin = time.perf_counter()
                while n == 0 or time.perf_counter() - begin < pr["min_window_s"]:
                    f()
                    n += 1
            return {u: cost(window.result(), u, pr["counters"]) / n for u in UNITS}

        def queries(recipe):
            """Cost window of one query of this recipe's network, the answer in host memory included."""
            sp, model = build(recipe)
            answer = pinn.answer(model, sp, val["coords_m"], recipe["pinn"])
            rows = itertools.cycle(val["h"])
            one = repeated(f"{recipe['name']} queries", lambda: answer(next(rows)))
            # A validation check always computes every point of G, as pinn.train does.
            theta = pinn.deploy(model, pinn.query_input(val["coords_m"], sp))
            check = repeated(f"{recipe['name']} validation", lambda: evaluate.errors(
                lambda p: pinn.rise_k(theta(p).cpu().numpy(), problem), p_mm, val["rise_k"]))
            return {u: {"query": one[u], "check": check[u]} for u in UNITS}

        def probe(recipe, units):
            """Adds the cost of the start, one Adam step and one L-BFGS iteration of this recipe to units."""
            n, (sp, model) = pr["probe_steps"], build(recipe)
            n_lbfgs = min(n, recipe["train"]["lbfgs_max_iter"])
            t = {**recipe["train"], "adam_steps": n, "lbfgs_max_iter": n_lbfgs, "lbfgs_max_eval": 2 * n, "val_every": n}
            # The probe always runs all its steps.
            t.pop("stop_error", None)
            with measure.Meter(counters, f"{recipe['name']} probe") as meter:
                def on_check(entry):
                    entry["energy_j"] = meter.read()

                history = pinn.train(model, sp, t, pr["seed"], val, on_check)["history"]
            # Checks after the first Adam step, after the Adam phase and, if the recipe has L-BFGS, at the end. The first
            # step also pays one-time costs, so it is counted once and not as a step.
            begin, middle, *end = [e for e in history if "val_error" in e]
            for u, c in units.items():
                at = [cost(e, u, pr["counters"]) for e in (begin, middle)]
                c.update(start=max(at[0] - c["check"], 0.0), adam=(at[1] - at[0] - c["check"]) / n, lbfgs=0.0)
                if end:
                    c["lbfgs"] = (cost(end[-1], u, pr["counters"]) - at[1] - len(end) * c["check"]) / max(end[-1]["step"], 1)

        recipes, units, by_network, skipped = {r["name"]: r for r in pr["recipes"]}, {}, {}, {}
        for name, recipe in recipes.items():
            network = json.dumps(recipe["pinn"], sort_keys=True)
            if network not in by_network:
                by_network[network] = queries(recipe)
            units[name] = {u: dict(c) for u, c in by_network[network].items()}
        if "probe_record" in pr:
            source = json.loads((root / pr["probe_record"]).read_text(encoding="utf-8"))
            attempts = json.loads(artifact(root, source, "prediction.json"))["attempts"]
        else:
            attempts = {}
            for name, recipe in recipes.items():
                try:
                    probe(recipe, units[name])
                except FloatingPointError as error:
                    # A recipe that diverges at once has no step cost; its full run will be short too.
                    skipped[name] = str(error)
                    continue
                attempts[name] = {u: crossover.attempt_cost(c, recipe["train"]) for u, c in units[name].items()}
        rows = []
        for name, target, (solver, sweep) in itertools.product(attempts, pr["targets"], sweeps.items()):
            row = {"recipe": name, "target": target, **({"solver": solver} if solver else {})}
            for u, by in UNITS.items():
                index = sweep["chosen"][repr(target)][by]
                if index is None:
                    raise ValueError(f"no classical candidate passes {target} ({by}) in {sweep_paths[solver]}")
                candidate = sweep["candidates"][index]
                others = sum(a[u] for n, a in attempts.items() if n != name)
                row[u] = crossover.predict(
                    t_tune=pr[f"fixed_{u.lower()}"] + others, t_attempt=attempts[name][u], p_pass=pr["p_pass"],
                    e_p=units[name][u]["query"], s_c=cost(candidate["setup"], u, pr["counters"]),
                    e_c=cost(candidate["per_query"], u, pr["counters"]), margin=pr["margin"],
                    planned_queries=pr["planned_queries"],
                )
            rows.append(row)
        result = {"started_at_utc": record["started_at_utc"], "device": device, "counters": pr["counters"],
                  "sweep_paths": list(sweep_paths.values()), "probe_steps": pr["probe_steps"], "skipped": skipped,
                  "unit_costs": units, "attempts": attempts, "rows": rows}
        data = (json.dumps(result, indent=2, allow_nan=False) + "\n").encode("utf-8")
        path = run_dir / "prediction.json"
        path.write_bytes(data)
        record["raw_artifacts"].append(
            {"path": path.relative_to(root).as_posix(), "sha256": hashlib.sha256(data).hexdigest()}
        )
        record["notes"] = "; ".join(
            f"{r['recipe']} at {r['target']}{' against ' + r['solver'] if 'solver' in r else ''}: {r['J']['outcome']} in J, {r['s']['outcome']} in s" for r in rows)


if __name__ == "__main__":
    main()
