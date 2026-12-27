"""Every number that the isometric machines use, as machines/data.json. Run it after make_tables.py and make_fields.py.

  python experiments/results-pack/scripts/make_machine_data.py      (numpy and matplotlib, see make_figures.py)
"""

import json
import tomllib

import numpy as np

from style import EXP, HEAT, PACK, STEPS, matplotlib, pick, table

LEVELS = 28


def chip():
    """The hottest corner of the cooling range, cut through the hottest point, as colour levels per grid cell."""
    f = np.load(PACK / "data/fields.npz")
    iy, iz = int(f["hot"][1]), int(f["hot"][2])
    cells = lambda a: (a[:-1, :-1] + a[1:, :-1] + a[:-1, 1:] + a[1:, 1:]) / 4
    top, cut = cells(f["top_view"][0][:, : iy + 1]), cells(f["side_view"][0])
    lo, hi = min(top.min(), cut.min()), max(top.max(), cut.max())
    level = lambda a: np.clip((a - lo) / (hi - lo) * LEVELS, 0, LEVELS - 1).astype(int).tolist()
    problem = tomllib.loads((EXP.parent / "configs/w1-problem.toml").read_text())["problem"]
    return {
        "top": level(top), "cut": level(cut), "z_mm": f["z_mm"].tolist(), "y_cut_mm": float(f["y_mm"][iy]), "z_open": iz, "low_k": float(lo), "high_k": float(hi),
        "colours": [matplotlib.colors.to_hex(HEAT(i / (LEVELS - 1))) for i in range(LEVELS)],
        "layers_mm": [1e3 * z for z in problem["layer_z_m"]], "sources_mm": [[1e3 * v for v in s[:4]] for s in problem["sources"]],
    }


def gate(name, target, method, campaign, **want):
    r = max(pick(table(10), campaign=campaign, target=target, method=method, **want), key=lambda r: r["worst_error"])
    return {"short": name, "worst": r["worst_error"], "mean": r["mean_error"], "target": target}


data = {
    "chip": chip(),
    "gates": [gate("PINN, 1%", 0.01, "pinn", "W1 rerun"), gate("Direct solver, 1%", 0.01, "classical", "W1 rerun", solver_step="5 Direct"),
              gate("PINN, 0.1%", 0.001, "pinn", "W1 rerun"), gate("Direct solver, 0.1%", 0.001, "classical", "W1 rerun", solver_step="5 Direct"),
              gate("PINN, first run", 0.001, "pinn", "W1 first run")],
    "ladder": [{"target": t, "pinn": rows[0]["pinn_cost_per_query"], "solver": [r["solver_cost_per_query"] for r in rows]}
               for t in (0.01, 0.001) for rows in [pick(table(3), target=t, measure="energy_both_devices")]],
    "bench": [{"short": r["solver_step"], "sP": r["pinn_setup_cost"], "eP": r["pinn_cost_per_query"], "sC": r["solver_setup_cost"], "eC": r["solver_cost_per_query"],
               "star": r["break_even_queries"]} for r in pick(table(1), target=0.001, measure="energy_both_devices")],
    "steps": STEPS,
}
(PACK / "machines/data.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")
print("wrote machines/data.json")
