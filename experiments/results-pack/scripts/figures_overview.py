"""Figures 01 to 08: the study, the chip and the data sets."""

import datetime as dt
import tomllib

import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

from style import *

PROBLEM = tomllib.loads((EXP.parent / "configs/w1-problem.toml").read_text())["problem"]


def research_overview():
    fig, _ = page("The entire research on one page",
                  "One question, two test problems and two full measurement runs. The lower part is the answer: break-even queries in energy (CPU and GPU) against five solver steps, from the weakest to the strongest. The PINN networks stay the same and only the solver changes.",
                  "Source: tables 01, 05, 10, 14, 17, 18", (13, 8.6))
    ax = fig.add_axes([0.03, 0.03, 0.94, 0.86])
    ax.set(xlim=(0, 101.5), ylim=(0, 60))
    ax.axis("off")

    def box(x, y, w, h, lines, face="white", edge="#c9c9c9"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.8", fc=face, ec=edge, lw=1.2))
        for text, dy, size, weight, color in lines:
            ax.text(x + w / 2, y + h * dy, text, fontsize=size, fontweight=weight, color=color, ha="center", va="center")

    def arrow(a, b):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=15, color="#8a8a8a", lw=1.6, shrinkA=0, shrinkB=0))

    log = table(17)
    box(18, 51, 64, 8, [("After how many queries does a PINN cost less than a solver?", 0.5, 14, "bold", INK)], "#eef5fd", "#b6d5f8")
    arrow((50, 51), (50, 46))
    for i, (camp, name, what) in enumerate((("W0 pilot", "W0 pilot", "simple chip"), ("W1 estimate", "Plan for W1", "cost estimate"),
                                            ("W1 first run", "W1 first run", "5 PINN recipes"), ("W1 rerun", "W1 rerun", "5 solver steps"))):
        x = 1 + 25 * i
        box(x, 32, 23, 14, [(name, 0.76, 13, "bold", INK), (what, 0.48, 11, "normal", SOFT), (f"{len(pick(log, campaign=camp))} runs", 0.22, 11, "normal", SOFT)])
        if i:
            arrow((x - 2, 39), (x, 39))
    arrow((50, 32), (50, 27))
    for j, name in enumerate(STEPS):
        ax.text(26.5 + 16.6 * j, 24.5, name, fontsize=12, fontweight="bold", ha="center", va="center")
    for i, (t, name) in enumerate(((0.01, "1% target"), (0.001, "0.1% target"))):
        y = 12.5 - 11 * i
        ax.text(1, y + 4.5, name, fontsize=12, fontweight="bold", va="center")
        for j, r in enumerate(pick(table(1), target=t, measure="energy_both_devices")):
            face = {"no_crossing": "#fbe3e3", "indistinguishable": "#fff3d6"}.get(r["outcome"], "#dff3e2")
            box(18.8 + 16.6 * j, y, 15.4, 9, [(answer(r), 0.5, 15, "bold", INK)], face, face)
    return fig


def answer(r):
    """The break-even number in three digits, or the outcome in one word."""
    return {"no_crossing": "never", "indistinguishable": "?"}.get(r["outcome"]) or f"{float(f'{r['break_even_queries']:.3g}'):,.0f}"


