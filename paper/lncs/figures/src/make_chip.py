"""Chip geometry and heat figures for the LNCS paper: the 3D film of docs/figures/chip-heat-animation in print form.

The fields come from the project's finite-difference solver on the film's grid (100 x 100 x 55 cells, rtol 1e-10),
through the functions of that film's compute_fields.py. They show how the chip behaves; they are not study runs, so
nothing is metered and nothing is written to experiments/. The peaks are checked against the film's checks.json.

Run from the repository root:
  PYTHONPATH=src uv run --isolated --no-project --python 3.13 --with "matplotlib==3.11.2" --with "numpy==2.5.3" \
    --with "scipy==1.18.1" --with "pyamg==5.4.1" python paper/lncs/figures/src/make_chip.py
It writes figures/{chip-model,chip-heat,chip-cooling}.{pdf,png} and prints the numbers used in the text.
"""

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon

PAPER = Path(__file__).resolve().parents[2]
FILM = PAPER.parents[1] / "docs" / "figures" / "chip-heat-animation"
sys.path.insert(0, str(FILM))
import compute_fields as film  # noqa: E402
from pinn_energy_break_even import classical, problems  # noqa: E402

MM = 1 / 25.4
WIDTH = 122 * MM  # LNCS text width
GREY, BLUE = "#555555", "#0072B2"
LO, HI, MID = film.H_MIN, film.H_MAX, film.H_MID
CORNERS = [(LO, LO), (HI, LO), (LO, HI), (HI, HI)]
POWER_COLOR = {0.5: "#FBD9A5", 1.0: "#F29E4C", 2.0: "#C8501E"}
HEAT = plt.get_cmap("inferno")

W1 = film.load("w1-problem.toml")
SRC = W1["sources"] * np.array([1e3] * 6 + [1])  # box edges in mm, q in W/m3
SRC_MW = np.array([(s[1] - s[0]) * (s[3] - s[2]) * (s[5] - s[4]) * s[6] * 1e-6 for s in SRC])
LAYERS = W1["layer_z_m"] * 1e3
LZ = LAYERS[-1]


def solve_all():
    """Rise (nx, ny, nz) in K, cell-face fluxes in W/m2 and heat out of (top, bottom) in mW for each h pair."""
    grid = classical.make_grid(W1, film.N_CELLS)
    parts = classical.assemble_parts(W1, grid)
    cfg = {**film.AMG_PER_QUERY}
    out = {}
    for h in [*CORNERS, (MID, MID)]:
        setup = classical.prepare(parts, "cg_amg", cfg)
        x, _ = classical.solve(classical.system(parts, h), parts["b"], "cg_amg", setup, film.RTOL, film.MAXITER)
        T = x.reshape(film.N_CELLS)
        faces = [1e3 * w for w in film.face_heat(parts, x, h)]
        if abs(sum(faces) - 13) > 1e-6:
            raise ValueError(f"heat out {sum(faces)} mW does not match 13 mW in at h = {h}")
        out[h] = {"T": T, "q": film.mac_fluxes(W1, grid, T, h, parts), "out": faces}
    peaks = json.loads((FILM / "checks.json").read_text())["c_corner_hottest_rise_k"]["values"]
    for h in CORNERS:
        if abs(out[h]["T"].max() - peaks[f"{h[0]:.2f},{h[1]:.2f}"]) > 1e-4:
            raise ValueError(f"peak at h = {h} differs from the film")
    return [c * 1e3 for c in grid["centres"]], out


def iso(x, y, z, elev=np.radians(25)):
    """Screen position, seen from 45 degrees around and 25 degrees up; larger x + y is nearer to the reader."""
    x, y, z = np.broadcast_arrays(np.asarray(x, float), y, z)
    return (x - y) / np.sqrt(2), z * np.cos(elev) - (x + y) * np.sin(elev) / np.sqrt(2)


def face(ax, corners, **kw):
    ax.add_patch(Polygon(np.column_stack(iso(*np.array(corners, float).T)), closed=True, **kw))


