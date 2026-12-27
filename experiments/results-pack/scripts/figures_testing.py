"""Figures 30 to 41: the test on the 20 held-out cooling pairs, and where the errors sit."""

import numpy as np

from style import *

TARGETS = ((0.01, "1%", "1pct"), (0.001, "0.1%", "0.1pct"))


def heldout(target, method, step=None, seed=None, campaign="W1 rerun"):
    """Errors of the 20 pairs of the first gate that fits."""
    rows = [r for r in table(11) if r["campaign"] == campaign and r["target"] == target and r["method"] == method
            and step in (None, r["solver_step"]) and seed in (None, r["seed"])]
    return np.array([r["error"] for r in rows if r["run_id"] == rows[0]["run_id"]])


def gates():
    fig, spec = page("Every PINN seed and every solver step passed the accuracy gate in the rerun",
                     "Error on the 20 held-out cooling pairs. Large dot: the worst pair, which decides. Small dot: the mean. Left of the dashed line is a pass. The number is the worst pair.",
                     "Source: table 10. The fine grid solver is much more accurate than asked, and this makes it a weak baseline.", (13, 6.9), left=0.12, wspace=0.08)
    axes = panels(fig, spec, 1, 2, sharey=True)
    for ax, (t, name, _) in zip(axes, TARGETS):
        rows, seen = [], set()
        for r in pick(table(10), campaign="W1 rerun", target=t):
            label = f"PINN, seed {r['seed']}" if r["method"] == "pinn" else r["solver_step"]
            if label not in seen:
                seen.add(label)
                rows.append((label, r))
        rows.sort(key=lambda x: (not x[0].startswith("PINN"), x[0]))
        for i, (label, r) in enumerate(rows):
            color = PINN if label.startswith("PINN") else STEP_COLOR[label]
            ax.plot([r["mean_error"], r["worst_error"]], [i, i], color=color, lw=2, alpha=0.4)
            ax.plot(r["mean_error"], i, "o", ms=6, color=color)
            ax.plot(r["worst_error"], i, "o", ms=13, color=color, mec="white", mew=1.5)
            right = r["worst_error"] < 0.5 * t
            ax.annotate(f"{100 * r['worst_error']:.3g}%", (r["worst_error"] if right else r["mean_error"], i), xytext=(12 if right else -10, 0),
                        textcoords="offset points", va="center", ha="left" if right else "right", fontsize=10.5)
        ax.set_xscale("log")
        ax.set_xlim(2e-5, 2 * t)
        ax.axvspan(t, 2 * t, color="#fcecec", zorder=0)
        percent(ax, "x")
        limit(ax, t, "limit", "x", where=1.04)
        ax.set(title=f"{name} target", xlabel="Relative error")
        ax.set_yticks(range(len(rows)), [x[0] for x in rows], color=INK, fontsize=11)
        ax.tick_params(axis="y", length=0)
    axes[0].invert_yaxis()
    return fig


def first_run_gates():
    rows = [r for r in table(10) if r["campaign"] == "W1 first run"]
    fig, spec = page("In the first run two of three PINN seeds missed the 0.1% gate",
                     "Worst error on the 20 held-out pairs divided by the target. Above 1 is a miss. At 1% the networks were seven to eight times better\nthan asked, so they were trained too long for that target. The rerun fixed both points.",
                     "Source: table 10")
    ax = panels(fig, spec)
    x = 0
    ticks = []
    for t, name, _ in TARGETS:
        start = x
        for r in pick(rows, target=t):
            v = r["worst_error"] / t
            ax.bar(x, v, width=0.6, color=PINN if r["method"] == "pinn" else ORANGE)
            ax.annotate(f"{v:.2f}", (x, v), xytext=(0, 5), textcoords="offset points", ha="center", fontsize=10.5, bbox={"fc": "white", "ec": "none", "pad": 1}, zorder=4,
                        fontweight="normal" if r["passes"] else "bold")
            ticks.append((x, f"PINN\nseed {r['seed']}" if r["method"] == "pinn" else "Solver"))
            x += 1
        ax.text((start + x - 1) / 2, 1.68, f"{name} target", ha="center", fontsize=13, fontweight="bold")
        x += 0.8
    ax.set_xticks([k for k, _ in ticks], [v for _, v in ticks], color=INK, fontsize=11)
    limit(ax, 1, "limit", where=0.995)
    ax.set(ylabel="Worst error / target", ylim=(0, 1.8))
    ax.grid(axis="x", visible=False)
    return fig


