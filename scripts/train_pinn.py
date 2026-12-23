"""One PINN training attempt for one config and seed, with setup, Adam, L-BFGS and validation windows.

Reads only the validation keys of the references file. Assigns no gate label; the gate reads the held-out set.
"""

import argparse
import hashlib
import json
import tomllib
from pathlib import Path

from pinn_energy_break_even import measure

# Kept out of history.json, so the same seed and config give the same file.
COSTS = ("elapsed_s", "energy_j")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True, help="TOML file with [pinn] and [train]")
    parser.add_argument("--root", type=Path, required=True, help="repository root; outputs and records go under it")
    parser.add_argument("--seed", type=int, required=True, help="training seed")
    args = parser.parse_args()
    first = tomllib.loads(args.config.read_text(encoding="utf-8"))
    threads = first["train"]["threads"]
    measure.fix_threads(threads)
    measure.fix_device(first["pinn"]["device"])
    import numpy as np
    import torch

    measure.fix_threads(threads)
    from pinn_energy_break_even import evaluate, pinn, problems

    with measure.recorded_run(args.config, f"train-pinn-seed-{args.seed}", args.root) as (cfg, _, run_dir, record):
        t, c = cfg["train"], measure.counters(cfg)
        record.update(problems.record_hashes(cfg), method="pinn", training_seed=args.seed)
        record["environment"].update(thread_count=threads, device=cfg["pinn"]["device"])
        record["device_placement"] = cfg["pinn"]["device"]
        record["accuracy"].update(target_relative_l2=t["target_relative_l2"], reference_path=t["references_path"])
        with measure.Meter(c, "setup") as setup:
            problem = problems.load_problem(cfg)
            sp = pinn.scaled(problem, cfg["pinn"])
            model = pinn.Model(cfg["pinn"], sp, args.seed)
            with np.load(args.root / t["references_path"]) as refs:
                val = {"h": refs["val_h"], "rise_k": refs["val_rise_k"], "coords_m": refs["coords_m"]}
        record.update(workload_id=problem["workload"])
        record["measurement"]["setup"].update(setup.result())

        with measure.Meter(c, "training") as training:
            def on_check(entry):
                entry["energy_j"] = training.read()

            try:
                result = pinn.train(model, sp, t, args.seed, val, on_check)
            except FloatingPointError:
                record["training"]["stop_reason"] = "diverged"
                raise
        record["measurement"]["training"].update(training.result())

        with measure.Meter(c, "validation") as validation:
            theta = pinn.deploy(model, pinn.query_input(val["coords_m"], sp))
            p_mm = problems.p_from_h(val["h"], problem) * pinn.MM_PER_M
            errors = evaluate.errors(
                lambda p: pinn.rise_k(theta(p).cpu().numpy(), problem), p_mm, val["rise_k"]
            )
        # The first L-BFGS check is the Adam end state, so its readings close the Adam window.
        first = next(e for e in result["history"] if e["phase"] == "lbfgs")
        record["phases"] = {
            "adam": {k: first[k] for k in COSTS},
            "lbfgs": {
                "elapsed_s": training.elapsed_s - first["elapsed_s"],
                "energy_j": {k: v - first["energy_j"][k] for k, v in training.energy_j.items()},
            },
            "validation": validation.result(),
        }
        record["notes"] = (
            "phases.adam ends at the first L-BFGS check, so it holds the L-BFGS point sampling and one loss and "
            "validation evaluation; training.phase_times_s splits at the last Adam step"
        )
        files = {
            "history.json": json.dumps({
                "history": [{k: v for k, v in e.items() if k not in COSTS} for e in result["history"]],
                "val_error": result["val_error"],
                "val_errors": errors.tolist(),
            }, indent=2, allow_nan=False),
            "checks.json": json.dumps([e for e in result["history"] if "val_error" in e], indent=2, allow_nan=False),
        }
        for name, text in files.items():
            (run_dir / name).write_text(text + "\n", encoding="utf-8")
        torch.save(model.state_dict(), run_dir / "model.pt")
        saved = {
            name: {"path": (run_dir / name).relative_to(args.root).as_posix(),
                   "sha256": hashlib.sha256((run_dir / name).read_bytes()).hexdigest()}
            for name in (*files, "model.pt")
        }
        record["raw_artifacts"] += saved.values()
        record.update(model_path=saved["model.pt"]["path"], model_sha256=saved["model.pt"]["sha256"])
        record["training"].update(stop_reason=result["stop_reason"], phase_times_s=result["phase_s"],
                                  history_path=saved["history.json"]["path"])


if __name__ == "__main__":
    main()
