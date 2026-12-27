"""Figures 50 to 64: the classical solver, the cost of one query, and the break-even answer."""

import numpy as np

from style import *

TARGETS = ((0.01, "1%"), (0.001, "0.1%"))
def plain(v, _=None):
    """A tick label without powers of ten."""
    return f"{v:,.0f}" if v >= 1000 else f"{v:g}"


def count(v):
    return f"{v:.0f}" if v < 1000 else short(v)


def ticks(ax, values):
    ax.yaxis.set_major_locator(matplotlib.ticker.FixedLocator(values))
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(plain))
    ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())


SHORT = [s.replace(" ", "\n", 1) for s in STEPS]


def trials(target):
    """Raw trial files of the rerun by label, only the settings of the energy headline."""
    out = {}
    for r in pick(table(14), campaign="W1 rerun", target=target):
        label = "PINN" if r["method"] == "pinn" else r["solver_step"]
        out.setdefault(label, []).append(r)
    if target == 0.01:  # step 4 has two settings, and the energy headline uses the second one
        out["4 Stored map"] = [r for r in out["4 Stored map"] if r["run_id"][:16] in ("20261224T195410Z", "20261224T200249Z")]
    return out


def colour(label):
    return PINN if label == "PINN" else STEP_COLOR[label]


def verification():
    rows = table(19)
    fig, spec = page("The solver converges as it should: halving the cell size cuts the error by four",
                     "Error against problems with a known exact answer (two made-up 3D answers and the simple chip W0). The last measured orders are 2.00, 2.01 and 2.00. The grey line is the expected second order.",
                     "Source: table 19", (12, 6.9))
    ax = panels(fig, spec)
    names = {"manufactured_one_layer": ("3D, one layer", BLUE), "manufactured_layered": ("3D, three layers", ORANGE), "w0_edges_on_faces": ("W0", AQUA)}
    for case, (label, color) in names.items():
        r = pick(rows, case=case)
        n = 2.0 ** np.arange(len(r))
        e = np.array([x["error"] for x in r])
        ax.plot(n, e, color=color, marker="o", ms=9, mec="white", mew=1.5, label=label)
    top = max(r["error"] for r in rows if r["case"] in names)
    ax.plot([1, 8], [2 * top, 2 * top / 64], color="#9a9a9a", lw=1.5, label="Order 2")
    ax.set(xscale="log", yscale="log", xlabel="Refinement of the grid", ylabel="Relative error")
    ax.set_xticks((1, 2, 4, 8), ("1x", "2x", "4x", "8x"))
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    percent(ax)
    ax.legend(loc="lower left")
    return fig


def settings_scatter():
    rows = [r for r in table(12) if r["campaign"] == "W1 rerun" and r["query_mj"]]
    fig, spec = page("The solver settings were searched, not guessed",
                     f"Every solver setting that was timed in the rerun ({len(rows)} settings). Each dot is one grid, method and tolerance. A ring marks a chosen setting:\nthe cheapest one that meets the target on all validation pairs. Step 1 has one fixed setting. Stronger steps are lower.",
                     "Source: table 12. Quick timings of the search, not the final trials.", (12.5, 7.8))
    ax = panels(fig, spec)
    for step in STEPS:
        r = pick(rows, solver_step=step)
        ax.scatter([x["val_error_worst"] for x in r], [x["query_mj"] / 1e3 for x in r], s=46, color=STEP_COLOR[step], alpha=0.75, ec="white", lw=0.6, label=step)
        c = [x for x in r if x["chosen_for"]]
        ax.scatter([x["val_error_worst"] for x in c], [x["query_mj"] / 1e3 for x in c], s=190, fc="none", ec=INK, lw=1.6, zorder=4)
    ax.set(xscale="log", yscale="log", xlabel="Worst validation error", ylabel="Energy per query (J, CPU and GPU)")
    percent(ax, "x")
    for t, name in TARGETS:
        limit(ax, t, f"{name} target", "x", where=0.99)
    ax.set_xlim(4e-5, 1.45e-2)
    ticks(ax, (0.1, 1, 10, 100))
    ax.legend(loc="lower left")
    return fig


