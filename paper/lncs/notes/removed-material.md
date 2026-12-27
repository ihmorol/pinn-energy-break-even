# Material removed in the shortening revision

The full first draft (32 pages) is commit `dff72dd` on branch `docs/add-lncs-paper-draft`. Every file below can be restored from it, for example:

```bash
git show dff72dd:paper/lncs/tables/cost-ledger.tex
```

## Tables removed from the paper

| Table in the first draft | File at `dff72dd` | Why it was removed | Where its content went |
|---|---|---|---|
| 4. Where each piece of work is charged | `tables/cost-ledger.tex` | Repeated what Sec. 3.2 says in prose | Two sentences in Sec. 3.2 (Cost Model) |
| 6. What exists in code and what does not | `tables/status.tex` | Project status, not something a reader of the paper needs | One sentence in Sec. 4.1; full list kept below |
| 11. W0 pilot and verification checks (TBD) | `tables/results-tbd.tex` (first table) | Internal pilot checklist, not a result readers compare | Pilot checks named in Sec. 3.1 and Table 7 (planned runs) |
| 12. W1 accuracy gate and training ledger (TBD) | `tables/results-tbd.tex` (second table) | Its key number, the pass rate, is an input to the main table | Kept as text in Sec. 5.2 |
| 16. Full literature comparison (appendix, 2 pages) | `tables/lit-full.tex`, `sections/appendix.tex` | Merged with the short table into one landscape table | Table 1 now holds task, method, baseline and cost columns |
| 1. Short literature comparison (19 rows) | `tables/lit-short.tex` | Nine rows cited papers outside the 27 approved sources | Table 1 keeps the ten rows that are among the 27 |

## Figures removed from the paper

| Figure | File | Why |
|---|---|---|
| Five outcome classes (schematic) | `figures/outcome-classes.pdf` | Nice to have; the five classes are now listed in one sentence in Sec. 3.2 |
| Break-even map placeholder | `figures/breakeven-map-placeholder.pdf` | A grid of TBD cells that repeated the experiment matrix |

## References removed (23)

The first draft cited 50 works. The paper now cites only the 27 sources marked "Cite" in `docs/methodology-sheets/5-sources.md` (17 journal articles, 10 conference papers). Removed, all published and verified, but outside that list: Karniadakis et al. 2021; Cuomo et al. 2022; Tschand et al. 2025 (MLPerf Power); Strubell et al. 2019; Schwartz et al. 2020; Dodge et al. 2022; Luccioni et al. 2024; Penwarden et al. 2023; Tandale and Stoffel 2024; Zhang et al. 2024 (HINTS); de Hoop et al. 2022; Wang et al. 2026 (PFEM); Khodak et al. 2026; Dong et al. 2026; Xue et al. 2026; Wang et al. 2025 (SOAP); and the method and software references Hestenes and Stiefel 1952, Vaněk et al. 1996, Roache 1994, Roache 2002, Efron 1979, Sobol' 1967, Glorot and Bengio 2010, Kingma and Ba 2015, Liu and Nocedal 1989, Virtanen et al. 2020 (SciPy), Bell et al. 2022 (PyAMG), Paszke et al. 2019 (PyTorch). Their verified BibTeX entries are in `references.bib` at `dff72dd`.

Two of the removed papers changed gap wording. Tandale and Stoffel 2024 was the only published row with an energy value (a software-model estimate); the gap G1 sentence now rests on the ten table rows and on the two documented literature searches. Khodak et al. 2026 was a third published break-even (non-neural); G2 now names the two that remain.

## Implementation status (from the removed Table 6)

- Built and covered by synthetic tests: `problems.py`, `classical.py`, `verify_classical.py`, `make_reference.py`, `sweep_classical.py`, `pinn.py`, `train_pinn.py`, `evaluate.py`, `gate.py`, `measure.py`, `check_counters.py`, `run_trials.py` (including the warm start), `crossover.py`, `analyze.py`, `predict_break_even.py`.
- Not yet: a script that writes tuning-search records (analyze.py already charges them); warm-start N* in analyze.py; the drift limit and counter list in the analysis config; W1 config files; W1b, W2, W3; GPU clock locking.

## Prose removed

- The "Walking through the protocol" subsection was cut to a short overview; the figure caption carries the rest.
- "What each outcome would mean" (Sec. 5.4) was cut; one sentence in the conclusion keeps the point.
- Repeated explanations of the boundary, the warm start and the predictor in Sec. 4 were cut; Sec. 4 now points back to Sec. 3.

## Removed on 2026-12-22, when the results were written

- The two empty W1 tables (`tables/results-tbd.tex`) and the empty cost-line figure (`figures/cost-lines-placeholder.pdf`). Table 10 now lists the W1 terms and marks those that are not run. Both files stay in the repository for the W1 trials.
- The section title is now "Results" instead of "Expected Results". The file name is unchanged.

## Removed on 2026-12-22, after the pre-submission review

The files before this change are at commit `7e5f28c`.

- `tables/design-choices.tex`: the reasons are in the text of Sec. 3 and the risks are in Table 10. Its source on small networks (Urbán et al.) is now cited in Sec. 3.1.
- `tables/energy-setup.tex`: the setup is in the text of Secs. 3.1, 3.2 and 4.1. The new Table 4 (`tables/costs.tex`) shows where each cost is counted.
- Table 3: the column with file names. Table 5: the gap and "rejected if" columns; rows 1 to 8 are H1 to H8. Table 10: idle draw, drift, open cost items, rule choice and literature search, which are in the text.
- Tables 8 and 9 are now both written by `figures/src/make_results.py`.

## Set aside on 2026-12-23 for the class version

Full version: commit `56e9c2c`.

- `sections/later/4-implementation.tex`: the Implementation section, with the attempt-states figure and the settings and run tables. It comes back later.
- `sections/later/5-results-w1.tex`: Secs. 5.2 and 5.3 (W1 preparation runs, discussion), with the W1 query and study energy figures and the W1 cost table.
- Section 4 stays in the paper as a short note that it will be written later. To bring the full text back, replace that file with the one in `later/`, append the W1 results, and restore the three sentences in the introduction and conclusion that point to them. The figure and table files did not move.
- Numbers in `traceability.md` refer to the full version.
- The introduction was shortened from about 1,500 to about 1,000 words. The longer text is `sections/1-introduction.tex` at `56e9c2c`.

## Taken out on 2026-12-25, when the paper was restructured

The owner asked for the final solution and not for the way to it. The version before is in `outputs/paper-draft/before-restructure-2026-12-25/` on the owner's PC (not in Git).

- Section 5.2 on the first W1 run with its table (`tables/w1-first.tex`). What stays: the cost of that run, the check that said "never", and the seeds that missed 0.1%.
- Section 4.3, "The Two W1 Runs", with the choices that had made both methods too expensive.
- The training curves of the first run. `figures/w1-training.pdf` now shows the six trainings of the final run.
- The W0 bound of 5.1 million queries. Table 8 shows the effect of the counted trainings with W1 instead.
- The worked example under Eq. 4.
- The table of limits (Table 11, `tables/threats.tex`), on the wish of the teacher (2026-12-25). Its points are now the last paragraph of Section 6.3, or were already in Sections 3.1, 4.1, 5.3 and 6.3.
