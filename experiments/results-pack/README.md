# Results pack

Tables, figures and moving machines for the full study, all built from the saved runs. Start with [all-figures.pdf](all-figures.pdf) (54 pages). The meaning of each figure is on the [captions page](figures/README.md).

## Main result

After how many queries does the trained PINN use less energy than the classical solver? Energy is CPU plus GPU, for the 3D chip W1.

| Solver step | 1% error | 0.1% error | 0.1% error, with the earlier search |
|---|---:|---:|---:|
| 1 Fine grid | 13 | 754 | 5,200 |
| 2 Matched | 38,800 | 73,400 | 507,000 |
| 3 Reuse | cannot tell | 818,000 | 5,650,000 |
| 4 Stored map | never | never | never |
| 5 Direct | never | never | never |

- Step 1 is the weakest solver and step 5 is the strongest. **Against the strongest solver the PINN never becomes cheaper**, so a break-even number depends on which solver we compare with.
- At 1% error, the numbers with the earlier search are 4,450 (step 1) and 13.1 million (step 2). "Earlier search" is the first run, where the PINN recipe was found.
- Both methods pass the accuracy gate. The worst test error at the 0.1% target is 0.0877% for the PINN and 0.0886% for the direct solver.
- 7 of the 11 long trainings levelled off, so not every training is fully converged. The 1% networks were stopped early on purpose.
- The usual PINN loss never gave a usable model (error 37.5%).

## What to show first

| Question | Figure |
|---|---|
| What is the study? | [01](figures/01-research-overview.png), [70](figures/70-chip-cut-open.png) |
| How did the training go? | [14](figures/14-validation-rerun-0.1pct.png), and 10 to 25 on the [captions page](figures/README.md) |
| Did the training converge? | [16](figures/16-convergence.png), [table 22](tables/22-training-convergence.csv) |
| Is the PINN accurate on the test pairs? | [30](figures/30-accuracy-gates-rerun.png), 31 to 40, [71](figures/71-accuracy-gate-machine.png) |
| Which method uses less energy per query? | [72](figures/72-energy-of-one-query-machine.png), [table 03](tables/03-solver-ladder.csv) |
| Where is the break-even point? | [02](figures/02-break-even-answer.png), [73](figures/73-break-even-bench.png), [table 01](tables/01-break-even-headline.csv) |

## What is inside

- `tables/`: 22 CSV tables, and [00-data-dictionary.csv](tables/00-data-dictionary.csv) explains every column.
- `figures/`: 54 pictures. 01 to 08 study, 10 to 25 training, 30 to 40 validation and test, 50 to 64 cost and break-even, 70 to 73 machines.
- [machines/index.html](machines/index.html): four moving machines. Download it and open it in a browser. It needs no internet.
- `data/`: temperature fields and error maps for the figures.
- `scripts/`: the code that builds everything.

## Limits

- One chip, one PC. The result can change on other hardware.
- Large break-even numbers are calculated from the measured costs. Nobody ran that many queries.
- A simple formula for the mean temperature, without any network, already has 1.2% to 3.2% error. So the 1% target is not a hard test for the PINN.
- The first run had drift in its energy trials, so only its time result is used. It has no break-even.
- The temperature fields were drawn after the study from the saved networks. No time or energy is read from them.
- The W0 pilot did not save its training curves, so only its final errors are shown.

## Build it again

Run from the repository root. The exact package versions are at the top of each script.

1. `scripts/make_tables.py`
2. `scripts/make_fields.py slices`, then `scripts/make_fields.py maps`. These read the saved networks (`model.pt`) of the runs.
3. `scripts/make_machine_data.py`
4. `machines/build.mjs`, then `machines/stills.sh`. These need Node, Chrome and the [anatomy skill](https://github.com/wheresryan22/anatomy).
5. `scripts/make_figures.py`