def ladder():
    fig, spec = page("Each solver step gets cheaper, and the direct solver costs less per query than the PINN",
                     "Cost of one query, measured in the rerun. The blue line is the PINN. A dot below the line means the PINN query costs more,\nso the PINN can never win back its training against that step.",
                     "Source: table 03. Log scale: each grid line is ten times the one below. The numbers are under the names.", (13, 9.6), hspace=0.46, wspace=0.2)
    axes = panels(fig, spec, 2, 2)
    for col, (t, name) in enumerate(TARGETS):
        for row, (measure, unit, scale) in zip(axes, (("energy_both_devices", "Energy per query (J)", 1), ("time", "Time per query (ms)", 1e3))):
            ax = row[col]
            r = pick(table(3), target=t, measure=measure)
            v = [x["solver_cost_per_query"] * scale for x in r]
            p = r[0]["pinn_cost_per_query"] * scale
            ax.scatter(range(5), v, s=170, color=[STEP_COLOR[s] for s in STEPS], zorder=3)
            ax.vlines(range(5), 1e-2 if scale == 1 else 0.3, v, color=[STEP_COLOR[s] for s in STEPS], lw=5, alpha=0.35)
            ax.axhline(p, color=PINN, lw=2.4)
            ax.annotate(f"PINN {p:.3g}", (4.45, p), xytext=(0, 5), textcoords="offset points", ha="right", va="bottom", fontsize=10.5, fontweight="bold")
            ax.set(yscale="log", title=f"{name} target", ylabel=unit, xlim=(-0.5, 4.5), ylim=(1e-2, 600) if scale == 1 else (0.3, 15000))
            ax.set_xticks(range(5), [f"{a}\n{f'{x:,.0f}' if x >= 100 else f'{x:.3g}'}" for a, x in zip(SHORT, v)], color=INK)
            ticks(ax, (0.01, 0.1, 1, 10, 100) if scale == 1 else (1, 10, 100, 1000, 10000))
            ax.grid(axis="x", visible=False)
    return fig


def phases():
    jobs = {"1 Fine grid": "20261224T182609Z", "2 Matched": "20261224T182704Z", "3 Reuse": "20261224T183028Z", "4 Stored map": "20261224T183644Z", "5 Direct": "20261224T184318Z"}
    groups = (("Build the matrix", ("assembly", "setup", "weights", "system"), BLUE), ("Solve", ("solve",), ORANGE), ("Fill the output grid", ("interpolation",), AQUA))
    fig, spec = page("For the direct solver, filling the output grid costs more than solving",
                     "Where the time of one solver query goes, for the chosen settings of the rerun. The output has 571,256 points at every step, so the last part\ncannot be avoided. The PINN has to do it too.",
                     "Source: phases_s in experiments/w1-rerun/*-sweep-classical/sweep.json, scaled to the time of one query. Step 1 is not shown: 3.3 s, nearly all of it is solving.", (13, 6.7), left=0.11, wspace=0.12)
    axes = panels(fig, spec, 1, 2, sharey=True)
    for ax, (t, name) in zip(axes, TARGETS):
        for i, step in enumerate(STEPS[1:]):
            chosen = [r for r in table(12) if r["campaign"] == "W1 rerun" and r["solver_step"] == step and f"{t:g}" in str(r["chosen_for"] or "").split() + [f"{r['chosen_for']:g}" if isinstance(r["chosen_for"], float) else ""]]
            c = raw(jobs[step], "sweep.json")["candidates"][int(chosen[-1]["candidate"])]
            total, left = sum(c["phases_s"].values()), 0
            ms = 1e3 * c["per_query"]["elapsed_s"]
            for label, keys, color in groups:
                v = ms * sum(c["phases_s"][k] for k in keys) / total
                ax.barh(i, v, left=left, height=0.5, color=color, ec="white", lw=1.5, label=label if not i else None)
                left += v
            ax.annotate(f"{ms:.3g} ms", (left, i), xytext=(6, 0), textcoords="offset points", va="center", fontsize=11, fontweight="bold")
        ax.set(title=f"{name} target", xlabel="Time per query (ms)")
        ax.set_yticks(range(4), STEPS[1:], color=INK, fontsize=11)
        ax.set_xlim(0, ax.get_xlim()[1] * 1.13)
        ax.grid(axis="y", visible=False)
    axes[0].invert_yaxis()
    axes[1].legend(loc="lower right")
    return fig


