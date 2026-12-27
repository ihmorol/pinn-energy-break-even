"""The W1 numbers and figures of the paper, from the committed run records. No number is typed by hand.

Run from the repository root, again after the records of the W1 rerun are in experiments/w1-rerun/:
  uv run --isolated --no-project --python 3.13 --with "matplotlib==3.11.2" --with "numpy==2.5.3" \\
    python paper/lncs/figures/src/make_w1.py
It writes w1-values.tex (\\val{key} in the text and tables), once the rerun exists,
figures/w1-training.{pdf,png} and figures/w1-ladder.{pdf,png}. It prints every value.

Keys: <unit>-<target>-<solver>-<what>. Units: s (ms per query, s for setup), J (devices that a method uses) and B (CPU
package plus GPU board for both methods). Targets: 1 and 0.1 percent. what: ec, ep, sp, sc, n.
"""

import argparse
import csv
import json
import re
import tomllib
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

PAPER = Path(__file__).resolve().parents[2]
WIDTH = 122 / 25.4  # LNCS text width in inches
PINN, CLAS, GREY = "#0072B2", "#D55E00", "#555555"
PERCENT = {0.01: "1", 0.001: "0.1"}
STEPS = ("fine", "matched", "solver", "stored", "transform")
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "DejaVu Sans"], "font.size": 7.5,
                     "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})


def number(x, digits=3):
    """x with the given significant digits and LaTeX thousands separators, never in exponent form."""
    text = f"{float(f'{x:.{digits}g}'):,.{max(0, digits - 1 - int(f'{x:e}'.split('e')[1]))}f}"
    return text.replace(",", "{,}")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def own(energy, counters):
    return sum(energy[c] for c in counters)


def n_text(cell):
    """The break-even point of one analysis cell as the paper prints it."""
    words = {None: "no valid result", "no_crossing": "never", "indistinguishable": "cannot tell",
             "cheaper_from_start": "from the start", "cheaper_at_first": "only at first"}
    if cell.get("outcome") in words:
        return words[cell.get("outcome")]
    return number(cell["n_star"], 2)


def first_run(root, values):
    """Values of the first run, from its two analyses and the CPU package energy of its solver trials."""
    for path in sorted((root / "experiments/w1-run").glob("*-analyze/analysis.json")):
        analysis = read(path)
        [cell] = analysis["cells"]
        t = PERCENT[cell["target"]]
        for unit, key, per_query, setup in (("s", "s", 1e3, 1), ("J", "B", 1, 1e-3)):
            c = cell[unit]
            values |= {f"first-{key}-{t}-ep": number(c["e_p"] * per_query), f"first-{key}-{t}-ec": number(c["e_c"] * per_query),
                       f"first-{key}-{t}-sp": number(c["s_p"] * setup, 4 if key == "s" else 3),
                       f"first-{key}-{t}-sc": number(c["s_c"] * setup, 2)}
        trials = [read(root / f"experiments/records/{i}.json") for i in analysis["records"] if "trial-classical" in i]
        blocks = [b for r in trials for b in r["measurement"]["query_blocks"]]
        queries = sum(b["query_count"] for b in blocks)
        values[f"first-J-{t}-ec"] = number(sum(b["energy_j"]["package-0"] for b in blocks) / queries)
        # The PINN trains and answers with both devices, so its two energy values are the same.
        values[f"first-J-{t}-ep"], values[f"first-J-{t}-sp"] = values[f"first-B-{t}-ep"], values[f"first-B-{t}-sp"]
        setup = sum(r["measurement"]["setup"]["energy_j"]["package-0"] for r in trials) / len(trials)
        values[f"first-J-{t}-sc"] = number(setup / 1e3, 2)
        values[f"first-s-{t}-bound"] = number((cell["s"]["s_p"] - cell["s"]["s_c"]) / cell["s"]["e_c"])


