# Methodology sheets

Short printable sheets that explain the current method from the project's own code, configs, and plans. Built on 2026-12-03 and updated on 2026-12-06 with AI assistance (Claude Code). A team member still needs to check them. Nothing on them is a measured result: no W0 or W1 run, training, or energy trial exists yet.

| File | Pages | What it holds |
|---|---|---|
| [1-overview.pdf](1-overview.pdf) | 1 | The whole method in 18 numbered steps and 4 decisions, in five phases |
| [2-equations.pdf](2-equations.pdf) | 2 | Twelve panels in method order: values, equations with the values put in, conditions, the W0 exact solution, sets and network, classical solve, loss, training, accuracy, measurement, cost model, workloads; then direct answers and a glossary |
| [3-words-and-symbols.pdf](3-words-and-symbols.pdf) | 1 | How to say each symbol and name, and plain meanings of the technical words |
| [4-questions-and-answers.pdf](4-questions-and-answers.pdf) | 2 | Questions on each overview box, each answered with an evidence line |
| [5-sources.pdf](5-sources.pdf) ([markdown](5-sources.md)) | 9 | Where each idea comes from: 37 sources with their type (journal, conference, preprint, thesis) and a cite verdict, one card per source (what we took, where used, how to defend it), standard methods with references, software, what to cite instead of each preprint idea, and our own choices |
| [6-defense-answers.md](6-defense-answers.md) | file | Short referenced answers: why this research, is it useful and publishable, is the process right, what is missing, and why each equation, architecture, value and choice |
| [7-defense-questions.pdf](7-defense-questions.pdf) | 7 | 75 deeper questions that test each part of the method (question and gap, physics, classical baseline, PINN, gate and energy, cost model and statistics, limits), each with a short answer and an evidence line, and a table of numbers to know |
| [9-feedback-and-diagrams.pdf](9-feedback-and-diagrams.pdf) | 5 | What changed in the paper after the marks on the printed draft, how the text follows Fig. 1, and what each figure means and how it was made. Printed from the HTML file with Chrome |
| [10-algorithms-explained.pdf](10-algorithms-explained.pdf) | 5 | Both algorithms of the paper in plain words, line by line, with an example made by [10-algorithms-example.py](10-algorithms-example.py) |

[print-pack.pdf](print-pack.pdf) joins sheets 1, 2, 3, 4 and 7 (13 A4 landscape pages) for printing in one go.

Each sheet also has an HTML file, PNG previews, and the JSON spec that built it. The overview replaces the two-part `docs/figures/methodology-flowchart-v3` figure, which still shows the earlier 2D diffusion plan.

## Changes on 2026-12-06

- Terms now follow `paper/lncs/notes/terms.md`: pilot predictor (not "blind predictor"), full cost ledger, training attempts, layer interface, reference solutions, pass rate *p*_pass (so *p* is only the cooling length *k*/*h*), *T*_att, and *c*_0 for the predictor floor. The classical matrix is *A*(*h*), so *K* is only the queries per block.
- Informal words were removed from every rebuilt sheet ("pays back", "charged", "stalled", "sealed", "beat"). Each spec now lists them in `writing`, so the builder refuses them.
- Every decision in the overview has labelled YES and NO exits.
- The equations sheet panels are numbered in method order. The panel numbers in the source map were updated to match.
- New answer on the equations sheet: a model that predicts no heating at all would pass 10⁻² if the error were measured on *T* (2.6 to 4.6 × 10⁻³), but its error on *θ* is 1.

## What was checked

- On 2026-12-06 the W0 values were checked again with `problems.w0_exact`: θ″ = −125.000 in the heat layer, both cooled faces hold to 10⁻¹², heat out equals the 625 W/m² put in, the peak rise is 1.13 K (both *h* = 1000) to 1.76 K (both 333.33), and the lowest face rise is 0.31 K.
- The classical W0 error with LU at one cooling pair (500, 700) falls by 4 each time the cells halve (11, 22, 44, 88, 176 cells: 4.95, 1.24, 0.309, 0.077, 0.019 × 10⁻³). The Richardson estimate for 44, 88, 176 cells was 2.8 × 10⁻⁵ against a true 1.9 × 10⁻⁵. These were quick checks run outside the run folders, not protocol runs.
- Network sizes (2 273 weights for W0, 2 337 for W1), the example *N*\* of 202.04, and the parameter sets were recomputed from the code.
- The source map was checked against the notes in `references/` on 2026-12-03. Two corrections came out of it: the Khan et al. 2018 figure of 1.7 to 4.3 % is a RAPL-to-plug regression error, and the FiLM "about 10 times lower error" figure in `docs/training-pipeline.md` (C14) is not in the current Lazareva and Tarakanov note, so the Q&A sheet no longer states it.
- Counts, settings, and block sizes come from `configs/w0-*.toml`. They are W0 pilot values; W1 values are set when the protocol is frozen.

## Rebuild

The builders live in the `methodology-flowchart` and `method-sheets` skills:

```bash
uv run --no-project --with fonttools --with pymupdf python <methodology-flowchart>/scripts/build_diagram.py 1-overview.json --out .
uv run --no-project --with fonttools --with pymupdf python <method-sheets>/scripts/build_sheets.py 2-equations.json --out .
```
