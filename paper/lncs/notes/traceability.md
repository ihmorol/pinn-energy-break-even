# Gap-to-result traceability

Each gap is introduced in Section 1, shown in Section 2, answered by a method part in Section 3, built in Section 4, tested by a hypothesis in Section 5, and revisited in Section 6. Section, table and figure numbers refer to the compiled paper/lncs/main.pdf (checked after the final build). Gap IDs follow docs/literature/gap-analysis.md.

| Gap | Introduced (Sec. 1) | Shown (Sec. 2) | Method part (Sec. 3) | Implementation part (Sec. 4) | Hypothesis (Sec. 5) | Conclusion point (Sec. 6) |
|---|---|---|---|---|---|---|
| G1 No energy measured for both a neural PDE solver and a classical solver at matched accuracy | Para. 3 (G1); contribution C1 | Table 1 energy column (18 of 19 "Not reported"); Table 2 row G1 | 3.3 Energy over one declared boundary; 3.5 baseline chosen once by J and once by s | 4.4 Energy measurement (`measure.py`, `run_trials.py`); Table 7 | H1 (N*_J vs N*_s), H6 (placement) | Para. 3, G1 sentence; limits in para. 4 (AMD RAPL model-based, no DRAM, no wall meter) |
| G2 No break-even for a physics-trained model under a full cost ledger | Para. 3 (G2); C1 | Table 1 break-even and "Tuning, failed" columns; Table 2 row G2 | 3.2 Cost lines, Eq. (3) S_P; Table 4 ledger; 3.4 shared gate; 3.6 PINN and its full ledger | 4.3 PINN and training ledger; 4.5 `analyze.py` charges every attempt | H2 (ledger moves N*), H3 (W1 crossing in measured range) | Para. 3, G2 sentence; one machine, three seeds in para. 4 |
| G3 No break-even map across targets, parameter dimension, PDE type and device | Para. 3 (G3); C2 | Table 2 row G3 | 3.7 Break-even map | Table 9 (Stage 2 rows); Table 6 (W1b, W2 not implemented) | H4 (target), H5 (m, Stage 2), H6 (placement) | Para. 3, G3 sentence; next steps (Stage 2) in para. 5 |
| G4 No pilot predictor of N* checked against measurement | Para. 3 (G4); C3 | Table 2 row G4 | 3.8 Pilot predictor, Eq. (7), factor f | 4.5 `predict_break_even.py` | H7 (ratio within [1/f, f]) | Para. 3, G4 sentence; predictor frozen before W1 trials in para. 5 |
| G5 No physics-trained warm start charged in an energy break-even against an AMG-level solver | Para. 3 (G5); C4 | Table 1 hybrid rows; Table 2 row G5 | 3.9 Warm start | 4.4 `run_trials.py` method "warm"; Table 6 notes warm-start N* not yet in `analyze.py` | H8 (warm start breaks even sooner) | Para. 3, G5 sentence |

Contributions appear in the same order and scope in Section 1 (C1 to C5 list), Section 3 (3.2 to 3.6 for C1, 3.7 for C2, 3.8 for C3, 3.9 for C4; C5 in 4.6) and Section 6 (para. 2).
