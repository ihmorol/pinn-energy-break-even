"""Figures 10 to 26: how the networks were trained, whether they converged, and what it cost."""

import numpy as np

from style import *


def curves(campaign, recipe=None, seed=None):
    rows = [r for r in table(6) if r["campaign"] == campaign and recipe in (None, r["recipe"]) and seed in (None, r["seed"])]
    out = {}
    for r in rows:
        out.setdefault((r["recipe"], r["seed"]), []).append(r)
    return {k: {c: np.array([r[c] for r in v]) for c in ("global_step", "loss", "val_error_worst", "val_error_mean", "energy_so_far_j", "elapsed_s")}
            for k, v in out.items()}


def error_axis(ax, lo, hi, ticks):
    ax.set_yscale("log")
    ax.set_ylim(lo, hi)
    ax.set_yticks(ticks)
    percent(ax)


def loss_curves():
    fig, spec = page("The training loss fell fast and then stayed flat",
                     "Energy loss at every step of recipe \"small\" (three seeds, first run). Thin: the value of each step. Thick: running mean over 200 steps.\nThe loss is the energy of the temperature field, so it is negative at its minimum. It is noisy because every step draws new random points.",
                     "Source: experiments/w1-run/*/history.json", (13, 6.9), wspace=0.2)
    a, b = panels(fig, spec, 1, 2, width_ratios=[1, 1.6])
    for run, seed in (("20261223T182611Z", "0"), ("20261223T191205Z", "1"), ("20261223T191643Z", "2")):
        h = [e for e in raw(run, "history.json")["history"] if e["phase"] == "adam"]
        x, y = np.array([e["step"] for e in h]), np.array([e["loss"] for e in h])
        a.plot(x[1:500], y[1:500], color=SEED[seed], lw=1.4, label=f"seed {seed}")
        b.plot(x, y, color=SEED[seed], lw=0.4, alpha=0.18, rasterized=True)
        b.plot(x, smooth(y, 200), color=SEED[seed], lw=2, label=f"seed {seed}")
    a.set(title="First 500 steps", xlabel="Adam step", ylabel="Energy loss (no unit)", ylim=(-0.036, 0.05))
    b.set(title="All 10,000 steps", xlabel="Adam step", ylim=(-0.036, -0.018))
    b.xaxis.set_major_formatter("{x:,.0f}")
    b.legend(loc="upper right", ncol=3)
    return fig


def loss_terms():
    h = [e for e in raw("20261223T182611Z", "history.json")["history"] if e["phase"] == "adam"]
    x = np.array([e["step"] for e in h])
    fig, spec = page("The three parts of the loss reach a balance and stay there",
                     "Recipe \"small\", seed 0, first run, running mean over 100 steps. The parts come from the physics, so they need no weights.\nThe cooling part is close to zero because a formula already gives the mean temperature, and the network learns only the rest.",
                     "Source: experiments/w1-run/20261223T182611Z-train-pinn-seed-0/history.json")
    ax = panels(fig, spec)
    for key, name, color in (("conduction", "Conduction", BLUE), ("cooling", "Cooling", AQUA), ("source", "Source", ORANGE)):
        y = smooth(np.array([e["terms"][key] for e in h]), 100)
        ax.plot(x, y, color=color, label=name)
    ax.plot(x, smooth(np.array([e["loss"] for e in h]), 100), color=INK, lw=2.4, label="Total")
    ax.axhline(0, color="#bdbdbd", lw=1)
    ax.set(xlabel="Adam step", ylabel="Part of the loss (no unit)", ylim=(-0.10, 0.10), xlim=(0, 10000))
    ax.xaxis.set_major_formatter("{x:,.0f}")
    ax.legend(loc="upper right", ncol=2)
    return fig


