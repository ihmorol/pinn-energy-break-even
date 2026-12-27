"""One look for every chart of the pack, and the loaders that the figure files share."""

import csv
import functools
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

PACK = Path(__file__).resolve().parents[1]
EXP = PACK.parent
INK, SOFT, GRID, PALE = "#191919", "#666666", "#e4e4e4", "#f4f4f2"
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED = (
    "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647")
# The PINN is always blue. The solver is always orange, darker for a stronger step.
PINN = BLUE
STEPS = ["1 Fine grid", "2 Matched", "3 Reuse", "4 Stored map", "5 Direct"]
STEP_COLOR = dict(zip(STEPS, ["#f39a62", "#e27632", "#c0561a", "#91400e", "#5f2805"]))
CPU, GPU = AQUA, VIOLET
RECIPE = {"small": BLUE, "start": ORANGE, "long": AQUA, "large": YELLOW, "residual": MAGENTA}
SEED = {"0": BLUE, "1": ORANGE, "2": AQUA}
GOOD, BAD, UNSURE = "#0aac23", "#dc3c3d", "#fbb315"
HEAT = LinearSegmentedColormap.from_list("heat", ["#fff6ec", "#fcd3ad", "#f6a062", "#e0672a", "#a83c12", "#5a1a06"])
BLUES = LinearSegmentedColormap.from_list("blues", ["#eef5fd", "#b6d5f8", "#6aabf1", "#257de0", "#1757ac", "#0b2f63"])
DIVERGE = LinearSegmentedColormap.from_list("diverge", ["#1757ac", "#84b9f3", "#efefef", "#f39b9b", "#b32324"])

plt.rcParams.update({
    "font.family": ["Inter", "DejaVu Sans"], "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT,
    "axes.edgecolor": "#bdbdbd", "axes.linewidth": 0.8, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlesize": 12, "axes.titleweight": "semibold", "axes.titlelocation": "left", "axes.titlecolor": INK,
    "xtick.color": SOFT, "ytick.color": SOFT, "xtick.labelsize": 10, "ytick.labelsize": 10, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True, "legend.frameon": False, "legend.fontsize": 10,
    "lines.linewidth": 2, "lines.solid_capstyle": "round", "figure.facecolor": "white", "savefig.facecolor": "white",
    "pdf.fonttype": 42, "axes.unicode_minus": False,
})


@functools.cache
def table(number):
    [path] = (PACK / "tables").glob(f"{number:02d}-*.csv")
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k, v in r.items():
            if k in ("run_id", "seed", "solver_step", "grid", "recipe", "chosen_for"):
                continue
            if v in ("True", "False"):
                r[k] = v == "True"
            else:
                try:
                    r[k] = float(v) if v else None
                except ValueError:
                    pass
    return rows


@functools.lru_cache(8)
def raw(run, name):
    [path] = EXP.glob(f"w1-*/{run}*/{name}")
    return json.loads(path.read_text()) if name.endswith("json") else path


def pick(rows, **want):
    return [r for r in rows if all(r[k] == v for k, v in want.items())]


def page(finding, reading, source, size=(12, 6.75), **grid):
    """An empty figure. Its finding, how to read it and its source go to the captions page, not into the image."""
    w, h = size[0], size[1] - 0.85 - 0.24 * reading.count("\n")
    fig = plt.figure(figsize=(w, h))
    fig.caption = f"**{finding}.** {reading} {source}".replace("\n", " ")
    return fig, {"left": 0.95 / w, "right": 1 - 0.45 / w, "top": 1 - 0.95 / h, "bottom": 0.75 / h} | grid


def panels(fig, spec, rows=1, cols=1, **kw):
    shape = {k: kw.pop(k) for k in ("width_ratios", "height_ratios") if k in kw}
    return fig.subplots(rows, cols, gridspec_kw=spec | shape, **kw)


def percent(ax, axis="y", digits=None):
    def text(v, _):
        p = 100 * v
        return f"{p:g}%" if digits is None else f"{p:.{digits}f}%"
    getattr(ax, f"{axis}axis").set_major_formatter(matplotlib.ticker.FuncFormatter(text))
    getattr(ax, f"{axis}axis").set_minor_formatter(matplotlib.ticker.NullFormatter())


def limit(ax, value, text, axis="y", where=0.995, above=True, ha="right"):
    """A target line with its name and number."""
    draw = ax.axhline if axis == "y" else ax.axvline
    draw(value, color=SOFT, lw=1.4, ls=(0, (6, 4)), zorder=1.5)
    if axis == "y":
        ax.annotate(text, (where, value), xycoords=("axes fraction", "data"), xytext=(0, 4 if above else -4),
                    textcoords="offset points", ha=ha, va="bottom" if above else "top", fontsize=9.5, color=SOFT)
    else:
        ax.annotate(text, (value, where), xycoords=("data", "axes fraction"), xytext=(4, 0),
                    textcoords="offset points", ha="left", va="top", fontsize=9.5, color=SOFT)


def short(v):
    """1234567 as 1.2M, for labels."""
    for size, unit in ((1e6, "M"), (1e3, "k")):
        if abs(v) >= size:
            return f"{v / size:.3g}{unit}"
    return f"{v:.3g}"


def smooth(y, n):
    """Running mean over n points, shorter at both ends."""
    c = np.cumsum(np.r_[0, y])
    i = np.arange(len(y))
    lo, hi = np.maximum(0, i - n // 2), np.minimum(len(y), i + n // 2 + 1)
    return (c[hi] - c[lo]) / (hi - lo)
