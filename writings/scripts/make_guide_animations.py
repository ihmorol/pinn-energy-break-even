"""Build the three teaching animations of docs/equation-guide.md.

1. W0 physics: the exact W0 solution as the cooling changes.
2. A classical solve: the project's finite-volume solver and CG on a W1-style chip.
3. PINN training: the project's W0 PINN, trained with the candidate settings of configs/w0-train.toml.
It also exports the solver data for the supervisor video (docs/figures/equation-guide/supervisor/), which
record_supervisor.mjs records to MP4.

These are teaching demos, not study runs: no energy is measured and nothing enters the study ledger. The W1-style
chip uses the published layers and powers with an example layout of the ten components, not the frozen W1 layout.

Run from the repository root (about 5 to 10 minutes on a laptop CPU):
    .venv/bin/python -B -X utf8 writings/scripts/make_guide_animations.py
"""

import json
import pickle
import subprocess
import textwrap
import tomllib
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
from matplotlib.animation import FFMpegWriter, FuncAnimation
from matplotlib.patches import Rectangle
from scipy.sparse.linalg import cg

from pinn_energy_break_even import classical, pinn, problems

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "figures" / "equation-guide"
CACHE = ROOT / "outputs" / "guide-animations" / "pinn-demo.pkl"
FPS = 10
MM = 1e3
HOT, PINN_C, EXACT_C = "inferno", "#1f5fa8", "#444444"
plt.rcParams.update({"font.size": 12, "mathtext.fontset": "cm", "axes.titlesize": 13, "axes.labelsize": 12})


def new_figure():
    return plt.figure(figsize=(12.8, 7.2), dpi=100)


def header(fig, title, *equations):
    fig.text(0.5, 0.975, title, ha="center", va="top", fontsize=17, weight="bold")
    for row, eq in enumerate(equations):
        fig.text(0.5, 0.915 - 0.06 * row, eq, ha="center", va="top", fontsize=17)


def caption(fig, text, note=None):
    fig.text(0.5, 0.025, textwrap.fill(text, 125), ha="center", va="bottom", fontsize=13,
             bbox=dict(boxstyle="round,pad=0.6", fc="#fff8e1", ec="#d9b650"))
    if note:
        fig.text(0.995, 0.995, note, ha="right", va="top", fontsize=9, color="#777777")


def save(fig, draw, n_frames, name):
    mp4, gif = OUT / f"{name}.mp4", OUT / f"{name}.gif"
    FuncAnimation(fig, draw, frames=n_frames).save(mp4, writer=FFMpegWriter(fps=FPS, bitrate=3000))
    plt.close(fig)
    palette = f"fps={FPS},scale=960:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp4), "-vf", palette, str(gif)], check=True)
    print(f"wrote {mp4.name} and {gif.name}, {n_frames} frames")


def glide(keys, steps, hold):
    """Rows (h_top, h_bot, segment) moving between the key pairs, with a hold after each move."""
    rows = []
    for i, (a, b) in enumerate(zip(keys[:-1], keys[1:])):
        # Smoothstep easing: motion starts and stops gently instead of at constant speed.
        rows += [(*(np.multiply(1 - t, a) + np.multiply(t, b)), i)
                 for t in (u * u * (3 - 2 * u) for u in np.linspace(0, 1, steps))]
        rows += [rows[-1]] * hold
    return rows


# 1. W0 physics -------------------------------------------------------------------------------------------------

W0_TEXT = [
    "The chip is a slab 0.55 mm tall. A thin heat layer in the middle (dashed lines) makes all the heat. "
    "Left: how much hotter each height is than the air. Middle: the same rise θ as a curve. Right: the heat flow.",
    "Face rule: follow the slope of the curve out of the chip (dashed line). It reaches air temperature exactly a "
    "distance p = k/h beyond the face. Strong cooling (large h) means a short p.",
    "Bottom cooling gets weaker (h_bot falls). Less heat can leave through the bottom, so more goes up and the "
    "whole chip gets warmer.",
    "Both faces now cool weakly. The rise is the largest. p is longer, so the dashed lines reach the air further away.",
    "Bottom cooling is strong again and the top is weak. Now most of the heat leaves through the bottom.",
    "Right panel: the heat flow is flat where no heat is made (divergence = 0). It changes only inside the heat layer, "
    "where heat is made (divergence = q_V). That is the whole heat equation.",
]


