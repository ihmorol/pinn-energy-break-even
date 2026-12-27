"""Figures 70 to 73: still pictures of the moving machines in machines/index.html."""

from style import *


def stills(names, titles, finding, reading, rows, cols, width=13):
    from PIL import Image
    images = [np.asarray(Image.open(PACK / f"machines/stills/{n}.png").convert("RGB")) for n in names]
    h, w = images[0].shape[:2]
    cell = width / cols
    fig = plt.figure(figsize=(width, rows * (cell * h / w + 0.3) + 0.55))
    fig.caption = f"**{finding}.** {reading} The moving version is [machines/index.html](../machines/index.html)."
    total = fig.get_size_inches()[1]
    for i, (image, title) in enumerate(zip(images, titles)):
        r, c = divmod(i, cols)
        ax = fig.add_axes([c / cols, 1 - (0.55 + (r + 1) * (cell * h / w + 0.3)) / total, 1 / cols, cell * h / w / total])
        ax.imshow(image, interpolation="lanczos")
        ax.axis("off")
        if title:
            ax.set_title(title, loc="center", fontsize=12)
    return fig


def chip():
    return stills(["chip"], [""], "The heat sources make hot blocks in the thin heat layer", "The test chip at weak cooling (h_top and h_bottom 333 W/(m² K)), cut through its hottest point and opened at the heat layer. Colours are the solver temperature above ambient. The lines are the ten heat sources. The shape is at true scale.", 1, 1, 9)


def gate():
    return stills(["gate-1", "gate-3", "gate-5"], ["1% target", "0.1% target", "0.1% target, first run"], "The worst test error decides who passes the gate",
                  "The mast is as tall as the worst error of 20 test pairs, on a log scale, and the ring is the mean error. The bars hang at 1% and 0.1%. The rerun networks pass (worst seeds: 0.675% and 0.0877%). In the first run the worst seed had 0.136% and stops at the 0.1% bar.", 1, 3, 16)


def ladder():
    return stills(["ladder-1", "ladder-2"], ["1% target", "0.1% target"], "A stronger solver needs less energy per query than the PINN",
                  "Energy of one query on a log scale that starts at 0.01 J, and each groove is ten times more. Orange: solver. Blue: PINN (0.0389 J at 1% and 0.140 J at 0.1%).", 1, 2, 15)


def bench():
    return stills([f"bench-{i}" for i in range(1, 6)], STEPS, "The two arms cross only against the weaker solvers",
                  "Total energy at the 0.1% target with the measured costs. Each arm starts at the setup cost and rises with the cost per query. Blue: PINN. Orange: solver. The carriage stands at the break-even point: 754, 73,400 and 818,000 queries. Against steps 4 and 5 the arms never cross. Each case has its own scale, and the numbers are calculated beyond the measured queries.", 2, 3, 16)


FIGURES = {"70-chip-cut-open": chip, "71-accuracy-gate-machine": gate, "72-energy-of-one-query-machine": ladder, "73-break-even-bench": bench}
