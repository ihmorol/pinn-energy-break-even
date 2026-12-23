"""The C3 pilot predictor: N* per accuracy target in J and in s, written before the full trials.

S_C and e_C come from the chosen candidates of the classical sweep, the error-against-cost curve from the
validation checks of the pilot training records, and e_P from a metered block of PINN forward passes on G.
"""

import argparse
import hashlib
import io
import json
import tomllib
from pathlib import Path

from pinn_energy_break_even import measure

HASHES = ("parameter_set_sha256", "output_grid_sha256", "problem_sha256")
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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True, help="TOML file with [pinn] and [predict]")
    parser.add_argument("--root", type=Path, required=True, help="repository root; inputs and outputs are under it")
    args = parser.parse_args()
    first = tomllib.loads(args.config.read_text(encoding="utf-8"))
    threads = first["predict"]["threads"]
    measure.fix_threads(threads)
    measure.fix_device(first["pinn"]["device"])
    import torch

    measure.fix_threads(threads)
    from pinn_energy_break_even import crossover, pinn, problems

    with measure.recorded_run(args.config, "predict-break-even", args.root) as (cfg, _, run_dir, record):
        pr, root = cfg["predict"], args.root
        record.update(problems.record_hashes(cfg), method="pinn")
        record["environment"].update(thread_count=threads, device=cfg["pinn"]["device"])
        record["device_placement"] = cfg["pinn"]["device"]
        sweep = json.loads((root / pr["sweep_path"]).read_text(encoding="utf-8"))
        pilots = [json.loads((root / path).read_text(encoding="utf-8")) for path in pr["pilot_records"]]
        for r in pilots:
            if any(r[key] != record[key] for key in HASHES):
                raise ValueError(f"pilot record {r['run_id']} is for another problem, parameter set or grid")
        checks = [json.loads(artifact(root, r, "checks.json")) for r in pilots]

        problem = problems.load_problem(cfg)
        sp = pinn.scaled(problem, cfg["pinn"])
        model = pinn.Model(cfg["pinn"], sp, pilots[0]["training_seed"])
        state = io.BytesIO(artifact(root, pilots[0], "model.pt"))
        model.load_state_dict(torch.load(state, map_location=cfg["pinn"]["device"], weights_only=True))
        record.update(workload_id=problem["workload"], model_path=pilots[0]["model_path"],
                      model_sha256=pilots[0]["model_sha256"])
        Xq = pinn.query_input(problems.output_grid(cfg, problem), sp)
        p_mm = problems.p_from_h(problems.parameter_sets(cfg)["val"], problem) * pinn.MM_PER_M

        def query(i):
            return pinn.rise_k(pinn.predict(model, Xq, p_mm[i % len(p_mm)]).cpu().numpy(), problem)

        # The first call pays one-time costs that are not per query.
        query(0)
        n = pr["query_count"]
        with measure.Meter(measure.counters(cfg), "queries") as block:
            for i in range(n):
                query(i)
        record["measurement"]["query_block"].update(query_count=n, **block.result())

        result = {
            "started_at_utc": record["started_at_utc"],
            "counters": pr["counters"],
            "sweep_path": pr["sweep_path"],
            "pilot_records": [r["run_id"] for r in pilots],
            # crossover.predict_n_star gives no interval until #3 fixes the predictor recipe (plan Sec. 2.6).
            "interval": None,
        }
        for unit, by in UNITS.items():
            chosen = [sweep["chosen"][repr(t)][by] for t in pr["targets"]]
            if None in chosen:
                raise ValueError(f"no classical candidate passes every target {pr['targets']} ({by})")
            candidates = [sweep["candidates"][i] for i in chosen]
            pilot = {
                "cost": [cost(e, unit, pr["counters"]) for c in checks for e in c],
                "error": [e["val_error"] for c in checks for e in c],
                "t_tune": pr[f"t_tune_{unit.lower()}"],
                "p_pass": pr["p_pass"],
                "e_p": cost(block.result(), unit, pr["counters"]) / n,
                "targets": pr["targets"],
                "candidates": chosen,
                "s_c": [cost(c["setup"], unit, pr["counters"]) for c in candidates],
                "e_c": [cost(c["per_query"], unit, pr["counters"]) for c in candidates],
            }
            result[unit] = {"inputs": pilot, **crossover.predict_n_star(pilot, pr)}
        data = (json.dumps(result, indent=2, allow_nan=False) + "\n").encode("utf-8")
        path = run_dir / "prediction.json"
        path.write_bytes(data)
        record["raw_artifacts"].append(
            {"path": path.relative_to(root).as_posix(), "sha256": hashlib.sha256(data).hexdigest()}
        )


if __name__ == "__main__":
    main()
