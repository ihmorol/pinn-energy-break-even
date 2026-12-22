"""Result figures and the W0 and W1 result tables for the LNCS paper, from the committed run records.

Costs and gate errors are read from experiments/records/. The W1 sweep values and the validation errors are only in
raw outputs on the pilot machine, so they are typed below from docs/research-plan.md Sec. 8, which states them.

Run from the repository root:
  uv run --isolated --no-project --python 3.13 --with "matplotlib==3.11.2" --with "numpy==2.5.3" \
    python paper/lncs/figures/src/make_results.py
It writes figures/{w0-setup-bound,w0-gates,w1-query,study-energy}.{pdf,png} and tables/{w0-pilot,w1-terms}.tex, and prints the
derived numbers that the text of Sections 5 and 6 uses.
"""

import json
import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

PAPER = Path(__file__).resolve().parents[2]
RECORDS = PAPER.parents[1] / "experiments" / "records"
MM = 1 / 25.4
WIDTH = 122 * MM  # LNCS text width
PINN, CLAS, GREY = "#0072B2", "#D55E00", "#555555"

R = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(RECORDS.glob("*.json"))}
# Verification runs carry no energy or error value used here; two early ones ran on a changed tree.
R = {i: r for i, r in R.items() if r["run_kind"] != "verification"}
if any(r["status"] != "completed" or r["working_tree_dirty"] for r in R.values()):
    raise ValueError("a record is not completed or was made on a changed tree")

# docs/research-plan.md Sec. 8: worst validation errors; W1 sweep picks (s and package J per query); where the 79.1 ms go.
VAL_PILOT, VAL_SPLIT = 0.0135, 1.34e-3
SWEEP = {1e-2: ("25 × 25 × 11", 0.0738, 4.57), 1e-3: ("25 × 25 × 22", 0.0791, 5.07)}
INTERPOLATION_S = 0.0697
W1_VAL_REFERENCES = (325.6, 20.94e3)  # s and package J of the 12 validation solves
STEP = {("CPU", 64): "20261212T153615Z", ("CPU", 32): "20261212T153648Z", ("GPU", 64): "20261212T153709Z",
        ("GPU", 32): "20261212T153738Z"}


def of(kind, workload=None, prefix=""):
    return [r for i, r in R.items() if r["run_kind"] == kind and i.startswith(prefix) and workload in (None, r["workload_id"])]


def joules(window):
    """Study boundary: CPU package plus GPU board. core lies inside the package and is never added."""
    return window["energy_j"]["package-0"] + window["energy_j"]["gpu-0"]


def config(r):
    return Path(r["config_path"]).stem


attempts = [r for r in of("training", "W0", "20261209") if "stepcost" not in config(r)]
split = {config(r)[-7:]: r for r in of("training", "W0", "20261212")}
if len(attempts) != 15 or set(split) != {"width64", "width32"}:
    raise ValueError(f"expected 15 pilot attempts and 2 split attempts, found {len(attempts)} and {set(split)}")
setup_j = np.array([joules(r["measurement"]["training"]) for r in attempts])
setup_s = np.array([r["measurement"]["training"]["elapsed_s"] for r in attempts])
[FINAL] = [i for i, r in enumerate(attempts)
           if config(r) == "w0-train-bc1000-points4000-width64" and r["training_seed"] == 0]


def classical(target):
    """Setup and per-query cost of the W0 classical trial at target, in J (package only for setup) and s."""
    [r] = [r for r in of("trial", "W0") if r["accuracy"]["target_relative_l2"] == target]
    blocks = r["measurement"]["query_blocks"]
    n = sum(b["query_count"] for b in blocks)
    s = r["measurement"]["setup"]
    return {"n": n, "S_J": joules(s), "S_s": s["elapsed_s"], "e_J": sum(map(joules, blocks)) / n,
            "e_s": sum(b["elapsed_s"] for b in blocks) / n}


C2 = classical(1e-2)


def bound(setup, unit):
    """Smallest N* any PINN with this setup cost could reach: (S_P - S_C) / e_C, the value at e_P = 0."""
    return (setup - C2[f"S_{unit}"]) / C2[f"e_{unit}"]