def answer_table():
    fig, _ = page("Break-even exists only against the weaker solvers",
                  "Number of queries after which the PINN has covered its training. Read each row from the weakest solver to the strongest. Dark green: inside the measured number of queries. Light green: calculated beyond it. ?: the two query costs are too close to call.",
                  "Source: table 01. Counted costs: training attempts and validation references. \"both devices\" also counts the idle GPU for the solver.", (13, 7.2))
    ax = fig.add_axes([0.03, 0.08, 0.94, 0.80])
    ax.set(xlim=(-1.75, 5), ylim=(6.6, -0.75))
    ax.axis("off")
    look = {"crossing_measured": ("#bfe8c5", "Measured"), "crossing_extrapolated": ("#e6f6e8", "Extrapolated"), "indistinguishable": ("#fff3d6", "Cannot tell"), "no_crossing": ("#fbe3e3", "No break-even")}
    names = {"energy_both_devices": "Energy, both devices", "energy_own_devices": "Energy, own devices", "time": "Time"}
    for j, s in enumerate(STEPS):
        ax.text(j + 0.5, -0.28, s, ha="center", fontsize=12.5, fontweight="bold")
    y = 0
    for t in (0.01, 0.001):
        for m, name in names.items():
            ax.text(-1.72, y + 0.5, f"{100 * t:g}% target", fontsize=12, fontweight="bold", va="center")
            ax.text(-1.02, y + 0.5, name, fontsize=10.5, color=SOFT, va="center")
            for j, s in enumerate(STEPS):
                [r] = pick(table(1), target=t, measure=m, solver_step=s)
                ax.add_patch(Rectangle((j + 0.03, y + 0.05), 0.94, 0.90, fc=look[r["outcome"]][0], ec="none"))
                ax.text(j + 0.5, y + 0.5, answer(r), ha="center", va="center", fontsize=16, fontweight="bold")
            y += 1
        y += 0.3
    ax.legend([Rectangle((0, 0), 1, 1, fc=c) for c, _ in look.values()], [n for _, n in look.values()], loc="upper right", bbox_to_anchor=(1, 0.0), ncol=4)
    return fig


def timeline():
    fig, spec = page("What ran, and when", "One bar per run. PINN training takes most of the time of the first run, and query trials most of the rerun.",
                     "Source: table 17. Gaps are waiting time and steps of a few seconds.", (13, 7), hspace=0.55, left=0.16, right=0.92)
    axes = panels(fig, spec, 2, 1)
    kinds = [("reference", "Reference solutions", "#9a9a9a"), ("sweep", "Search for settings", YELLOW), ("prediction", "Quick check", MAGENTA),
             ("tuning training", "PINN training", PINN), ("gate", "Accuracy gates", GREEN), ("trial", "Query trials", ORANGE)]
    for ax, camp in zip(axes, ("W1 first run", "W1 rerun")):
        rows = pick(table(17), campaign=camp)
        t0 = min(dt.datetime.fromisoformat(r["started_at_utc"]) for r in rows)
        for i, (key, name, color) in enumerate(kinds):
            for r in rows:
                if r["run_kind"] in key.split():
                    x = (dt.datetime.fromisoformat(r["started_at_utc"]) - t0).total_seconds() / 60
                    ax.barh(i, max(r["time_s"] / 60, 0.25), left=x, height=0.62, color=color, ec="white", lw=0.8)
            total = sum(r["time_s"] for r in rows if r["run_kind"] in key.split()) / 60
            ax.annotate(f"{total:.0f} min" if total >= 1 else f"{60 * total:.0f} s", (1.005, i), xycoords=("axes fraction", "data"), va="center", fontsize=10, color=SOFT)
        ax.set_yticks(range(len(kinds)), [k[1] for k in kinds], color=INK)
        ax.invert_yaxis()
        ax.grid(axis="y", visible=False)
        ax.set_title(f"{camp}, {t0:%d %B %Y}, start {t0:%H:%M} UTC")
        ax.set_xlabel("Minutes since the start")
    return fig


def study_energy():
    rows = table(18)
    fig, spec = page("PINN training used most of the electricity of the study",
                     "Energy of all runs by activity, CPU package and GPU board. This is the cost of the research, not the cost of using a method. All runs together used 1.68 MJ, or 0.47 kWh.",
                     "Source: table 18. The W0 reference, sweep and gates, and the W1 estimate reference, sweep and gates, have no GPU reading, so only their CPU energy is in the bar.", left=0.21)
    ax = panels(fig, spec)
    acts = sorted({r["activity"] for r in rows}, key=lambda a: -sum(r["total_kj"] for r in pick(rows, activity=a)))
    acts = [a for a in acts if sum(r["total_kj"] for r in pick(rows, activity=a)) > 0]
    left = np.zeros(len(acts))
    for camp, color in zip(("W0 pilot", "W1 estimate", "W1 first run", "W1 rerun"), (BLUE, ORANGE, AQUA, YELLOW)):
        v = np.array([sum(r["total_kj"] for r in pick(rows, activity=a, campaign=camp)) for a in acts])
        ax.barh(range(len(acts)), v, left=left, height=0.55, color=color, ec="white", lw=1.5, label=camp)
        left += v
    for i, v in enumerate(left):
        ax.annotate(f"{v:,.0f} kJ" if v >= 10 else f"{v:.1f} kJ", (v, i), xytext=(6, 0), textcoords="offset points", va="center", fontsize=10.5)
    ax.set_yticks(range(len(acts)), acts, color=INK)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Energy (kJ)")
    ax.set_xlim(0, left.max() * 1.1)
    ax.legend(loc="lower right")
    return fig