def training_figure(root, folder, out):
    """Validation error during the six trainings of the final run, one line per seed."""
    fig, ax = plt.subplots(figsize=(WIDTH, 2.2))
    styles, seen = {"0.01": (PINN, "Networks for the 1% target"), "0.001": (CLAS, "Networks for the 0.1% target")}, set()
    for path in sorted((root / folder).glob("*-train-pinn-seed-*/checks.json")):
        target = re.search(r"(?:tune|train)-(0\.0+1)-", read(root / f"experiments/records/{path.parent.name}.json")["config_path"])[1]
        checks = [c for c in read(path) if c["phase"] == "adam" and c["step"]]
        color, label = styles[target]
        ax.plot([c["step"] for c in checks], [100 * c["val_error"] for c in checks], color=color, lw=1,
                marker="o" if target == "0.01" else None, ms=3, label=None if target in seen else label)
        seen.add(target)
    for target in (1, 0.1):
        ax.axhline(target, color="black", lw=0.8, ls=":")
        ax.text(31500, target, f"{target:g}% target", va="center", fontsize=7)
    ax.set(xscale="log", yscale="log", xlabel="Training steps", ylabel="Worst validation error (%)", xlim=(90, 30500))
    ax.set_xticks([100, 300, 1000, 3000, 10000, 30000], ["100", "300", "1,000", "3,000", "10,000", "30,000"])
    ax.set_yticks([0.1, 1], ["0.1", "1"])
    ax.minorticks_off()
    ax.legend(frameon=False, fontsize=7, ncols=2, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    save(fig, out / "w1-training")


def rerun(root, folder, values, out):
    """Values and the ladder figure of the rerun; False while its analyses do not exist."""
    paths = sorted((root / folder).glob("*-analyze/analysis.json"))
    if not paths:
        return False
    records, points, judged, unclear, errors = root / "experiments/records", {}, [], [], {}
    for path in paths:
        analysis = read(path)
        config = tomllib.loads((root / read(records / f"{path.parent.name}.json")["config_path"]).read_text(encoding="utf-8"))
        [cell] = analysis["cells"]
        target, solver = re.search(r"-analyze-([\d.]+)-([a-z]+)-", read(records / f"{path.parent.name}.json")["config_path"]).groups()
        t, units = PERCENT[float(target)], config["analysis"]["read_units"]
        if "gate_missed" in cell:
            for key in "sJB":
                values[f"{key}-{t}-{solver}-n"] = "target missed"
            continue
        gates = [read(records / f"{i}.json") for i in analysis["records"] if "gate" in i]
        for gate in gates:
            setting = tomllib.loads((root / gate["config_path"]).read_text(encoding="utf-8"))
            cells = setting["classical"]["n_cells"] if gate["method"] == "classical" else setting["pinn"].get("query_cells")
            name = solver if gate["method"] == "classical" else "pinn"
            values.setdefault(f"cells-{t}-{name}", f"{cells[0] * cells[1] * cells[2]:,}".replace(",", "{,}"))
            # The worst error over the 20 held-out pairs, in percent. The PINN has one value per seed.
            worst = 100 * float(re.search(r"worst error (\S+),", gate["notes"])[1])
            errors.setdefault((t, name), []).append(worst)
            if gate["method"] == "classical":
                c = setting["classical"]
                how = {"lu": "LU", "cg_lu": "CG, kept LU", "transform": "Direct",
                       "cg_amg": "CG, new AMG" if c.get("amg_reuse") == "per_query" else "CG, kept AMG"}[c["method"]]
                values.setdefault(f"how-{t}-{name}", how)
        for unit, key, block in (("s", "s", cell), ("J", "J", cell["active_devices"]), ("J", "B", cell)):
            if unit not in units:
                continue
            c, scale = block[unit], 1e3 if unit == "s" else 1
            values |= {f"{key}-{t}-{solver}-ec": number(c["e_c"] * scale), f"{key}-{t}-{solver}-n": n_text(c)}
            if key == "J":
                # Every seed charged in full, not the mean attempt over the pass rate as in S_P.
                seeds = sum("gate-pinn" in i for i in analysis["records"])
                full = c["s_p"] + (seeds - 1 / c["p_pass"]) * (c["s_p"] - cell["J"]["t_tune"]) * c["p_pass"]
                values[f"J-{t}-{solver}-n-seeds"] = (number((full - c["s_c"]) / (c["e_c"] - c["e_p"]), 2)
                                                     if c["outcome"].startswith("crossing") else n_text(c))
                # Own devices with less or more of the training counted; the parts of S_P come from the whole boundary.
                for part, name in (("attempts_only", "attempts"), ("with_earlier_search", "earlier")):
                    s_p = c["s_p"] + cell[part]["J"]["s_p"] - cell["J"]["s_p"]
                    values[f"J-{t}-{solver}-n-{name}"] = (number((s_p - c["s_c"]) / (c["e_c"] - c["e_p"]), 2)
                                                          if c["outcome"].startswith("crossing") else n_text(c))
            if solver == STEPS[-1]:
                # The fewest queries that could cover the setup cost, if the PINN answered for free.
                values[f"{key}-{t}-bound"] = number((c["s_p"] - c["s_c"]) / c["e_c"], 2)
                values |= {f"{key}-{t}-ep": number(c["e_p"] * scale), f"{key}-{t}-sp": number(c["s_p"] / (1 if unit == "s" else 1e3))}
            if key != "B":
                points[key, t, solver] = c if c.get("outcome", "").startswith("crossing") else None
                if c.get("outcome") == "indistinguishable":
                    unclear.append((key, t, STEPS.index(solver) + 1))
            if key == "B":
                for part, name in (("attempts_only", "attempts"), ("with_earlier_search", "earlier"), ("with_sweeps", "sweeps")):
                    values[f"B-{t}-{solver}-n-{name}"] = n_text(cell[part]["J"])
                # With the search for the cheapest query settings of both methods in the setup costs.
                swept = cell["with_sweeps"]["J"]
                values |= {f"sweeps-{t}-sp": number(swept["s_p"] / 1e3), f"sweeps-{t}-{solver}-sc": number(swept["s_c"] / 1e3)}
                if swept["outcome"] == "cheaper_at_first":
                    values[f"sweeps-{t}-{solver}-until"] = number(swept["reverse_crossing"], 2)
        for unit in units:
            check = cell.get("prediction_check", {}).get(unit)
            if check and cell[unit].get("outcome") not in (None, "indistinguishable"):
                yes = cell[unit]["outcome"] not in ("no_crossing", "cheaper_at_first")
                # The check may also say that the two query costs are too close to call, which is no answer.
                said = {"crossing": True, "no_crossing": False}.get(check["predicted_outcome"])
                judged.append((None if said is None else yes == said, check["ratio"], check["correct"], t))
                values[f"check-{t}-sp"] = number(cell["prediction_check"]["J"]["parts"]["s_p"], 2)
    for (t, name), worst in errors.items():
        values[f"err-{t}-{name}"] = number(max(worst) if name == "pinn" else worst[0], 2)
        values[f"err-{t}-{name}-low"] = number(min(worst), 2)
    # The PINN query on each device, from the search for query settings (validation pairs, not the trials).
    for path in sorted((root / folder).glob("*-sweep-pinn/sweep.json")):
        sweep = read(path)
        for target, chosen in sweep["chosen"].items():
            ms = sweep["candidates"][chosen["by_runtime"]]["per_query"]["elapsed_s"] * 1e3
            values[f"device-{PERCENT[float(target)]}-{sweep['device']}"] = number(ms)
    ratios = [ratio for _, ratio, *_ in judged if ratio]
    answers = [right for right, *_ in judged if right is not None]
    # The full rule of the plan: the same answer and, where both say yes, within a factor of 2.
    values["check-full"] = str(sum(correct is True for *_, correct, _ in judged))
    for t in PERCENT.values():
        if per_target := [ratio for _, ratio, _, of in judged if ratio and of == t]:
            values |= {f"check-{t}-low": number(min(per_target), 2), f"check-{t}-high": number(max(per_target), 2)}
    with open(root / folder / "runs.csv", encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    joules = sum(float(row[c] or 0) for row in rows for c in ("package-0_j", "gpu-0_j"))
    values |= {"rerun-steps": str(len(rows)), "rerun-kj": number(joules / 1e3),
               "rerun-hours": number(sum(float(row["elapsed_s"] or 0) for row in rows) / 3600, 2)}
    for t, target in (("1", "0.01"), ("0.1", "0.001")):
        # The check against all five steps with the PINN on both devices, and the three trainings that it comes before.
        for name, kinds in (("check", ("prediction",)), ("train", ("tuning", "training"))):
            used = [row for row in rows if row["kind"] in kinds and f"-{target}-" in row["step"]]
            joules = sum(float(row[c]) for row in used for c in ("package-0_j", "gpu-0_j"))
            values[f"cost-{t}-{name}"] = number(joules / 1e3)
    for row in rows:
        if row["kind"] in ("tuning", "training"):
            record = read(records / f"{row['run_id']}.json")
            if record["training"]["stop_reason"] != "target_met":
                continue
            t = PERCENT[float(record["accuracy"]["target_relative_l2"])]
            last = max(c["step"] for c in read(root / folder / row["run_id"] / "checks.json"))
            values[f"steps-{t}-max"] = max(last, values.get(f"steps-{t}-max", 0))
    values |= {k: f"{v:,}".replace(",", "{,}") for k, v in values.items() if isinstance(v, int)}
    values |= {"check-right": str(sum(answers)), "check-all": str(len(answers)), "check-open": str(len(judged) - len(answers))}
    if ratios:
        values |= {"check-low": number(min(ratios), 2), "check-high": number(max(ratios), 2)}
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 2.5), sharey=True)
    top = 10 ** (len(str(int(max((c["hi"] for c in points.values() if c), default=1000)))) + 1)
    for ax, key, title in zip(axes, "Js", ("Energy, own devices", "Time")):
        for t, color, marker in (("1", PINN, "o"), ("0.1", CLAS, "s")):
            cells = [points.get((key, t, s)) or dict.fromkeys(("n_star", "lo", "hi"), top) for s in STEPS]
            y = [c["n_star"] for c in cells]
            ax.errorbar(range(1, 6), y, yerr=[[c["n_star"] - c["lo"] for c in cells], [c["hi"] - c["n_star"] for c in cells]],
                        color=color, marker=marker, ms=4, lw=1.1, capsize=2.5, label=f"{t}% target")
            # An open marker: the measurement cannot tell a very late break-even point from none.
            for x in (x for k, of, x in unclear if (k, of) == (key, t)):
                ax.plot(x, top, marker=marker, ms=5, color=color, mfc="white", zorder=5)
        ax.axhline(top, color="black", lw=0.6)
        ax.set(yscale="log", title=title, xlabel="Step of the solver", xticks=range(1, 6), xlim=(0.7, 5.2))
        ax.title.set_fontsize(8)
    ticks = [10 ** k for k in range(1, len(str(top)) - 1)]
    axes[0].set_yticks([*ticks, top], [*(f"{n:,}" for n in ticks), "never"])
    axes[0].set_ylabel("Break-even point (queries)")
    axes[0].plot([], [], "o", ms=5, mec="black", mfc="white", label="cannot tell")
    axes[0].legend(frameon=False, fontsize=7)
    for ax in axes:
        ax.minorticks_off()
    save(fig, out / "w1-ladder")
    return True