def w0_physics(cfg):
    problem = problems.load_problem(cfg)
    k, length = problem["k_w_per_mk"][0], problem["size_m"][2]
    z0, z1 = problem["sources"][0, 4:6]
    z = np.linspace(0, length, 1101)
    keys = [(1000, 1000), (1000, 333.33), (333.33, 333.33), (333.33, 1000), (1000, 1000)]
    timeline = [(*keys[0], -2)] * 45 + [(*keys[0], -1)] * 45 + glide(keys, 30, 25)
    theta_max = 1.1 * max(problems.w0_exact(z, h, problem).max() for h in keys)
    fig = new_figure()

    def draw(i):
        h_top, h_bot, seg = timeline[i]
        theta = problems.w0_exact(z, (h_top, h_bot), problem)
        flux = -k * np.gradient(theta, z)
        p_top, p_bot = k / h_top * MM, k / h_bot * MM
        fig.clf()
        header(fig, "1. What the heat equation says (W0: one slab, heat layer in the middle)",
               r"$k\,\frac{d^2\theta}{dz^2} + q_V(z) = 0$"
               r"$\qquad\mathrm{top:}\ \theta + p_{top}\,\frac{d\theta}{dz} = 0"
               r"\qquad\mathrm{bottom:}\ \theta - p_{bot}\,\frac{d\theta}{dz} = 0\qquad p = k/h$")
        grid = fig.add_gridspec(1, 3, left=0.07, right=0.98, top=0.8, bottom=0.2, width_ratios=[0.8, 1.3, 1.3],
                                wspace=0.45)
        ax_chip, ax_theta, ax_flux = (fig.add_subplot(grid[0, c]) for c in range(3))

        ax_chip.set_facecolor("#e8f4fc")
        image = ax_chip.imshow(theta[::-1, None], extent=[0, 1, 0, length * MM], aspect="auto", cmap=HOT,
                               vmin=0, vmax=theta_max)
        fig.colorbar(image, ax=ax_chip, fraction=0.08).ax.set_title("θ (K)", fontsize=10)
        for edge in (z0, z1):
            ax_chip.plot([0, 1], [edge * MM] * 2, color="white", ls="--", lw=1)
        ax_chip.text(0.5, (z0 + z1) / 2 * MM, "heat layer", color="white", ha="center", va="center", fontsize=10)
        scale = 0.15 / 625
        out_top, out_bot = flux[-1], -flux[0]
        ax_chip.annotate("", (0.5, 0.57 + out_top * scale), (0.5, 0.57),
                         arrowprops=dict(arrowstyle="-|>", color="#c0392b", lw=3))
        ax_chip.annotate("", (0.5, -0.02 - out_bot * scale), (0.5, -0.02),
                         arrowprops=dict(arrowstyle="-|>", color="#c0392b", lw=3))
        ax_chip.text(0.5, 0.84, f"air, h_top = {h_top:.0f}\nheat out {out_top:.0f} W/m²", ha="center",
                     va="top", fontsize=10)
        ax_chip.text(0.5, -0.29, f"air, h_bot = {h_bot:.0f}\nheat out {out_bot:.0f} W/m²", ha="center",
                     va="bottom", fontsize=10)
        ax_chip.set_xticks([])
        ax_chip.set_ylabel("height z (mm)")
        ax_chip.set_xlim(0, 1)
        ax_chip.set_ylim(-0.3, 0.85)
        ax_chip.set_title("the chip")

        ax_theta.axhspan(0, length * MM, color="#f2f2f2")
        ax_theta.axhspan(z0 * MM, z1 * MM, color="#ffd9b3")
        ax_theta.plot(theta, z * MM, color="#c0392b", lw=3)
        ax_theta.plot([theta[-1], 0], [length * MM, length * MM + p_top], "--", color=PINN_C, lw=2)
        ax_theta.plot([theta[0], 0], [0, -p_bot], "--", color=PINN_C, lw=2)
        ax_theta.annotate(f"p_top = {p_top:.2f} mm", (0.02, length * MM + p_top), fontsize=10, color=PINN_C,
                          va="bottom")
        ax_theta.annotate(f"p_bot = {p_bot:.2f} mm", (0.02, -p_bot), fontsize=10, color=PINN_C, va="top")
        ax_theta.axvline(0, color="#888888", lw=1)
        ax_theta.text(theta_max * 0.98, length * MM + 0.02, "inside the chip ↓", ha="right", fontsize=10)
        ax_theta.set_xlim(0, theta_max)
        ax_theta.set_ylim(-0.4, 0.95)
        ax_theta.set_xlabel("rise above air θ (K)   (θ = 0 is air temperature)")
        ax_theta.set_ylabel("height z (mm)")
        ax_theta.set_title(f"temperature rise, peak {theta.max():.2f} K")

        ax_flux.axhspan(z0 * MM, z1 * MM, color="#ffd9b3")
        ax_flux.axvline(0, color="#888888", lw=1)
        ax_flux.plot(flux, z * MM, color="#16a085", lw=3)
        ax_flux.text(0.02, 0.98, "right of 0: heat flows up\nleft of 0: heat flows down", fontsize=10,
                     color="#16a085", va="top", transform=ax_flux.transAxes)
        for x, height in ((-380, 0.42), (380, 0.12)):
            ax_flux.text(x, height, "flat: no heat made\n(divergence = 0)", fontsize=10, ha="center")
        ax_flux.text(-680, 0.275, "changes: heat made here", fontsize=9, va="center")
        ax_flux.set_xlim(-700, 700)
        ax_flux.set_ylim(0, length * MM)
        ax_flux.set_xlabel(r"heat flow $-k\,d\theta/dz$ (W/m², up is +)")
        ax_flux.set_title("heat flow")
        caption(fig, W0_TEXT[seg + 2])

    save(fig, draw, len(timeline), "1-heat-equation-w0")