def clean(ax, *sides):
    for side in ("top", "right", *sides):
        ax.spines[side].set_visible(False)


def setup_bound():
    fig, (a, b) = plt.subplots(1, 2, figsize=(WIDTH, 58 * MM), layout="constrained", width_ratios=[1, 1.15])
    x, total = np.arange(1, 16), np.cumsum(setup_j) / 1e3
    own = setup_j / 1e3
    a.bar(x, total - own, width=0.75, color="#BFD9EA", label="Spent before")
    a.bar(x, own, bottom=total - own, width=0.75, color=PINN, label="This attempt")
    a.annotate(f"attempt {FINAL + 1}, sent to\nthe gate: {own[FINAL]:.1f} kJ", (FINAL + 1, total[FINAL]),
               xytext=(1, 79), fontsize=6.5, va="center", arrowprops=dict(arrowstyle="-", lw=0.6, color=GREY))
    a.text(15.4, total[-1] + 1.5, f"{total[-1]:.1f} kJ", ha="right", va="bottom", fontsize=6.5)
    a.set(xlabel="W0 training attempt, in run order", ylabel="Cumulative training energy (kJ)", xticks=[1, 5, 10, 15],
          ylim=(0, 95))
    a.set_title("(a) What the search cost", fontsize=7, loc="left")
    a.legend(loc="upper left", bbox_to_anchor=(0, 0.75), fontsize=6.5, frameon=False, handlelength=1.2)
    clean(a)

    n = np.logspace(3, 7.5, 200)
    b.axvspan(n[0], C2["n"], color="#999999", alpha=0.15, lw=0)
    b.text(C2["n"] * 0.9, 13, "measured\nqueries", fontsize=6.5, ha="right", va="bottom", color=GREY)
    b.plot(n, C2["S_J"] + n * C2["e_J"], color=CLAS, lw=1.3)
    b.text(1.7e5, 1.25e3, "Classical solver,\n$S_C + N e_C$", fontsize=6.5, va="center")
    for s, label, style in ((setup_j[FINAL], "Final attempt only", "--"), (setup_j.sum(), "All 15 attempts", "-")):
        b.axhline(s, color=PINN, lw=1.2, ls=style)
        b.text(1.15e3, s * 0.88, f"{label}, {s / 1e3:.1f} kJ", fontsize=6.5, va="top")
        k = bound(s, "J")
        b.plot(k, s, "o", ms=4.5, color=PINN, mec="white", mew=0.7, zorder=4)
        b.annotate(f"{k / 1e6:.2f} million" if k < 1e6 else f"{k / 1e6:.1f} million", (k, s), xytext=(-4, 4),
                   textcoords="offset points", ha="right", fontsize=6.5)
    b.set(xscale="log", yscale="log", xlabel="Queries $N$", ylabel="Cumulative energy (J)", xlim=(n[0], n[-1]),
          ylim=(1e1, 4e5))
    b.set_title("(b) Crossing if PINN queries were free", fontsize=7, loc="left")
    clean(b)
    return fig


def gate_notes(prefix):
    [r] = [r for i, r in R.items() if i.startswith(prefix) and r["run_kind"] == "gate"]
    worst, mean = re.search(r"worst error (\S+), mean (\S+) over 20", r["notes"]).groups()
    return float(worst), float(mean)