def pinn_settings():
    rows = [r for r in table(13) if r["query_mj"]]
    fig, spec = page("The PINN query was tuned too: compute few points, then fill the rest",
                     "Every PINN query setting that was timed. The network is evaluated on a small grid, and a smooth fill gives the other points.\nA ring marks the setting that was used. At 1% the CPU is the best device, at 0.1% the GPU is.",
                     "Source: table 13. Quick timings of the search, not the final trials.", (13, 7.2), wspace=0.2)
    axes = panels(fig, spec, 1, 2)
    for ax, (t, name), best in zip(axes, TARGETS, ("cpu", "cuda")):
        for device, color, label in (("cpu", CPU, "Network on the CPU"), ("cuda", GPU, "Network on the GPU")):
            r = pick(rows, target=t, device=device)
            ax.scatter([x["n_cells"] for x in r], [x["query_mj"] / 1e3 for x in r], s=80, color=color, ec="white", lw=1, label=label, zorder=3)
            if device == best:
                [c] = [x for x in r if x["chosen_for"]]
                ax.scatter(c["n_cells"], c["query_mj"] / 1e3, s=280, fc="none", ec=INK, lw=1.8, zorder=4)
                ax.annotate(f"used: {c['grid']}", (c["n_cells"], c["query_mj"] / 1e3), xytext=(0, -20), textcoords="offset points", ha="center", va="top", fontsize=10.5, fontweight="bold")
        ax.set(xscale="log", yscale="log", title=f"{name} target", xlabel="Points where the network is evaluated", ylabel="Energy per query (J)")
        lo, hi = ax.get_ylim()
        ax.set_ylim(lo / 1.7, hi)
        ax.set_xlim(ax.get_xlim()[0] / 1.15, ax.get_xlim()[1])
        ticks(ax, (0.03, 0.05, 0.1, 0.15) if t == 0.01 else (0.1, 0.2, 0.5, 1, 2))
        ax.set_xticks(sorted({x["n_cells"] for x in rows if x["target"] == t}))
        ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
        ax.xaxis.set_major_formatter("{x:,.0f}")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper right", bbox_to_anchor=(0.975, 0.985), ncol=2)
    return fig


def stability():
    fig, spec = page("The measurements are steady: most blocks are within 5% of the mean",
                     "Energy per query in every block, divided by the mean of that method. Each method was measured twice, and the second round ran in reverse order.\nEach dot is one block of about 10 seconds, the longest solver steps take more.",
                     "Source: table 15, rerun. The first round of a method is drawn left of its second round.", (13, 7.6), hspace=0.34)
    axes = panels(fig, spec, 2, 1, sharey=True)
    for ax, (t, name) in zip(axes, TARGETS):
        blocks, x, ticks = table(15), 0, []
        for label in ("PINN", *STEPS):
            ids = [r["run_id"] for r in trials(t)[label]]
            r = [b for b in blocks if b["run_id"] in ids]
            v = np.array([b["query_mj"] for b in r])
            k = np.arange(len(v))
            ax.plot(x + k, 100 * (v / v.mean() - 1), "o", ms=6, color=colour(label), mec="white", mew=0.6)
            ax.axvline(x + len(v) / 2 - 0.5, color=GRID, lw=1)
            ticks.append((x + len(v) / 2 - 0.5, label))
            x += len(v) + 5
        ax.axhline(0, color="#8a8a8a", lw=1)
        ax.set_xticks([a for a, _ in ticks], [b for _, b in ticks], color=INK)
        ax.set(title=f"{name} target", ylabel="Difference from mean (%)")
        ax.grid(axis="x", visible=False)
    return fig


