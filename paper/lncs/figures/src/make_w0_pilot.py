"""W0 pilot figures and table for the LNCS paper, from the run records of issue #2 (PR #62 on main).

Every value comes from a committed record in experiments/records/ or from a raw output in outputs/<run-id>/ whose
SHA-256 matches the one in its record; the script stops on any mismatch. Raw outputs are git-ignored and stay on the
pilot machine, so <repo> must be a checkout that holds the records of #62 and the outputs of those runs.

Run from the scientific-visualization skill folder so its style and export helpers import:
  uv run --isolated --no-project --python 3.13 --with "matplotlib==3.11.2" --with "numpy==2.5.3" \
    --with "pillow==13.0.0" python <paper-repo>/paper/lncs/figures/src/make_w0_pilot.py <repo> <paper-repo>/paper/lncs
It writes figures/w0-pilot-recipes.{pdf,png}, figures/w0-pilot-heldout.{pdf,png} and tables/w0-pilot.tex.
"""

import hashlib
import io
import json
import sys
from pathlib import Path

sys.path[:0] = [str(Path.cwd() / "scripts"), str(Path.cwd() / "assets")]

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from figure_export import export_figure  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, LogNorm  # noqa: E402
from style_presets import style_context  # noqa: E402

REPO, PAPER = Path(sys.argv[1]), Path(sys.argv[2])
MM = 1 / 25.4
WIDTH = 122 * MM  # LNCS text width
PINN, CLAS, GREY = "#0072B2", "#D55E00", "#555555"

REFERENCE = "20261209T161042Z-make-reference"
# The 13 seed-0 recipes in the order they ran, grouped as in docs/research-plan.md Sec. 8, then seeds 1 and 2.
# Each label names how its config differs from configs/w0-train.toml; record() checks the config path.
RECIPES = [
    ("Robin weight 1", [
        ("20261209T172101Z-train-pinn-seed-0", "w0-train", "Base recipe"),
        ("20261209T172203Z-train-pinn-seed-0", "w0-train-adam-only", "Adam only"),
        ("20261209T172233Z-train-pinn-seed-0", "w0-train-width64", "Width 64"),
        ("20261209T172409Z-train-pinn-seed-0", "w0-train-points4000", "4000 points per Adam step"),
        ("20261209T172520Z-train-pinn-seed-0", "w0-train-lbfgs8000", "8000 L-BFGS points"),
        ("20261209T174529Z-train-pinn-seed-0", "w0-train-adam10k-lbfgs10k", "Adam 10k, L-BFGS up to 10k steps"),
        ("20261209T175004Z-train-pinn-seed-0", "w0-train-adam30k-lbfgs10k", "Adam 30k, L-BFGS up to 10k steps"),
    ]),
    ("Robin weight raised", [
        ("20261209T180508Z-train-pinn-seed-0", "w0-train-bc100", "Weight 100"),
        ("20261209T180611Z-train-pinn-seed-0", "w0-train-bc1000", "Weight 1000"),
        ("20261209T180712Z-train-pinn-seed-0", "w0-train-bc10000", "Weight 10000"),
    ]),
    ("Robin weight 1000 with", [
        ("20261209T182141Z-train-pinn-seed-0", "w0-train-bc1000-points4000", "4000 points"),
        ("20261209T182252Z-train-pinn-seed-0", "w0-train-bc1000-width64", "width 64"),
        ("20261209T182427Z-train-pinn-seed-0", "w0-train-bc1000-points4000-width64", "4000 points, width 64 (picked)"),
    ]),
]
PICKED = "w0-train-bc1000-points4000-width64"
PICKED_SEEDS = ["20261209T183659Z-train-pinn-seed-1", "20261209T183854Z-train-pinn-seed-2"]
GATES = {
    ("classical", 1e-2): "20261209T184622Z-gate-classical",
    ("classical", 1e-3): "20261209T184625Z-gate-classical",
    ("pinn", 1e-2): "20261209T184632Z-gate-pinn",
    ("pinn", 1e-3): "20261209T184638Z-gate-pinn",
}
TRIALS = {1e-2: "20261209T185210Z-trial-classical", 1e-3: "20261209T185313Z-trial-classical"}