def gates():
    rows = [("Classical, 22 cells", "20261209T184622Z", CLAS, None), ("Classical, 44 cells", "20261209T184625Z", CLAS, None),
            ("PINN, pilot recipe", "20261209T184632Z", PINN, VAL_PILOT),
            ("PINN, split network (later check)", "20261212T142737Z", PINN, VAL_SPLIT)]
    fig, ax = plt.subplots(figsize=(WIDTH, 44 * MM), layout="constrained")
    for y, (_, run, color, val) in enumerate(rows):
        worst, mean = gate_notes(run)
        ax.plot([mean, worst], [y, y], color=color, lw=1.4, zorder=2)
        ax.plot(mean, y, "o", ms=4.5, mfc="white", mec=color, mew=1.1, zorder=3)
        ax.plot(worst, y, "o", ms=5, color=color, zorder=3)
        if val:
            ax.plot(val, y - 0.27, "s", ms=3.6, mfc="white", mec="black", mew=0.8, zorder=3)
        mantissa, exponent = f"{worst:.2e}".split("e")
        ax.text(worst * 1.13, y, f"{mantissa} × $10^{{{int(exponent)}}}$", va="center", fontsize=6.5,
                bbox=dict(fc="white", ec="none", pad=0.6), zorder=2)
    for t, name in ((1e-2, "$10^{-2}$"), (1e-3, "$10^{-3}$")):
        ax.axvline(t, color=GREY, lw=0.7, ls="--", zorder=1)
        ax.text(t, -0.72, f"target {name}", ha="center", fontsize=6.5, color=GREY)
    ax.set(xscale="log", xlim=(2e-4, 1.1e-1), ylim=(3.5, -0.65), xlabel="Relative L2 error")
    ax.set_yticks(range(4), [r[0] for r in rows])
    ax.tick_params(axis="y", length=0)
    clean(ax, "left")
    mark = dict(ls="", color=GREY)
    fig.legend(handles=[plt.Line2D([], [], marker="o", ms=4.5, mfc="white", label="Mean of 20 held-out sets", **mark),
                        plt.Line2D([], [], marker="o", ms=5, label="Worst held-out set (decides the gate)", **mark),
                        plt.Line2D([], [], marker="s", ms=3.6, mfc="white", mec="black", ls="",
                                   label="Worst validation set")],
               loc="outside lower center", ncol=3, fontsize=6.5, frameon=False, handletextpad=0.2, columnspacing=1.2)
    return fig


def step_costs():
    """Per device and width: s and J per validation query (upper estimate) and per Adam step."""
    out = {}
    for key, prefix in STEP.items():
        [r] = [r for i, r in R.items() if i.startswith(prefix)]
        v, adam = r["phases"]["validation"], r["phases"]["adam"]
        out[key] = {"q_s": v["elapsed_s"] / 12, "q_J": joules(v) / 12, "step_s": adam["elapsed_s"] / 200,
                    "step_J": joules(adam) / 200}
    return out


STEPS = step_costs()
# Idle GPU board power of the two CPU step-cost runs, W; the sweep did not meter the GPU.
IDLE_GPU_W = np.mean([r["measurement"]["training"]["energy_j"]["gpu-0"] / r["measurement"]["training"]["elapsed_s"]
                      for i, r in R.items() if i[:16] in (STEP["CPU", 64], STEP["CPU", 32])])


def w1_query():
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 56 * MM), layout="constrained", sharey=True)
    names = ["Classical, $10^{-2}$ grid", "Classical, $10^{-3}$ grid"] + [f"PINN, {d}, width {w}" for d, w in STEPS]
    est = dict(facecolor="white", edgecolor=CLAS, hatch="/////", lw=0.8, height=0.62)
    for y, (_, s, j) in enumerate(SWEEP.values()):
        idle = s * IDLE_GPU_W
        axes[0].barh(y, j, color=CLAS, height=0.62)
        axes[0].barh(y, idle, left=j, **est)
        axes[0].text(j + idle + 0.5, y, f"{j + idle:.1f}", va="center", fontsize=6.5)
        axes[1].barh(y, s * 1e3, color=CLAS, height=0.62)
        axes[1].text(s * 1e3 + 5, y, f"{s * 1e3:.0f}", va="center", fontsize=6.5)
    axes[1].barh(1, INTERPOLATION_S * 1e3, color="#F3C39C", height=0.62)
    for y, c in enumerate(STEPS.values(), start=2):
        for ax, v, gap in ((axes[0], c["q_J"], 0.5), (axes[1], c["q_s"] * 1e3, 5)):
            ax.barh(y, v, color=PINN, height=0.62)
            ax.text(v + gap, y, f"{v:.1f}" if ax is axes[0] else f"{v:.0f}", va="center", fontsize=6.5)
    axes[0].set(xlabel="Energy per query (J)", xlim=(0, 31))
    axes[1].set(xlabel="Time per query (ms)", xlim=(0, 295))
    axes[0].set_yticks(range(6), names)
    axes[0].set_ylim(5.6, -0.6)
    for ax, title in zip(axes, ("(a) Energy", "(b) Time"), strict=True):
        ax.set_title(title, fontsize=7, loc="left")
        ax.tick_params(axis="y", length=0)
        clean(ax, "left")
    patch = plt.Rectangle
    fig.legend(handles=[patch((0, 0), 1, 1, color=CLAS, label="Classical, provisional sweep"),
                        patch((0, 0), 1, 1, fc="white", ec=CLAS, hatch="/////", label="Idle GPU board, estimated"),
                        patch((0, 0), 1, 1, color="#F3C39C", label="Part spent on interpolation to $G$"),
                        patch((0, 0), 1, 1, color=PINN, label="PINN, upper estimate from a validation window")],
               loc="outside lower center", ncol=2, fontsize=6.5, frameon=False)
    return fig