def save(fig, stem):
    fig.tight_layout(pad=0.4)
    fig.savefig(stem.with_suffix(".pdf"), metadata={"CreationDate": None})
    fig.savefig(stem.with_suffix(".png"), dpi=200)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=PAPER.parents[1], help="repository root with the records")
    parser.add_argument("--out", type=Path, default=PAPER, help="paper folder that gets the values and the figures")
    parser.add_argument("--rerun", default="experiments/w1-rerun", help="folder of the rerun under the root")
    args = parser.parse_args()
    values, figures = {}, args.out / "figures"
    figures.mkdir(exist_ok=True)
    first_run(args.root, values)
    done = rerun(args.root, args.rerun, values, figures)
    if done:
        training_figure(args.root, args.rerun, figures)
    lines = [f"\\expandafter\\def\\csname w1@{k}\\endcsname{{{v}}}" for k, v in sorted(values.items())]
    header = "% Made by figures/src/make_w1.py from the run records; do not edit."
    note = "" if done else "\n% The W1 rerun has no records yet, so its keys are missing and the paper prints [rerun]."
    (args.out / "w1-values.tex").write_text("\n".join([header + note, *lines]) + "\n", encoding="utf-8", newline="\n")
    for k, v in sorted(values.items()):
        print(f"{k:28s} {v}")
    print("rerun included" if done else "no rerun records yet")


if __name__ == "__main__":
    main()
