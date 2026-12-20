"""Heat fields for the chip animation, from the project's finite-difference solver.

Run from anywhere with the project venv and PYTHONPATH pointing at the repository src folder:

    PYTHONPATH=<repo>/src <repo>/.venv/bin/python compute_fields.py

Writes data/*.bin (little-endian float16 or float32), data/manifest.json and checks.json next to this file.
"""

import json
import os
import time
import tomllib
from pathlib import Path

import numpy as np
from scipy import sparse

from pinn_energy_break_even import classical, problems

HERE = Path(__file__).resolve().parent
REPO = Path(os.environ.get("CHIP_REPO", HERE.parents[2]))
DATA = HERE / "data"

N_CELLS = (100, 100, 55)  # solver grid for W1: 0.01 mm cells, layer faces at z cells 10 and 15
COARSE = 2  # volume textures average 2 x 2 cells in x and y: 50 x 50 x 55 texels
AMG = {"amg_kind": "smoothed_aggregation", "amg_cycle": "V", "amg_reuse": "fixed"}
AMG_PER_QUERY = {**AMG, "amg_reuse": "per_query"}
RTOL, MAXITER = 1e-10, 1000
N_PATHS, N_PTS = 600, 64
RHO_C = 1.6e6  # J/(m3 K), assumed silicon-like; only for the illustrative transient
H_MIN, H_MAX = 333.33, 1000.0
H_MID = (H_MIN + H_MAX) / 2


def load(name):
    with open(REPO / "configs" / name, "rb") as f:
        cfg = tomllib.load(f)
    return problems.load_problem(cfg)


def log(*a):
    print(f"[{time.strftime('%H:%M:%S')}]", *a, flush=True)


# ---------------------------------------------------------------- solver helpers


def robin_conductance(parts, h):
    """Per face (top, bottom): cell index (n,), conductance per area 1/(r_half + 1/h) in W/(m2 K), shape (n,)."""
    return [(cells, 1.0 / (r_half + 1.0 / hf)) for (cells, _area, r_half), hf in zip(parts["robin"], h, strict=True)]


def face_maps(parts, x, h, shape_xy):
    """Heat leaving the top and bottom faces per area, h (T_face - T_amb), in W/m2, each (nx, ny)."""
    return [(x[cells] * g).reshape(shape_xy) for cells, g in robin_conductance(parts, h)]


def face_heat(parts, x, h):
    """Total heat leaving the top and bottom faces in W."""
    return [float(np.sum(x[cells] * area / (r_half + 1.0 / hf))) for (cells, area, r_half), hf in zip(parts["robin"], h)]


def mac_fluxes(problem, grid, T, h, parts):
    """Heat flux q = -k grad T in W/m2 on the cell faces (staggered): qx (nx+1,ny,nz), qy (nx,ny+1,nz), qz (nx,ny,nz+1)."""
    widths = [np.diff(e) for e in grid["edges"]]
    k = problems.conductivity(grid["centres"][2], problem)
    nx, ny, nz = T.shape
    out = []
    for axis in range(3):
        w = widths[axis].reshape([-1 if a == axis else 1 for a in range(3)])
        r_half = w / (2 * k.reshape(1, 1, -1))
        r_half = np.broadcast_to(r_half, T.shape)
        lo = [slice(None)] * 3
        hi = [slice(None)] * 3
        lo[axis], hi[axis] = slice(None, -1), slice(1, None)
        inner = (T[tuple(lo)] - T[tuple(hi)]) / (r_half[tuple(lo)] + r_half[tuple(hi)])
        shape = list(T.shape)
        shape[axis] += 1
        q = np.zeros(shape)
        mid = [slice(None)] * 3
        mid[axis] = slice(1, -1)
        q[tuple(mid)] = inner
        if axis == 2:
            (top_cells, g_top), (bot_cells, g_bot) = robin_conductance(parts, h)
            q[:, :, -1] = (T.ravel()[top_cells] * g_top).reshape(nx, ny)
            q[:, :, 0] = -(T.ravel()[bot_cells] * g_bot).reshape(nx, ny)
        out.append(q)
    return out