def record(run_id, config=None):
    """The completed, clean record of run_id, made from configs/<config>.toml when config is given."""
    r = json.loads((REPO / "experiments" / "records" / f"{run_id}.json").read_text(encoding="utf-8"))
    if r["status"] != "completed" or r["working_tree_dirty"]:
        raise ValueError(f"{run_id} is not a completed record made on a clean tree")
    if config is not None and r["config_path"] != f"configs/{config}.toml":
        raise ValueError(f"{run_id} ran {r['config_path']}, not configs/{config}.toml")
    return r


def raw(run_id, name):
    """The bytes of outputs/<run_id>/<name>, after checking them against the SHA-256 in the record."""
    path = f"outputs/{run_id}/{name}"
    [entry] = [a for a in record(run_id)["raw_artifacts"] if a["path"] == path]
    data = (REPO / path).read_bytes()
    if hashlib.sha256(data).hexdigest() != entry["sha256"]:
        raise ValueError(f"{path} does not match the SHA-256 in its record")
    return data


def best_val(run_id, config):
    record(run_id, config)
    return json.loads(raw(run_id, "history.json"))["val_error"]


def training_j(run_id):
    e = record(run_id)["measurement"]["training"]["energy_j"]
    return e["package-0"] + e["gpu-0"]


def exponent(target):
    return int(round(np.log10(target)))


def gate(method, target):
    record(GATES[method, target], f"w0-gate-{method}-1e{exponent(target)}")
    return json.loads(raw(GATES[method, target], "gate.json"))


def trial(target):
    return record(TRIALS[target], f"w0-trials-classical-1e{exponent(target)}")


