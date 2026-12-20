"""Demo run for the film: train the project's parametric PINN on W0 on this laptop and log each loss piece.

Illustrative only. This is not a study run: it is not recorded in experiments/, it uses a short budget, and its
numbers are not study results. It uses one network (interface = "single", no split_z_m), the settings of
configs/w0-train-bc1000-points4000-width64.toml, float64 on the CPU, and a shorter budget.

    PYTHONPATH=<repo>/src <repo>/.venv/bin/python pinn_demo.py

Writes data/pinn_demo.json.
"""

import json
import os
import time
import tomllib
from pathlib import Path

import numpy as np
import torch

from pinn_energy_break_even import evaluate, pinn, problems

HERE = Path(__file__).resolve().parent
REPO = Path(os.environ.get("CHIP_REPO", HERE.parents[2]))
RECIPE = "w0-train-bc1000-points4000-width64.toml"
SEED = 0
ADAM_STEPS = int(os.environ.get("DEMO_ADAM", 800))  # recipe: 2000
LBFGS_MAX_ITER = int(os.environ.get("DEMO_LBFGS", 400))  # recipe: 2000
LBFGS_CHUNK = 25
BUDGET_S = 330.0
H_SHOW = [(333.33, 333.33), (666.665, 666.665), (1000.0, 1000.0)]
N_Z_CURVE, N_Z_RES = 111, 221