def first_run_validation():
    fig, spec = page("Four of the five recipes reached about 0.1% error, the usual loss did not",
                     "Worst error of the 12 validation pairs during training, first run, seed 0. Four recipes use the energy loss.\n\"residual\" is the usual PINN loss with weighted equation residuals.",
                     "Source: table 06")
    ax = panels(fig, spec)
    for (recipe, _), c in curves("W1 first run", seed="0").items():
        ax.plot(c["global_step"], c["val_error_worst"], color=RECIPE[recipe])
        end = {"start": 0.72, "small": 0.93, "long": 0.98, "large": 0.86, "residual": 1.0}[recipe]
        ax.annotate(recipe, (c["global_step"][-1], c["val_error_worst"][-1] * end), xytext=(8, 0), textcoords="offset points", va="center", fontsize=11, fontweight="semibold",
                    bbox={"fc": "white", "ec": "none", "pad": 1.5}, zorder=4)
    error_axis(ax, 5e-4, 2, (1, 0.1, 0.01, 0.001))
    ax.set(xlabel="Training step (Adam, then L-BFGS for \"residual\")", ylabel="Worst validation error", xlim=(0, 33000))
    ax.xaxis.set_major_formatter("{x:,.0f}")
    limit(ax, 0.01, "1% target")
    limit(ax, 0.001, "0.1% target", where=0.01, above=False, ha="left")
    return fig


def residual_failure():
    c = next(iter(curves("W1 first run", "residual").values()))
    fig, spec = page("With the usual PINN loss, the loss fell a lot but the answer stayed wrong",
                     "Recipe \"residual\" at its validation checks. A low loss is not proof of a correct answer: the heat source jumps at 40 edges, and a smooth\nnetwork cannot follow such a jump. The plan expected this, so the main recipes use the energy loss, which needs only first derivatives.",
                     "Source: table 06. Adam for 10,000 steps, then L-BFGS for 10,000 iterations.", (12, 7.4), hspace=0.32)
    a, b = panels(fig, spec, 2, 1, sharex=True)
    a.plot(c["global_step"], c["loss"], color=MAGENTA, marker="o", ms=4)
    a.set(yscale="log", title="Training loss", ylabel="Loss (no unit)")
    b.plot(c["global_step"], c["val_error_worst"], color=MAGENTA, marker="o", ms=4, label="worst pair")
    b.plot(c["global_step"], c["val_error_mean"], color=VIOLET, marker="o", ms=4, label="mean of 12 pairs")
    error_axis(b, 5e-3, 3, (1, 0.1, 0.01))
    limit(b, 0.01, "1% target")
    b.set(title="Validation error", ylabel="Error", xlabel="Training step")
    b.legend(loc="upper left", ncol=2, bbox_to_anchor=(0.55, 1.14))
    b.xaxis.set_major_formatter("{x:,.0f}")
    for ax in (a, b):
        ax.axvline(10000, color=SOFT, lw=1)
    a.annotate("L-BFGS starts", (10000, 0.93), xycoords=("data", "axes fraction"), xytext=(5, 0), textcoords="offset points", fontsize=10, color=SOFT, va="top")
    return fig


def rerun_strict():
    fig, spec = page("0.1% target: the error falls fast, then moves up and down near the target",
                     "Worst validation error of the three rerun trainings (recipe \"long\", 30,000 steps). The dot is the best check (0.075%, 0.068% and 0.069%), and that network was kept.\nNo seed met the stop rule (two checks in a row at or below 0.07%), so all three used every step.",
                     "Source: table 06")
    ax = panels(fig, spec)
    for (_, seed), c in curves("W1 rerun", "long").items():
        ax.plot(c["global_step"], c["val_error_worst"], color=SEED[seed], lw=1.6)
        i = c["val_error_worst"].argmin()
        ax.plot(c["global_step"][i], c["val_error_worst"][i], "o", ms=11, color=SEED[seed], mec="white", mew=2, zorder=5,
                label=f"seed {seed}")
    error_axis(ax, 4e-4, 0.1, (0.1, 0.01, 0.005, 0.002, 0.001, 0.0005))
    limit(ax, 0.001, "0.1% target", where=0.01, ha="left")
    limit(ax, 0.0007, "stop rule 0.07%", where=0.01, above=False, ha="left")
    ax.set(xlabel="Adam step", ylabel="Worst validation error", xlim=(-300, 30300))
    ax.xaxis.set_major_formatter("{x:,.0f}")
    ax.legend(loc="upper right", ncol=3)
    return fig