def latency():
    fig, spec = page("Time of single queries: the PINN is fast at 0.1%, but the direct solver is faster",
                     "Spread of the time of single queries over all trials. Box: the middle half. Line in the box: median. Whiskers: 1% to 99% of the queries.",
                     "Source: query_s in experiments/w1-rerun/*/trials.json. Step 1 is not shown, it takes about 3,300 ms.", (13, 6.6), wspace=0.16)
    axes = panels(fig, spec, 1, 2)
    for ax, (t, name) in zip(axes, TARGETS):
        labels = ["PINN", *STEPS[1:]]
        for i, label in enumerate(labels):
            q = 1e3 * np.concatenate([b["query_s"] for r in trials(t)[label] for b in raw(r["run_id"], "trials.json")["blocks"]])
            a, b, c, d, e = np.percentile(q, (1, 25, 50, 75, 99))
            ax.vlines(i, a, e, color=colour(label), lw=2)
            ax.bar(i, d - b, bottom=b, width=0.5, color=colour(label), zorder=3)
            ax.hlines(c, i - 0.25, i + 0.25, color="white", lw=2.4, zorder=4)
            ax.annotate(f"{c:.3g}", (i + 0.28, c), xytext=(3, 0), textcoords="offset points", va="center", fontsize=10.5, fontweight="bold")
        ax.set(yscale="log", title=f"{name} target", ylabel="Time of one query (ms)", xlim=(-0.5, 4.7))
        ax.set_xticks(range(5), ["PINN", *SHORT[1:]], color=INK)
        ticks(ax, (0.6, 0.8, 1, 1.5, 2, 3) if t == 0.01 else (1, 2, 5, 10, 20, 50))
        ax.grid(axis="x", visible=False)
    return fig


def power():
    fig, spec = page("Most of the power during queries is there even when the computer is idle",
                     "Mean power during the query trials. The black mark is the idle power, measured just before each trial. So the energy of a query mostly\nfollows its time. Only the PINN at 0.1% works on the GPU: its power is more than two times higher, and the GPU also idles higher.",
                     "Source: table 15 (blocks) and idle_power_w in trials.json, rerun", (13, 6.7), wspace=0.08)
    axes = panels(fig, spec, 1, 2, sharey=True)
    for ax, (t, name) in zip(axes, TARGETS):
        blocks = table(15)
        for i, label in enumerate(("PINN", *STEPS)):
            runs = trials(t)[label]
            r = [b for b in blocks if b["run_id"] in [x["run_id"] for x in runs]]
            cpu, gpu = (np.mean([b[k] / b["query_ms"] for b in r]) for k in ("query_cpu_mj", "query_gpu_mj"))
            ax.bar(i, cpu, width=0.55, color=CPU, ec="white", lw=1.5, label=None if i else "CPU package")
            ax.bar(i, gpu, bottom=cpu, width=0.55, color=GPU, ec="white", lw=1.5, label=None if i else "GPU board")
            ax.annotate(f"{cpu + gpu:.0f} W", (i, cpu + gpu), xytext=(0, 5), textcoords="offset points", ha="center", fontsize=11, fontweight="bold")
            idle = np.mean([sum(raw(x["run_id"], "trials.json")["idle_power_w"][k] for k in ("package-0", "gpu-0")) for x in runs])
            ax.hlines(idle, i - 0.36, i + 0.36, color=INK, lw=2.4, zorder=5, label=None if i else "Idle power")
        ax.set(title=f"{name} target", xlim=(-0.5, 5.5), ylim=(0, 115))
        ax.set_xticks(range(6), ["PINN", *SHORT], color=INK)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("Mean power (W)")
    axes[0].legend(loc="upper right")
    return fig