def main():
    torch.set_num_threads(4)
    with open(REPO / "configs" / RECIPE, "rb") as f:
        cfg = tomllib.load(f)
    cfg_pinn, tr = cfg["pinn"], cfg["train"]
    assert cfg_pinn["interface"] == "single" and "split_z_m" not in cfg_pinn, "the demo uses one network, no split"
    problem = problems.load_problem(cfg)
    sp = pinn.scaled(problem, cfg_pinn)
    model = pinn.Model(cfg_pinn, sp, SEED)
    bounds = sp["bounds"]
    lz_mm = problem["size_m"][2] * 1e3

    # Validation as in the recipe: the 8 Sobol rows (12 with corners if configured) on the output grid G, against
    # w0_exact (the study compares against its reference run; the exact answer stands in for it here).
    val_h = problems.parameter_sets(cfg)["val"]
    G = problems.output_grid(cfg, problem)
    val_ref = np.array([problems.w0_exact(G[:, 2], h, problem) for h in val_h])
    Xg = pinn.query_input(G, sp)

    def rise(h, Xq):
        p = problems.p_from_h(np.asarray(h, float), problem) * pinn.MM_PER_M
        return pinn.rise_k(pinn.predict(model, Xq, p).numpy(), problem)

    def val_error():
        return float(np.max(evaluate.errors(lambda h: rise(h, Xg), val_h, val_ref)))

    z_curve = np.linspace(0, lz_mm, N_Z_CURVE) / 1e3
    Xc = pinn.query_input(np.column_stack([np.full(N_Z_CURVE, 5e-4), np.full(N_Z_CURVE, 5e-4), z_curve]), sp)
    exact = [problems.w0_exact(z_curve, h, problem).tolist() for h in H_SHOW]

    # |r| along z at the hottest corner: interior PDE residual, plus the two face residuals.
    z_res = np.linspace(0, lz_mm, N_Z_RES)
    p_hot = problems.p_from_h(np.array(H_SHOW[0]), problem) * pinn.MM_PER_M

    def rows_at(z_mm, p):
        X = torch.empty((len(z_mm), len(bounds)), dtype=bounds.dtype)
        X[:, 0] = torch.as_tensor(z_mm)
        X[:, 1], X[:, 2] = float(p[0]), float(p[1])
        return X

    res_pts = {"interior": rows_at(z_res, p_hot), "top": rows_at([lz_mm], p_hot), "bottom": rows_at([0.0], p_hot)}

    # A fixed small set of collocation points for the 3D dots; their own residuals are logged at each snapshot.
    gen_dots = torch.Generator().manual_seed(123)
    dots = pinn.sample(sp, {"interior": 360, "top": 60, "bottom": 60},
                       lambda n: torch.rand(n, len(bounds), generator=gen_dots, dtype=bounds.dtype))

    def snapshot(phase, step):
        r = pinn.residuals(model, res_pts, sp)
        rd = pinn.residuals(model, dots, sp)
        return {
            "phase": phase,
            "step": step,
            "elapsed_s": time.perf_counter() - start,
            "val_error": val_error(),
            "theta": [rise(h, Xc).round(6).tolist() for h in H_SHOW],
            "r_pde_abs": np.abs(r["pde"].detach().numpy()).tolist(),
            "r_top_abs": float(r["top"].abs().item()),
            "r_bot_abs": float(r["bottom"].abs().item()),
            "dots_r_abs": np.abs(torch.cat([rd["pde"], rd["top"], rd["bottom"]]).detach().numpy()).astype(np.float32).tolist(),
        }

    def pieces(pts):
        r = pinn.residuals(model, pts, sp)
        ms = {k: torch.mean(v**2) for k, v in r.items()}
        total = sum(tr["weights"][k] * v for k, v in ms.items())
        return total, {k: float(v.item()) for k, v in ms.items()}

    log = {"step": [], "phase": [], "pde": [], "top": [], "bottom": [], "total": []}

    def record(step, phase, total, ms):
        log["step"].append(step)
        log["phase"].append(phase)
        for k in ("pde", "top", "bottom"):
            log[k].append(ms[k])
        log["total"].append(float(total.item()))

    snaps = []
    start = time.perf_counter()
    gen = torch.Generator().manual_seed(int(np.random.SeedSequence(SEED).generate_state(1)[0]))
    adam = torch.optim.Adam(model.parameters(), lr=tr["lr"])
    decay = torch.optim.lr_scheduler.LambdaLR(adam, lambda k: tr["lr_decay_rate"] ** (k / tr["lr_decay_steps"]))
    adam_snap = {0, 10, 25, 50, 100, 150} | set(range(200, ADAM_STEPS + 1, 100))
    for step in range(ADAM_STEPS):
        if step in adam_snap:
            snaps.append(snapshot("adam", step))
        adam.zero_grad()
        pts = pinn.sample(sp, tr["points"], lambda n: torch.rand(n, len(bounds), generator=gen, dtype=bounds.dtype))
        total, ms = pieces(pts)
        total.backward()
        record(step, "adam", total, ms)
        torch.nn.utils.clip_grad_norm_(model.parameters(), tr["clip_norm"])
        adam.step()
        decay.step()
    adam_s = time.perf_counter() - start
    snaps.append(snapshot("adam", ADAM_STEPS))

    sobol = torch.quasirandom.SobolEngine(len(bounds), scramble=True, seed=SEED + 1)
    fixed = pinn.sample(sp, tr["lbfgs_points"], lambda n: sobol.draw(n, dtype=bounds.dtype))
    lbfgs = torch.optim.LBFGS(model.parameters(), history_size=tr["lbfgs_history"], line_search_fn="strong_wolfe",
                              tolerance_grad=tr["tolerance_grad"], tolerance_change=tr["tolerance_change"],
                              max_iter=LBFGS_CHUNK)
    state = lbfgs.state[next(model.parameters())]

    def closure():
        lbfgs.zero_grad()
        total, _ = pieces(fixed)
        total.backward()
        return total

    stop = "budget_done"
    while state.get("n_iter", 0) < LBFGS_MAX_ITER:
        if time.perf_counter() - start > BUDGET_S:
            stop = "time_budget"
            break
        n0 = state.get("n_iter", 0)
        lbfgs.step(closure)
        n1 = state["n_iter"]
        total, ms = pieces(fixed)
        record(ADAM_STEPS + n1, "lbfgs", total, ms)
        snaps.append(snapshot("lbfgs", ADAM_STEPS + n1))
        if n1 - n0 < LBFGS_CHUNK:
            stop = "lbfgs_stopped_early"
            break
    total_s = time.perf_counter() - start
    errs = [s["val_error"] for s in snaps]
    out = {
        "note": "Illustrative demo run on this laptop (2-core i5-6200U, float64, CPU). Not a study run, not in experiments/.",
        "recipe": RECIPE,
        "settings": {
            "interface": cfg_pinn["interface"], "split_z_m": None, "width": cfg_pinn["width"], "depth": cfg_pinn["depth"],
            "activation": cfg_pinn["activation"], "dtype": cfg_pinn["dtype"], "weights": tr["weights"],
            "points": tr["points"], "lbfgs_points": tr["lbfgs_points"], "lr": tr["lr"],
            "lr_decay": [tr["lr_decay_rate"], tr["lr_decay_steps"]], "clip_norm": tr["clip_norm"],
            "adam_steps": ADAM_STEPS, "recipe_adam_steps": tr["adam_steps"], "lbfgs_max_iter": LBFGS_MAX_ITER,
            "recipe_lbfgs_max_iter": tr["lbfgs_max_iter"], "seed": SEED, "threads": torch.get_num_threads(),
            "val_rows": len(val_h), "val_metric": "largest relative L2 over the validation rows, against w0_exact on G",
        },
        "timing_s": {"adam": adam_s, "lbfgs": total_s - adam_s, "total": total_s},
        "stop": stop,
        "target": tr["target_relative_l2"],
        "final_val_error": errs[-1],
        "best_val_error": min(errs),
        "h_show": H_SHOW,
        "z_curve_mm": (z_curve * 1e3).round(5).tolist(),
        "exact": exact,
        "z_res_mm": z_res.round(5).tolist(),
        "heat_layer_mm": [0.25, 0.30],
        "dots": {"z_mm": torch.cat([dots["interior"][:, 0], dots["top"][:, 0], dots["bottom"][:, 0]]).tolist(),
                 "kind": ["pde"] * 360 + ["top"] * 60 + ["bottom"] * 60},
        "loss": log,
        "snapshots": snaps,
    }
    (HERE / "data").mkdir(exist_ok=True)
    (HERE / "data" / "pinn_demo.json").write_text(json.dumps(out))
    print(f"adam {adam_s:.1f} s, lbfgs {total_s - adam_s:.1f} s, stop {stop}, final val {errs[-1]:.4g}, best {min(errs):.4g}")


if __name__ == "__main__":
    main()