def box(ax, x0, x1, y0, y1, z0, z1, color, alpha=1.0, **kw):
    """The three visible faces of a box: top, x = x1 (right) and y = y1 (left), each a shade apart."""
    rgb = np.array(plt.matplotlib.colors.to_rgb(color))
    for pts, shade in (([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], 1.0),
                       ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], 0.86),
                       ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], 0.93)):
        face(ax, pts, fc=(*(rgb * shade), alpha), **{"ec": GREY, "lw": 0.5, "joinstyle": "round", **kw})


def arrow(ax, start, end, color, lw=1.0):
    ax.annotate("", end, start, arrowprops=dict(arrowstyle="-|>,head_width=0.16,head_length=0.32", color=color, lw=lw,
                                                shrinkA=0, shrinkB=0))


def chip_model(centres, state):
    fig, (a, b) = plt.subplots(1, 2, figsize=(WIDTH, 84 * MM), layout="constrained", width_ratios=[1.12, 1])
    # (a) Exploded: each part keeps its true size and is lifted by a gap.
    lift = [0.0, 0.34, 1.02]
    names = ["Bottom layer\n$k=20$, 0.10 mm", "Power layer\n$k=1$, 0.05 mm", "Top layer\n$k=1$, 0.40 mm"]
    for i, (dz, name) in enumerate(zip(lift, names, strict=True)):
        z0, z1 = LAYERS[i] + dz, LAYERS[i + 1] + dz
        box(a, 0, 1, 0, 1, z0, z1, ["#AFC3D6", "#E9E9E9", "#DCE6EF"][i])
        a.text(-0.77, iso(0, 1, (z0 + z1) / 2)[1], name, ha="right", va="center", fontsize=6.5)
        if i == 1:
            for s, mw in sorted(zip(SRC, SRC_MW, strict=True), key=lambda t: t[0][0] + t[0][2]):
                box(a, s[0], s[1], s[2], s[3], z1 + 0.09, z1 + 0.14, POWER_COLOR[round(float(mw), 1)], lw=0.4)
    a.text(-0.77, iso(0, 1, LAYERS[2] + lift[1] + 0.26)[1], "Ten sources\n13 mW in total", ha="right", va="center",
           fontsize=6.5)
    u, v = iso(0.5, 0.5, LZ + lift[2])
    for du in (-0.3, 0, 0.3):
        arrow(a, (u + du, v), (u + du, v + 0.5), BLUE)
    a.text(u, v + 0.55, "Top cooling, $h_{\\mathrm{top}}$ from 333 to 1000", ha="center", fontsize=6.5, color=BLUE)
    u, v = iso(1, 1, 0)
    for du, up in ((-0.3, 0.127), (0, 0), (0.3, 0.127)):
        arrow(a, (u + du, v + up - 0.03), (u + du, v + up - 0.26), BLUE)
    a.text(u, v - 0.37, "Bottom cooling, $h_{\\mathrm{bot}}$ from 333 to 1000", ha="center", fontsize=6.5, color=BLUE)
    for (p, q), text, off in ((((0, 1, 0), (1, 1, 0)), "1 mm", (-0.14, -0.06)), (((1, 1, 0), (1, 0, 0)), "1 mm", (0.14, -0.06))):
        (u0, v0), (u1, v1) = iso(*p), iso(*q)
        a.text((u0 + u1) / 2 + off[0], (v0 + v1) / 2 + off[1], text, fontsize=6.5, ha="center", va="center", color=GREY)
    a.set_title("(a) Parts of the chip, pulled apart", fontsize=7, loc="left")
    a.legend(handles=[plt.Rectangle((0, 0), 1, 1, fc=c, ec=GREY, lw=0.4, label=f"{p:g} mW") for p, c in POWER_COLOR.items()],
             loc="upper center", bbox_to_anchor=(0.6, 0.0), ncol=3, fontsize=6.5, frameon=False, title="Power of one source",
             title_fontsize=6.5, handlelength=1.1, columnspacing=1.0)

    # (b) Cut at the hottest point: temperature painted on the cut, the left side and the top.
    T, (cx, cy, cz) = state["T"], centres
    i, j, k = np.unravel_index(T.argmax(), T.shape)
    edges = [np.linspace(0, size, n + 1) for size, n in zip((1, 1, LZ), T.shape, strict=True)]
    norm = plt.Normalize(np.floor(T.min()), T.max())
    x_cut = cx[i]
    ex = np.append(edges[0][: i + 1], x_cut)
    paint = dict(cmap=HEAT, norm=norm, rasterized=True, shading="flat")
    X, Y = np.meshgrid(ex, edges[1], indexing="ij")
    b.pcolormesh(*iso(X, Y, LZ), T[: i + 1, :, -1], **paint)
    X, Z = np.meshgrid(ex, edges[2], indexing="ij")
    b.pcolormesh(*iso(X, 1, Z), T[: i + 1, -1, :], **paint)
    Y, Z = np.meshgrid(edges[1], edges[2], indexing="ij")
    mesh = b.pcolormesh(*iso(x_cut, Y, Z), T[i], **paint)
    Y, Z = np.meshgrid(cy, cz, indexing="ij")
    b.contour(*iso(x_cut, Y, Z), T[i], levels=np.arange(8, 13, 0.5), colors="black", linewidths=0.35)
    line = dict(color="black", lw=0.5)
    for pts in ([(0, 1, 0), (x_cut, 1, 0), (x_cut, 0, 0), (x_cut, 0, LZ), (0, 0, LZ), (0, 1, LZ), (0, 1, 0)],
                [(0, 1, LZ), (x_cut, 1, LZ), (x_cut, 0, LZ)], [(x_cut, 1, 0), (x_cut, 1, LZ)],
                *[[(0, 1, z), (x_cut, 1, z), (x_cut, 0, z)] for z in LAYERS[1:3]]):
        b.plot(*iso(*np.array(pts, float).T), **line)
    ghost = dict(color=GREY, lw=0.5, ls=(0, (3, 2)))
    for pts in ([(x_cut, 1, 0), (1, 1, 0), (1, 0, 0), (x_cut, 0, 0)], [(x_cut, 1, LZ), (1, 1, LZ), (1, 0, LZ), (x_cut, 0, LZ)],
                [(1, 1, 0), (1, 1, LZ)], [(1, 0, 0), (1, 0, LZ)]):
        b.plot(*iso(*np.array(pts, float).T), **ghost)
    u, v = iso(x_cut, cy[j], cz[k])
    b.plot(u, v, "o", ms=4, mfc="none", mec="black", mew=0.9)
    b.annotate(f"Hottest point\n{T.max():.1f} K", (u, v), xytext=(u - 0.2, v - 0.42), fontsize=6.5, ha="center", va="top",
               arrowprops=dict(arrowstyle="-", lw=0.5, shrinkB=3))
    b.text(0.47, -0.62, f"part in front of\n$x$ = {x_cut:.3f} mm\nremoved", fontsize=6.5, color=GREY, ha="center", va="center")
    b.set_title("(b) Temperature rise in the cut chip", fontsize=7, loc="left")
    fig.colorbar(mesh, cax=b.inset_axes([0.12, 0.24, 0.76, 0.025]), orientation="horizontal", label="Temperature rise (K)")
    for ax in (a, b):
        ax.set_aspect("equal", anchor="N")
        ax.axis("off")
    a.set(xlim=(-1.4, 0.8), ylim=(-1.05, 1.8))
    b.set(xlim=(-0.8, 0.8), ylim=(-1.6, 0.6))
    return fig