def rerun_main():
    fig, spec = page("1% target: training stops after 400 to 500 steps, in about 15 seconds",
                     "Worst validation error of the three rerun trainings (recipe \"small\"). Training stops when two checks in a row are at or below 0.7%. The three runs used 1.73, 1.45 and 1.77 kJ.",
                     "Source: tables 05 and 06. Time and energy are for the entire metered run.")
    ax = panels(fig, spec)
    for (_, seed), c in curves("W1 rerun", "small").items():
        ax.plot(c["global_step"], c["val_error_worst"], color=SEED[seed], marker="o", ms=8, mec="white", mew=1.5,
                label=f"seed {seed}")
        e = c["val_error_worst"][-1]
        ax.annotate(f"{100 * e:.2f}%", (c["global_step"][-1], e), xytext=(10, 0), textcoords="offset points", va="center", fontsize=10.5)
    error_axis(ax, 2.5e-3, 0.12, (0.1, 0.05, 0.02, 0.01, 0.005))
    limit(ax, 0.01, "1% target")
    limit(ax, 0.007, "stop rule 0.7%")
    ax.set(xlabel="Adam step", ylabel="Worst validation error", xlim=(-10, 560))
    ax.legend(loc="upper right")
    return fig


def convergence():
    rows = [r for r in table(22) if r["error_quarter_4"] is not None and r["recipe"] != "residual"]
    fig, spec = page("Did the training converge? Seven of eleven long trainings had levelled off",
                     "Change of the worst validation error from the third to the last quarter of the steps (medians). Rule of this figure: at most 15% change is levelled off.\nThe recipe \"large\" and one seed of \"long\" were still getting slowly better.",
                     "Source: table 22. Not shown: \"residual\" (39% error, never usable) and the three 1% rerun trainings, which stopped early on purpose.", (13, 7.4), left=0.22, wspace=0.32)
    a, b = panels(fig, spec, 1, 2, sharey=True)
    y = np.arange(len(rows))
    a.axvspan(-15, 15, color="#eef8ef", zorder=0)
    done = [abs(r["change_last_quarter"]) <= 15 for r in rows]
    a.barh(y, [r["change_last_quarter"] for r in rows], height=0.5, color=[BLUE if d else ORANGE for d in done])
    for i, r in enumerate(rows):
        v = r["change_last_quarter"]
        a.annotate(f"{v:+.0f}%" if abs(v) >= 0.5 else "0%", (v, i), xytext=(6 if v > 0 else -6, 0), textcoords="offset points", ha="left" if v > 0 else "right", va="center", fontsize=10.5)
    a.set_yticks(y, [f"{r['campaign'][3:]}, {r['recipe']}, seed {r['seed']}" for r in rows], color=INK)
    a.invert_yaxis()
    a.axvline(0, color="#8a8a8a", lw=1)
    a.text(0, 1.005, "levelled off", transform=a.get_xaxis_transform(), ha="center", va="bottom", fontsize=9.5, color=SOFT)
    a.set(xlim=(-40, 20), xlabel="Change in the last quarter (%)")
    for q, color, name in ((2, "#b6d5f8", "second quarter"), (3, "#519ced", "third quarter"), (4, "#0f4a96", "last quarter")):
        b.scatter([r[f"error_quarter_{q}"] for r in rows], y, s=85, color=color, ec="white", lw=1.4, zorder=3, label=name)
    percent(b, "x")
    limit(b, 0.001, "0.1% target", "x")
    b.set(xlim=(0.0007, 0.0019), xlabel="Median worst validation error")
    b.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, handletextpad=0.1, columnspacing=1)
    for ax in (a, b):
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="y", length=0)
    return fig