def errors_per_pair():
    rows = pick(table(11), run_id="20261224T193710Z-gate-pinn")
    order = np.argsort([r["h_top"] + r["h_bottom"] for r in rows])
    fig, spec = page("On the test pairs the PINN is about as accurate as the direct solver",
                     "Error on each of the 20 held-out pairs, from weak cooling (left) to strong cooling (right). PINN: three seeds. Solver: the direct solver, step 5.",
                     "Source: table 11. Errors grow to the right because the temperature rise gets smaller there.", (13, 7.8), hspace=0.32, bottom=0.17)
    axes = panels(fig, spec, 2, 1, sharex=True)
    x = np.arange(20)
    for ax, (t, name, _) in zip(axes, TARGETS):
        seeds = np.array([heldout(t, "pinn", seed=s) for s in "012"])[:, order]
        ax.vlines(x, seeds.min(0), seeds.max(0), color="#b6d5f8", lw=7)
        for k, y in enumerate(seeds):
            ax.plot(x, y, "o", ms=6, color=PINN, mec="white", mew=0.8, label="PINN, each seed" if not k else None)
        ax.plot(x, heldout(t, "classical", "5 Direct")[order], "D", ms=8, color=STEP_COLOR["5 Direct"], mec="white", mew=1, label="Direct solver")
        limit(ax, t, f"{name} target", where=0.005, ha="left")
        ax.set(title=f"{name} target", ylabel="Relative error", ylim=(0, 1.22 * t))
        percent(ax)
        ax.grid(axis="x", visible=False)
    axes[0].legend(loc="lower right", bbox_to_anchor=(1, 1), ncol=2)
    axes[1].set_xticks(x, [f"{rows[i]['h_top']:.0f}\n{rows[i]['h_bottom']:.0f}" for i in order], fontsize=9)
    axes[1].set_xlabel("Test pair, h_top over h_bottom (W/(m² K))")
    return fig


def cooling_maps():
    m = np.load(PACK / "data/cooling_maps.npz")
    fig, spec = page("The error is below the target everywhere in the cooling range",
                     "Error for 11 x 11 cooling pairs, seed 0. Each row has its own colour scale, and the scale ends at the target.\nBoth methods are weakest at strong cooling (upper right corner of each map).",
                     "Source: data/cooling_maps.npz, against the direct solver on 100 x 100 x 88 cells, drawn after the study.", (10.5, 10), hspace=0.32, wspace=0.12, right=0.86, left=0.1)
    axes = panels(fig, spec, 2, 2, sharex=True, sharey=True)
    for row, (t, name, key) in zip(axes, TARGETS):
        for ax, who, label in zip(row, ("pinn", "solver"), ("PINN", "Direct solver")):
            v = m[f"{who}_{key}"]
            im = ax.pcolormesh(m["h"], m["h"], 100 * v.T, cmap=BLUES, vmin=0, vmax=100 * t, shading="nearest")
            ax.set_title(f"{label}, {name} target", fontsize=11.5)
            ax.grid(False)
        box = row[1].get_position()
        bar = fig.colorbar(im, cax=fig.add_axes([0.885, box.y0, 0.018, box.height]), ticks=np.linspace(0, 100 * t, 6))
        bar.set_label("Relative error (%)")
        row[0].set_ylabel("h_bottom (W/(m² K))")
    for ax in axes[1]:
        ax.set_xlabel("h_top (W/(m² K))")
    return fig


