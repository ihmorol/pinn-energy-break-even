# Writings

This folder holds the paper templates, the shared bibliography, and the figure and build scripts. There is no current paper draft. Drafts are written from the [research plan](../docs/research-plan.md), the [methodology](../docs/methodology.md), and the [gap analysis](../docs/literature/gap-analysis.md), and they report measured results only after the trials run.

| Path | Contents |
|---|---|
| `conference/IEEEtran.cls`, `conference/IEEEtran.bst` | Official IEEE class (V1.8b) and BibTeX style for a conference version, unchanged |
| `journal/IEEEtran.cls`, `journal/IEEEtran.bst` | The same files for a journal version, unchanged |
| `template/` | The official IEEE conference template source (version 6/27/2024), kept for reference |
| `shared/references.bib` | Bibliography built from the notes in [references](../references/README.md) |
| `shared/figures/` | Figures made by `scripts/make_figures.py`: a sketch of the possible break-even outcomes and the old W1 conductivity family. Sketches only, no data. The conductivity sketch is out of date since the workloads changed to the chip use case on 2026-12-01. |
| `scripts/` | Figure script, and `build_paper.py`, which builds `conference/main.tex` or `journal/main.tex` once a draft exists |

The template and style files come from the IEEE page [Manuscript Templates for Conference Proceedings](https://www.ieee.org/conferences/publishing/templates). Do not change margins, fonts, or column settings. Pick the target journal before writing the journal draft, and switch templates if it is not an IEEE journal.

## Build

Install a LaTeX distribution with `pdflatex` and `bibtex` (MiKTeX on Windows, TeX Live on Linux), then run from the repository root:

```bash
python -B -X utf8 writings/scripts/make_figures.py
```

```bash
python -B -X utf8 writings/scripts/build_paper.py journal
```

## Before submission

- Cite the existing break-even frameworks and decision rules, and say how this work differs (see the gap analysis).
- Recheck every preprint in the bibliography for a published version.
- Fill in the author block and follow the teacher's AI-use and disclosure rules.
- Members must read and check the drafts.
