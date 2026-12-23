"""Observed order of the finite-difference solver on refined grids, and its error against the exact W0 solution."""

import argparse
import hashlib
import json
import math
import tomllib
from pathlib import Path

from pinn_energy_break_even import measure


def observed_orders(n_cells, errors):
    """log(e_coarse / e_fine) / log(r) for each pair of neighbouring grids; r from the z cell counts."""
    pairs = zip(n_cells, n_cells[1:], errors, errors[1:])
    return [math.log(e0 / e1) / math.log(n1[2] / n0[2]) for n0, n1, e0, e1 in pairs]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True, help="TOML file with [classical] and [verify]")
    parser.add_argument("--root", type=Path, required=True, help="repository root; outputs and records go under it")
    args = parser.parse_args()
    threads = tomllib.loads(args.config.read_text(encoding="utf-8"))["classical"]["threads"]
    measure.fix_threads(threads)
    from pinn_energy_break_even import classical, evaluate, problems

    with measure.recorded_run(args.config, "verify-classical", args.root) as (cfg, _, run_dir, record):
        c, v = cfg["classical"], cfg["verify"]
        h = v["h_w_per_m2k"]
        w0 = problems.load_problem(cfg)
        layers = {"layer_z_m": v["layered_z_m"], "k_w_per_mk": v["layered_k_w_per_mk"]}
        layered = problems.load_problem({**cfg, "problem": {**cfg["problem"], **layers}})
        G = problems.output_grid(cfg, w0)
        iterations = []

        def error(problem, n, against):
            """Relative L2 error against the manufactured solution or w0_exact at cell centres, or w0_exact on G."""
            grid = classical.make_grid(problem, n)
            parts = classical.assemble_parts(problem, grid)
            if against == "manufactured":
                b, ref = classical.manufactured(problem, grid, h)
            else:
                z = G[:, 2] if against == "w0_on_G" else grid["centres"][2]
                b, ref = parts["b"], problems.w0_exact(z, h, problem)
            setup = classical.prepare(parts, c["method"], c)
            x, iters = classical.solve(classical.system(parts, h), b, c["method"], setup, c["rtol"], c["maxiter"])
            iterations.append(iters)
            return evaluate.rel_l2(classical.interpolation(grid, G) @ x if against == "w0_on_G" else x, ref)

        cases = {
            "manufactured_one_layer": (w0, v["n_cells_one_layer"], "manufactured"),
            "manufactured_layered": (layered, v["n_cells_layered"], "manufactured"),
            "w0_edges_on_faces": (w0, v["n_cells_w0"], "w0_on_G"),
        }
        # With a heat-layer edge inside a cell, the interpolation to G crosses the jump in the second derivative of
        # the exact rise at a different place on each grid, so the error on G does not settle to one order. The
        # error at cell centres does when a sequence keeps the edges at one fraction of a cell; the config gives
        # one sequence per fraction.
        for i, sequence in enumerate(v["n_cells_w0_edges_inside"], start=1):
            cases[f"w0_edges_inside_cells_{i}"] = (w0, sequence, "w0_at_centres")
        results = {}
        for name, (problem, sequence, against) in cases.items():
            errors = [error(problem, n, against) for n in sequence]
            results[name] = {"n_cells": sequence, "errors": errors, "orders": observed_orders(sequence, errors)}
        path = run_dir / "verification.json"
        path.write_text(json.dumps({"h_w_per_m2k": h, "cases": results}, indent=2) + "\n", encoding="utf-8")
        relative = path.relative_to(args.root).as_posix()
        record["raw_artifacts"].append({"path": relative, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
        record["accuracy"]["errors_path"] = relative
        record.update(workload_id=w0["workload"], method=c["method"])
        record["environment"]["thread_count"] = threads
        record["solver"].update(method=c["method"], rtol=c["rtol"], iteration_counts=iterations)
        record["notes"] = "observed orders: " + "; ".join(
            f"{name} {', '.join(f'{o:.3f}' for o in r['orders'])}" for name, r in results.items()
        )


if __name__ == "__main__":
    main()
