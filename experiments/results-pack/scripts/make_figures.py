"""Every chart of the pack from the tables and data/, as figures/<name>.png one PDF booklet and the captions page figures/README.md.

Run from the repository root, after make_tables.py, make_fields.py and machines/stills.sh:
  uv run --isolated --no-project --python 3.13 --with "matplotlib==3.11.2" --with "numpy==2.5.3" --with pillow \\
    python experiments/results-pack/scripts/make_figures.py [part of a figure name ...]
With names it draws only those figures and leaves the booklet as it is. The booklet needs pdfunite (poppler).
"""

import subprocess
import sys
import tempfile
from multiprocessing import Pool
from pathlib import Path

import figures_cost
import figures_machines
import figures_overview
import figures_testing
import figures_training
from style import PACK, plt

FIGURES = {**figures_overview.FIGURES, **figures_training.FIGURES, **figures_testing.FIGURES, **figures_cost.FIGURES, **figures_machines.FIGURES}


TITLES = {
    "01": "Overview of the study", "02": "Break-even number of queries", "03": "Timeline of the runs", "04": "Energy of the study", "05": "Test chip W1",
    "06": "Temperature in the heat layer", "07": "Hottest point", "08": "Cooling pairs", "10": "Training loss", "11": "Parts of the training loss",
    "12": "Validation error, first run", "13": "Usual PINN loss", "14": "Validation error, 0.1% target", "15": "Validation error, 1% target",
    "16": "Convergence", "17": "Error and training energy", "18": "Energy (kJ) to reach an error level", "19": "Training energy", "20": "Power during training",
    "21": "Error of each validation pair", "22": "Last and best network", "23": "Repeatability", "24": "PINN setup cost", "25": "W0 pilot recipes",
    "30": "Accuracy gates, rerun", "31": "Accuracy gates, first run", "32": "Test error of each pair", "33": "Error over the cooling range",
    "34": "Temperature field, 1% target", "35": "Temperature field, 0.1% target", "36": "Temperature field, usual PINN loss", "37": "Vertical temperature profile",
    "38": "Error of the hottest point", "39": "Validation and test error", "40": "Formula alone and PINN", "50": "Solver verification", "51": "Solver settings",
    "52": "Cost per query", "53": "Time parts of a solver query", "54": "PINN query settings", "55": "Stability of the measurements", "56": "Time of single queries",
    "57": "Power during queries", "58": "Total energy and break-even", "59": "Break-even points", "60": "Break-even under other cost readings",
    "61": "Quick check and measurement", "62": "Energy ratio of the two methods", "63": "Time per query, first run and rerun", "64": "PINN and direct solver",
    "70": "Test chip, cut open", "71": "Accuracy gate", "72": "Energy of one query", "73": "Break-even, 0.1% target",
}


def draw(job):
    """Draw one figure with its short title and give back its caption."""
    name, folder = job
    fig = FIGURES[name]()
    w, h = fig.get_size_inches()
    fig.text(0.4 / w, 1 - 0.27 / h, TITLES[name[:2]], fontsize=14, fontweight="bold", va="top")
    fig.savefig(PACK / "figures" / f"{name}.png", dpi=150)
    fig.savefig(Path(folder) / f"{name}.pdf", dpi=150)
    plt.close(fig)
    return f"## {name[:2]}. {TITLES[name[:2]]}\n\n![{TITLES[name[:2]]}]({name}.png)\n\n{fig.caption}\n"


if __name__ == "__main__":
    wanted = [n for n in FIGURES if not sys.argv[1:] or any(a in n for a in sys.argv[1:])]
    with tempfile.TemporaryDirectory() as folder, Pool(3) as pool:
        done = pool.map(draw, [(n, folder) for n in wanted], chunksize=1)
        if len(done) == len(FIGURES):
            (PACK / "figures/README.md").write_text("# Figures and captions\n\nmake_figures.py writes this page. Table numbers point to `../tables/`.\n\n" + "\n".join(done), encoding="utf-8")
            subprocess.run(["pdfunite", *(f"{folder}/{n}.pdf" for n in wanted), PACK / "all-figures.pdf"], check=True)
    print(f"{len(done)} figures")