class Tracer:
    """Streamlines of the heat flux q on a uniform grid, with staggered (face) trilinear interpolation."""

    def __init__(self, size, n):
        self.size = np.asarray(size, float)
        self.n = np.asarray(n)
        self.d = self.size / self.n

    def _interp(self, q, axis, p):
        # Face values along `axis`, cell-centre values along the other two axes.
        f = p / self.d
        idx = []
        for a in range(3):
            if a == axis:
                fa = np.clip(f[:, a], 0, self.n[a])
                upper = self.n[a] - 1
            else:
                fa = np.clip(f[:, a] - 0.5, 0, self.n[a] - 1)
                upper = self.n[a] - 2
            i0 = np.clip(np.floor(fa).astype(int), 0, upper)
            idx.append((i0, fa - i0))
        (i, tx), (j, ty), (k, tz) = idx
        c = 0.0
        for di, wx in ((0, 1 - tx), (1, tx)):
            for dj, wy in ((0, 1 - ty), (1, ty)):
                for dk, wz in ((0, 1 - tz), (1, tz)):
                    c = c + wx * wy * wz * q[i + di, j + dj, k + dk]
        return c

    def q(self, Q, p):
        return np.stack([self._interp(Q[a], a, p) for a in range(3)], axis=1)

    def trace(self, Q, seeds, ds=3e-6, max_steps=2500):
        """Follow q from each seed until it leaves through z = 0 or z = Lz. Returns per path (pts (m,3), |q| (m,), exit)."""
        p = seeds.copy()
        n = len(p)
        alive = np.ones(n, bool)
        pts = np.zeros((max_steps + 1, n, 3))
        mags = np.zeros((max_steps + 1, n))
        count = np.ones(n, int)
        pts[0] = seeds
        mags[0] = np.linalg.norm(self.q(Q, seeds), axis=1)
        exit_face = np.zeros(n, int)
        lz = self.size[2]
        for step in range(1, max_steps + 1):
            ids = np.nonzero(alive)[0]
            if len(ids) == 0:
                break
            x = p[ids]
            v1 = self.q(Q, x)
            d1 = v1 / np.maximum(np.linalg.norm(v1, axis=1, keepdims=True), 1e-30)
            xm = x + 0.5 * ds * d1
            xm[:, :2] = np.clip(xm[:, :2], 0, self.size[:2])
            v2 = self.q(Q, xm)
            d2 = v2 / np.maximum(np.linalg.norm(v2, axis=1, keepdims=True), 1e-30)
            xn = x + ds * d2
            xn[:, :2] = np.clip(xn[:, :2], 0, self.size[:2])
            out_top, out_bot = xn[:, 2] >= lz, xn[:, 2] <= 0
            out = out_top | out_bot
            # Cut the last step at the face.
            zt = np.where(out_top, lz, 0.0)
            frac = np.where(out, (zt - x[:, 2]) / np.where(np.abs(xn[:, 2] - x[:, 2]) > 0, xn[:, 2] - x[:, 2], 1), 1.0)
            xn = np.where(out[:, None], x + frac[:, None] * (xn - x), xn)
            pts[step, ids] = xn
            mags[step, ids] = np.linalg.norm(self.q(Q, xn), axis=1)
            count[ids] += 1
            p[ids] = xn
            exit_face[ids[out_top]] = 1
            exit_face[ids[out_bot]] = -1
            alive[ids[out]] = False
        return [(pts[: count[i], i], mags[: count[i], i], exit_face[i]) for i in range(n)]


def speed_mm_s(qmag):
    """Particle speed in mm per animation second, rising with log10 |q| (illustrative mapping, set here once)."""
    return 0.07 + 0.065 * np.clip(np.log10(np.maximum(qmag, 1.0) / 300.0), 0.0, 3.2)


def resample_paths(paths):
    """Each path to N_PTS points at equal travel time. Returns (P, N, 4) [x, y, z in mm, log10|q|], T (P,), exit (P,)."""
    out = np.zeros((len(paths), N_PTS, 4), np.float32)
    total = np.zeros(len(paths), np.float32)
    exits = np.zeros(len(paths), np.float32)
    for i, (pts, mag, ex) in enumerate(paths):
        pmm = pts * 1e3
        if ex == 0 or len(pmm) < 3:
            out[i, :, :3] = pmm[0]
            out[i, :, 3] = np.log10(max(mag[0], 1.0))
            continue
        seg = np.linalg.norm(np.diff(pmm, axis=0), axis=1)
        v = speed_mm_s(0.5 * (mag[1:] + mag[:-1]))
        tau = np.concatenate([[0], np.cumsum(seg / v)])
        tq = np.linspace(0, tau[-1], N_PTS)
        for c in range(3):
            out[i, :, c] = np.interp(tq, tau, pmm[:, c])
        out[i, :, 3] = np.interp(tq, tau, np.log10(np.maximum(mag, 1.0)))
        total[i], exits[i] = tau[-1], ex
    return out, total, exits


