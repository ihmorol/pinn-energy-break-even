"""Metered query blocks for the classical solver, the PINN or the warm start at one target, after gate V and the gate.

One warm-up block is not counted. Then R blocks of K held-out queries run in a seeded random order with seeded random
gaps; each block is one Meter window, so per-query cost is the block total divided by K. Idle power is read once.
"""

import argparse
import hashlib
import io
import json
import sys
import time
import tomllib
from pathlib import Path

from pinn_energy_break_even import measure


def check_gates(cfg, root, hashes):
    """Exit with the reason unless gate V holds and a completed, passing gate record judged this setting."""
    t = cfg["trials"]

    def need(ok, reason):
        if not ok:
            sys.exit(f"run_trials.py refuses to start: {reason}")

    def read(path):
        need((root / path).is_file(), f"{path} does not exist")
        return json.loads((root / path).read_text(encoding="utf-8"))

    verify = read(t["verify_record"])
    need(
        verify["run_kind"] == "verification" and verify["status"] == "completed",
        f"{t['verify_record']} is not a completed verification record",
    )
    cases = read(verify["accuracy"]["errors_path"])["cases"]
    orders = {name: cases[name]["orders"] for name in t["verify_cases"]}
    need(
        all(o >= t["min_order"] for case in orders.values() for o in case),
        f"gate V: observed orders {orders} are not all at least {t['min_order']}",
    )
    # The warm start runs the classical setting to its own rtol, so the classical gate sets its accuracy.
    table = "pinn" if t["method"] == "pinn" else "classical"
    gate = read(t["gate_record"])
    a = gate["accuracy"]
    need(
        gate["run_kind"] == "gate" and gate["status"] == "completed" and gate["method"] == table
        and a["target_relative_l2"] == t["target"] and a["passes"] is True,
        f"{t['gate_record']} is not a completed, passing {table} gate record at target {t['target']}",
    )
    setting = read(a["errors_path"])["setting"]
    need(
        {k: v for k, v in setting.items() if k != "device"} == {k: v for k, v in cfg[table].items() if k != "device"}
        and all(gate[k] == v for k, v in hashes.items())
        and (table == "classical" or gate["model_sha256"] == cfg["model"]["sha256"]),
        f"{t['gate_record']} judged another {table} setting, model or problem",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True, help="TOML file with [trials] and the method setting")
    parser.add_argument("--root", type=Path, required=True, help="repository root; outputs and records go under it")
    args = parser.parse_args()
    cfg = tomllib.loads(args.config.read_text(encoding="utf-8"))
    method, threads = cfg["trials"]["method"], cfg["trials"]["threads"]
    if method not in ("classical", "pinn", "warm"):
        raise ValueError(f"[trials] method = {method!r}, expected 'classical', 'pinn' or 'warm'")
    measure.fix_threads(threads)
    import numpy as np
    # Loaded before the windows, as in the sweep, so S_C does not pay for the import.
    import pyamg

    from pinn_energy_break_even import classical, problems

    if method != "classical":
        measure.fix_device(cfg["pinn"]["device"])
        import torch

        measure.fix_threads(threads)
        from pinn_energy_break_even import pinn

    hashes = problems.record_hashes(cfg)
    check_gates(cfg, args.root, hashes)

    with measure.recorded_run(args.config, f"trial-{method}", args.root) as (cfg, _, run_dir, record):
        t, c = cfg["trials"], cfg["classical"]
        if not set(t["active_counters"]) <= set(record["measurement"]["boundary"]):
            raise ValueError(f"active_counters {t['active_counters']} are not all in the boundary")
        counters = measure.counters(cfg)
        problem = problems.load_problem(cfg)
        G = problems.output_grid(cfg, problem)
        heldout = problems.parameter_sets(cfg)["heldout"]

        with measure.Meter(counters, "setup") as setup_meter:
            if method != "pinn":
                grid = classical.make_grid(problem, c["n_cells"])
                parts = classical.assemble_parts(problem, grid)
                setup = classical.prepare(parts, c["method"], c)
                start = classical.start(problem, grid, c, parts)
                to_G = classical.interpolation(
                    grid, G, c.get("output_dtype", "float64"), c.get("fill", "linear"), problem)
            if method != "classical":
                data = (args.root / cfg["model"]["path"]).read_bytes()
                if hashlib.sha256(data).hexdigest() != cfg["model"]["sha256"]:
                    raise ValueError(f"{cfg['model']['path']} does not match [model] sha256")
                sp = pinn.scaled(problem, cfg["pinn"])
                # The seed only sets the first weights, which the model file replaces.
                model = pinn.Model(cfg["pinn"], sp, 0)
                model.load_state_dict(torch.load(io.BytesIO(data), map_location=sp["bounds"].device, weights_only=True))
                if method == "pinn":
                    answer = pinn.answer(model, sp, G, cfg["pinn"])
                else:
                    # θ at the cell centres, in the order of the solver's unknowns, can start CG.
                    theta = pinn.deploy(model, pinn.query_input(classical.cell_points(grid), sp))

        def query(h):
            """One query for h (2,) in W/(m² K); returns the CG iteration count, or None for the PINN."""
            # The answer ends in host memory for every method, so a GPU query pays for its copy.
            if method == "pinn":
                answer(h)
                return None
            if method == "classical":
                x0 = start(h)
            else:
                x0 = pinn.rise_k(theta(problems.p_from_h(h, problem) * pinn.MM_PER_M), problem).cpu().numpy()
            A = classical.system(parts, h)
            # LU uses neither rtol nor maxiter, so an LU setting may leave both out.
            x, iters = classical.solve(A, parts["b"], c["method"], setup, c.get("rtol"), c.get("maxiter"), x0)
            to_G(x, h)
            return iters

        def block(name, order, gap_s):
            time.sleep(gap_s)
            # Queries before the window are not counted; on a GPU they let the power reading rise first.
            lead_end = time.perf_counter() + t["rise_discard_s"]
            while time.perf_counter() < lead_end:
                query(heldout[order[0]])
            iterations, ends_s = [], []
            with measure.Meter(counters, name) as meter:
                start = time.perf_counter()
                for i in order:
                    iterations.append(query(heldout[i]))
                    ends_s.append(time.perf_counter() - start)
            # The time of each query; the per-query cost still comes from the block total.
            query_s = np.diff(ends_s, prepend=0.0).round(7).tolist()
            return {"order": order.tolist(), "gap_s": gap_s, "iterations": iterations, "query_s": query_s,
                    **meter.result()}

        k = t["queries_per_block"]
        rng = np.random.default_rng(t["seed"])
        # Each block cycles through one random order of the held-out rows, so K >= n covers every row evenly.
        plans = [
            (np.resize(rng.permutation(len(heldout)), k), float(rng.uniform(*t["gap_s"])))
            for _ in range(t["blocks"] + 1)
        ]
        idle_power_w = measure.idle_power(counters, cfg["measure"]["idle_s"])
        warmup, *blocks = [block(f"block {i}" if i else "warm-up", *plan) for i, plan in enumerate(plans)]
        for b in blocks:
            b["per_query"] = {"energy_j": {n: e / k for n, e in b["energy_j"].items()}, "elapsed_s": b["elapsed_s"] / k}

        # A counter that this method does not use must stay idle; if it does not, another program was on it. The block is
        # kept, because leaving out blocks after seeing them would choose the result.
        for name, limit in cfg["measure"].get("quiet_w", {}).items():
            busy = {i: round(b["energy_j"][name] / b["elapsed_s"], 1) for i, b in enumerate(blocks)
                    if name not in t["active_counters"] and b["energy_j"][name] / b["elapsed_s"] > limit}
            if busy:
                record["warnings"].append(f"another program used {name} in these blocks (W): {busy}; "
                                          f"programs on the GPU: {measure.gpu_users(counters)}")

        result = {"idle_power_w": idle_power_w, "active_counters": t["active_counters"], "warmup": warmup}
        path = run_dir / "trials.json"
        # One line without spaces: a block of short queries holds tens of thousands of numbers.
        path.write_text(json.dumps({**result, "blocks": blocks}, separators=(",", ":"), allow_nan=False) + "\n",
                        encoding="utf-8")
        relative = path.relative_to(args.root).as_posix()
        record["raw_artifacts"].append({"path": relative, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
        record.update(
            hashes,
            workload_id=problem["workload"],
            method=method,
            query_seed=t["seed"],
            query_batch_size=1,
            warmup_policy=f"one block of {k} queries before the counted blocks, not counted",
            gpu_synchronization="measure.Meter synchronizes the GPU when each window opens and closes",
        )
        placement = "cpu" if method == "classical" else cfg["pinn"]["device"]
        record["device_placement"] = record["environment"]["device"] = placement
        record["environment"]["thread_count"] = threads
        record["accuracy"]["target_relative_l2"] = t["target"]
        m = record["measurement"]
        m["setup"].update(setup_meter.result())
        m["query_blocks"] = [
            {"index": i, "query_count": k, **{key: b[key] for key in ("energy_j", "elapsed_s", "source_kind")}}
            for i, b in enumerate(blocks)
        ]
        m["query_block"].update(
            query_count=k * len(blocks),
            energy_j={n: sum(b["energy_j"][n] for b in blocks) for n in blocks[0]["energy_j"]},
            elapsed_s=sum(b["elapsed_s"] for b in blocks),
            source_kind=blocks[0]["source_kind"],
            notes="sum of the counted blocks; the warm-up block is left out",
        )
        m["background_energy_policy"] = (
            f"idle power per counter is in {relative}, read once in this run and not subtracted; active devices are"
            f" {t['active_counters']}, the whole boundary is every counter"
        )
        if method != "pinn":
            # The block of trials.json holds the count of every query; the record keeps those of one pass over the rows.
            by_row = dict(zip(blocks[0]["order"], blocks[0]["iterations"]))
            record["solver"].update(method=c["method"], rtol=c.get("rtol"), iteration_counts=[by_row[i] for i in sorted(by_row)])
        if method != "classical":
            record.update(model_path=cfg["model"]["path"], model_sha256=cfg["model"]["sha256"])


if __name__ == "__main__":
    main()