def section(ax, centres, T, i, ink="white", **kw):
    """Temperature on the cut x = centres[0][i], y across and z up."""
    mesh = ax.pcolormesh(np.linspace(0, 1, T.shape[1] + 1), np.linspace(0, LZ, T.shape[2] + 1), T[i].T, cmap=HEAT,
                         rasterized=True, **kw)
    for z in LAYERS[1:3]:
        ax.axhline(z, color=ink, lw=0.5, ls=(0, (4, 2)))
    ax.set_aspect("equal")
    ax.set(xlim=(0, 1), ylim=(0, LZ))
    return mesh


def chip_heat(centres, state):
    T, (qx, qy, qz) = state["T"], state["q"]
    cx, cy, cz = centres
    i, j, k = np.unravel_index(T.argmax(), T.shape)
    fig, axes = plt.subplots(2, 2, figsize=(WIDTH, 100 * MM), layout="constrained", height_ratios=[1.25, 1])
    (a, b), (c, d) = axes
    norm = plt.Normalize(np.floor(T.min()), T.max())

    e = np.linspace(0, 1, 101)
    a.pcolormesh(e, e, T[:, :, k].T, cmap=HEAT, norm=norm, rasterized=True)
    for s in SRC:
        a.add_patch(plt.Rectangle((s[0], s[2]), s[1] - s[0], s[3] - s[2], fc="none", ec="white", lw=0.6))
    a.axvline(cx[i], color="black", lw=0.8, ls="--")
    a.plot(cx[i], cy[j], "o", ms=4, mfc="none", mec="black", mew=0.9)
    a.set(xlabel="$x$ (mm)", ylabel="$y$ (mm)", aspect="equal", xticks=[0, 0.5, 1], yticks=[0, 0.5, 1])
    a.set_title(f"(a) From above, at $z$ = {cz[k]:.3f} mm", fontsize=7, loc="left")

    mesh = section(b, centres, T, i, norm=norm)
    # In-plane part of q = -k grad T at the cell centres.
    v, w = (qy[i, :-1] + qy[i, 1:]) / 2, (qz[i, :, :-1] + qz[i, :, 1:]) / 2
    b.streamplot(cy, cz, v.T, w.T, color="white", linewidth=0.5, arrowsize=0.45, density=(1.1, 0.75))
    b.plot(cy[j], cz[k], "o", ms=4, mfc="none", mec="black", mew=0.9)
    b.set(xlabel="$y$ (mm)", ylabel="$z$ (mm)", xticks=[0, 0.5, 1], yticks=[0, 0.1, 0.15, LZ])
    b.set_yticklabels(["0", "0.10", "0.15", "0.55"])
    b.set_title(f"(b) Section at $x$ = {cx[i]:.3f} mm, with heat flow", fontsize=7, loc="left")
    fig.colorbar(mesh, ax=b, orientation="horizontal", label="Temperature rise (K), panels (a) and (b)", aspect=28)

    peak = T.max(axis=2)
    ic, jc = np.unravel_index(peak.argmin(), peak.shape)
    c.axhspan(LAYERS[0], LAYERS[1], color="#AFC3D6", alpha=0.6, lw=0)
    c.axhspan(LAYERS[1], LAYERS[2], color="#F29E4C", alpha=0.35, lw=0)
    c.plot(T[i, j], cz, color="#C8501E", lw=1.3)
    c.plot(T[ic, jc], cz, color=BLUE, lw=1.3, ls="--")
    c.text(9.35, 0.27, "Coolest\ncolumn", fontsize=6.5, ha="right", va="center")
    c.text(10.15, 0.40, "Hottest\ncolumn", fontsize=6.5, va="center")
    c.text(7.8, 0.05, "bottom layer, $k=20$", fontsize=6.5, va="center")
    c.text(7.8, 0.123, "power layer", fontsize=6.5, va="center")
    c.set(xlabel="Temperature rise (K)", ylabel="$z$ (mm)", ylim=(0, LZ), xlim=(7.7, 12.4), yticks=[0, 0.1, 0.15, LZ])
    c.set_yticklabels(["0", "0.10", "0.15", "0.55"])
    c.set_title("(c) W1 along two columns", fontsize=7, loc="left")

    w0 = film.load("w0-problem.toml")
    z = np.linspace(0, 0.55e-3, 500)
    rise = problems.w0_exact(z, (MID, MID), w0)
    d.axhspan(0.25, 0.30, color="#F29E4C", alpha=0.35, lw=0)
    d.plot(rise, z * 1e3, color="#C8501E", lw=1.3)
    d.text(0.42, 0.273, "heat layer", fontsize=6.5, va="center")
    d.set(xlabel="Temperature rise (K)", ylabel="$z$ (mm)", ylim=(0, LZ), xlim=(0.4, 1.35), yticks=[0, 0.25, 0.30, LZ])
    d.set_yticklabels(["0", "0.25", "0.30", "0.55"])
    d.set_title("(d) W0, the same in every column", fontsize=7, loc="left")
    for ax in (c, d):
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    print(f"centre: peak {T.max():.2f} K at ({cx[i]:.3f}, {cy[j]:.3f}, {cz[k]:.3f}) mm, min {T.min():.2f} K, heat out {state['out']};"
          f" coolest column at ({cx[ic]:.3f}, {cy[jc]:.3f}) peaks at {peak[ic, jc]:.2f} K; W0 peak {rise.max():.3f} K")
    print(f"  hot column: bottom cell {T[i, j, 0]:.2f}, z=0.095 {T[i, j, 9]:.2f}, top cell {T[i, j, -1]:.2f} K")
    return fig