def seeds_for(sources, rng_state):
    """N_PATHS seed points in m, with density proportional to the source power density (overlaps add)."""
    comp, rel = rng_state
    s = sources[comp]
    return s[:, 0:6:2] + rel * (s[:, 1:6:2] - s[:, 0:6:2])


def coarse_volume(T):
    """(nx, ny, nz) cell values to (nz, ny/2, nx/2) float16 texels, each the mean of 2 x 2 cells."""
    nx, ny, nz = T.shape
    c = T.reshape(nx // COARSE, COARSE, ny // COARSE, COARSE, nz).mean(axis=(1, 3))
    return np.ascontiguousarray(c.transpose(2, 1, 0)).astype("<f2")


def face_tex(m):
    """(nx, ny) face map to (ny, nx) float16, x fastest."""
    return np.ascontiguousarray(m.T).astype("<f2")


def write_colormap():
    """256-entry inferno table (sRGB, 0..255) from matplotlib, so every part of the page uses the same map."""
    from matplotlib import colormaps

    rgb = (colormaps["inferno"](np.linspace(0, 1, 256))[:, :3] * 255).round().astype(np.uint8)
    DATA.mkdir(exist_ok=True)
    (DATA / "inferno.json").write_text(json.dumps(rgb.tolist()))


# ---------------------------------------------------------------- main work


def main():
    t_start = time.time()
    DATA.mkdir(exist_ok=True)
    write_colormap()
    checks = {}
    manifest = {}

    # ------------------------------------------------ W0: solver against the exact answer
    w0 = load("w0-problem.toml")
    w0_states = [(H_MIN, H_MIN), (H_MAX, H_MIN), (H_MIN, H_MAX), (H_MAX, H_MAX), (H_MID, H_MID)]
    checks["a_w0_solver_vs_exact"] = {}
    for n_z in (55, 550):
        w0_check = []
        g = classical.make_grid(w0, (8, 8, n_z))
        pw = classical.assemble_parts(w0, g)
        for h in w0_states:
            x, _ = classical.solve(classical.system(pw, h), pw["b"], "lu", None, RTOL, MAXITER)
            exact = problems.w0_exact(g["centres"][2], h, w0)
            rel = float(np.max(np.abs(x.reshape(8, 8, n_z) - exact[None, None, :])) / np.max(np.abs(exact)))
            w0_check.append({"h_top": h[0], "h_bot": h[1], "max_rel_diff": rel, "max_rise_k": float(exact.max())})
        checks["a_w0_solver_vs_exact"][f"grid_8x8x{n_z}"] = {
            "states": w0_check,
            "max_rel_diff": max(c["max_rel_diff"] for c in w0_check),
        }
        log("W0 check", n_z, checks["a_w0_solver_vs_exact"][f"grid_8x8x{n_z}"]["max_rel_diff"])
    checks["a_w0_solver_vs_exact"]["note"] = "cell-centre values against w0_exact; the gap falls about 100x for 10x more z cells"
    w0_grid = classical.make_grid(w0, (8, 8, 55))
    w0_parts = classical.assemble_parts(w0, w0_grid)

    # W0 visual data: profile at the centre h on a fine z grid, and its flux paths (vertical).
    zf = np.linspace(0, w0["size_m"][2], 221)
    manifest["w0"] = {
        "z_mm": (zf * 1e3).round(5).tolist(),
        "profiles": {f"{h[0]:.2f},{h[1]:.2f}": problems.w0_exact(zf, h, w0).round(6).tolist() for h in w0_states},
        "heat_layer_mm": [0.25, 0.30],
        "k": 0.1,
        "source_power_w": float(w0_parts["b"].sum()),
    }
    h = (H_MID, H_MID)
    x = classical.solve(classical.system(w0_parts, h), w0_parts["b"], "lu", None, RTOL, MAXITER)[0]
    T0 = x.reshape(8, 8, 55)
    Q0 = mac_fluxes(w0, w0_grid, T0, h, w0_parts)
    tr0 = Tracer(w0["size_m"], (8, 8, 55))
    rng = np.random.default_rng(11)
    n0 = 160
    seeds0 = np.column_stack([rng.uniform(0.02e-3, 0.98e-3, n0), rng.uniform(0.02e-3, 0.98e-3, n0), rng.uniform(0.25e-3, 0.30e-3, n0)])
    p0, tot0, ex0 = resample_paths(tr0.trace(Q0, seeds0))
    p0.astype("<f2").tofile(DATA / "w0_paths.bin")
    np.stack([tot0, ex0], axis=1).astype("<f4").tofile(DATA / "w0_pathmeta.bin")
    top0, bot0 = face_heat(w0_parts, x, h)
    manifest["w0"].update({"n_paths": n0, "top_w": top0, "bottom_w": bot0})
    log("W0 paths", int((ex0 == 1).sum()), "up", int((ex0 == -1).sum()), "down")

    # ------------------------------------------------ W1 setup
    w1 = load("w1-problem.toml")
    grid = classical.make_grid(w1, N_CELLS)
    parts = classical.assemble_parts(w1, grid)
    p_total = float(parts["b"].sum())
    nx, ny, nz = N_CELLS
    dz = np.diff(grid["edges"][2])
    assert np.allclose(dz, dz[0]), "the tracer expects uniform z cells"
    setup = classical.prepare(parts, "cg_amg", AMG)
    tracer = Tracer(w1["size_m"], N_CELLS)
    src = w1["sources"]
    power = src[:, 6] * np.prod(src[:, 1:6:2] - src[:, 0:6:2], axis=1)
    rng = np.random.default_rng(7)
    comp = rng.choice(len(src), size=N_PATHS, p=power / power.sum())
    rel = rng.uniform(0.04, 0.96, size=(N_PATHS, 3))
    seed_state = (comp, rel)
    log("W1 grid", N_CELLS, "power W", p_total, "component powers mW", (power * 1e3).round(3).tolist())

    balance = []
    k_cells = problems.conductivity(grid["centres"][2], w1)
    r_half_top, r_half_bot = dz[-1] / (2 * k_cells[-1]), dz[0] / (2 * k_cells[0])
    profile_z = np.concatenate([[0.0], grid["centres"][2], [w1["size_m"][2]]]) * 1e3
    cool = {}

    def column(T, i, j, h):
        """Rise in K along the vertical line through cell column (i, j), with the two face values added."""
        c = T[i, j, :]
        return np.concatenate([[c[0] / (h[1] * r_half_bot + 1)], c, [c[-1] / (h[0] * r_half_top + 1)]]).round(5).tolist()

    def steady(h, b=None, problem=None, label=""):
        A = classical.system(parts, h)
        rhs = parts["b"] if b is None else b
        x, iters = classical.solve(A, rhs, "cg_amg", setup, RTOL, MAXITER)
        top, bot = face_heat(parts, x, h)
        p_in = float(rhs.sum())
        T = x.reshape(N_CELLS)
        i, j, k = np.unravel_index(np.argmax(T), T.shape)
        if not cool:
            # The column whose hottest cell is the coolest, found once on the published layout.
            cool["ij"] = np.unravel_index(np.argmin(T.max(axis=2)), T.shape[:2])
        stat = {
            "label": label,
            "h_top": float(h[0]),
            "h_bot": float(h[1]),
            "power_in_w": p_in,
            "top_w": top,
            "bottom_w": bot,
            "rel_balance_error": abs(top + bot - p_in) / p_in,
            "max_rise_k": float(T.max()),
            "min_rise_k": float(T.min()),
            "hot_xyz_mm": [float(grid["centres"][0][i] * 1e3), float(grid["centres"][1][j] * 1e3), float(grid["centres"][2][k] * 1e3)],
            "cg_iters": int(iters),
            "profile_hot": column(T, i, j, h),
            "profile_cool": column(T, *cool["ij"], h),
        }
        balance.append(stat)
        return x, T, stat

    def trace_state(T, h, sources):
        Q = mac_fluxes(w1, grid, T, h, parts)
        return resample_paths(tracer.trace(Q, seeds_for(sources, seed_state)))

    # ------------------------------------------------ corners and centre
    corners = {}
    for h in [(H_MIN, H_MIN), (H_MAX, H_MIN), (H_MIN, H_MAX), (H_MAX, H_MAX), (H_MID, H_MID)]:
        _, _, st = steady(h, label="corner" if h != (H_MID, H_MID) else "centre")
        corners[f"{h[0]:.2f},{h[1]:.2f}"] = st
        log("state", h, "max", round(st["max_rise_k"], 4), "at", st["hot_xyz_mm"], "bal", st["rel_balance_error"])
    peak = {k: v["max_rise_k"] for k, v in corners.items() if v["label"] == "corner"}
    checks["c_corner_hottest_rise_k"] = {
        "values": peak,
        "hot_spot_xyz_mm": {k: v["hot_xyz_mm"] for k, v in corners.items()},
        "hottest_is_333_333": max(peak, key=peak.get) == f"{H_MIN:.2f},{H_MIN:.2f}",
        "coolest_is_1000_1000": min(peak, key=peak.get) == f"{H_MAX:.2f},{H_MAX:.2f}",
    }

    # ------------------------------------------------ cooling sweep path through the h box
    waypoints = [(H_MID, H_MID), (H_MIN, H_MIN), (H_MAX, H_MIN), (H_MAX, H_MAX), (H_MIN, H_MAX), (H_MID, H_MID)]
    steps = [8, 12, 12, 12, 8]
    hs, seg_of = [], []
    for s, ((a0, b0), (a1, b1), n) in enumerate(zip(waypoints[:-1], waypoints[1:], steps)):
        for i in range(n):
            u = i / n
            hs.append((a0 + u * (a1 - a0), b0 + u * (b1 - b0)))
            seg_of.append(s)
    hs.append(waypoints[-1])
    seg_of.append(len(steps) - 1)
    vols, faces, paths, metas, stats = [], [], [], [], []
    for n_state, h in enumerate(hs):
        x, T, st = steady(h, label="sweep")
        pth, tot, ex = trace_state(T, h, src)
        vols.append(coarse_volume(T))
        faces.extend(face_tex(m) for m in face_maps(parts, x, h, (nx, ny)))
        paths.append(pth.astype("<f2"))
        metas.append(np.stack([tot, ex], axis=1).astype("<f4"))
        st.update(paths_top=int((ex == 1).sum()), paths_bottom=int((ex == -1).sum()), paths_lost=int((ex == 0).sum()))
        stats.append(st)
        log(f"sweep {n_state + 1}/{len(hs)}", tuple(round(v, 1) for v in h), "max", round(st["max_rise_k"], 3),
            "paths up/down/lost", st["paths_top"], st["paths_bottom"], st["paths_lost"])
    np.concatenate(vols).tofile(DATA / "w1_sweep_vol.bin")
    np.concatenate(faces).tofile(DATA / "w1_sweep_face.bin")
    np.concatenate(paths).tofile(DATA / "w1_sweep_paths.bin")
    np.concatenate(metas).tofile(DATA / "w1_sweep_pathmeta.bin")
    manifest["sweep"] = {
        "h": [list(map(float, h)) for h in hs],
        "waypoints": [list(map(float, w)) for w in waypoints],
        "steps_per_segment": steps,
        "segment": seg_of,
        "stats": stats,
    }

    # ------------------------------------------------ illustrative transient at the centre h (backward Euler)
    h = (H_MID, H_MID)
    A = classical.system(parts, h)
    widths = np.meshgrid(*(np.diff(e) for e in grid["edges"]), indexing="ij")
    cap = RHO_C * (widths[0] * widths[1] * widths[2]).ravel()  # J/K per cell
    setup_q = classical.prepare(parts, "cg_amg", AMG_PER_QUERY)
    dt, r, t = 2e-4, 1.25, 0.0
    x = np.zeros(A.shape[0])
    t_list, tvols, tfaces, tstats = [0.0], [coarse_volume(x.reshape(N_CELLS))], [], []
    tfaces.extend(face_tex(m) for m in face_maps(parts, x, h, (nx, ny)))
    tstats.append({"t_s": 0.0, "max_rise_k": 0.0, "out_w": 0.0, "top_w": 0.0, "bottom_w": 0.0})
    while t < 15.0:
        M = (A + sparse.diags_array(cap / dt)).tocsr()
        x, _ = classical.solve(M, cap / dt * x + parts["b"], "cg_amg", setup_q, RTOL, MAXITER)
        t += dt
        dt *= r
        top, bot = face_heat(parts, x, h)
        t_list.append(t)
        tvols.append(coarse_volume(x.reshape(N_CELLS)))
        tfaces.extend(face_tex(m) for m in face_maps(parts, x, h, (nx, ny)))
        tstats.append({"t_s": t, "max_rise_k": float(x.max()), "out_w": top + bot, "top_w": top, "bottom_w": bot})
    x_be_end = x
    x_ss, T_ss, st_ss = steady(h, label="transient_end_steady")
    diff = float(np.max(np.abs(x_be_end - x_ss)) / np.max(x_ss))
    # The last frame is the steady solve itself.
    t_list.append(t * 1.3)
    tvols.append(coarse_volume(T_ss))
    tfaces.extend(face_tex(m) for m in face_maps(parts, x_ss, h, (nx, ny)))
    tstats.append({"t_s": t * 1.3, "max_rise_k": st_ss["max_rise_k"], "out_w": st_ss["top_w"] + st_ss["bottom_w"],
                   "top_w": st_ss["top_w"], "bottom_w": st_ss["bottom_w"]})
    np.concatenate(tvols).tofile(DATA / "w1_transient_vol.bin")
    np.concatenate(tfaces).tofile(DATA / "w1_transient_face.bin")
    manifest["transient"] = {
        "rho_c_j_per_m3k": RHO_C,
        "h": list(h),
        "t_s": t_list,
        "stats": tstats,
        "last_backward_euler_vs_steady_max_rel_diff": diff,
        "note": "illustrative: heat capacity is assumed, not a project value",
    }
    checks["transient_last_step_vs_steady_max_rel_diff"] = diff
    log("transient frames", len(t_list), "end t", round(t, 3), "BE end vs steady", diff)

    # ------------------------------------------------ illustrative layout slide (component sizes and powers kept)
    size_xy = src[:, [1, 3]] - src[:, [0, 2]]
    new_lo = np.array([  # x0, y0 in mm of each component in the spread-out layout; sizes stay as published
        [0.80, 0.30],  # C0 0.10 x 0.40
        [0.30, 0.62],  # C1 0.40 x 0.10
        [0.40, 0.40],  # C2 0.20 x 0.20
        [0.375, 0.06],  # C3 0.25 x 0.16
        [0.40, 0.76],  # C4 0.20 x 0.20
        [0.06, 0.40],  # C5 0.16 x 0.25
        [0.05, 0.05],  # C6 0.16 x 0.25
        [0.70, 0.06],  # C7 0.25 x 0.16
        [0.05, 0.74],  # C8 0.20 x 0.20
        [0.74, 0.74],  # C9 0.20 x 0.20
    ]) * 1e-3
    assert np.all(new_lo >= 0) and np.all(new_lo + size_xy <= w1["size_m"][:2] + 1e-12)
    n_lay = 12
    lvols, lfaces, lpaths, lmetas, lstats, lsources = [], [], [], [], [], []
    h = (H_MID, H_MID)
    for i in range(n_lay + 1):
        lam = i / n_lay
        lam_s = lam * lam * (3 - 2 * lam)
        s = src.copy()
        lo = (1 - lam_s) * src[:, [0, 2]] + lam_s * new_lo
        s[:, 0], s[:, 2] = lo[:, 0], lo[:, 1]
        s[:, 1], s[:, 3] = lo[:, 0] + size_xy[:, 0], lo[:, 1] + size_xy[:, 1]
        prob = {**w1, "sources": s}
        b = problems.source_cell_power(grid["edges"], prob).ravel()
        x, T, st = steady(h, b=b, label="layout")
        pth, tot, ex = trace_state(T, h, s)
        lvols.append(coarse_volume(T))
        lfaces.extend(face_tex(m) for m in face_maps(parts, x, h, (nx, ny)))
        lpaths.append(pth.astype("<f2"))
        lmetas.append(np.stack([tot, ex], axis=1).astype("<f4"))
        lstats.append(st)
        lsources.append((s[:, :6] * 1e3).round(6).tolist())
        log(f"layout {i}/{n_lay}", "max", round(st["max_rise_k"], 3), "power", st["power_in_w"])
    np.concatenate(lvols).tofile(DATA / "w1_layout_vol.bin")
    np.concatenate(lfaces).tofile(DATA / "w1_layout_face.bin")
    np.concatenate(lpaths).tofile(DATA / "w1_layout_paths.bin")
    np.concatenate(lmetas).tofile(DATA / "w1_layout_pathmeta.bin")
    manifest["layout"] = {"h": list(h), "lambda": [i / n_lay for i in range(n_lay + 1)], "sources_mm": lsources, "stats": lstats,
                          "note": "illustrative layouts: published sizes and powers, moved positions"}

    # ------------------------------------------------ checks and manifest
    worst = max(balance, key=lambda s: s["rel_balance_error"])
    checks["b_w1_energy_balance"] = {
        "n_fields": len(balance),
        "power_in_w": p_total,
        "max_rel_error": worst["rel_balance_error"],
        "worst_state": {k: worst[k] for k in ("label", "h_top", "h_bot", "top_w", "bottom_w", "power_in_w")},
    }
    sweep_max = max(s["max_rise_k"] for s in stats)
    all_w1 = [s["max_rise_k"] for s in balance]
    ok = (
        checks["a_w0_solver_vs_exact"]["grid_8x8x55"]["max_rel_diff"] < 5e-3
        and checks["a_w0_solver_vs_exact"]["grid_8x8x550"]["max_rel_diff"] < 1e-4
        and checks["b_w1_energy_balance"]["max_rel_error"] < 1e-3
        and checks["c_corner_hottest_rise_k"]["hottest_is_333_333"]
        and checks["c_corner_hottest_rise_k"]["coolest_is_1000_1000"]
    )
    checks["all_passed"] = bool(ok)
    face_max = float(max(np.max(np.abs(np.concatenate(faces).astype(np.float32))), np.max(np.concatenate(lfaces).astype(np.float32))))
    manifest.update(
        {
            "chip_mm": (w1["size_m"] * 1e3).tolist(),
            "layer_z_mm": (w1["layer_z_m"] * 1e3).tolist(),
            "k": w1["k_w_per_mk"].tolist(),
            "sources_mm": (src[:, :6] * 1e3).round(6).tolist(),
            "source_power_mw": (power * 1e3).round(6).tolist(),
            "solver_grid": list(N_CELLS),
            "vol_dims": [nx // COARSE, ny // COARSE, nz],
            "face_dims": [nx, ny],
            "n_paths": N_PATHS,
            "n_pts": N_PTS,
            "rise_scale_k": float(max(all_w1)),
            "sweep_max_rise_k": sweep_max,
            "face_flux_max_w_m2": face_max,
            "corners": corners,
            "h_box": [H_MIN, H_MAX],
            "speed_mapping": "v = 0.07 + 0.065 clip(log10(|q|/300 W/m2), 0, 3.2) mm per animation second",
            "compute_seconds": round(time.time() - t_start, 1),
            "profile_z_mm": profile_z.round(5).tolist(),
            "cool_xy_mm": [float(grid["centres"][0][cool["ij"][0]] * 1e3), float(grid["centres"][1][cool["ij"][1]] * 1e3)],
        }
    )
    checks["panel_data"] = {
        "hot_profile_peak_equals_max_rise": bool(all(abs(max(s["profile_hot"]) - s["max_rise_k"]) < 1e-4 for s in balance)),
        "transient_end_top_plus_bottom_w": tstats[-1]["top_w"] + tstats[-1]["bottom_w"],
        "cool_column_xy_mm": manifest["cool_xy_mm"],
    }
    demo = DATA / "pinn_demo.json"
    if demo.exists():
        d = json.loads(demo.read_text())
        checks["demo_pinn_illustrative_not_a_study_result"] = {
            "note": d["note"], "recipe": d["recipe"], "adam_steps": d["settings"]["adam_steps"],
            "lbfgs_iterations": d["loss"]["step"][-1] - d["settings"]["adam_steps"], "run_s": round(d["timing_s"]["total"], 1),
            "final_val_error": d["final_val_error"], "best_val_error": d["best_val_error"], "target": d["target"],
        }
    (DATA / "manifest.json").write_text(json.dumps(manifest, indent=1))
    (HERE / "checks.json").write_text(json.dumps(checks, indent=1))
    log("checks", json.dumps({k: checks[k] for k in ("all_passed",)}), "total s", round(time.time() - t_start, 1))
    if not ok:
        raise SystemExit("a check failed")


if __name__ == "__main__":
    main()