def field_maps(key, name, title, note, corner=3):
    f = np.load(PACK / "data/fields.npz")
    true, net = f["top_view"][corner], f[f"{key}_top_view"][corner]
    diff = net - true
    h = f["corners"][corner]
    fig, spec = page(title, f"Heat layer at the hardest test pair (h_top {h[0]:.0f}, h_bottom {h[1]:.0f}). " + note,
                     "Source: data/fields.npz, direct solver on 100 x 100 x 88 cells, seed 0, drawn after the study.", (13, 6.1), wspace=0.36, bottom=0.13, right=0.945)
    axes = panels(fig, spec, 1, 3)
    lo, hi = min(true.min(), net.min()), max(true.max(), net.max())
    for ax, v, label, kw in ((axes[0], true, "Solver on a fine grid", {"cmap": HEAT, "vmin": lo, "vmax": hi}), (axes[1], net, f"PINN, {name}", {"cmap": HEAT, "vmin": lo, "vmax": hi}),
                             (axes[2], diff, "PINN minus solver", {"cmap": DIVERGE, "vmin": -abs(diff).max(), "vmax": abs(diff).max()})):
        im = ax.imshow(v.T, origin="lower", extent=(0, 1, 0, 1), **kw)
        ax.set(title=label, xlabel="x (mm)")
        ax.grid(False)
        fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03).set_label("K")
    axes[0].set_ylabel("y (mm)")
    return fig


def field_1pct():
    return field_maps("pinn_1pct", "1% target", "1% target: the level is right, but the hot spots are blurred",
                      "The two left maps share one scale.\nThe right map shows where the PINN is too hot (red) or too cold (blue).")


def field_01pct():
    return field_maps("pinn_0.1pct", "0.1% target", "0.1% target: every hot spot is right, and the difference stays below 0.1 K",
                      "The two left maps share one scale.\nWhat is left sits near the edges of the heat sources, where the source jumps.")


def field_residual():
    return field_maps("residual", "usual loss", "The usual PINN loss got the level wrong and blurred the hot spots",
                      "Recipe \"residual\" of the first run.\nThe two left maps share one scale. Its worst validation error was 37.5%.")


def column():
    f = np.load(PACK / "data/fields.npz")
    z = 1000 * f["z_mm"]
    fig, spec = page("From bottom to top through the hottest point, the PINN follows the solver",
                     "Temperature along a vertical line through the hottest point, for four pairs h_top / h_bottom. Line: solver on a fine grid. Dots: PINN of the 0.1% target, seed 0.\nThe dashed curves are the usual PINN loss, which has the wrong level.",
                     "Source: data/fields.npz, drawn after the study.", (13, 7.4), wspace=0.28, bottom=0.2)
    axes = panels(fig, spec, 1, 4, sharey=True)
    for i, ax in enumerate(axes):
        ax.plot(f["column"][i], z, color=ORANGE, lw=2.6, label="Solver")
        ax.plot(f["pinn_0.1pct_column"][i][::4], z[::4], "o", ms=6, color=PINN, mec="white", mew=0.8, label="PINN, 0.1% target")
        ax.plot(f["residual_column"][i], z, color=MAGENTA, lw=2, ls=(0, (4, 2)), label="PINN, usual loss")
        ax.set(title=f"{f['corners'][i][0]:.0f} / {f['corners'][i][1]:.0f}", xlabel="Above ambient (K)")
    axes[0].set_ylabel("Height z (µm)")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", bbox_to_anchor=(0.5, 0.045), ncol=3)
    return fig


def peak():
    f = np.load(PACK / "data/fields.npz")
    fig, spec = page("The hottest point is right to 0.04 K at the 0.1% target",
                     "Error of the hottest temperature, PINN minus solver, at the four corners of the cooling range (seed 0).\nThis is not the error of the gate. It is an extra check, because the hottest point is what a chip designer asks for.",
                     "Source: data/fields.npz, drawn after the study.", (12, 6.8), wspace=0.25, bottom=0.19)
    axes = panels(fig, spec, 1, 2)
    names = [f"{a:.0f} / {b:.0f}" for a, b in f["corners"]]
    for ax, (_, name, key) in zip(axes, TARGETS):
        d = f[f"pinn_{key}_peak_k"] - f["peak_k"]
        ax.bar(range(4), d, width=0.5, color=PINN)
        for i, v in enumerate(d):
            ax.annotate(f"{v:+.3f}", (i, v), xytext=(0, 5 if v > 0 else -5), textcoords="offset points", ha="center", va="bottom" if v > 0 else "top", fontsize=10.5)
        ax.axhline(0, color="#8a8a8a", lw=1)
        ax.set_xticks(range(4), names, color=INK)
        ax.set(title=f"{name} target", ylabel="PINN minus solver (K)", xlabel="h_top / h_bottom (W/(m² K))")
        lim = 1.3 * abs(d).max()
        ax.set_ylim(-lim, lim)
        ax.grid(axis="x", visible=False)
    return fig