def break_even_lines():
    fig, spec = page("The break-even picture: the PINN line crosses the solver line, or it never does",
                     "Total energy against the number of queries (setup plus queries). Blue: PINN, starts high because of the training. Orange: solver, starts near zero.\nSolid: inside the measured number of queries. Dashed: calculated further with the same cost per query.",
                     "Source: table 01, energy of both devices", (15, 8.4), hspace=0.42, wspace=0.28)
    axes = panels(fig, spec, 2, 5)
    for row, (t, name) in zip(axes, TARGETS):
        for ax, r in zip(row, pick(table(1), target=t, measure="energy_both_devices")):
            star = r["break_even_queries"]
            hi = 2 * star if star else 3 * r["pinn_setup_cost"] / r["pinn_cost_per_query"]
            n = np.linspace(0, hi, 50)
            scale = 1e3 if r["pinn_setup_cost"] + hi * r["pinn_cost_per_query"] < 1e6 else 1e6
            for setup, query, color in ((r["solver_setup_cost"], r["solver_cost_per_query"], STEP_COLOR[r["solver_step"]]), (r["pinn_setup_cost"], r["pinn_cost_per_query"], PINN)):
                y = (setup + n * query) / scale
                ax.plot(n, y, color=color, lw=2, ls=(0, (4, 2)))
                inside = n <= r["queries_measured"]
                ax.plot(n[inside], y[inside], color=color, lw=2.8)
            if star:
                y = (r["pinn_setup_cost"] + star * r["pinn_cost_per_query"]) / scale
                ax.plot(star, y, "o", ms=11, color=INK, mec="white", mew=1.5, zorder=5)
                verdict, bg = f"N* = {star:,.0f}" if star < 1e4 else f"N* = {round(star, -2 if star < 1e5 else -3):,.0f}", "#ddf1df"
            else:
                verdict, bg = ("cannot tell", "#fdf1d3") if r["outcome"] == "indistinguishable" else ("no break-even", "#fadfdf")
            ax.text(0.04, 0.95, verdict, transform=ax.transAxes, va="top", fontsize=11, fontweight="bold", bbox={"fc": bg, "ec": "none", "boxstyle": "round,pad=0.35"}, zorder=6)
            ax.set_title(f"{name}, {r['solver_step']}", fontsize=11.5)
            ax.set(xlim=(0, hi), ylim=(0, None))
            ax.set_ylabel("Total (kJ)" if scale == 1e3 else "Total (MJ)", labelpad=2)
            ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(3))
            ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: short(v) if v else "0"))
    for ax in axes[1]:
        ax.set_xlabel("Queries")
    return fig


def star_intervals():
    fig, spec = page("The stronger the solver, the later the break-even point, until there is none",
                     "Break-even number of queries N*. The thin mark through each dot is the 95% interval of the measurement, and it is small.\nFilled dot: inside the measured number of queries. Open dot: calculated beyond it.",
                     "Source: table 01. The intervals hold for this chip, this computer and these trained networks only.", (13, 7.8), left=0.13, wspace=0.08, bottom=0.18)
    axes = panels(fig, spec, 1, 2, sharey=True)
    kinds = (("energy_both_devices", BLUE, "Energy, both devices"), ("energy_own_devices", AQUA, "Energy, own devices"), ("time", VIOLET, "Time"))
    for ax, (t, name) in zip(axes, TARGETS):
        for k, (measure, color, label) in enumerate(kinds):
            for i, r in enumerate(pick(table(1), target=t, measure=measure)):
                y, star = i + 0.24 * (k - 1), r["break_even_queries"]
                if star:
                    ax.hlines(y, r["break_even_low"], r["break_even_high"], color=color, lw=3)
                    ax.plot(star, y, "o", ms=9, color=color if r["outcome"] == "crossing_measured" else "white", mec=color, mew=2, zorder=4)
                    ax.annotate(count(star), (star, y), xytext=(11, 0), textcoords="offset points", va="center", fontsize=10)
                else:
                    ax.text(4e6, y, "cannot tell" if r["outcome"] == "indistinguishable" else "never", fontsize=10, va="center", color="#9a6a00" if r["outcome"] == "indistinguishable" else "#a82728")
        for k, (_, color, label) in enumerate(kinds):
            ax.plot([], [], "o", ms=9, color=color, label=label)
        ax.set(xscale="log", xlim=(3, 5e7), title=f"{name} target", xlabel="Queries until break-even")
        ax.set_yticks(range(5), STEPS, color=INK, fontsize=11.5)
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: short(v)))
        ax.set_xticks((10, 1e3, 1e5, 1e7))
        ax.set_ylim(4.5, -0.5)
        for y in np.arange(0.5, 4):
            ax.axhline(y, color=GRID, lw=1)
        ax.grid(axis="y", visible=False)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", bbox_to_anchor=(0.55, 0.01), ncol=3)
    return fig


