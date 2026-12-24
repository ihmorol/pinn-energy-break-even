# Gap-to-result traceability

> **Out of date since 2026-12-24.** The draft has a new structure. See [outline.md](outline.md), Sec. 5 and 6, for where each figure and number comes from now. The rows below on W0, the chip figures and the two DeepOHeat papers are still right.

Each gap is introduced in Section 1, shown in Section 2, answered by a method part in Section 3, built in Section 4, tested by a hypothesis in Section 5, and revisited in Section 6. Numbers refer to the compiled paper/lncs/main.pdf after the 2026-12-22 revision. Section 3 follows Fig. 1 and has two subsections: 3.1 covers groups 1 to 3 (problem, classical baseline, PINN) and 3.2 covers group 4 (gate, measurement, break-even). H1 to H8 are rows 1 to 8 of Table 5. Gap IDs follow docs/literature/gap-analysis.md. The paper no longer prints the G and C codes; they are used only in this note, in the order of the two lists in Section 1.

| Gap | Introduced (Sec. 1) | Shown (Sec. 2) | Method part (Sec. 3) | Implementation part (Sec. 4) | Hypothesis (Sec. 5) | Conclusion point (Sec. 6) |
|---|---|---|---|---|---|---|
| G1 No energy measured for both a neural PDE solver and a classical solver | Gap list (G1); C1 | Table 1 energy column; Table 2 | 3.1 counters and classical sweep, chosen by J and by s | 4.1 Code and Energy Readings | H1, H6 | Para. 1 (G1); limits in para. 3 |
| G2 No physics-trained break-even with the full training cost | Gap list (G2); C1 | Table 1 break-even and "Tuning, failures" columns; Table 2 | PINN tuning and training; held-out gate, Algorithm 1; setup cost, Eq. (6) | 4.1 (the analysis counts every attempt) | H2, H3 | Para. 1 (G2), para. 2 (C1) |
| G3 No break-even map across targets, parameters, PDE and device | Gap list (G3); C2 | Table 2 | Break-even outcome, Algorithm 2; last paragraph (targets, devices, W1b, W2) | 4.1 (Stage 2 not written yet) | H4, H5, H6 | Para. 2 (C2); next steps |
| G4 No pilot predictor checked against measurement | Gap list (G4); C3 | Table 2 | Pilot predictor, Eq. (4); prediction check in Algorithm 2 | Table 7 (predictor row) | H7 | Para. 2 (C3); next steps |
| G5 No physics-trained warm start charged in energy | Gap list (G5); C4 | Table 1 (NOWS row); Table 2 | Warm-start paragraph; Eq. (5) | Table 7 (warm-start row) | H8 | Para. 2 (C4) |

## Where the results come from

All result figures and tables are made from committed records. None holds a W1 break-even count.

| Item in the paper | Made by | Data |
|---|---|---|
| Table 1 (literature) | By hand | `docs/literature/evidence-table.csv` and `references/`. DeepOHeat rows checked on 2026-12-22 in arXiv 2302.12949v1 (Secs. V-A, V-B: about 2 min per Celsius 3D run, 1200x on the same CPU, about 2 h of training) and arXiv 2504.03955v2 (Tables I to III; Sec. VI-C2 and Table III: 1,000 layout steps, 4.94 h with the classical solver). "About 60 simulations" in Sec. 1 is our own division, 2 h by 2 min. 0.47 h for W0 is the 1692 s of the 15 training windows |
| Fig. 1 (protocol) | `figures/src/method-overview.html` | The team's own diagram as committed on 2026-12-03. It shows the plan; the text of Sec. 3 names the two points that changed (Windows Energy Meter, 12 validation pairs for W1) |
| Figs. 2 to 4 (W1 chip, heat flow, cooling) | `figures/src/make_chip.py` | Classical solves on 100 x 100 x 55 cells through `docs/figures/chip-heat-animation/compute_fields.py`; corner peaks checked against its `checks.json`, heat out checked against 13 mW. Illustration only, no run record |
| Fig. 5 (states of an attempt) | `figures/attempt-states.tex` | Drawn by hand from `pinn.train`, `train_pinn.py`, `gate.py` and `run_trials.py` |
| Figs. 6 and 7 (W0 pilot) | `figures/src/make_w0_pilot.py` | Records and raw outputs of 2026-12-09 |
| Fig. 8 (W0 gates) | `figures/src/make_results.py` | Four gate records; validation errors from research plan Sec. 8 |
| Fig. 9 (setup cost and bound, Eq. 8) | `figures/src/make_results.py` | 15 training records and the classical trial at 1e-2 |
| Table 8 (W0), Fig. 10 and Table 9 (W1 cost terms) | `figures/src/make_results.py` | W0 gate and trial records; four step-cost records; sweep and reference values from research plan Sec. 8 |
| Fig. 11 (study energy) | `figures/src/make_results.py` | Run windows of all records with energy |

The script prints the derived numbers used in Sections 5 and 6, so a changed record shows up as a changed number.

Contributions C1 to C5 appear in the same order in Section 1 (list), Section 3 (by topic, in the order of Fig. 1), Section 4.2 (C5) and Section 6 (para. 2).
