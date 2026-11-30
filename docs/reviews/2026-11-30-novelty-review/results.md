# Novelty review results

**Run:** 2026-11-30, by Claude Code (AI agent). Not yet checked by a team member.
**Protocol:** [protocol.md](protocol.md). **Studies that decide a claim:** [key-studies.csv](key-studies.csv).
**Scripts:** [search/](search/) (tests in `tests/test_novelty_screen.py`). Raw downloads are under the ignored `downloads/novelty-2026-11-30/`; working files under the ignored `outputs/novelty-review/`.

## 1. Search and selection

| Source | Queries | Raw records |
|---|---|---:|
| Semantic Scholar bulk search | S2-DEC 892, S2-PRED 340, S2-WARM 398, S2-BENCH 281 | 1,911 |
| OpenAlex keyword search | OA-DEC 329, OA-PRED 457, OA-WARM 369, OA-BENCH 557 | 1,712 |
| arXiv API | AX-DEC 92, AX-PRED 79, AX-WARM 114, AX-BENCH 103, AX-NEW 1 | 389 |
| OpenAlex forward citations | Grossmann 2024 392, McGreivy and Hakim 2024 272, Zhang 2026 1, Winkler and Stoll 2026 (journal) 1, Sun 2026 1; Huang 2026 and Li 2026 had none; the Winkler arXiv record was not in OpenAlex | 667 |

| Step | Records |
|---|---:|
| Records identified | 4,679 |
| Unique after merging by DOI, then title and year | 3,359 |
| Passed the per-claim filter | 1,765 |
| Titles screened (ranking cutoff per claim, all NC3 records kept) | 885 |
| Abstracts read | 83 |
| Full texts checked | 6 (plus 2 SSRN papers that refused access) |

The update query for GC1 to GC5 (arXiv, 2026-11-23 to 2026-11-30) found one record, which is not relevant. Of the 885 titles, 71 had already been screened in the 2026-11-23 review. The 48 high-scoring energy or break-even titles not seen before all use "energy" as a physical quantity (buildings, materials, power systems) or are PINN applications without a classical cost comparison. None changes a GC verdict.

## 2. Verdict for each claim

