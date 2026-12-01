# Literature

The current evidence for the study. Everything here was written on 2026-11-30 from full-text reads, with AI assistance, and still needs a team member's check.

| File | Use it for |
|---|---|
| [literature-review.md](literature-review.md) | What earlier work shows, by theme |
| [evidence-table.csv](evidence-table.csv) | The literature review table: one row per paper (P01 to P59), with model, training, comparator, accuracy matching, energy method, hardware, costs charged, seeds, break-even, decision rule, predictor, key results with locations, and limits |
| [gap-analysis.md](gap-analysis.md) | The five gaps (G1 to G5), what is not a gap, and how the earlier claims were resolved |
| [gap-evidence.md](gap-evidence.md) | Study-by-study matrices behind each gap |
| [use-case-chip-thermal.md](use-case-chip-thermal.md) | Proposed real use case: steady thermal simulation of 3D chips (DeepOHeat), with equations, parameters and what would change in the plan (proposal, not yet approved) |
| [chip-thermal-feasibility.md](chip-thermal-feasibility.md) | How DeepOHeat implemented its model, the scaled equations in their code, the exact problems our model would learn (W0, W1, W1b), feasibility estimates, and a draft use-case paragraph with references (proposal, not yet approved) |
| [benchmark-equations.md](benchmark-equations.md) | Published benchmark equations checked as replacements for the W1 to W3 equations, with sources and pages (proposal, not yet approved) |

**How the evidence was found:** two documented searches, kept in [docs/reviews/](../reviews/README.md).
**Where each claim comes from:** the paper notes in [references/](../../references/README.md). Each note records the version read, the access level, the local file hash, and the page, section, or table for every claim.

## Evidence table columns

Values are `not reported` (checked and absent), `not accessible` (text not read), `not applicable`, or `uncertain`. Key columns:

- `access_level`: full-text, partial, abstract-only, or notes-only.
- `training_mode`: physics-only, data, data+physics, online from solver, or none.
- `accuracy_matching`: how, if at all, the two methods were held to the same accuracy.
- `energy_method`: counter, meter, estimate-from-TDP, tool-estimate, or none.
- `training_cost_counted`, `tuning_counted`, `failed_runs_counted`: what is charged to setup cost.
- `break_even`, `decision_rule`, `predictor`, `warm_start_hybrid`: what the paper reports on each, with locations.
- `claims_bearing`: which earlier claim IDs (GC1 to GC5, NC1 to NC5) the paper bears on. The [gap analysis](gap-analysis.md#4-how-the-earlier-claims-were-resolved) maps these to the current gaps G1 to G5.

## When adding a paper

Write a note with the [paper-note template](../../references/paper-note-template.md), add a row to the evidence table with the next P number, and update the gap analysis if the paper changes a gap. Do not renumber existing papers.