def cost_readings():
    names = (("attempts_only", "Training only"), ("headline", "Headline"), ("with_sweeps", "With settings search"), ("with_earlier_search", "With first-run search"))
    fig, spec = page("The answer depends on which training costs are counted",
                     "Break-even queries (energy, both devices) when more of the work is charged to the PINN. The headline counts the training attempts and the validation references. If the search of the first run is counted, the break-even\npoint moves far to the right. Against steps 4 and 5 there is no break-even point under any reading.",
                     "Source: table 02. With the solver search counted at 1%, step 2 has no point to show: its search cost more than the PINN setup, so the PINN is cheaper from the start. Step 3 at 1%: cannot tell.", (13, 7), left=0.17, wspace=0.08, bottom=0.2)
    axes = panels(fig, spec, 1, 2, sharey=True)
    for ax, (t, name) in zip(axes, TARGETS):
        rows = pick(table(2), campaign="W1 rerun", target=t, measure="energy_both_devices")
        for step in STEPS[:3]:
            pts = [(r["break_even_queries"], i) for i, (key, _) in enumerate(names) for r in pick(rows, solver_step=step, cost_reading=key) if r["break_even_queries"] and r["break_even_queries"] > 0]
            if pts:
                ax.plot(*zip(*pts), "o", ms=12, color=STEP_COLOR[step], mec="white", mew=1.2, label=step)
                for v, i in pts:
                    ax.annotate(count(v), (v, i), xytext=(0, 11), textcoords="offset points", ha="center", fontsize=10)
        ax.set(xscale="log", xlim=(3, 1e8), title=f"{name} target", xlabel="Queries until break-even", ylim=(3.5, -0.6))
        ax.set_xticks((10, 1e3, 1e5, 1e7))
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: short(v)))
        ax.set_yticks(range(4), [n for _, n in names], color=INK, fontsize=11)
    fig.legend(*axes[1].get_legend_handles_labels(), loc="lower center", bbox_to_anchor=(0.57, 0.01), ncol=3)
    return fig


def quick_check():
    rows = [r for r in table(16) if r["campaign"] == "W1 rerun"]
    fig, spec = page("The quick check predicts the query costs well, but not the training cost at 1%",
                     "Prediction of the quick check divided by the full measurement, for the rerun. 1 is a perfect prediction, and the green band is within a factor of two. At 1% the check took the full training\nlength of the recipe, and the real training stopped after 400 to 500 steps, so the setup cost was predicted about 30 times too high.",
                     "Source: table 16. The yes or no answer was right in every case where the check gave one and the measurement could decide.", (12.5, 6.9), left=0.2)
    ax = panels(fig, spec)
    kinds = (("predicted_over_measured_setup", "PINN setup cost", MAGENTA), ("predicted_over_measured_pinn_query", "PINN query cost", PINN), ("predicted_over_measured_solver_query", "Solver query cost", ORANGE))
    y, ticks = 0, []
    for t, name in TARGETS:
        for measure, m in (("energy_both_devices", "energy"), ("time", "time")):
            for k, (key, label, color) in enumerate(kinds):
                v = [r[key] for r in pick(rows, target=t, measure=measure)]
                ax.plot(v, [y + 0.22 * (k - 1)] * len(v), "o", ms=9, color=color, mec="white", mew=1, label=None if y else label)
            ticks.append(f"{name} target, {m}")
            y += 1
    ax.axvspan(0.5, 2, color="#eef8ef", zorder=0)
    ax.axvline(1, color=SOFT, lw=1.4)
    ax.set(xscale="log", xlim=(0.4, 60), xlabel="Predicted / measured")
    ax.set_xticks((0.5, 1, 2, 5, 10, 30), ("0.5", "1", "2", "5", "10", "30"))
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.set_yticks(range(y), ticks, color=INK, fontsize=11)
    ax.invert_yaxis()
    ax.legend(loc="lower right")
    return fig