# 2. Classical solve ---------------------------------------------------------------------------------------------

def w1_example():
    """W1-style chip: published layers, k, and powers; the component layout is an example, not the frozen one."""
    side, z0, z1 = 0.2e-3, 0.10e-3, 0.15e-3
    # (x centre mm, y centre mm, power W) for C0 to C9.
    layout = [(0.14, 0.82, 0.5e-3), (0.86, 0.82, 0.5e-3), (0.38, 0.82, 1e-3), (0.14, 0.50, 1e-3),
              (0.86, 0.50, 1e-3), (0.38, 0.18, 1e-3), (0.62, 0.82, 2e-3), (0.38, 0.50, 2e-3),
              (0.62, 0.50, 2e-3), (0.62, 0.18, 2e-3)]
    sources = [[x / MM - side / 2, x / MM + side / 2, y / MM - side / 2, y / MM + side / 2, z0, z1,
                power / (side * side * (z1 - z0))] for x, y, power in layout]
    cfg = {"problem": {"workload": "W1-style example", "size_m": [1e-3, 1e-3, 0.55e-3],
                       "layer_z_m": [0.0, z0, z1, 0.55e-3], "k_w_per_mk": [20.0, 1.0, 1.0], "t_amb_k": 298.15,
                       "dt_ref_k": 1.0, "sources": sources},
           "params": {"h_min": 333.33, "h_max": 1000.0}}
    return problems.load_problem(cfg), layout


def cg_history(A, b, setup, maxiter):
    """Relative residual per CG iteration (n,) and copies of the iterates at about 60 spread-out iterations."""
    keep = set(np.unique(np.geomspace(1, maxiter, 60).astype(int)).tolist())
    residual, snaps, b_norm = [], {0: np.zeros_like(b)}, np.linalg.norm(b)

    def record(x):
        residual.append(np.linalg.norm(b - A @ x) / b_norm)
        if len(residual) in keep:
            snaps[len(residual)] = x.copy()

    x, info = cg(A, b, rtol=1e-8, maxiter=maxiter, M=setup(A) if setup else None, callback=record)
    if info:
        raise RuntimeError(f"CG stopped at {len(residual)} iterations without reaching rtol 1e-8")
    snaps[len(residual)] = x
    return np.array(residual), snaps