def chip_cooling(centres, states):
    i = np.unravel_index(states[MID, MID]["T"].argmax(), film.N_CELLS)[0]
    fig, axes = plt.subplots(2, 2, figsize=(WIDTH, 100 * MM), layout="constrained")
    norm = plt.Normalize(0, max(states[h]["T"].max() for h in CORNERS))
    # Rows from strong to weak bottom cooling, columns from weak to strong top cooling, as in the h box.
    for ax, h in zip(axes.ravel(), [(LO, HI), (HI, HI), (LO, LO), (HI, LO)], strict=True):
        T, (top, bottom) = states[h]["T"], states[h]["out"]
        ink = "black" if T.mean() > 15 else "white"
        mesh = section(ax, centres, T, i, ink, norm=norm)
        ax.contour(centres[1], centres[2], T[i].T, levels=np.arange(6, 23, 0.5), colors=ink, linewidths=0.35)
        _, jj, kk = np.unravel_index(T.argmax(), T.shape)
        ax.plot(centres[1][jj], centres[2][kk], "o", ms=3.5, mfc="none", mec=ink, mew=0.8)
        # Arrow width is proportional to the heat leaving the face.
        for y0, y1, mw in ((LZ + 0.015, LZ + 0.125, top), (-0.015, -0.125, bottom)):
            ax.annotate("", (0.3, y1), (0.3, y0), annotation_clip=False,
                        arrowprops=dict(arrowstyle=f"simple,tail_width={mw / 13:.3f},head_width={mw / 13 + 0.35:.3f},head_length=0.35",
                                        fc=BLUE, ec="none", mutation_scale=14, shrinkA=0, shrinkB=0))
            ax.text(0.42, (y0 + y1) / 2, f"{mw:.1f} mW ({100 * mw / 13:.0f}%)", fontsize=6.5, va="center")
        ax.set_title(f"$h_{{\\mathrm{{top}}}}$ = {h[0]:.0f}, $h_{{\\mathrm{{bot}}}}$ = {h[1]:.0f}:  peak {T.max():.1f} K", fontsize=7,
                     pad=21)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_xlabel(" ", labelpad=9)
        print(f"h = {h}: peak {T.max():.2f} K, min {T.min():.2f} K, top {top:.2f} mW, bottom {bottom:.2f} mW")
    fig.colorbar(mesh, ax=axes, orientation="horizontal", label="Temperature rise (K), one scale for all four", shrink=0.6,
                 aspect=36)
    return fig


if __name__ == "__main__":
    plt.rcParams.update({"font.family": "Arial", "font.size": 7, "axes.labelsize": 7, "xtick.labelsize": 6.5,
                         "ytick.labelsize": 6.5, "mathtext.fontset": "custom", "mathtext.rm": "Arial",
                         "mathtext.it": "Arial:italic", "axes.linewidth": 0.6, "pdf.fonttype": 42})
    centres, states = solve_all()
    print("source power, mW:", SRC_MW.round(3), SRC_MW.sum())
    for name, fig in (("chip-model", chip_model(centres, states[MID, MID])), ("chip-heat", chip_heat(centres, states[MID, MID])),
                      ("chip-cooling", chip_cooling(centres, states))):
        for ext in ("pdf", "png"):
            fig.savefig(PAPER / "figures" / f"{name}.{ext}", dpi=400, metadata={"CreationDate": None} if ext == "pdf" else None)
        plt.close(fig)