def who_is_cheaper():
    fig, spec = page("Which method uses less energy for a given number of queries?",
                     "The colour shows the cheaper method, and the number says how many times cheaper it is (total energy, setup plus queries).\nAgainst the direct solver in the right columns, the solver stays cheaper for every number of queries.",
                     "Source: table 04, energy of both devices. Numbers beyond the measured queries are calculated with the same cost per query.", (13, 7.4), wspace=0.16, left=0.1, right=0.97)
    axes = panels(fig, spec, 1, 2)
    cmap = LinearSegmentedColormap.from_list("who", [(0, "#c0561a"), (0.5, "#fdeadd"), (0.5, "#e6f0fc"), (1, "#1757ac")])
    for ax, (t, name) in zip(axes, TARGETS):
        rows = pick(table(4), target=t, measure="energy_both_devices")
        counts = sorted({r["queries_asked"] for r in rows})
        v = np.array([[next(r["solver_total"] / r["pinn_total"] for r in rows if r["queries_asked"] == n and r["solver_step"] == s) for s in STEPS] for n in counts])
        ax.imshow(np.log10(v), cmap=cmap, vmin=-2, vmax=2, aspect="auto")
        for i, j in np.ndindex(v.shape):
            x = v[i, j]
            k = max(x, 1 / x)
            text = f"{f'{k:.2f}' if k < 1.095 else f'{k:.1f}' if k < 9.95 else f'{k:,.0f}' if k > 9950 else f'{k:,.0f}'}"
            ax.text(j, i, text, ha="center", va="center", fontsize=11, color="white" if abs(np.log10(x)) > 1.3 else INK)
        ax.set_xticks(range(5), SHORT, color=INK)
        ax.set_yticks(range(len(counts)), [f"{n:,.0f}" for n in counts], color=INK)
        ax.set_title(f"{name} target")
        ax.set_xticks(np.arange(-0.5, 5), minor=True)
        ax.set_yticks(np.arange(-0.5, len(counts)), minor=True)
        ax.grid(False)
        ax.grid(which="minor", color="white", lw=2)
        ax.tick_params(which="both", length=0)
        for s in ax.spines.values():
            s.set_visible(False)
    axes[0].set_ylabel("Number of queries")
    fig.legend([plt.Rectangle((0, 0), 1, 1, color=c) for c in ("#1757ac", "#c0561a")], ["PINN cheaper", "Solver cheaper"], loc="upper right", bbox_to_anchor=(0.975, 0.985), ncol=2)
    return fig


def first_run_vs_rerun():
    fig, spec = page("Both methods got much cheaper from the first run to the rerun",
                     "Time of one query. Rerun solver: the direct solver, step 5. In the first run a PINN query took 2.2 to 3.8 times as long as a solver query,\nin the rerun about 1.3 times.",
                     "Source: table 02. Time is shown because the energy of the first run drifted more than the limit allows, so it is not quoted.", (12.5, 6.7), wspace=0.22)
    axes = panels(fig, spec, 1, 2)
    for ax, (t, name) in zip(axes, TARGETS):
        [a] = pick(table(2), campaign="W1 first run", target=t, measure="time", cost_reading="headline")
        [b] = pick(table(2), campaign="W1 rerun", target=t, measure="time", cost_reading="headline", solver_step="5 Direct")
        for x, r in ((0, a), (1, b)):
            for dx, key, color, label in ((-0.2, "pinn_cost_per_query", PINN, "PINN"), (0.2, "solver_cost_per_query", ORANGE, "Solver")):
                ax.bar(x + dx, 1e3 * r[key], width=0.36, color=color, label=None if x else label)
                ax.annotate(f"{1e3 * r[key]:.3g} ms", (x + dx, 1e3 * r[key]), xytext=(0, 4), textcoords="offset points", ha="center", fontsize=11, fontweight="bold")
        ax.set_xticks((0, 1), ("First run", "Rerun, step 5"), color=INK, fontsize=11.5)
        ax.set(title=f"{name} target", ylabel="Time per query (ms)")
        ax.margins(y=0.12)
        ax.grid(axis="x", visible=False)
    axes[0].legend(loc="upper right")
    return fig