def classical_solve():
    problem, layout = w1_example()
    n = np.array([50, 50, 55])
    grid = classical.make_grid(problem, n)
    parts = classical.assemble_parts(problem, grid)
    b = parts["b"]
    A = classical.system(parts, (500.0, 500.0))
    amg = classical.prepare(parts, "cg_amg", {"amg_kind": "smoothed_aggregation", "amg_cycle": "V",
                                              "amg_reuse": "per_query"})
    plain_res, plain = cg_history(A, b, None, 20000)
    amg_res, amg_snaps = cg_history(A, b, amg, 200)
    queries = []
    for h in [(500.0, 500.0), (1000.0, 1000.0), (333.33, 333.33), (1000.0, 333.33)]:
        res, snaps = cg_history(classical.system(parts, h), b, amg, 200)
        queries.append((h, len(res), snaps[len(res)]))
    small = classical.assemble_parts(problem, classical.make_grid(problem, np.array([4, 4, 11])))["A0"]

    xc, yc, zc = (c * MM for c in grid["centres"])
    k_heat, j_row = 12, 25
    vmax = 1.05 * max(x.max() for _, _, x in queries)
    final = queries[0][2].reshape(n)
    i_hot, j_hot = np.unravel_index(np.argmax(final[:, :, k_heat]), final.shape[:2])

    plain_its, amg_its = sorted(plain), sorted(amg_snaps)
    timeline = ([("grid", None)] * 70 + [("plain", it) for it in plain_its] + [("plain", plain_its[-1])] * 20
                + [("amg", it) for it in amg_its for _ in range(3)] + [("amg", amg_its[-1])] * 20
                + [("kink", None)] * 60 + [("query", q) for q in range(len(queries)) for _ in range(25)])
    fig = new_figure()

    def field_panels(grid_spec, x, title, tight=False):
        x3 = x.reshape(n)
        lo, hi = (x3.min(), x3.max()) if tight else (0, vmax)
        ax_top, ax_side = fig.add_subplot(grid_spec[0, 0]), fig.add_subplot(grid_spec[0, 1])
        ax_top.imshow(x3[:, :, k_heat].T, origin="lower", extent=[0, 1, 0, 1], cmap=HOT, vmin=lo, vmax=hi)
        for cx, cy, power in layout:
            ax_top.add_patch(Rectangle((cx - 0.1, cy - 0.1), 0.2, 0.2, fill=False, ec="#7fdbff", lw=1))
            ax_top.text(cx, cy, f"{power * 1e3:g}", color="#7fdbff", ha="center", va="center", fontsize=9)
        ax_top.axhline(yc[j_row], color="white", ls=":", lw=1)
        ax_top.set_title(f"{title}, from above")
        ax_top.set_xlabel("x (mm)")
        ax_top.set_ylabel("y (mm)")
        image = ax_side.imshow(x3[:, j_row, :].T, origin="lower", extent=[0, 1, 0, 0.55], cmap=HOT, vmin=lo,
                               vmax=hi, aspect="auto")
        for edge in (0.10, 0.15):
            ax_side.axhline(edge, color="#7fdbff", ls="--", lw=1)
        ax_side.text(0.02, 0.05, "bottom slab, k = 20", color="white", fontsize=10)
        ax_side.text(0.02, 0.45, "top slab, k = 1", color="white", fontsize=10)
        ax_side.set_title("side cut along the dotted line")
        ax_side.set_xlabel("x (mm)")
        ax_side.set_ylabel("z (mm)")
        fig.colorbar(image, ax=ax_side, label="rise θ (K)" + (", colours stretched" if tight else ""), fraction=0.06)

    def residual_panel(ax, it, phase):
        ax.semilogy(np.arange(1, len(plain_res) + 1)[: it if phase == "plain" else None],
                    plain_res[: it if phase == "plain" else None], color="#888888", label="plain CG")
        if phase == "amg":
            ax.semilogy(np.arange(1, it + 1), amg_res[:it], color="#c0392b", lw=3, marker="o", label="CG + AMG")
        ax.axhline(1e-8, color="black", ls=":", lw=1)
        ax.text(1.2, 2e-8, "stop here (rtol = 1e-8)", fontsize=10)
        ax.set_xscale("log")
        ax.set_xlim(1, len(plain_res) * 1.5)
        ax.set_ylim(1e-9, 3 * max(plain_res.max(), 1))
        ax.set_xlabel("iteration")
        ax.set_ylabel("how badly A θ = b is broken")
        ax.set_title(f"iteration {it}")
        ax.legend(loc="lower left", fontsize=10)

    def draw(i):
        phase, value = timeline[i]
        fig.clf()
        header(fig, "2. How the classical solver works (W1-style three-slab chip, h = 500)",
               r"each cell: $\sum_{6\ \mathrm{neighbours}} G\,(\theta_{nb} - \theta_{cell}) + P_{cell} = 0"
               r"\quad\Rightarrow\quad A\,\theta = b\quad$ (one row per cell, 137,500 rows)")
        spec = fig.add_gridspec(1, 3, left=0.06, right=0.97, top=0.8, bottom=0.26, wspace=0.45,
                                width_ratios=[1, 1.2, 1.1])
        if phase == "grid":
            ax_grid = fig.add_subplot(spec[0, 0:2])
            for x in grid["edges"][0][::1]:
                ax_grid.plot([x * MM] * 2, [0, 0.55], color="#bbbbbb", lw=0.4)
            for z_edge in grid["edges"][2]:
                ax_grid.plot([0, 1], [z_edge * MM] * 2, color="#bbbbbb", lw=0.4)
            ax_grid.add_patch(Rectangle((0, 0), 1, 0.10, color="#aed6f1", alpha=0.6))
            ax_grid.add_patch(Rectangle((0, 0.10), 1, 0.05, color="#ffd9b3", alpha=0.8))
            for cx, _, _ in layout[3:5] + layout[7:9]:
                ax_grid.add_patch(Rectangle((cx - 0.1, 0.10), 0.2, 0.05, color="#e67e22"))
            ci, ck = 24, 9
            ex, ez = grid["edges"][0] * MM, grid["edges"][2] * MM
            for di, dk, color in [(0, 0, "#c0392b"), (1, 0, PINN_C), (-1, 0, PINN_C), (0, 1, PINN_C),
                                  (0, -1, PINN_C)]:
                ax_grid.add_patch(Rectangle((ex[ci + di], ez[ck + dk]), ex[1] - ex[0], ez[1] - ez[0], color=color))
            ax_grid.annotate("one cell (red) and its neighbours (blue);\ntwo more sit in front and behind",
                             (ex[ci + 1], ez[ck]), (0.62, 0.30), fontsize=10, arrowprops=dict(arrowstyle="->"))
            ax_grid.text(0.01, 0.03, "bottom slab, k = 20", fontsize=10)
            ax_grid.text(0.01, 0.4, "top slab, k = 1", fontsize=10)
            ax_grid.text(0.01, 0.118, "heat layer", fontsize=9)
            ax_grid.set_xlim(0, 1)
            ax_grid.set_ylim(0, 0.55)
            ax_grid.set_xlabel("x (mm)")
            ax_grid.set_ylabel("z (mm)")
            ax_grid.set_title("side cut of the grid: 50 × 50 × 55 small boxes (cells)")
            ax_spy = fig.add_subplot(spec[0, 2])
            ax_spy.spy(small.toarray(), markersize=1.2, color="#2c3e50")
            ax_spy.set_title("matrix A for a tiny 4 × 4 × 11 grid:\nmostly empty (zeros)", fontsize=11)
            ax_spy.set_xticks([])
            ax_spy.set_yticks([])
            caption(fig, "Step 1. Cut the chip into small boxes (cells). For each cell, write one balance: heat from "
                         "its 6 neighbours plus heat made in the cell = 0. A face cell also loses heat to the air. "
                         "All the balances together form A θ = b, where b holds the heat made in each cell.")
        elif phase in ("plain", "amg"):
            snaps = plain if phase == "plain" else amg_snaps
            field_panels(spec, snaps[value], "current guess")
            residual_panel(fig.add_subplot(spec[0, 2]), value, phase)
            if phase == "plain":
                caption(fig, f"Step 2. Plain CG starts from θ = 0 and improves the guess. Each iteration passes heat "
                             f"information only about one cell further, so it needs {len(plain_res)} iterations "
                             f"on this grid.")
            else:
                caption(fig, f"Step 3. CG with AMG also works on coarse copies of the grid, so heat information "
                             f"crosses the chip quickly: {len(amg_res)} iterations instead of {len(plain_res)}. "
                             f"This is why a strong baseline matters.")
        elif phase == "kink":
            field_panels(spec, queries[0][2], "answer", tight=True)
            ax = fig.add_subplot(spec[0, 2])
            ax.plot(final[i_hot, j_hot], zc, color="#c0392b", lw=3, marker="o", ms=3)
            ax.axhspan(0, 0.10, color="#aed6f1", alpha=0.5)
            ax.axhspan(0.10, 0.15, color="#ffd9b3", alpha=0.8)
            ax.text(0.98, 0.04, "k = 20: 20× flatter", transform=ax.transAxes, ha="right", fontsize=10)
            ax.annotate("kink at z = 0.10 mm", (final[i_hot, j_hot, 10], 0.10), (0.3, 0.3),
                        textcoords="axes fraction", fontsize=10, arrowprops=dict(arrowstyle="->"))
            ax.set_xlabel("rise θ (K)")
            ax.set_ylabel("z (mm)")
            ax.set_title("θ up through the hottest point")
            caption(fig, "Step 4. The answer (colours stretched to show detail). Hot spots sit on the 2 mW parts. Going up through the hottest point, "
                         "the curve bends sharply at z = 0.10 mm: the bottom slab carries heat 20 times better, "
                         "so it needs a 20 times smaller slope for the same heat flow. Grid cells handle this easily.")
        else:
            h, its, x = queries[value]
            field_panels(spec, x, f"query {value + 1}", tight=True)
            ax = fig.add_subplot(spec[0, 2])
            bars = ax.bar(range(1, value + 2), [q[2].max() for q in queries[: value + 1]], color="#c0392b")
            ax.bar_label(bars, [f"{q[1]} its" for q in queries[: value + 1]], fontsize=10)
            ax.set_xlim(0.4, len(queries) + 0.6)
            ax.set_ylim(0, vmax)
            ax.set_xticks(range(1, len(queries) + 1),
                          [f"{q[0][0]:.0f}\n{q[0][1]:.0f}" for q in queries])
            ax.set_xlabel("h_top / h_bot of each query")
            ax.set_ylabel("hottest rise (K)")
            ax.set_title(f"query {value + 1}: a new solve")
            caption(fig, "Step 5. A new cooling pair changes the face rows of A, so the solver runs again for every "
                         "query (bar labels: CG + AMG iterations). Stronger cooling gives a cooler chip. Paying for every "
                         "query again is the classical per-query cost e_C in the break-even equation.")

    save(fig, draw, len(timeline), "2-classical-solver-w1")


