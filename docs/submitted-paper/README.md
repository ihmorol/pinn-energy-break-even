# Submitted paper

This folder holds the final paper the team submitted, kept here so we can study it. It is a record, like [docs/proposal/](../proposal/manifest.json). Do not edit these files. Write any analysis in a separate file, and build or change the paper in a copy.

Title: *Reaching the energy and computational break-even point between PINNs, and classical solvers*

Authors as listed in `main.tex`: Ikramul Hasan Moral, Samiur Rahman Omlan, Nahid Hassan, Dr. Md. Motaharul Islam.

## Files

| Path | What it is |
|---|---|
| [Reaching_the_energy_and_computational_break_even_point_between_PINNs__and_classical_solvers__1_.zip](Reaching_the_energy_and_computational_break_even_point_between_PINNs__and_classical_solvers__1_.zip) | The zip as submitted, byte for byte. 147,929 bytes. SHA-256 `840b7482ee5c3ce9dd318b30b0ae37d250a02f6e5ceaef795df3c96e98db1d5b`. File dates inside it are 12 December 2026. |
| [source/](source/main.tex) | The same 23 files, unpacked. Checked identical to the zip contents when added. |

The source is Springer LNCS LaTeX (`llncs.cls` and `splncs04.bst`). `main.tex` pulls in seven files from `source/sections/`. The bibliography is `source/references.bib` (27 entries). The zip has no compiled PDF.

## What to know before analysing it

These are facts read from the files, not a review.

- The paper describes planned work. Sections 4 (Implementation) and 5 (Results) are one paragraph each, marked "(FUTURE)". `tables/results-tbd.tex` has every value set to TBD.
- `main.tex` includes only four tables (`lit-table`, `gap-summary`, `notation`, `design-choices`) and one figure (`method-overview.pdf`). Six table files and `figures/cost-lines-placeholder.pdf` are in the zip but not used.
- The conclusion refers to `tab:hyp` and `tab:matrix`. Those labels are in `hypotheses.tex` and `experiment-matrix.tex`, which are not included, so a compiled copy would show "Table ??" there.
- The credits block still has draft text: the acknowledgement says the authors must check every statement before submission, and the disclosure of interests says "To be completed by the authors."
- A comment in `main.tex` mentions `notes/template-source/`, which is not in the zip.

## Reference check

[reference-check.md](reference-check.md) checks all 27 references and every cited claim (12 December 2026). It lists the published and unpublished sources, ranks the published papers by importance, and gives four errors and seven loose claims.

## Build a copy

To read it as a PDF, copy `source/` somewhere outside this folder and run `pdflatex main`, `bibtex main`, then `pdflatex main` twice. Overleaf also works. Do not build inside `source/`, since the build files would mix with the record.