def chip_layout():
    fig, spec = page("The test chip W1: three layers and ten heat sources",
                     "All heat is made in a layer that is only 0.05 mm thick. The two cooling values h_top and h_bottom are the only inputs that change, from 333 to 1000 W/(m² K). Layers from the bottom: 0.10 mm with k = 20 W/(m K), 0.05 mm with k = 1, 0.40 mm with k = 1. The four sides are insulated.",
                     "Source: configs/w1-problem.toml (layout of DeepOHeat-v1, test power map 27). Overlapping sources add.", (13, 6.9), wspace=0.32)
    a, b = panels(fig, spec, 1, 2, width_ratios=[1, 1.15])
    n = 200
    xy = (np.arange(n) + 0.5) / n
    q = np.zeros((n, n))
    for x0, x1, y0, y1, *_, w in PROBLEM["sources"]:
        q += w * np.outer((xy > x0 * 1e3) & (xy < x1 * 1e3), (xy > y0 * 1e3) & (xy < y1 * 1e3))
    im = a.imshow(q.T / 1e9, origin="lower", extent=(0, 1, 0, 1), cmap=HEAT)
    for x0, x1, y0, y1, *_ in PROBLEM["sources"]:
        a.add_patch(Rectangle((x0 * 1e3, y0 * 1e3), (x1 - x0) * 1e3, (y1 - y0) * 1e3, fill=False, ec=INK, lw=0.9))
    a.grid(False)
    a.set(title="Heat layer from above", xlabel="x (mm)", ylabel="y (mm)")
    fig.colorbar(im, ax=a, fraction=0.046, pad=0.03).set_label("Heat source (W/mm³)")
    z = [1e3 * v for v in PROBLEM["layer_z_m"]]
    for (lo, hi), color, name in zip(zip(z, z[1:]), ("#dbe7f5", "#f6a062", "#eeeeea"),
                                     ("Bottom layer", "Heat layer", "Top layer")):
        b.add_patch(Rectangle((0, lo), 1, hi - lo, fc=color, ec="white", lw=2))
        b.text(0.5, (lo + hi) / 2, name, ha="center", va="center", fontsize=11)
    for y, text, d in ((0.55, "h_top", 1), (0, "h_bottom", -1)):
        for x in np.linspace(0.08, 0.92, 7):
            b.annotate("", (x, y + d * 0.07), (x, y), arrowprops={"arrowstyle": "-|>", "color": BLUE, "lw": 1.6})
        b.text(0.5, y + d * 0.095, text, ha="center", va="center", fontsize=11)
    b.set(title="Cut through the chip", xlim=(-0.08, 1.08), ylim=(-0.13, 0.68), xlabel="x (mm)", ylabel="z (mm)")
    b.grid(False)
    return fig