# 3. PINN training ---------------------------------------------------------------------------------------------

def train_demo(cfg, seed=0):
    """Train the W0 PINN with the candidate config; return snapshots taken at each validation check."""
    if CACHE.exists():
        return pickle.loads(CACHE.read_bytes())
    torch.set_num_threads(4)
    problem = problems.load_problem(cfg)
    sp = pinn.scaled(problem, cfg["pinn"])
    model = pinn.Model(cfg["pinn"], sp, seed)
    G = problems.output_grid(cfg, problem)
    h_val = problems.parameter_sets(cfg)["val"]
    val = {"h": h_val, "rise_k": np.array([problems.w0_exact(G[:, 2], h, problem) for h in h_val]), "coords_m": G}
    z = np.linspace(0, problem["size_m"][2], 221)
    show_h = np.array([[950.0, 950.0], [350.0, 350.0], [950.0, 350.0]])
    lines = [torch.tensor(np.column_stack([z * MM, np.full_like(z, p[0]), np.full_like(z, p[1])]))
             for p in problems.p_from_h(show_h, problem) * MM]
    gen = torch.Generator().manual_seed(seed + 1)
    check_pts = pinn.sample(sp, {"interior": 2000, "top": 200, "bottom": 200},
                            lambda m: torch.rand(m, 3, generator=gen, dtype=torch.float64))
    snaps = []

    def on_check(entry):
        terms = {key: float(torch.mean(r.detach()**2)) for key, r in pinn.residuals(model, check_pts, sp).items()}
        r_line = pinn.residuals(model, {"interior": lines[0], "top": lines[0][-1:], "bottom": lines[0][:1]}, sp)
        with torch.no_grad():
            curves = [model(X)[:, 0].numpy().copy() for X in lines]
        snaps.append({"phase": entry["phase"], "step": entry["step"], "val_error": entry["val_error"],
                      "terms": terms, "curves": curves, "r_line": r_line["pde"].detach().numpy().copy()})

    result = pinn.train(model, sp, cfg["train"], seed, val, on_check)
    sweep = glide([(1000, 1000), (1000, 333.33), (333.33, 333.33), (333.33, 1000), (1000, 1000)], 20, 5)
    Xq = pinn.query_input(np.column_stack([np.zeros_like(z), np.zeros_like(z), z]), sp)
    preds = [pinn.predict(model, Xq, problems.p_from_h(np.array([h[:2]]), problem)[0] * MM).numpy().copy()
             for h in sweep]
    exact = [problems.w0_exact(z, h[:2], problem) for h in sweep]
    demo = {"z": z, "show_h": show_h, "snaps": snaps, "sweep": sweep, "preds": preds, "exact": exact,
            "show_exact": [problems.w0_exact(z, h, problem) for h in show_h], "z_heat": problem["sources"][0, 4:6],
            "stop": result["stop_reason"], "best": result["val_error"], "adam_steps": cfg["train"]["adam_steps"]}
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_bytes(pickle.dumps(demo))
    return demo