| Claim | Verdict | Deciding studies |
|---|---|---|
| NC1 Full fair-comparison protocol (matched accuracy, metered energy, tuning and failures charged, seeds, break-even) for a PINN-type model | **Holds within this search.** No study meets more than three of the seven conditions. | Li et al. 2026 (break-even, physics-only, no matched accuracy, energy or seeds); Jediný 2025 (energy estimated from TDP); Zhang et al. 2026 (error-matched, same hardware, no PINN, no energy). Shapovalov 2026 and Huang et al. 2026 *recommend* charging tuning and failures but measure nothing of the kind for a PINN. |
| NC2 Break-even map for physics-informed models across problems and accuracy targets | **Holds for physics-informed models.** Partly met for neural operators. | Zhang et al. 2026: break-even over six PDE families and several training budgets, but supervised and foundation models only. Huang and Stuart 2026: neural operators across problems and accuracy, with training treated as already paid. Single-solve multi-problem comparisons exist for physics-informed methods (Grossmann et al. 2024; PIELM against FEM, IEEE Access 2026), but with no repeated-query break-even. |
| NC2b How parameter dimension moves the break-even | **Holds within this search.** No study found. | None. |
| NC3 A predictor of break-even from cheap or a priori quantities, checked against measurement | **Partly met.** The missing pieces are a physics-trained model and a predictor proposed and tested as a method. | Huang et al. 2026 give an a priori order-of-magnitude estimate (Sec. 4.4) and then report that the measured N* was higher "because the estimate understated training cost" (Sec. 4.6). Their Eq. (2) predicts N* for other training-set sizes from one completed training run. Zhang et al. 2026 extrapolate the best data allocation from small-budget runs (Sec. 4.2), which is not a break-even prediction. |
| NC4 A decision procedure for choosing a physics-informed model or a classical solver, with energy | **Partly met. Energy is the only missing condition.** | Huang et al. 2026: decision rules that cover PINNs (Sec. 6, rule iv), in solve units, wall-clock and GPU-hours. Shapovalov 2026: break-even condition with architecture searches, unsuccessful runs and fallback probability charged, and the rule "the least costly complete workflow that meets the declared accuracy" (Sec. 5 and 8), with hypothetical numbers only. Zhang et al. 2026: "prefer the classical solver" below the break-even count (Fig. 1). |
| NC5 Break-even for a physics-informed warm start or preconditioner, with training charged | **Falsified as worded** (the wording said "physics-informed or neural"). **Holds in a narrower form.** | NOWS (2025 preprint; CMAME 2026): neural operator warm start with a break-even of about 188 runs including data generation and training (Sec. S2.4, from the reader's summary of the supplement; arithmetic checked against Table S3). Its training uses data plus physics, the baselines are CG with Jacobi, SSOR, ICC or ILU (no AMG), and there is no energy. Physics-only warm starts exist (Sun et al. 2026; PFEM 2026; label-free HINTS 2024; PINN-MG 2024), but none found charges training in a break-even. |

## 3. What this means for the reshaped goal

**Not new, and the report must say so:**

- The break-even formula. Huang et al. 2026, Zhang et al. 2026, Winkler and Stoll 2026 and Shapovalov 2026 all give the same S + N·e form. Shapovalov 2026 even charges failed runs and architecture searches in it.
- A decision framework as such. At least three 2026 papers give decision rules for learned against classical solvers, and Huang et al. and Shapovalov cover PINNs.
- Recommending fair-comparison rules (matched accuracy, strong baselines, tuning charged). McGreivy and Hakim 2024, Huang et al. 2026, Zhang et al. 2026 and Shapovalov 2026 already recommend them.
- A neural warm-start break-even. NOWS reports one.

**Still open, so these are where the contribution has to be:**

1. **Measured energy.** No decision framework or break-even study found uses energy. GC1 still holds only because of the word "metered" (Jediný 2025 estimates from TDP).
2. **Physics-trained models measured under the full protocol.** The frameworks above are either analytical (Shapovalov), for supervised models (Zhang), or measured only on an untuned FNO (Huang). Nobody has *measured* what they recommend for a PINN.
3. **A break-even map for physics-informed models** across problems and accuracy targets, and the effect of parameter dimension.
4. **Whether a cheap pilot can predict N\*.** Huang et al. report that their a priori estimate understated training cost. So the question is real and the answer is not obvious, which makes it worth testing. It could also come out negative.
5. **A physics-only warm start charged in a break-even, in energy, against an AMG-level baseline.** NOWS used data plus physics, runtime only and weaker baselines.

**Bottom line:** the decision framework is not the novelty, because others have proposed it in 2026. The novelty is the **measurement**: energy, physics-trained models, the full cost ledger, several problems and accuracy targets, and a test of whether the framework's predictions hold. Framed as an empirical test of frameworks others have proposed, the study fills a gap the literature itself points to. Framed as a new framework, it would not be new.

## 4. Speed of the field

Most of the deciding studies appeared in 2026. Huang et al. (October), Shapovalov (October), Li et al. (November) and the Zhang et al. v2 (November) are all from the last two months, and all are preprints. A study that measures what they propose has a window, but it may not stay open long.

## 5. Limits

- One AI reader, no second reviewer. The deciding studies need a team member's check.
- Several full-text answers rest on a page reader's summary of the parts it could not show verbatim (marked in key-studies.csv). The NOWS break-even of 188 runs is one of them. Check it on the PDF before citing.
- Two SSRN papers could not be read: a decision tree for neural PDE solver selection (SSRN 7620452) and a paper on under-resolved references (SSRN 7549397). The first could bear on NC4. A team member should open it in a browser.
- Title and abstract search, with ranking cutoffs before title screening (the cutoffs are in `outputs/novelty-review/zone2.csv`). Scopus and Web of Science were not searched.
- "Holds within this search" means not found, not proven absent.