def chip_temperature():
    f = np.load(PACK / "data/fields.npz")
    top = f["top_view"]
    z = f["z_mm"][f["hot"][2]]
    rest = top - top.mean((1, 2), keepdims=True)
    fig, spec = page("Cooling changes how hot the chip gets, but hardly changes the pattern",
                     f"Solver answer in the heat layer (z = {z:.2f} mm) at the four corners of the cooling range (h_top / h_bottom in W/(m² K)). The hottest points are {", ".join(f"{p:.1f}" for p in f["peak_k"])} K. Upper row: temperature above ambient.\nLower row: the same maps minus their own mean. They look almost the same, so a stored solution is already a very good start for the solver.",
                     "Source: data/fields.npz, direct solver on 100 x 100 x 88 cells, drawn after the study.", (13, 8.6), wspace=0.10, hspace=0.26, right=0.90)
    axes = panels(fig, spec, 2, 4)
    big = abs(rest).max()
    for i, h in enumerate(f["corners"]):
        hot = axes[0, i].imshow(top[i].T, origin="lower", extent=(0, 1, 0, 1), cmap=HEAT, vmin=0, vmax=top.max())
        pattern = axes[1, i].imshow(rest[i].T, origin="lower", extent=(0, 1, 0, 1), cmap=DIVERGE, vmin=-big, vmax=big)
        axes[0, i].set_title(f"{h[0]:.0f} / {h[1]:.0f}", fontsize=11)
        axes[1, i].set_xlabel("x (mm)")
    for ax in axes.flat:
        ax.grid(False)
    for row in axes:
        row[0].set_ylabel("y (mm)")
        for ax in row[1:]:
            ax.set_yticklabels([])
    for im, y, text in ((hot, 0.53, "Above ambient (K)"), (pattern, 0.12, "Minus the mean (K)")):
        fig.colorbar(im, cax=fig.add_axes([0.915, y, 0.013, 0.28])).set_label(text)
    return fig


def peak_temperature():
    m = np.load(PACK / "data/cooling_maps.npz")
    fig, spec = page("Stronger cooling brings the hottest point from 21.9 K down to 8.8 K",
                     "Hottest point of the chip above ambient for every pair of cooling values. One query is one point of this map.",
                     "Source: data/cooling_maps.npz, direct solver on 100 x 100 x 88 cells, 11 x 11 pairs, drawn after the study.", (9.4, 8.2), left=0.11, right=0.86)
    ax = panels(fig, spec)
    c = ax.contourf(m["h"], m["h"], m["peak_k"].T, levels=np.arange(8, 23, 1), cmap=HEAT)
    lines = ax.contour(m["h"], m["h"], m["peak_k"].T, levels=np.arange(8, 23, 2), colors="white", linewidths=1)
    ax.clabel(lines, fmt="%d K", fontsize=10)
    ax.set(xlabel="Cooling of the top face h_top (W/(m² K))", ylabel="Cooling of the bottom face h_bottom (W/(m² K))")
    ax.grid(False)
    fig.colorbar(c, cax=fig.add_axes([0.885, 0.2, 0.02, 0.5])).set_label("Hottest point above ambient (K)")
    return fig


def data_sets():
    fig, spec = page("Training, validation and test data are kept apart",
                     "Each dot is one pair of cooling values. The network never sees a solved example: it is trained from the heat equation\non random points and random cooling pairs from the entire square. The validation pairs choose the recipe, stop the training and select the best network. The test pairs are used only at the accuracy gate, and the worst pair decides. The error is the relative L2 error of the temperature rise on 571,256 points.",
                     "Source: table 11 (test pairs), configs/w1-problem.toml and problems.parameter_sets (validation pairs).", (8.6, 8.4), bottom=0.13)
    ax = panels(fig, spec)
    gate = pick(table(11), run_id=table(11)[0]["run_id"])
    val = np.load(PACK / "data/validation_pairs.npy")
    ax.add_patch(Rectangle((333.33, 333.33), 666.67, 666.67, fc="#eef5fd", ec="#b6d5f8", lw=1.2, label="Training range"))
    ax.scatter(val[:, 0], val[:, 1], s=95, color=AQUA, ec="white", lw=1.6, label="Validation (12)", zorder=3)
    ax.scatter([r["h_top"] for r in gate], [r["h_bottom"] for r in gate], s=95, marker="D", color=ORANGE, ec="white", lw=1.6, label="Test (20)", zorder=3, clip_on=False)
    ax.set(xlabel="h_top (W/(m² K))", ylabel="h_bottom (W/(m² K))", xlim=(300, 1035), ylim=(300, 1035), aspect="equal")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3)
    return fig


FIGURES = {
    "01-research-overview": research_overview, "02-break-even-answer": answer_table, "03-timeline-of-runs": timeline,
    "04-study-energy": study_energy, "05-chip-layout": chip_layout, "06-chip-temperature-maps": chip_temperature,
    "07-hottest-point-vs-cooling": peak_temperature, "08-training-validation-test-data": data_sets,
}
