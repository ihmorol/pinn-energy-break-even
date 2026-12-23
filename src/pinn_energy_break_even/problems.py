"""Chip problems W0 and W1: layers, heat sources, parameter sets, output grid, exact W0 solution."""

import hashlib
import itertools
import json

import numpy as np
from scipy.stats import qmc


def load_problem(cfg):
    """Problem in SI units: size_m (3,), layer_z_m (L+1,), k_w_per_mk (L,), sources (S, 7), h_box (2, 2)."""
    name = cfg.get("problem", {}).get("workload", "<no workload>")
    try:
        p, par = cfg["problem"], cfg["params"]
        problem = {
            "workload": p["workload"],
            "size_m": np.array(p["size_m"], dtype=float),
            "layer_z_m": np.array(p["layer_z_m"], dtype=float),
            "k_w_per_mk": np.array(p["k_w_per_mk"], dtype=float),
            # Rows x0, x1, y0, y1, z0, z1 in m, then q in W/m³.
            "sources": np.array(p["sources"], dtype=float).reshape(-1, 7),
            "t_amb_k": float(p["t_amb_k"]),
            "dt_ref_k": float(p["dt_ref_k"]),
            # Rows (top, bottom) face, columns (min, max), W/(m² K).
            "h_box": np.array([[par["h_min"], par["h_max"]]] * 2, dtype=float),
        }
    except KeyError as key:
        raise ValueError(f"problem {name}: missing key {key}") from None
    size, z, k, s = problem["size_m"], problem["layer_z_m"], problem["k_w_per_mk"], problem["sources"]
    lo, hi = s[:, 0:6:2], s[:, 1:6:2]
    checks = {
        "a value is NaN or infinite": all(np.isfinite(v).all() for v in problem.values() if not isinstance(v, str)),
        "layer_z_m must increase strictly from 0 to the chip height, so no layer is empty": (
            z[0] == 0 and z[-1] == size[2] and np.all(np.diff(z) > 0)
        ),
        "k_w_per_mk needs one positive value per layer": k.shape == (len(z) - 1,) and np.all(k > 0),
        "a source lies outside the chip or has zero size": np.all((0 <= lo) & (lo < hi) & (hi <= size)),
        "h_min and h_max must satisfy 0 < h_min < h_max": 0 < problem["h_box"][0, 0] < problem["h_box"][0, 1],
    }
    for message, ok in checks.items():
        if not ok:
            raise ValueError(f"problem {name}: {message}")
    return problem


def conductivity(z_m, problem):
    """Conductivity k in W/(m K) at heights z_m (N,) in m; a point on an interface takes the layer above."""
    return problem["k_w_per_mk"][np.searchsorted(problem["layer_z_m"][1:-1], z_m, side="right")]


def heat_source(xyz_m, problem):
    """Heat source q in W/m³ at points xyz_m (N, 3) in m, summed over all S sources; source boxes are closed."""
    s = problem["sources"]
    inside = np.all((s[:, 0:6:2] <= xyz_m[:, None, :]) & (xyz_m[:, None, :] <= s[:, 1:6:2]), axis=2)
    return inside @ s[:, 6]


def source_cell_power(edges, problem):
    """Exact source power in W per cell, shape (nx, ny, nz), from the cell face coordinates edges = (x, y, z) in m."""
    s = problem["sources"]
    overlap = [
        np.clip(np.minimum(e[1:], s[:, [2 * axis + 1]]) - np.maximum(e[:-1], s[:, [2 * axis]]), 0.0, None)
        for axis, e in enumerate(edges)
    ]
    return np.einsum("s,si,sj,sk->ijk", s[:, 6], *overlap)


def p_from_h(h, problem):
    """Robin length p = k_face / h in m, shape (n, 2), for h (n, 2) in W/(m² K); columns are (top, bottom)."""
    k = problem["k_w_per_mk"]
    return np.array([k[-1], k[0]]) / h


def w0_exact(z_m, h, problem):
    """Exact W0 temperature rise in K at heights z_m (N,) in m, for h = (h_top, h_bot) in W/(m² K)."""
    k, s, length = problem["k_w_per_mk"], problem["sources"], problem["size_m"][2]
    if len(k) != 1 or len(s) != 1 or np.any(s[0, [0, 2]] != 0) or np.any(s[0, [1, 3]] != problem["size_m"][:2]):
        raise ValueError(f"problem {problem['workload']}: w0_exact needs one layer and one source over the whole area")
    (k,), (a, b, q) = k, s[0, 4:7]
    h_top, h_bot = h

    def double_integral(z):
        # Integral of (z - t) for t in [0, z] inside the heat layer: q times it is the source integrated twice in z.
        c = np.clip(z, a, b)
        return (c - a) * (z - (a + c) / 2)

    # Heat flux out through the bottom face, W/m², from the energy balance and both Robin conditions.
    f_bot = (q * (b - a) / h_top + q * double_integral(length) / k) / (1 / h_top + 1 / h_bot + length / k)
    return f_bot / h_bot + (f_bot * z_m - q * double_integral(z_m)) / k