def validation_vs_test():
    fig, spec = page("The test errors are a little larger than the validation errors, and still pass",
                     "Worst validation error of the kept network against the worst error on the 20 test pairs. On the grey line both errors are the same. The test set also has the four corners of the\ncooling range, which are harder, and the query computes a small grid and fills the rest. Both make the test error a little larger.",
                     "Source: tables 05 and 10", (12, 8))
    ax = panels(fig, spec)
    runs = [r for r in table(5) if r["campaign"] == "W1 rerun"]
    ax.plot([4e-4, 1e-2], [4e-4, 1e-2], color="#8a8a8a", lw=1.2)
    for t, name, _ in TARGETS:
        for r in pick(runs, recipe="small" if t == 0.01 else "long"):
            [g] = pick(table(10), campaign="W1 rerun", target=t, method="pinn", seed=r["seed"])
            ax.plot(r["best_val_error"], g["worst_error"], "o" if t == 0.01 else "s", ms=12, color=SEED[r["seed"]], mec="white", mew=1.5,
                    label=f"{name} target, seed {r['seed']}")
        limit(ax, t, f"{name} gate", where=0.01 if t == 0.01 else 0.995, ha="left" if t == 0.01 else "right")
    ax.set(xscale="log", yscale="log", xlim=(4e-4, 1.4e-2), ylim=(4e-4, 1.4e-2), xlabel="Worst validation error (network alone)", ylabel="Worst test error (as deployed)")
    ax.set_xticks((5e-4, 1e-3, 2e-3, 5e-3, 1e-2))
    ax.set_yticks((5e-4, 1e-3, 2e-3, 5e-3, 1e-2))
    percent(ax)
    percent(ax, "x")
    ax.legend(loc="center left", bbox_to_anchor=(0.02, 0.62))
    return fig


def mean_only():
    f = np.load(PACK / "data/fields.npz")
    mean = f["mean_only_errors"]
    rows = pick(table(11), run_id="20261224T193710Z-gate-pinn")
    order = np.argsort([r["h_top"] + r["h_bottom"] for r in rows])
    fig, spec = page("A formula for the mean temperature already gives 1% to 3% error",
                     "The PINN adds a network to an exact formula for the temperature averaged over x and y. Grey: the formula alone. Blue: with the network, seed 0.\nSo at the 1% target the network has only a small job, and this helps the PINN. This limit must be said when the 1% result is shown.",
                     "Source: data/fields.npz (formula alone, drawn after the study) and table 11.", (13, 6.7), bottom=0.19)
    ax = panels(fig, spec)
    x = np.arange(20)
    for v, color, marker, label in ((mean, "#8a8a8a", "D", "Formula alone, no network"), (heldout(0.01, "pinn", seed="0"), "#84b9f3", "o", "PINN, 1% target"), (heldout(0.001, "pinn", seed="0"), "#0f4a96", "o", "PINN, 0.1% target")):
        ax.plot(x, v[order], marker, ms=9, color=color, mec="white", mew=1, label=label)
    error_ticks = (1e-4, 1e-3, 1e-2)
    ax.set(yscale="log", ylim=(1e-4, 0.08), yticks=error_ticks, ylabel="Relative error (log scale)", xlabel="Test pair, h_top over h_bottom (W/(m² K))")
    percent(ax)
    limit(ax, 0.01, "1% target")
    limit(ax, 0.001, "0.1% target")
    ax.set_xticks(x, [f"{rows[i]['h_top']:.0f}\n{rows[i]['h_bottom']:.0f}" for i in order], fontsize=9)
    ax.grid(axis="x", visible=False)
    ax.legend(loc="lower right", ncol=3)
    return fig


FIGURES = {
    "30-accuracy-gates-rerun": gates, "31-accuracy-gates-first-run": first_run_gates, "32-test-error-per-pair": errors_per_pair,
    "33-error-over-cooling-range": cooling_maps, "34-field-pinn-1pct": field_1pct, "35-field-pinn-0.1pct": field_01pct,
    "36-field-usual-loss": field_residual, "37-vertical-profile": column, "38-hottest-point-error": peak,
    "39-validation-vs-test": validation_vs_test, "40-formula-alone-vs-pinn": mean_only,
}
