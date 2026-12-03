"""Schematic and placeholder figures for the LNCS paper. No measured data exists yet; nothing here is a result.

Run from the scientific-visualization skill folder so its style and export helpers import:
  uv run --isolated --no-project --python 3.13 --with "matplotlib==3.11.2" --with "pillow==12.3.0" \
    --with "pypdf==6.19.0" python <repo>/paper/lncs/figures/src/make_figures.py <repo>/paper/lncs/figures
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path.cwd() / "scripts"), str(Path.cwd() / "assets")]

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from figure_export import export_figure  # noqa: E402
from style_presets import style_context  # noqa: E402

OUT = Path(sys.argv[1])
MM = 1 / 25.4
WIDTH = 122 * MM  # LNCS text width
# Okabe-Ito, paired with distinct line styles so grayscale print still separates the methods.
PINN = dict(color="#0072B2", linestyle="-", label="PINN")
CLAS = dict(color="#D55E00", linestyle="--", label="Classical solver")
WARM = dict(color="#009E73", linestyle="-.", label="Warm start")
NOTE = dict(fontsize=6.5, color="#444444")


def bare(ax):
    """Axes without tick values: the schematic has shapes, not numbers."""
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def outcome_classes():
    # Illustrative lines only: each panel shows one shape of S + N e, never a measured value.
    n = np.linspace(0, 1, 50)
    panels = [
        ("(a) Crossing inside\nthe measured range", (0.6, 0.4), (0.1, 1.4), 0.75, None),
        ("(b) Crossing needs\nextrapolation", (0.9, 0.6), (0.1, 1.0), 0.55, None),
        ("(c) No crossing", (0.6, 1.0), (0.1, 0.6), 1.0, None),
        ("(d) PINN cheaper\nfrom the start", (0.05, 0.3), (0.2, 1.0), 1.0, None),
        ("(e) Cannot tell apart\nwithin the interval", (0.45, 0.5), (0.1, 0.9), 0.85, 0.12),
    ]
    fig, axes = plt.subplots(1, 5, figsize=(WIDTH, 34 * MM), layout="constrained", sharey=True)
    for ax, (title, (s_p, e_p), (s_c, e_c), n_meas, band) in zip(axes, panels, strict=True):
        p, c = s_p + n * e_p, s_c + n * e_c
        ax.plot(n, p, lw=1.2, **{k: v for k, v in PINN.items() if k != "label"})
        ax.plot(n, c, lw=1.2, **{k: v for k, v in CLAS.items() if k != "label"})
        if band:
            ax.fill_between(n, p - band, p + band, color=PINN["color"], alpha=0.18, lw=0)
        ax.axvspan(n_meas, 1, color="#999999", alpha=0.15, lw=0)
        ax.set_title(title, fontsize=6.5)
        ax.set_xlabel("Queries $N$", fontsize=6.5)
        bare(ax)
    axes[0].set_ylabel("Cumulative cost", fontsize=6.5)
    handles = [plt.Line2D([], [], lw=1.2, **PINN), plt.Line2D([], [], lw=1.2, **CLAS),
               plt.Rectangle((0, 0), 1, 1, color="#999999", alpha=0.3, label="beyond the measured range")]
    fig.legend(handles=handles, loc="outside lower center", ncol=3, fontsize=6.5, frameon=False)
    return fig


def cost_line_placeholder():
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 50 * MM), layout="constrained")
    for ax, unit in zip(axes, ("Cumulative energy (J)", "Cumulative runtime (s)"), strict=True):
        ax.set_xlabel("Queries $N$")
        ax.set_ylabel(unit)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.text(0.5, 0.5, "No measurement yet:\nfilled from the W1 trials", ha="center", va="center",
                transform=ax.transAxes, **NOTE)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    handles = [plt.Line2D([], [], lw=1.2, **PINN), plt.Line2D([], [], lw=1.2, **CLAS),
               plt.Line2D([], [], lw=1.2, **WARM),
               plt.Rectangle((0, 0), 1, 1, color="#777777", alpha=0.25, label="95% bootstrap interval")]
    fig.legend(handles=handles, loc="outside lower center", ncol=4, fontsize=6.5, frameon=False)
    return fig


def map_placeholder():
    rows = ["W1", "W1b, $m$ = 2", "W1b, $m$ = 5", "W1b, $m$ = 10", "W2"]
    stage2 = [False, True, True, True, True]
    cols = ["$10^{-2}$", "$10^{-3}$", "$10^{-4}$ (stretch)"]
    fig, ax = plt.subplots(figsize=(WIDTH, 48 * MM), layout="constrained")
    ax.set_aspect("auto")
    for i, later in enumerate(stage2):
        for j in range(len(cols)):
            ax.add_patch(plt.Rectangle((j, i), 1, 1, facecolor="white", edgecolor="#555555", lw=0.6,
                                       hatch="////" if later else None))
            ax.text(j + 0.5, i + 0.5, "TBD", ha="center", va="center", fontsize=7,
                    bbox=dict(facecolor="white", edgecolor="none", pad=1.2))
    ax.set_xlim(0, len(cols))
    ax.set_ylim(len(rows), 0)
    ax.set_xticks(np.arange(len(cols)) + 0.5, cols)
    ax.set_yticks(np.arange(len(rows)) + 0.5, rows)
    ax.xaxis.tick_top()
    ax.set_xlabel("Accuracy target $\\varepsilon^*$ (relative L2 error on $\\theta$)")
    ax.xaxis.set_label_position("top")
    ax.tick_params(length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    return fig


if __name__ == "__main__":
    provenance = {"raw_data": "none: schematic or placeholder", "script": "paper/lncs/figures/src/make_figures.py"}
    with style_context("default", palette_name="okabe_ito_on_white"):
        plt.rcParams.update({"font.size": 7, "axes.labelsize": 7, "xtick.labelsize": 7, "ytick.labelsize": 7})
        for name, make in (("outcome-classes", outcome_classes), ("cost-lines-placeholder", cost_line_placeholder),
                           ("breakeven-map-placeholder", map_placeholder)):
            fig = make()
            export_figure(fig, OUT / name, formats=["pdf", "png"], dpi=600, overwrite=True,
                          provenance=provenance)
            plt.close(fig)
