"""Accuracy gate for one method setting at one target: held-out errors on G, the pass flag and the label in one record.

One run judges one target, so each target gets its own run and record. The label is passed, missed_some_parameters
(the mean error meets the target but the gate rule does not) or missed_target (training-pipeline.md Sec. 6).
"""

import argparse
import hashlib
import io
import json
import tomllib
from pathlib import Path

from pinn_energy_break_even import measure


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True, help="TOML file with [gate] and the method setting")
    parser.add_argument("--root", type=Path, required=True, help="repository root; outputs and records go under it")
    args = parser.parse_args()
    first = tomllib.loads(args.config.read_text(encoding="utf-8"))
    gate = first["gate"]
    measure.fix_threads(gate["threads"])
    import numpy as np

    from pinn_energy_break_even import classical, evaluate, problems

    if gate["method"] == "pinn":
        measure.fix_device(first["pinn"]["device"])
        import torch

        measure.fix_threads(gate["threads"])
        from pinn_energy_break_even import pinn

    with measure.recorded_run(args.config, f"gate-{gate['method']}", args.root) as (cfg, _, run_dir, record):
        g, method = cfg["gate"], cfg["gate"]["method"]
        problem = problems.load_problem(cfg)
        G = problems.output_grid(cfg, problem)
        heldout = problems.parameter_sets(cfg)["heldout"]
        with np.load(args.root / g["references"]) as refs:
            if not (np.array_equal(refs["heldout_h"], heldout) and np.array_equal(refs["coords_m"], G)):
                raise ValueError(f"{g['references']} holds other held-out parameters or another G than the config")
            ref_rise = refs["heldout_rise_k"]
        if method == "classical":
            c = cfg["classical"]
            grid = classical.make_grid(problem, c["n_cells"])
            parts = classical.assemble_parts(problem, grid)
            setup = classical.prepare(parts, c["method"], c)
            start = classical.start(problem, grid, c)
            to_G = classical.interpolation(grid, G, c.get("output_dtype", "float64"))

            def rise(h):
                A = classical.system(parts, h)
                # LU uses neither rtol nor maxiter, so an LU setting may leave both out; the record then shows null.
                x, _ = classical.solve(A, parts["b"], c["method"], setup, c.get("rtol"), c.get("maxiter"), start(h))
                return to_G(x)

            record["solver"].update(method=c["method"], rtol=c.get("rtol"))
        elif method == "pinn":
            data = (args.root / cfg["model"]["path"]).read_bytes()
            if hashlib.sha256(data).hexdigest() != cfg["model"]["sha256"]:
                raise ValueError(f"{cfg['model']['path']} does not match [model] sha256")
            sp = pinn.scaled(problem, cfg["pinn"])
            # The seed only sets the first weights, which the model file replaces.
            model = pinn.Model(cfg["pinn"], sp, 0)
            model.load_state_dict(torch.load(io.BytesIO(data), map_location=sp["bounds"].device, weights_only=True))
            theta = pinn.deploy(model, pinn.query_input(G, sp))

            def rise(h):
                return pinn.rise_k(theta(problems.p_from_h(h, problem) * pinn.MM_PER_M), problem).cpu().numpy()

            record.update(model_path=cfg["model"]["path"], model_sha256=cfg["model"]["sha256"])
        else:
            raise ValueError(f"[gate] method = {method!r}, expected 'classical' or 'pinn'")
        errors = evaluate.errors(rise, heldout, ref_rise)
        target = g["target"]
        method_q = g.get("quantile_method", "linear")
        passes = evaluate.passes(errors, target, g["rule"], g["quantile"], method_q)
        label = "passed" if passes else "missed_some_parameters" if errors.mean() <= target else "missed_target"
        result = {
            "method": method,
            "setting": cfg[method],
            "target": target,
            "rule": g["rule"],
            "quantile": g["quantile"],
            "quantile_method": method_q,
            "heldout_h": heldout.tolist(),
            "errors": errors.tolist(),
            "passes": passes,
            "label": label,
        }
        path = run_dir / "gate.json"
        path.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        relative = path.relative_to(args.root).as_posix()
        record["raw_artifacts"].append({"path": relative, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
        record.update(problems.record_hashes(cfg))
        record.update(workload_id=problem["workload"], method=method)
        placement = cfg["pinn"]["device"] if method == "pinn" else "cpu"
        record["device_placement"] = record["environment"]["device"] = placement
        record["environment"]["thread_count"] = g["threads"]
        record["accuracy"].update(
            target_relative_l2=target,
            acceptance_rule=evaluate.rule_label(g["rule"], g["quantile"], method_q),
            reference_path=g["references"],
            errors_path=relative,
            passes=passes,
        )
        record["notes"] = (
            f"{label}: worst error {errors.max():.3e}, mean {errors.mean():.3e} over {len(errors)} held-out parameters"
        )


if __name__ == "__main__":
    main()