def study_energy():
    """Package and GPU board energy of every run window, by activity; None marks a GPU that was not metered."""
    groups = {"W1 classical sweep": of("sweep", "W1"), "W0 pilot training (15 attempts)": attempts,
              "W1 reference solves": of("reference", "W1"), "W0 split-network check (2 attempts)": list(split.values()),
              "Step-cost and timing runs": [r for r in of("training") if "stepcost" in config(r)],
              "W0 classical trials": of("trial")}
    used = {r["run_id"] for g in groups.values() for r in g}
    groups["Counter check, W0 sweep, gates, other"] = [r for i, r in R.items()
                                                       if i not in used and r["measurement"]["run"]["energy_j"]]
    rows = []
    for name, runs in groups.items():
        e = [r["measurement"]["run"]["energy_j"] for r in runs]
        rows.append((name, sum(x["package-0"] for x in e) / 1e3, sum(x.get("gpu-0", 0) for x in e) / 1e3))
    fig, ax = plt.subplots(figsize=(WIDTH, 48 * MM), layout="constrained")
    for y, (_, pkg, gpu) in enumerate(rows):
        ax.barh(y, pkg, color=GREY, height=0.62)
        ax.barh(y, gpu, left=pkg, color="#BBBBBB", height=0.62)
        ax.text(pkg + gpu + 1, y, f"{pkg + gpu:.1f}", va="center", fontsize=6.5)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.set(xlabel="Metered energy of the run windows (kJ)", ylim=(len(rows) - 0.4, -0.6), xlim=(0, 98))
    ax.tick_params(axis="y", length=0)
    clean(ax, "left")
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=GREY, label="CPU package"),
                       plt.Rectangle((0, 0), 1, 1, color="#BBBBBB", label="GPU board")],
              loc="lower right", fontsize=6.5, frameon=False)
    print("study energy, kJ:", {n: (round(p, 2), round(g, 2)) for n, p, g in rows},
          "total", round(sum(p + g for _, p, g in rows), 1))
    return fig


def latex_table(name, source, caption, columns, head, rows, note=()):
    text = "\n".join([
        f"% Made by figures/src/make_results.py from {source}; do not edit.", "\\begin{table}[!tb]",
        f"\\caption{{{caption}}}\\label{{tab:{name}}}", "\\centering", "\\footnotesize", "\\setlength{\\tabcolsep}{4pt}",
        "\\renewcommand{\\arraystretch}{1.15}", f"\\begin{{tabularx}}{{\\textwidth}}{{@{{}}{columns}@{{}}}}", "\\toprule",
        *head, "\\midrule", *rows, "\\bottomrule", *note, "\\end{tabularx}", "\\end{table}", ""])
    (PAPER / "tables" / f"{name}.tex").write_text(text, encoding="utf-8", newline="\n")


