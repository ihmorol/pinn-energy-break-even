# Methodology sheets

Short printable sheets that explain the current method from the project's own code, configs, and plans. Built on 2026-12-03 with AI assistance (Claude Code). A team member still needs to check them. Nothing on them is a measured result: no W0 or W1 run, training, or energy trial exists yet.

| File | Pages | What it holds |
|---|---|---|
| [1-overview.pdf](1-overview.pdf) | 1 | The whole method in 18 numbered steps and 4 decisions, in five phases |
| [2-equations.pdf](2-equations.pdf) | 2 | Values, equations with the values put in, the classical solve, loss, training, gate, cost model; then direct answers and a glossary |
| [3-words-and-symbols.pdf](3-words-and-symbols.pdf) | 1 | How to say each symbol and name, and plain meanings of the technical words |
| [4-questions-and-answers.pdf](4-questions-and-answers.pdf) | 2 | Questions on each overview box, each answered with an evidence line |
| [5-sources.pdf](5-sources.pdf) ([markdown](5-sources.md)) | 9 | Where each idea comes from: 37 sources with their type (journal, conference, preprint, thesis) and a cite verdict, one card per source (what we took, where used, how to defend it), standard methods with references, software, what to cite instead of each preprint idea, and our own choices |
| [6-defense-answers.md](6-defense-answers.md) | file | Short referenced answers: why this research, is it useful and publishable, is the process right, what is missing, and why each equation, architecture, value and choice |

Each sheet also has an HTML file, PNG previews, and the JSON spec that built it. The overview replaces the two-part `docs/figures/methodology-flowchart-v3` figure, which still shows the earlier 2D diffusion plan.

## What was checked

- All 214 tests and `scripts/check_workspace.py` passed on this branch before the sheets were written.
- The scaled W0 equation was checked against `problems.w0_exact`: θ″ = −125 in the heat layer, both cooled faces hold to 10⁻¹², and heat out equals the 625 W/m² put in.
- The classical W0 error with LU at one cooling pair (500, 700) falls by 4 each time the cells halve (11, 22, 44, 88 cells: 5.0, 1.2, 0.31, 0.077 × 10⁻³). The Richardson estimate for 44, 88, 176 cells was 2.8 × 10⁻⁵ against a true 1.9 × 10⁻⁵. These were quick checks run outside the run folders, not protocol runs.
- The source map was checked against the notes in `references/`. Two corrections came out of it: the Khan et al. 2018 figure of 1.7 to 4.3 % is a RAPL-to-plug regression error, and the FiLM "about 10 times lower error" figure in `docs/training-pipeline.md` (C14) is not in the current Lazareva and Tarakanov note, so the Q&A sheet no longer states it.
- Counts, settings, and block sizes come from `configs/w0-*.toml`. They are W0 pilot values; W1 values are set when the protocol is frozen.

## Rebuild

The builders live in the `methodology-flowchart` and `method-sheets` skills:

```bash
uv run --no-project --with fonttools --with pymupdf python <methodology-flowchart>/scripts/build_diagram.py 1-overview.json --out .
uv run --no-project --with fonttools --with pymupdf python <method-sheets>/scripts/build_sheets.py 2-equations.json --out .
```