def lateral_mean(z_m, problem):
    """Closed-form mean of the rise over x and y at heights z_m (N,) in m: rise in K = flux(h) (1 / h_bot + R) - D.

    With insulated sides and one h per face, the mean over x and y obeys the 1D problem with the mean source, exactly and
    for every layout. flux(h) is the heat flux out of the bottom in W/m², R (N,) the thermal resistance from the bottom
    to z in m² K/W, and D (N,) in K the drop that the heat made below z causes.
    """
    layer_z, k, s, (lx, ly, _) = problem["layer_z_m"], problem["k_w_per_mk"], problem["sources"], problem["size_m"]
    edges = np.unique(np.concatenate([layer_z, s[:, 4], s[:, 5]]))
    mid, dz = (edges[:-1] + edges[1:]) / 2, np.diff(edges)
    k = conductivity(mid, problem)
    q = ((s[:, 4] <= mid[:, None]) & (mid[:, None] <= s[:, 5])) @ (
        s[:, 6] * (s[:, 1] - s[:, 0]) * (s[:, 3] - s[:, 2]) / (lx * ly))
    made = np.concatenate([[0.0], np.cumsum(q * dz)])
    resistance = np.concatenate([[0.0], np.cumsum(dz / k)])
    drop = np.concatenate([[0.0], np.cumsum((made[:-1] + q * dz / 2) * dz / k)])

    def flux(h):
        h_top, h_bot = h
        return (made[-1] / h_top + drop[-1]) / (1 / h_top + 1 / h_bot + resistance[-1])

    i = np.clip(np.searchsorted(edges, z_m, side="right") - 1, 0, len(mid) - 1)
    d = z_m - edges[i]
    return flux, resistance[i] + d / k[i], drop[i] + (made[i] + q[i] * d / 2) * d / k[i]


def _sha256(a):
    return hashlib.sha256(np.ascontiguousarray(a, dtype="<f8").tobytes()).hexdigest()


def parameter_sets(cfg):
    """Validation and held-out rows (h_top, h_bot) in W/(m² K), float64 (n, 2), each with its SHA-256."""
    h_box, par = load_problem(cfg)["h_box"], cfg["params"]
    corners = np.array(list(itertools.product(*h_box)))
    val = qmc.scale(qmc.Sobol(2, rng=par["seed_val"]).random(par["n_val"]), *h_box.T)
    frac = par.get("val_near_corner_frac")
    if frac is not None:
        if not 0 < frac < 0.5:
            raise ValueError(f"[params] val_near_corner_frac = {frac}, expected 0 < frac < 0.5")
        # Four points frac of the range in from each corner, after the Sobol rows, so the validation set sees the
        # corner region while the held-out corners stay unseen.
        lo, hi = h_box[:, 0], h_box[:, 1]
        inner = np.stack([lo + frac * (hi - lo), hi - frac * (hi - lo)], axis=1)
        val = np.vstack([val, np.array(list(itertools.product(*inner)))])
    sobol = qmc.Sobol(2, rng=par["seed_heldout"]).random(par["n_heldout"] - len(corners))
    heldout = np.vstack([corners, qmc.scale(sobol, *h_box.T)])
    if np.any(np.all(val[:, None, :] == heldout[None, :, :], axis=2)):
        raise ValueError(f"problem {cfg['problem']['workload']}: a row appears in both val and heldout")
    return {"val": val, "val_sha256": _sha256(val), "heldout": heldout, "heldout_sha256": _sha256(heldout)}


def output_grid(cfg, problem):
    """Shared output grid G in m, shape (M, 3), z changing fastest; an axis with one point uses the mid-plane."""
    axes = [
        np.linspace(0, length, n) if n > 1 else np.array([length / 2])
        for n, length in zip(cfg["grid_out"]["n_xyz"], problem["size_m"], strict=True)
    ]
    return np.stack(np.meshgrid(*axes, indexing="ij"), axis=-1).reshape(-1, 3)


def record_hashes(cfg):
    """SHA-256 of the problem table, of both parameter sets, and of G, for the run record of every script."""
    sets = parameter_sets(cfg)
    return {
        "problem_sha256": hashlib.sha256(json.dumps(cfg["problem"], sort_keys=True).encode()).hexdigest(),
        "parameter_set_sha256": hashlib.sha256((sets["val_sha256"] + sets["heldout_sha256"]).encode()).hexdigest(),
        "output_grid_sha256": _sha256(output_grid(cfg, load_problem(cfg))),
    }