def tables():
    def sci(x):
        mantissa, exponent = f"{x:.2e}".split("e")
        return f"${mantissa}\\times10^{{{int(exponent)}}}$"

    rows = []
    for name, run, target, result in (
            ("Classical, 22 cells", "20261209T184622Z", 1e-2, "Passed $10^{-2}$"),
            ("Classical, 44 cells", "20261209T184625Z", 1e-3, "Passed $10^{-3}$"),
            ("PINN, pilot", "20261209T184632Z", None, "Missed both"),
            ("PINN, split (later)", "20261212T142737Z", None, "Passed $10^{-2}$ only")):
        c = classical(target) if target else None
        cost = f"{c['e_s'] * 1e3:.3f} & {c['e_J'] * 1e3:.1f}" if c else "-- & --"
        rows.append(f"{name} & {' & '.join(map(sci, gate_notes(run)))} & {result} & {cost} \\\\")
    latex_table("w0-pilot", "the W0 gate and trial records", "W0 accuracy and query cost.", "Llllrr",
                ["Model & Worst error & Mean error & Gate & Time (ms) & Energy (mJ) \\\\"], rows)

    rows = [f"Classical, target $10^{{{round(np.log10(t))}}}$ & {s * 1e3:.0f} & {j:.1f}$^{{*}}$ & -- & -- \\\\"
            for t, (_, s, j) in SWEEP.items()]
    rows += [f"PINN, {d}, width {w} & {c['q_s'] * 1e3:.0f} & {c['q_J']:.1f} & {c['step_s'] * 1e3:.0f} & {c['step_J']:.1f} \\\\"
             for (d, w), c in STEPS.items()]
    latex_table("w1-terms", "the W1 step-cost records and docs/research-plan.md Sec. 8", "Early W1 cost estimates.", "Lrrrr",
                [" & \\multicolumn{2}{c}{One query} & \\multicolumn{2}{c}{One Adam step} \\\\",
                 "\\cmidrule(lr){2-3}\\cmidrule(l){4-5}", "Method & Time (ms) & Energy (J) & Time (ms) & Energy (J) \\\\"],
                rows, ["\\multicolumn{5}{@{}l}{$^{*}$ CPU package only.}"])


if __name__ == "__main__":
    plt.rcParams.update({"font.family": "Arial", "font.size": 7, "axes.labelsize": 7, "xtick.labelsize": 7,
                         "ytick.labelsize": 7, "mathtext.fontset": "custom", "mathtext.rm": "Arial",
                         "mathtext.it": "Arial:italic", "axes.linewidth": 0.6, "hatch.linewidth": 0.5, "pdf.fonttype": 42})
    for name, make in (("w0-setup-bound", setup_bound), ("w0-gates", gates), ("w1-query", w1_query),
                       ("study-energy", study_energy)):
        fig = make()
        for ext in ("pdf", "png"):
            fig.savefig(PAPER / "figures" / f"{name}.{ext}", dpi=300, metadata={"CreationDate": None} if ext == "pdf" else None)
        plt.close(fig)
    tables()

    print(f"W0 setup: all {setup_j.sum():.1f} J, {setup_s.sum():.1f} s; final {setup_j[FINAL]:.1f} J, {setup_s[FINAL]:.1f} s; "
          f"ratio {setup_j.sum() / setup_j[FINAL]:.2f} in J, {setup_s.sum() / setup_s[FINAL]:.2f} in s")
    print("W0 classical at 1e-2:", C2)
    for name, j, s in (("all", setup_j.sum(), setup_s.sum()), ("final", setup_j[FINAL], setup_s[FINAL])):
        print(f"smallest N*, {name}: {bound(j, 'J'):.4g} in J, {bound(s, 's'):.4g} in s")
    w64 = split["width64"]["measurement"]["training"]
    print(f"split w64: {joules(w64):.0f} J, {w64['elapsed_s']:.1f} s, smallest N* {bound(w64['elapsed_s'], 's'):.4g} in s")
    v = attempts[FINAL]["phases"]["validation"]
    print(f"picked W0 PINN validation window: {v['elapsed_s'] / 8 * 1e3:.3f} ms per query")
    print(f"idle GPU {IDLE_GPU_W:.1f} W; W1 classical boundary J:", [round(j + s * IDLE_GPU_W, 2) for _, s, j in SWEEP.values()])
    print("W1 PINN:", {k: {a: round(b, 4) for a, b in c.items()} for k, c in STEPS.items()})
