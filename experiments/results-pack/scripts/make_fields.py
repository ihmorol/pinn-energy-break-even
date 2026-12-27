"""Temperature fields and error maps of W1 from the saved networks and the direct solver, for the figures only.

This is drawing work done after the study. It is not a metered run, and no time or energy is read from it.
The solver field on 100 x 100 x 88 cells stands for the true field here. The gate used 200 x 200 x 176 cells, so the
errors here can differ a little from the gate errors; table 09 has the recorded ones.

Run from the repository root (each part writes its own file in data/):
  uv run --isolated --no-project --python 3.13 --with "numpy==2.5.3" --with "scipy==1.18.1" --with "pyamg==5.4.1" \\
    --with "torch==2.15.0" python experiments/results-pack/scripts/make_fields.py slices
  ... make_fields.py maps
"""

import json
import sys
import tomllib
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
from pinn_energy_break_even import classical, evaluate, pinn, problems  # noqa: E402

torch.set_num_threads(2)
OUT = Path(__file__).resolve().parents[1] / "data"
# name: (config with [pinn], folder of the saved network)
NETS = {
    "pinn_1pct": ("w1-rerun-gate-pinn-0.01-cpu-3-seed-0", "w1-rerun/20261224T184919Z-train-pinn-seed-0"),
    "pinn_0.1pct": ("w1-rerun-gate-pinn-0.001-cuda-27-seed-0", "w1-rerun/20261224T185058Z-train-pinn-seed-0"),
    "residual": ("w1-run-tune-residual", "w1-run/20261223T185802Z-train-pinn-seed-0"),
}


def config(name):
    return tomllib.loads((ROOT / "configs" / f"{name}.toml").read_text())


CFG = config(NETS["pinn_1pct"][0])
PROBLEM = problems.load_problem(CFG)
G = problems.output_grid(CFG, PROBLEM)
SHAPE = CFG["grid_out"]["n_xyz"]


def network(name):
    cfg_name, folder = NETS[name]
    cfg = {**config(cfg_name)["pinn"], "device": "cpu"}
    sp = pinn.scaled(PROBLEM, cfg)
    model = pinn.Model(cfg, sp, 0)
    model.load_state_dict(torch.load(ROOT / "experiments" / folder / "model.pt", map_location="cpu", weights_only=True))
    return pinn.answer(model, sp, G, cfg)


def direct(cells, fill):
    grid = classical.make_grid(PROBLEM, cells)
    solve, on_G = classical.transform(PROBLEM, grid), classical.interpolation(grid, G, np.float64, fill, PROBLEM)
    return lambda h: on_G(solve(h), h)


truth = direct([100, 100, 88], "linear")

if sys.argv[1] == "slices":
    axes = [np.unique(c) * 1e3 for c in G.T]
    pairs = problems.parameter_sets(CFG)
    heldout = pairs["heldout"]
    np.save(OUT / "validation_pairs.npy", pairs["val"])
    corners = heldout[:4]
    fields = np.array([truth(h).reshape(SHAPE) for h in corners], dtype=np.float32)
    ix, iy, iz = np.unravel_index(fields[0].argmax(), SHAPE)
    out = {"x_mm": axes[0], "y_mm": axes[1], "z_mm": axes[2], "corners": corners, "hot": [ix, iy, iz],
           "top_view": fields[:, :, :, iz], "side_view": fields[:, :, iy, :], "column": fields[:, ix, iy, :],
           "peak_k": fields.max((1, 2, 3))}
    flux, resistance, drop = problems.lateral_mean(G[:, 2], PROBLEM)
    out["mean_only_errors"] = [
        float(evaluate.rel_l2(flux(h) * (1 / h[1] + resistance) - drop, truth(h))) for h in heldout]
    for name in NETS:
        query = network(name)
        at = np.array([query(h).reshape(SHAPE) for h in corners], dtype=np.float32)
        out[f"{name}_top_view"], out[f"{name}_side_view"] = at[:, :, :, iz], at[:, :, iy, :]
        out[f"{name}_column"], out[f"{name}_peak_k"] = at[:, ix, iy, :], at.max((1, 2, 3))
        out[f"{name}_errors"] = [float(evaluate.rel_l2(a.ravel(), f.ravel())) for a, f in zip(at, fields)]
        print(name, out[f"{name}_errors"])
    np.savez_compressed(OUT / "fields.npz", **out)
else:
    h_axis = np.linspace(CFG["params"]["h_min"], CFG["params"]["h_max"], 11)
    methods = {"pinn_1pct": network("pinn_1pct"), "pinn_0.1pct": network("pinn_0.1pct"),
               "solver_1pct": direct([5, 5, 11], "smooth"), "solver_0.1pct": direct([20, 20, 22], "smooth")}
    maps = {k: np.zeros((11, 11)) for k in [*methods, "peak_k"]}
    for i, h_top in enumerate(h_axis):
        for j, h_bot in enumerate(h_axis):
            h = np.array([h_top, h_bot])
            ref = truth(h)
            maps["peak_k"][i, j] = ref.max()
            for name, f in methods.items():
                maps[name][i, j] = evaluate.rel_l2(f(h), ref)
    np.savez_compressed(OUT / "cooling_maps.npz", h=h_axis, **maps)
    print({k: (v.min(), v.max()) for k, v in maps.items()})