def recipes():
    rows, y, ticks, labels, headers = [], 0.0, [], [], []
    for header, items in RECIPES:
        headers.append((y - 0.75, header))
        for run_id, config, label in items:
            rows.append((y, best_val(run_id, config)))
            ticks.append(y)
            labels.append(label)
            y += 1
        y += 0.9
    picked_y = rows[-1][0]
    seeds = [best_val(run_id, PICKED) for run_id in PICKED_SEEDS]

    fig, ax = plt.subplots(figsize=(WIDTH, 72 * MM), layout="constrained")
    for target in (1e-2, 1e-3):
        ax.axvline(target, color=GREY, lw=0.7, ls="--", zorder=1)
        ax.text(target, -1.65, f"target $10^{{{exponent(target)}}}$", ha="center", va="bottom", fontsize=6.5,
                color=GREY)
    ax.scatter([v for _, v in rows], [y for y, _ in rows], s=18, color=PINN, edgecolor="white", lw=0.6, zorder=3,
               label="Seed 0")
    ax.scatter(seeds, [picked_y] * len(seeds), s=18, facecolor="white", edgecolor=PINN, lw=1.0, zorder=3,
               label="Seeds 1 and 2 of the picked recipe")
    for y0, header in headers:
        ax.text(-0.01, y0, header, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=6.5,
                fontweight="bold")
    ax.set_xscale("log")
    ax.set_xlim(6e-4, 3e-1)
    ax.set_ylim(ticks[-1] + 0.8, -1.7)
    ax.set_yticks(ticks, labels)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Best validation error (largest relative L2 error over the 8 validation sets)")
    ax.grid(axis="x", which="major", color="#DDDDDD", lw=0.5, zorder=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    fig.legend(loc="outside lower center", ncol=2, fontsize=6.5, frameon=False)
    return fig


def heldout():
    with np.load(io.BytesIO(raw(REFERENCE, "references.npz"))) as refs:
        val_h, heldout_h = refs["val_h"], refs["heldout_h"]
    pinn = gate("pinn", 1e-2)
    if not np.array_equal(np.array(pinn["heldout_h"]), heldout_h) or pinn["errors"] != gate("pinn", 1e-3)["errors"]:
        raise ValueError("the PINN gate runs judged other parameters or gave other errors")
    picked = RECIPES[-1][1][-1][0]
    [model] = [a["sha256"] for a in record(picked, PICKED)["raw_artifacts"] if a["path"].endswith("/model.pt")]
    if {record(GATES["pinn", t])["model_sha256"] for t in (1e-2, 1e-3)} != {model}:
        raise ValueError("the PINN gates did not judge the seed-0 model of the picked recipe")
    strips = [("Classical\n22 cells", gate("classical", 1e-2)["errors"], CLAS),
              ("Classical\n44 cells", gate("classical", 1e-3)["errors"], CLAS),
              ("PINN\nseed 0", pinn["errors"], PINN)]

    fig, (a, b) = plt.subplots(1, 2, figsize=(WIDTH, 68 * MM), layout="constrained", width_ratios=[1, 1.05])
    # One row per method; a deterministic spread by rank keeps every point visible without random jitter.
    offsets = np.linspace(-0.2, 0.2, len(heldout_h))
    for y, (_, errors, color) in enumerate(strips):
        order = np.argsort(np.argsort(errors))
        a.scatter(errors, y + offsets[order], s=10, color=color, edgecolor="white", lw=0.4, zorder=3)
    for target in (1e-2, 1e-3):
        a.axvline(target, color=GREY, lw=0.7, ls="--", zorder=1)
        a.text(target * 1.08, -0.62, f"$10^{{{exponent(target)}}}$", va="center", fontsize=6.5, color=GREY)
    a.set_xscale("log")
    a.set_ylim(len(strips) - 0.5, -0.8)
    a.set_yticks(range(len(strips)), [s[0] for s in strips])
    a.tick_params(axis="y", length=0)
    a.set_xlabel("Held-out error (relative L2)")
    a.set_title("(a) Errors of the 20 held-out sets", fontsize=7, loc="left")
    for side in ("top", "right", "left"):
        a.spines[side].set_visible(False)

    errors = np.array(pinn["errors"])
    # One hue, light to dark; the lightest step is kept dark enough to show on white.
    ramp = LinearSegmentedColormap.from_list("pinn", ["#C6DBEF", "#6BAED6", PINN, "#08306B"])
    lo, hi = heldout_h.min(), heldout_h.max()
    b.add_patch(plt.Rectangle((lo, lo), hi - lo, hi - lo, fill=False, ls=":", lw=0.7, ec=GREY))
    dots = b.scatter(heldout_h[:, 0], heldout_h[:, 1], c=errors, cmap=ramp, norm=LogNorm(), s=22, edgecolor="#333333",
                     lw=0.4, zorder=3, label="Held-out set")
    b.scatter(val_h[:, 0], val_h[:, 1], marker="s", s=16, facecolor="none", edgecolor="black", lw=0.8, zorder=4,
              label="Validation set")
    for i in np.argsort(errors)[::-1][:2]:
        b.annotate(f"{errors[i]:.3f}", heldout_h[i], xytext=(0, -6), textcoords="offset points", ha="center",
                   va="top", fontsize=6.5)
    b.set_xlabel("$h_{\\mathrm{top}}$ (W m$^{-2}$ K$^{-1}$)")
    b.set_ylabel("$h_{\\mathrm{bottom}}$ (W m$^{-2}$ K$^{-1}$)")
    b.set_title("(b) Where the PINN error is large", fontsize=7, loc="left")
    b.set_aspect("equal")
    b.set_xlim(lo - 70, hi + 70)
    b.set_ylim(lo - 140, hi + 60)
    b.set_yticks([400, 600, 800, 1000])
    b.legend(loc="upper center", bbox_to_anchor=(0.5, -0.3), ncol=2, fontsize=6.5, frameon=False,
             columnspacing=1.0, handletextpad=0.3)
    fig.colorbar(dots, ax=b, label="PINN held-out error", shrink=0.8)
    for side in ("top", "right"):
        b.spines[side].set_visible(False)
    return fig


def sci(x):
    """x in LaTeX scientific notation with three significant digits."""
    mantissa, exponent = f"{x:.2e}".split("e")
    return f"${mantissa}\\times 10^{{{int(exponent)}}}$"


def table():
    attempts = [run_id for _, items in RECIPES for run_id, _, _ in items] + PICKED_SEEDS
    total_kj = sum(training_j(run_id) for run_id in attempts) / 1e3
    rows = []
    for (method, target), run_id in GATES.items():
        g = gate(method, target)
        e = np.array(g["errors"])
        if method == "classical":
            setting = f"LU, {g['setting']['n_cells'][2]} cells"
            blocks = trial(target)["measurement"]["query_blocks"]
            k = sum(b["query_count"] for b in blocks)
            ms = sum(b["elapsed_s"] for b in blocks) / k * 1e3
            pkg = sum(b["energy_j"]["package-0"] for b in blocks) / k * 1e3
            whole = sum(b["energy_j"]["package-0"] + b["energy_j"]["gpu-0"] for b in blocks) / k * 1e3
            cost = f"{ms:.3f} & {pkg:.1f} & {whole:.1f}"
        else:
            setting = "weight 1000, 4000 points, width 64, seed 0"
            cost = "-- & -- & --"
        label = "passed" if g["passes"] else "missed"
        rows.append(f"{method.capitalize() if method == 'classical' else 'PINN'} & {setting} & "
                    f"$10^{{{exponent(target)}}}$ & {sci(e.max())} & {sci(e.mean())} & {label} & {cost} \\\\")
    return "\n".join([
        "% Made by figures/src/make_w0_pilot.py from the W0 pilot records (issue #2, PR #62); do not edit by hand.",
        "\\begin{table}[!tbp]",
        "\\caption{W0 pilot on the pilot machine (issue \\#2). Errors are relative L2 errors over the 20 held-out "
        "parameter sets, and a target passes only if the worst one meets it. Query costs are means over 10 blocks of "
        "4000 queries. The whole boundary adds the idle GPU board to the CPU package. The PINN missed its gate, so it "
        f"has no query blocks. Its 15 training attempts used {total_kj:.1f}~kJ in their training windows (CPU package "
        "plus GPU board).}\\label{tab:w0-pilot}",
        "\\centering",
        "\\scriptsize",
        "\\setlength{\\tabcolsep}{2.5pt}",
        "\\renewcommand{\\arraystretch}{1.06}",
        "\\begin{tabularx}{\\textwidth}{@{}P{1.0cm}LP{0.7cm}P{1.35cm}P{1.35cm}P{0.8cm}P{1.0cm}P{1.15cm}P{1.15cm}@{}}",
        "\\toprule",
        "Method & Setting & Target & Worst error & Mean error & Gate & ms per query & Package mJ per query & "
        "Whole boundary mJ per query \\\\",
        "\\midrule",
        *rows,
        "\\bottomrule",
        "\\end{tabularx}",
        "\\end{table}",
        "",
    ])


if __name__ == "__main__":
    provenance = {
        "raw_data": "experiments/records and outputs of the W0 pilot runs (issue #2, PR #62), SHA-256 checked",
        "script": "paper/lncs/figures/src/make_w0_pilot.py",
    }
    with style_context("default", palette_name="okabe_ito_on_white"):
        plt.rcParams.update({"font.size": 7, "axes.labelsize": 7, "xtick.labelsize": 7, "ytick.labelsize": 7})
        for name, make in (("w0-pilot-recipes", recipes), ("w0-pilot-heldout", heldout)):
            fig = make()
            export_figure(fig, PAPER / "figures" / name, formats=["pdf", "png"], dpi=600, overwrite=True,
                          provenance=provenance)
            plt.close(fig)
    (PAPER / "tables" / "w0-pilot.tex").write_text(table(), encoding="utf-8", newline="\n")