def error_vs_energy():
    fig, spec = page("Most of the training energy buys very little extra accuracy",
                     "Best validation error so far against the energy used so far, all W1 trainings with the energy loss. The first 1 to 3 kJ bring the error\nbelow 1%. Going from 0.2% to 0.1% takes more than ten times the energy of going from 1% to 0.2%.",
                     "Source: tables 06 and 07. Rerun trainings are drawn darker.")
    ax = panels(fig, spec)
    seen = set()
    for camp, alpha, lw in (("W1 first run", 0.45, 1.5), ("W1 rerun", 1, 2.4)):
        for (recipe, _), c in curves(camp).items():
            if recipe == "residual":
                continue
            ax.step(c["energy_so_far_j"] / 1e3, np.minimum.accumulate(c["val_error_worst"]), where="post", color=RECIPE[recipe], alpha=alpha, lw=lw,
                    label=None if recipe in seen else f"recipe \"{recipe}\"")
            seen.add(recipe)
    ax.set_xscale("log")
    error_axis(ax, 5e-4, 0.12, (0.1, 0.01, 0.005, 0.002, 0.001))
    ax.set_xticks((0.2, 1, 2, 10, 50, 100), ("0.2", "1", "2", "10", "50", "100"))
    ax.set(xlabel="Energy used so far (kJ, CPU and GPU)", ylabel="Best worst-pair validation error so far")
    limit(ax, 0.01, "1% target")
    limit(ax, 0.001, "0.1% target", where=0.01, ha="left")
    ax.legend(loc="upper right")
    return fig