def pinn_training(cfg):
    d = train_demo(cfg)
    z, snaps, adam = d["z"] * MM, d["snaps"], d["adam_steps"]
    x_of = [s["step"] + (adam if s["phase"] == "lbfgs" else 0) for s in snaps]
    colors = ["#1f5fa8", "#c0392b", "#16a085"]
    timeline = ([("train", 0)] * 40 + [("train", i) for i in range(len(snaps)) for _ in range(2)]
                + [("train", len(snaps) - 1)] * 30 + [("sweep", i) for i in range(len(d["sweep"]))])
    note = "teaching demo run: configs/w0-train.toml, seed 0, laptop CPU; not a study result"
    fig = new_figure()

    def history(ax, upto):
        for key, color in zip(("pde", "top", "bottom"), colors):
            ax.semilogy(x_of[: upto + 1], [s["terms"][key] for s in snaps[: upto + 1]], color=color,
                        label=f"mean $r_{{{key}}}^2$" if key != "pde" else r"mean $r^2$ (equation)")
        ax.semilogy(x_of[: upto + 1], [s["val_error"] for s in snaps[: upto + 1]], color="black", lw=3,
                    label="validation error")
        for target in (1e-2, 1e-3):
            ax.axhline(target, color="black", ls=":", lw=1)
            ax.text(x_of[-1], target * 1.2, f"target {target:g}", ha="right", fontsize=9)
        ax.axvline(adam, color="#888888", ls="--", lw=1)
        ax.text(adam * 0.5, 0.5, "Adam", ha="center", transform=ax.get_xaxis_transform(), fontsize=10)
        ax.text(adam + (x_of[-1] - adam) * 0.5, 0.5, "L-BFGS", ha="center", transform=ax.get_xaxis_transform(),
                fontsize=10)
        ax.set_xlim(0, x_of[-1] * 1.02)
        ax.set_xlabel("training step")
        ax.set_title("loss terms and error")
        ax.legend(fontsize=9, loc="lower left")

    def draw(i):
        phase, j = timeline[i]
        fig.clf()
        header(fig, "3. How the PINN learns (W0)",
               r"input $(z,\ p_{top},\ p_{bot})\ \rightarrow$ network $\rightarrow\ \hat\theta$"
               r"$\qquad r = \kappa\,\hat\theta'' + s\qquad r_{top} = \hat\theta + p_{top}\,\hat\theta'"
               r"\qquad r_{bot} = \hat\theta - p_{bot}\,\hat\theta'$",
               r"$L = \lambda_r\,\mathrm{mean}(r^2) + \lambda_{top}\,\mathrm{mean}(r_{top}^2)"
               r" + \lambda_{bot}\,\mathrm{mean}(r_{bot}^2),\qquad \mathrm{all}\ \lambda = 1$")
        spec = fig.add_gridspec(1, 3, left=0.06, right=0.98, top=0.76, bottom=0.2, wspace=0.35)
        ax_curve, ax_res, ax_hist = (fig.add_subplot(spec[0, c]) for c in range(3))
        for ax in (ax_curve, ax_res) if phase == "train" else (ax_curve,):
            ax.axhspan(*(d["z_heat"] * MM), color="#ffd9b3")
            ax.set_ylabel("height z (mm)")
            ax.set_ylim(0, z[-1])
        if phase == "train":
            s = snaps[j]
            for curve, exact, h, color in zip(s["curves"], d["show_exact"], d["show_h"], colors):
                ax_curve.plot(exact, z, "--", color=EXACT_C, lw=1.5)
                ax_curve.plot(curve, z, color=color, lw=2.5, label=f"h_top {h[0]:.0f}, h_bot {h[1]:.0f}")
            ax_curve.set_xlim(-0.5, 2.2)
            ax_curve.set_title("PINN guess (solid) vs exact (dashed)")
            ax_res.semilogx(np.maximum(np.abs(s["r_line"]), 1e-8), z, color=colors[0], lw=2)
            ax_res.set_xlim(1e-8, 1e4)
            ax_res.set_xlabel("|r|, how badly the equation is broken")
            ax_res.set_title("residual along z (blue case)")
            history(ax_hist, j)
            e = s["val_error"]
            if j == 0:
                text = ("Start. The network has random weights, so its guesses are wrong and the residual is large "
                        "everywhere. It has never seen an answer and never will: it only sees the rules.")
            elif s["phase"] == "adam":
                text = (f"Adam phase, step {s['step']}. Each step picks fresh random points (z, p_top, p_bot), "
                        f"measures how badly each rule is broken, and nudges the weights to break them less. "
                        f"Validation error now {e:.1%}.")
            else:
                text = (f"L-BFGS phase, iteration {s['step']}. A stronger optimiser on one fixed point set does the "
                        f"fine work. Validation error now {e:.2%} (targets 1% and 0.1%). Note the residual stays "
                        f"largest at the edges of the heat layer, where the source jumps.")
        else:
            h = d["sweep"][j]
            pred, exact = d["preds"][j], d["exact"][j]
            ax_curve.plot(exact, z, "--", color=EXACT_C, lw=1.5, label="exact")
            ax_curve.plot(pred, z, color=PINN_C, lw=2.5, label="PINN")
            ax_curve.set_xlim(-0.1, 2.2)
            ax_curve.set_title(f"query: h_top {h[0]:.0f}, h_bot {h[1]:.0f}")
            err = np.linalg.norm(pred - exact) / np.linalg.norm(exact)
            ax_res.axis("off")
            ax_res.text(0.5, 0.6, f"error on this query\n{err:.2%}", ha="center", va="center", fontsize=22,
                        transform=ax_res.transAxes)
            ax_res.text(0.5, 0.3, "no new training\nno new solve\none forward pass", ha="center", va="center",
                        fontsize=14, transform=ax_res.transAxes, color="#555555")
            history(ax_hist, len(snaps) - 1)
            text = (f"Training is done ({d['stop'].replace('_', ' ')}; best validation error {d['best']:.2%}). "
                    "A new cooling pair is just a new input: one fast forward pass, the per-query cost e_P. ")
            if d["best"] > 1e-2:
                text += ("But this run misses the 1% target, so it fails the accuracy gate. Its cost still counts "
                         "in S_P, and the pilot must fix the settings (for example the loss weights).")
        ax_curve.set_xlabel("rise θ (K)")
        ax_curve.legend(fontsize=9, loc="upper right")
        caption(fig, text, note)

    save(fig, draw, len(timeline), "3-pinn-training-w0")