def scoreboard():
    fig, spec = page("PINN against the best solver, on one page",
                     "The strongest solver is the direct solver, step 5. Every cost and error is measured in the rerun. Green marks the better value of each pair. There is no break-even point in energy or in time.",
                     "Source: tables 01, 03 and 10. PINN errors are for the worst of three seeds. Setup of the PINN: mean training attempt plus validation references.", (13, 7.2), left=0.035, right=0.965, bottom=0.02, top=0.92)
    ax = panels(fig, spec)
    ax.set(xlim=(0, 10), ylim=(6.4, -0.9))
    ax.axis("off")
    cols = ((3.0, "PINN"), (4.6, "Direct solver"), (7.0, "PINN"), (8.6, "Direct solver"))
    for x, text in cols:
        ax.text(x, -0.1, text, fontsize=12.5, fontweight="bold", ha="center")
    for x, text in ((3.8, "1% target"), (7.8, "0.1% target")):
        ax.text(x, -0.65, text, fontsize=14, fontweight="bold", ha="center")
    data = {}
    for t, _ in TARGETS:
        [e] = pick(table(1), target=t, measure="energy_both_devices", solver_step="5 Direct")
        [s] = pick(table(1), target=t, measure="time", solver_step="5 Direct")
        g = pick(table(10), campaign="W1 rerun", target=t)
        worst = max(r["worst_error"] for r in g if r["method"] == "pinn"), next(r["worst_error"] for r in g if r["solver_step"] == "5 Direct")
        data[t] = [worst, (e["pinn_setup_cost"], e["solver_setup_cost"]), (s["pinn_setup_cost"], s["solver_setup_cost"]),
                   (e["pinn_cost_per_query"], e["solver_cost_per_query"]), (s["pinn_cost_per_query"], s["solver_cost_per_query"])]
    def joule(v):
        return f"{v / 1e3:.3g} kJ" if v >= 1e3 else f"{v:.3g} J" if v >= 1 else f"{1e3 * v:.3g} mJ"
    def second(v):
        return f"{v / 60:.3g} min" if v >= 60 else f"{v:.3g} s" if v >= 1 else f"{1e3 * v:.3g} ms"
    rows = (("Worst test error", lambda v: f"{100 * v:.3g}%"), ("Setup energy", joule), ("Setup time", second), ("Energy of one query", joule), ("Time of one query", second))
    for i, (label, fmt) in enumerate(rows):
        y = i + 0.55
        ax.axhline(y - 0.5, color=GRID, lw=1)
        ax.text(0.05, y, label, fontsize=12.5, va="center")
        for (t, _), (a, b) in zip(TARGETS, (cols[:2], cols[2:])):
            p, c = data[t][i]
            for (x, _), v, wins in ((a, p, p < c), (b, c, c < p)):
                ax.text(x, y, fmt(v), fontsize=14, va="center", ha="center", fontweight="bold" if wins else "normal",
                        bbox={"fc": "#ddf1df" if wins else "white", "ec": "none", "boxstyle": "round,pad=0.4"})
    ax.axhline(5.05, color=GRID, lw=1)
    ax.text(0.05, 5.65, "Break-even point", fontsize=12.5, va="center")
    for x in (3.8, 7.8):
        ax.text(x, 5.65, "none", fontsize=14, fontweight="bold", ha="center", va="center", bbox={"fc": "#fadfdf", "ec": "none", "boxstyle": "round,pad=0.4"})
    return fig


FIGURES = {
    "50-solver-verification": verification, "51-solver-settings-tried": settings_scatter, "52-cost-per-query-ladder": ladder,
    "53-solver-time-parts": phases, "54-pinn-query-settings-tried": pinn_settings, "55-measurement-stability": stability,
    "56-single-query-time": latency, "57-power-during-queries": power, "58-break-even-lines": break_even_lines,
    "59-break-even-points": star_intervals, "60-break-even-other-cost-readings": cost_readings, "61-quick-check-vs-measurement": quick_check,
    "62-who-is-cheaper": who_is_cheaper, "63-first-run-vs-rerun-query": first_run_vs_rerun, "64-pinn-vs-best-solver": scoreboard,
}