def milestones():
    rows = [r for r in table(7) if r["recipe"] != "residual"]
    levels = (0.05, 0.02, 0.01, 0.005, 0.002, 0.001)
    names = list(dict.fromkeys((r["campaign"], r["recipe"], r["seed"], r["run_id"]) for r in rows))
    fig, spec = page("Energy needed to reach each error level",
                     "kJ used when the worst validation error was first at or below the level. A dash means the training never got there or had stopped before.",
                     "Source: table 07. The first run checked every 500 steps, the rerun every 100 or 250, so the first run cannot show an early hit.", (12, 7.4), left=0.22, top=0.84)
    ax = panels(fig, spec)
    v = np.full((len(names), len(levels)), np.nan)
    for r in rows:
        if r["first_energy_j"] is not None:
            v[names.index((r["campaign"], r["recipe"], r["seed"], r["run_id"])), levels.index(r["error_level"])] = r["first_energy_j"] / 1e3
    ax.imshow(np.log10(v), cmap=BLUES, aspect="auto", vmin=-0.6, vmax=2.1)
    for i, j in np.ndindex(v.shape):
        ax.text(j, i, "-" if np.isnan(v[i, j]) else f"{v[i, j]:.3g}", ha="center", va="center", fontsize=11, color="white" if v[i, j] > 12 else INK)
    ax.set_xticks(range(len(levels)), [f"{100 * x:g}%" for x in levels], color=INK, fontsize=11.5)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(names)), [f"{c[3:]}, {r}, seed {s}" for c, r, s, _ in names], color=INK)
    ax.set_xticks(np.arange(-0.5, len(levels)), minor=True)
    ax.set_yticks(np.arange(-0.5, len(names)), minor=True)
    ax.grid(False)
    ax.grid(which="minor", color="white", lw=2)
    ax.tick_params(which="both", length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    return fig


def training_energy():
    rows = [r for r in table(5) if r["campaign"] in ("W1 first run", "W1 rerun")]
    fig, spec = page("The GPU takes about three quarters of the training energy",
                     "Energy of every W1 training, split into CPU package and GPU board. Times and best errors are in table 05.",
                     "Source: table 05", (12.5, 7.2), left=0.2)
    ax = panels(fig, spec)
    y = np.arange(len(rows))
    cpu, gpu = (np.array([r[k] / 1e3 for r in rows]) for k in ("cpu_energy_j", "gpu_energy_j"))
    ax.barh(y, cpu, height=0.58, color=CPU, ec="white", lw=1.5, label="CPU package")
    ax.barh(y, gpu, left=cpu, height=0.58, color=GPU, ec="white", lw=1.5, label="GPU board")
    for i, r in enumerate(rows):
        ax.annotate(f"{cpu[i] + gpu[i]:.3g}", (cpu[i] + gpu[i], i), xytext=(7, 0), textcoords="offset points", va="center", fontsize=10)
    ax.set_yticks(y, [f"{r['campaign'][3:]}, {r['recipe']}, seed {r['seed']}" for r in rows], color=INK)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.set(xlabel="Energy (kJ)", xlim=(0, 125))
    ax.legend(loc="lower right", bbox_to_anchor=(1, 0.2))
    return fig


def power_trace():
    fig, spec = page("Power is steady in the long training: about 95 W on the GPU and 32 W on the CPU",
                     "Power from the energy counters, running mean over 5 seconds. Left: the 1% training (seed 0). Right: the 0.1% training (seed 0).",
                     "Source: experiments/w1-rerun/*/power.csv. The GPU power limit was set to 100 W.", (13, 6.6), wspace=0.12)
    axes = panels(fig, spec, 1, 2, width_ratios=[1, 2.6], sharey=True)
    for ax, run, name in zip(axes, ("20261224T184919Z", "20261224T185058Z"), ("1% target, recipe \"small\"", "0.1% target, recipe \"long\"")):
        with open(raw(run, "power.csv"), newline="") as f:
            rows = list(csv.DictReader(f))
        marks = {r["event"]: float(r["elapsed_s"]) for r in rows if r["event"]}
        e = np.array([[float(r["elapsed_s"]), float(r["package-0"]), float(r["gpu-0"])] for r in rows if not r["event"]])
        t = (e[1:, 0] + e[:-1, 0]) / 2
        for col, color, label in ((2, GPU, "GPU board"), (1, CPU, "CPU package")):
            ax.plot(t, smooth(np.diff(e[:, col]) / np.diff(e[:, 0]), 5), color=color, lw=1.8, label=label)
        ax.axvspan(marks["training start"], marks["training end"], color=PALE, zorder=0)
        ax.set(title=name, xlabel="Time (s)", ylim=(0, 115))
    axes[0].set_ylabel("Power (W)")
    axes[1].legend(loc="center right", bbox_to_anchor=(1, 0.58))
    return fig


def pairs_heatmap():
    rows = [r for r in table(8) if r["run_id"].startswith("20261224T190519Z")]
    steps = sorted({r["global_step"] for r in rows})
    v = np.zeros((12, len(steps)))
    for r in rows:
        v[int(r["pair"]), steps.index(r["global_step"])] = r["error"]
    val = np.load(PACK / "data/validation_pairs.npy")
    order = np.argsort(val.sum(1))
    fig, spec = page("All 12 cooling pairs improve together, and strong cooling is the hardest",
                     "Error of each validation pair during one 0.1% training (rerun, seed 1). Rows go from weak cooling (top) to strong cooling (bottom).\nWith strong cooling the temperature rise is small, so the same absolute error is a larger relative error.",
                     "Source: table 08", (13, 6.9), left=0.14, right=0.9)
    ax = panels(fig, spec)
    im = ax.pcolormesh(steps[:-1] + [steps[-1]], np.arange(12), v[order], cmap=BLUES, shading="nearest", rasterized=True,
                       norm=matplotlib.colors.LogNorm(2e-4, 1e-2))
    ax.set_yticks(range(12), [f"{val[i, 0]:.0f} / {val[i, 1]:.0f}" for i in order], color=INK)
    ax.invert_yaxis()
    ax.grid(False)
    ax.set(xlabel="Adam step", ylabel="h_top / h_bottom (W/(m² K))")
    ax.xaxis.set_major_formatter("{x:,.0f}")
    bar = fig.colorbar(im, cax=fig.add_axes([0.915, 0.2, 0.013, 0.5]), extend="both", ticks=(2e-4, 5e-4, 1e-3, 2e-3, 5e-3, 1e-2))
    bar.ax.minorticks_off()
    bar.ax.set_yticklabels(["0.02%", "0.05%", "0.1%", "0.2%", "0.5%", "1%"])
    bar.set_label("Relative error")
    return fig


def best_and_last():
    rows = [r for r in table(5) if r["campaign"] in ("W1 first run", "W1 rerun") and r["recipe"] in ("start", "small", "long", "large") and r["adam_steps_done"] > 1000]
    last = {k: v["val_error_worst"][-1] for camp in ("W1 first run", "W1 rerun") for k, v in {(camp, *k): v for k, v in curves(camp).items()}.items()}
    fig, spec = page("Keeping the best network matters, because the last one is often worse",
                     "Validation error of the last network (light) and of the best check (dark). The first run kept the last network.\nThe rerun keeps the best one, and all three of its seeds passed the 0.1% gate.",
                     "Source: tables 05 and 06", (12, 6.9), left=0.2)
    ax = panels(fig, spec)
    for i, r in enumerate(rows):
        end, best = last[r["campaign"], r["recipe"], r["seed"]], r["best_val_error"]
        ax.plot([best, end], [i, i], color="#b6d5f8", lw=4, solid_capstyle="butt", zorder=2)
        ax.plot(end, i, "o", ms=11, color="#84b9f3", mec="white", mew=1.5, zorder=3, label="last network" if not i else None)
        ax.plot(best, i, "o", ms=11, color="#0f4a96", mec="white", mew=1.5, zorder=4, label="best check" if not i else None)
    ax.set_yticks(range(len(rows)), [f"{r['campaign'][3:]}, {r['recipe']}, seed {r['seed']}" for r in rows], color=INK)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    limit(ax, 0.001, "0.1% target", "x", where=0.05)
    percent(ax, "x")
    ax.set(xlabel="Worst validation error", xlim=(0.0006, 0.0014))
    ax.legend(loc="lower right")
    return fig


def repeatability():
    a, b = (next(iter(curves(c, "long", "0").values())) for c in ("W1 first run", "W1 rerun"))
    common = np.intersect1d(a["global_step"], b["global_step"])
    va, vb = (np.array([c["val_error_worst"][list(c["global_step"]).index(s)] for s in common]) for c in (a, b))
    same = "the two errors are identical" if (va == vb).all() else f"the largest difference between the two errors is {100 * np.max(abs(va / vb - 1)):.2g}% of the error"
    fig, spec = page("The same recipe and seed gave the same training on two different days",
                     f"Recipe \"long\", seed 0, trained in the first run (23 December) and again in the rerun (24 December). At the {len(common)} steps that both\nchecked, {same} in all recorded digits.",
                     "Source: table 06. The rerun checked every 250 steps, the first run every 500.")
    ax = panels(fig, spec)
    ax.plot(b["global_step"], b["val_error_worst"], color=BLUE, lw=2, label="rerun")
    ax.plot(a["global_step"], a["val_error_worst"], "o", ms=7, color=ORANGE, mec="white", mew=1.2, label="first run")
    error_axis(ax, 5e-4, 0.12, (0.1, 0.01, 0.005, 0.002, 0.001))
    limit(ax, 0.001, "0.1% target", where=0.01, ha="left")
    ax.set(xlabel="Adam step", ylabel="Worst validation error")
    ax.xaxis.set_major_formatter("{x:,.0f}")
    ax.legend(loc="upper right")
    return fig


def cost_breakdown():
    rows = table(9)
    parts = list(dict.fromkeys(r["part"] for r in sorted(rows, key=lambda r: r["campaign"])))
    color = dict(zip(parts, (BLUE, ORANGE, AQUA, YELLOW, MAGENTA)))
    fig, spec = page("Stopping at the target cut the PINN setup cost at 1% from 408 kJ to 1.9 kJ",
                     "What the setup cost of the PINN is made of (CPU and GPU). At 0.1% it fell from 592 kJ to 107 kJ, because no seed failed and\nno other recipe was tried. The recipe list of the rerun was written after the first run was known.",
                     "Source: table 09. If the search of the first run is also counted, the rerun setup costs are 631 kJ (1%) and 735 kJ (0.1%), see table 02.", (12.5, 6.6), left=0.18, bottom=0.24)
    ax = panels(fig, spec)
    bars = [("W1 first run", 0.01), ("W1 rerun", 0.01), ("W1 first run", 0.001), ("W1 rerun", 0.001)]
    for i, (camp, t) in enumerate(bars):
        left = 0
        for p in parts:
            for r in pick(rows, campaign=camp, target=t, part=p):
                if r["energy_j"]:
                    ax.barh(i, r["energy_j"] / 1e3, left=left, height=0.5, color=color[p], ec="white", lw=1.5)
                    left += r["energy_j"] / 1e3
        ax.annotate(f"{left:.3g} kJ", (left, i), xytext=(7, 0), textcoords="offset points", va="center", fontsize=12, fontweight="bold")
    ax.set_yticks(range(4), [f"{100 * t:g}% target, {c[3:]}" for c, t in bars], color=INK, fontsize=11)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.set(xlabel="Energy (kJ)", xlim=(0, 660))
    handles = [plt.Rectangle((0, 0), 1, 1, color=color[p]) for p in parts]
    ax.legend(handles, [p[0].upper() + p[1:] for p in parts], loc="upper center", bbox_to_anchor=(0.42, -0.17), ncol=3)
    return fig


def w0_recipes():
    rows = [r for r in table(5) if r["workload"] == "W0" and r["role"] != "check"]
    known = sorted((r for r in rows if r["best_val_error"]), key=lambda r: -r["best_val_error"])
    fig, spec = page("W0 pilot: splitting the network at the heat layer solved the accuracy problem",
                     "Validation error of the pilot recipes on the simple chip W0. The two darker dots use one network on each side of the heat layer faces.\nMore steps did not help. A larger weight on the cooled faces helped, and the split helped most.",
                     f"Source: table 05. The errors are rounded values from the research plan. {len(rows) - len(known)} of the {len(rows)} trainings have no written validation error and are not shown.", (12, 7), left=0.24)
    ax = panels(fig, spec)
    split = [r["recipe"].startswith("split") for r in known]
    ax.scatter([r["best_val_error"] for r in known], range(len(known)), s=150, color=["#0f4a96" if s else "#6aabf1" for s in split], zorder=3)
    for i, r in enumerate(known):
        ax.annotate(f"{100 * r['best_val_error']:.3g}%", (r["best_val_error"], i), xytext=(11, 0), textcoords="offset points", va="center", fontsize=10.5)
    ax.set_yticks(range(len(known)), [r["recipe"] + (f", seed {r['seed']}" if "picked" in r["recipe"] else "") for r in known], color=INK)
    ax.invert_yaxis()
    ax.set_xscale("log")
    ax.set_xlim(8e-4, 0.3)
    percent(ax, "x")
    limit(ax, 0.01, "1% target", "x", where=0.04)
    ax.set_xlabel("Validation error (log scale)")
    return fig


FIGURES = {
    "10-training-loss": loss_curves, "11-training-loss-parts": loss_terms, "12-validation-first-run": first_run_validation,
    "13-usual-loss-failed": residual_failure, "14-validation-rerun-0.1pct": rerun_strict, "15-validation-rerun-1pct": rerun_main,
    "16-convergence": convergence, "17-error-vs-energy": error_vs_energy, "18-energy-to-reach-error": milestones,
    "19-training-energy": training_energy, "20-training-power": power_trace, "21-error-per-validation-pair": pairs_heatmap,
    "22-best-vs-last-network": best_and_last, "23-repeatability": repeatability, "24-training-cost-breakdown": cost_breakdown,
    "25-w0-pilot-recipes": w0_recipes,
}