# 4. Data for the supervisor video ------------------------------------------------------------------------------

def supervisor_data():
    """Heat-layer fields of the W1-style chip for the 3D supervisor video, as JSON in centi-kelvin."""
    problem, layout = w1_example()
    n = np.array([50, 50, 55])
    grid = classical.make_grid(problem, n)
    parts = classical.assemble_parts(problem, grid)
    cfg_amg = {"amg_kind": "smoothed_aggregation", "amg_cycle": "V", "amg_reuse": "per_query"}
    k_heat = 12

    def heat_layer(A, b, setup):
        x, _ = classical.solve(A, b, "cg_amg", setup, 1e-8, 200)
        return np.rint(x.reshape(n)[:, :, k_heat] * 100).astype(int).tolist()

    per_query = classical.prepare(parts, "cg_amg", cfg_amg)
    keys = [(500, 500), (1000, 1000), (333.33, 333.33), (1000, 333.33), (500, 500)]
    h_rows = [h[:2] for h in glide(keys, 9, 0)]
    cooling = [{"h": [round(v) for v in h], "field": heat_layer(classical.system(parts, h), parts["b"], per_query)}
               for h in h_rows]
    # Layout search as in DeepOHeat-v1 (W1b): each move shifts one component. Only b changes, so the AMG
    # hierarchy built once for h = 500 is valid reuse.
    A500 = classical.system(parts, (500.0, 500.0))
    fixed = per_query(A500)
    rng = np.random.default_rng(0)
    centres = np.array([(x, y) for x, y, _ in layout])
    centres_0 = centres.copy()
    layouts = []
    for _ in range(20):
        start, goal = centres.copy(), centres.copy()
        # Redraw until the moved 0.2 mm part does not overlap another, as in a real layout search.
        while True:
            i = rng.integers(len(goal))
            goal[i] = np.clip(start[i] + rng.normal(0, 0.2, 2), 0.1, 0.9)
            if np.all(np.max(np.abs(np.delete(goal, i, axis=0) - goal[i]), axis=1) >= 0.2):
                break
            goal[i] = start[i]
        for t in (1 / 3, 2 / 3, 1):
            c = start + t * (goal - start)
            # Same 0.2 mm square footprint and q = power / volume as w1_example; only the centres move.
            moved = dict(problem, sources=problem["sources"].copy())
            moved["sources"][:, 0:4] += np.repeat(c / MM - centres_0 / MM, 2, axis=1)
            b = problems.source_cell_power(grid["edges"], moved).ravel()
            layouts.append({"centres": np.round(c, 4).tolist(), "field": heat_layer(A500, b, lambda A: fixed)})
        centres = goal
    lut = (plt.get_cmap(HOT)(np.linspace(0, 1, 64))[:, :3] * 255).round().astype(int).tolist()
    data = {"layout": [[x, y, p * 1e3] for x, y, p in layout], "cooling": cooling, "layouts": layouts, "lut": lut,
            "grid": "50 x 50 x 55 cells, CG + AMG to rtol 1e-8; fields are the heat-layer cells in centi-kelvin"}
    # A script file, not JSON, so the page also works when opened straight from disk (file://).
    target = OUT / "supervisor" / "data.js"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("window.SUPERVISOR_DATA = " + json.dumps(data, separators=(",", ":")) + ";\n")
    print(f"wrote {target.relative_to(ROOT)}, {len(cooling)} cooling and {len(layouts)} layout fields")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cfg = tomllib.loads((ROOT / "configs" / "w0-train.toml").read_text())
    # More frequent checks than the candidate 100 only to give the animation more frames.
    cfg["train"]["val_every"] = 50
    cfg["train"]["threads"] = 4
    w0_physics(cfg)
    classical_solve()
    pinn_training(cfg)
    supervisor_data()


if __name__ == "__main__":
    main()
