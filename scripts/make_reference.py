"""Reference rises on G for the validation and held-out sets, with a grid-refinement estimate of their error.

With [reference] method = "refined", every parameter is solved on a sequence of at least three grids with one
refinement ratio, and the error of the finest solution on G is estimated from the sequence (Richardson, with the GCI
safety factor). The run fails, and writes no references.npz, unless that estimate plus the change from a solve at
rtol / 10 is at least ten times below the tightest target. Method "exact" takes the W0 values from w0_exact.
"""

import argparse
import hashlib
import json
import tomllib
from pathlib import Path

from pinn_energy_break_even import measure

# Methodology Sec. 3: the reference error is at least ten times below the tightest target.
MARGIN = 10


def refinement_estimate(rises, ratio, order_max, safety):
    """Relative error of the finest rise on G and the observed order, from rises (grids, M) in K, coarse to fine."""
    import numpy as np

    f3, f2, f1 = rises[-3:]
    d21, d32 = np.linalg.norm(f1 - f2), np.linalg.norm(f2 - f3)
    order = float(np.log(d32 / d21) / np.log(ratio))
    if not order > 0:
        raise ValueError(f"the grid sequence does not converge: observed order {order}")
    # Capped at the scheme's order, so a pre-asymptotic high order cannot shrink the estimate.
    return float(safety * d21 / ((ratio ** min(order, order_max) - 1) * np.linalg.norm(f1))), order


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True, help="TOML file with [reference], [classical], [gate]")
    parser.add_argument("--root", type=Path, required=True, help="repository root; outputs and records go under it")
    args = parser.parse_args()
    threads = tomllib.loads(args.config.read_text(encoding="utf-8"))["classical"]["threads"]
    measure.fix_threads(threads)
    import numpy as np

    from pinn_energy_break_even import classical, evaluate, problems

    with measure.recorded_run(args.config, "make-reference", args.root) as (cfg, _, run_dir, record):
        r, c = cfg["reference"], cfg["classical"]
        problem = problems.load_problem(cfg)
        G = problems.output_grid(cfg, problem)
        sets = problems.parameter_sets(cfg)
        counters = measure.counters(cfg)
        tightest = min(cfg["gate"]["targets"])
        record.update(problems.record_hashes(cfg), workload_id=problem["workload"], method=r["method"])
        record["environment"]["thread_count"] = threads
        record["accuracy"]["target_relative_l2"] = tightest
        iterations = []
        if r["method"] == "exact":

            def rises(H):
                return np.array([[problems.w0_exact(G[:, 2], h, problem)] for h in H])

        elif r["method"] == "refined":
            ratios = {n1[2] / n0[2] for n0, n1 in zip(r["n_cells"], r["n_cells"][1:])}
            if len(r["n_cells"]) < 3 or len(ratios) != 1:
                raise ValueError(f"n_cells needs at least three grids with one refinement ratio, got {r['n_cells']}")
            [ratio] = ratios
            all_grids = [classical.make_grid(problem, n) for n in r["n_cells"]]

            def rises(H, rtol=c["rtol"], grids=all_grids):
                out = np.empty((len(H), len(grids), len(G)))
                for j, grid in enumerate(grids):
                    parts = classical.assemble_parts(problem, grid)
                    setup = classical.prepare(parts, c["method"], c)
                    to_G = classical.interpolation(grid, G)
                    for i, h in enumerate(H):
                        A = classical.system(parts, h)
                        x, iters = classical.solve(A, parts["b"], c["method"], setup, rtol, c["maxiter"])
                        iterations.append(iters)
                        out[i, j] = to_G @ x
                return out

        else:
            raise ValueError(f"unknown reference method {r['method']!r}, expected 'exact' or 'refined'")
        # Separate windows: validation references may be charged to S_P (plan decision 5), held-out ones never are.
        solved = {}
        for name in ("val", "heldout"):
            with measure.Meter(counters, f"{name} references") as window:
                solved[name] = rises(sets[name])
            record["phases"][f"{name}_references"] = window.result()
        result = {"method": r["method"], "tightest_target": tightest}
        if r["method"] == "refined":
            for name in solved:
                pairs = [refinement_estimate(v, ratio, r["order_max"], r["safety_factor"]) for v in solved[name]]
                result[f"{name}_estimate"], result[f"{name}_order"] = (list(x) for x in zip(*pairs))
            tight = rises(sets["val"][:1], c["rtol"] / 10, all_grids[-1:])[0, 0]
            result.update(n_cells=r["n_cells"], rtol_change=evaluate.rel_l2(solved["val"][0, -1], tight))
            allowance = max(result["val_estimate"] + result["heldout_estimate"]) + result["rtol_change"]
            record["solver"].update(method=c["method"], rtol=c["rtol"], iteration_counts=iterations)
            record["notes"] = (
                f"reference error estimate {allowance:.3e}: the largest refinement estimate plus the change"
                f" {result['rtol_change']:.3e} on G from a finest-grid solve at rtol / 10"
            )
        else:
            allowance = 0.0
            record["notes"] = "exact W0 values from problems.w0_exact, so the reference error is zero by construction"
        result["allowance"] = allowance
        record["accuracy"]["reference_error_allowance"] = allowance

        def save(path, write):
            write(path)
            relative = path.relative_to(args.root).as_posix()
            record["raw_artifacts"].append({"path": relative, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
            return relative

        text = json.dumps(result, indent=2, allow_nan=False) + "\n"
        record["accuracy"]["errors_path"] = save(
            run_dir / "refinement.json", lambda p: p.write_text(text, encoding="utf-8")
        )
        if not MARGIN * allowance <= tightest:
            raise ValueError(
                f"estimated reference error {allowance:.3e} is not {MARGIN} times below the tightest target"
                f" {tightest:g}, so no references were written"
            )
        arrays = {
            "val_h": sets["val"],
            "val_rise_k": solved["val"][:, -1],
            "heldout_h": sets["heldout"],
            "heldout_rise_k": solved["heldout"][:, -1],
            "coords_m": G,
        }
        record["accuracy"]["reference_path"] = save(
            run_dir / "references.npz", lambda p: np.savez(p, **{k: v.astype(np.float64) for k, v in arrays.items()})
        )


if __name__ == "__main__":
    main()
