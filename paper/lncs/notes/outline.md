> Planning outline written before the first draft. The paper was shortened on 2026-12-03 (see `removed-material.md`); section titles are now Introduction, Related Work, Method, Implementation, Expected Results and Conclusion, and the table list is in `traceability.md` and the compiled PDF.

# One-page outline

Checked against docs/research-plan.md (goal, C1 to C5, Q1 to Q7, scope, stages, limits of claims) on 2026-12-03 before drafting. Result of the check is at the end.

| Sec. | Main point | Opener idea | Bridge to next | Tables and figures |
|---|---|---|---|---|
| Abstract | Spine in about 230 words: problem, gap, measurement design, hypotheses, meaning | — | — | 5 keywords |
| 1 Introduction (≤2 pp) | Inference speedups hide training energy; nobody has metered both sides; we measure the existing break-even in joules | A chip designer's layout search needs many temperature solves; a trained PINN answers fast, but only after it is trained | "To show that these gaps are real, the next section compares the published work cell by cell." | none |
| 2 Related Work and Gap Analysis (≤2 pp prose) | Five themes; each solves part of the problem and leaves energy, the full ledger, or the physics-trained case open | The gaps claimed above should come from the record, so we group the published work by what it measures | "The methodology answers G1 to G5 in that order." | Table 1 short literature comparison (+ Table A.1 full, appendix); Table 2 gap summary |
| 3 Methodology (flexible) | The formula is borrowed; the contribution is what goes into each term and how it is metered | Notation first, then one subsection per gap | "The next section shows how each part is built in code and which values are fixed." | Table 3 notation; Table 4 cost ledger (what is charged where); Table 5 design choices; Fig. 1 overview (methodology-flowchart); Fig. 2 outcome classes (schematic, no data) |
| 4 Implementation | What exists in code, what each script measures, the machine, how to rerun it | The method only counts if its values can be traced to files | "With the harness fixed, we can state in advance what each run would have to show." | Table 6 configuration; Table 7 energy measurement setup; Table 8 experiment matrix; Table 9 implementation status |
| 5 Results (Expected) | Hypotheses with support and refute rules; empty result tables in the final layout | Nothing is measured on W1 yet; this section fixes what will count as evidence. Sec. 5.3 reports the W0 pilot, where the PINN missed its gate | "We close by tying these hypotheses back to the gaps and listing what could still mislead us." | Table 10 hypotheses; Table 11 pilot and verification checks (TBD); Table 12 W1 break-even (TBD); Table 13 ledger, predictor and warm start (TBD); Table 14 Stage 2 map (TBD); Fig. 3 placeholder cost lines; Fig. 4 placeholder map |
| 6 Conclusion (≤2 pp) | Problem, gaps, design, expectations, limits, next steps | Return to the designer's question | — (end) | Table 15 threats to validity |
| Appendix A | Full literature comparison | — | — | Table A.1 |

## Contributions (same order and scope in Sec. 1, Sec. 3 and Sec. 6)

- C1 A protocol and harness that meter the energy and runtime break-even of a physics-trained PINN against an error-matched classical solver on one machine, with tuning and failed runs charged (G1, G2). Main claim.
- C2 A plan for a break-even map over accuracy targets, parameter dimension, PDE type and device placement (G3); Stage 1 covers targets and placement on W1.
- C3 A pilot predictor of N*, frozen before the trials and then checked (G4).
- C4 A physics-trained warm start charged in the same energy break-even (G5).
- C5 The open harness and run records (deliverable, not a novelty claim).

## Check against the research plan

- Goal and contributions C1 to C5 match research-plan Sec. 1 and 3. Questions Q1 to Q7 map to H1 to H8 (Q1→H3, Q2→H1, Q3→H4, Q4→interval widths in Table 12, Q5→H7, Q6→H5, H6, Q7→H8).
- Workloads limited to W0, W1, W1b, W2, optional W3. No new workload or method is added. W1 is described as our own test chip (its values come from a preprint, which is not cited).
- Stage 1 and Stage 2 kept apart; Stage 2 is presented as planned and not implemented.
- Limits of claims (research-plan Sec. 10): no claim that PINNs win, that a break-even exists, or that energy and runtime rankings differ; these appear only as hypotheses.
- Novelty: the formula and decision rules are cited as earlier work (published sources only: McGreivy and Hakim Eq. 1, Winkler and Stoll Eqs. 26 to 27); the claim is the measurement.
