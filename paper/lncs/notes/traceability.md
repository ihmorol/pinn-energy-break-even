# Gap-to-result traceability

Each gap is introduced in Section 1, shown in Section 2, answered by a method part in Section 3, built in Section 4, tested by a hypothesis in Section 5, and revisited in Section 6. Numbers refer to the compiled paper/lncs/main.pdf after the shortening revision. Gap IDs follow docs/literature/gap-analysis.md.

| Gap | Introduced (Sec. 1) | Shown (Sec. 2) | Method part (Sec. 3) | Implementation part (Sec. 4) | Hypothesis (Sec. 5) | Conclusion point (Sec. 6) |
|---|---|---|---|---|---|---|
| G1 No energy measured for both a neural PDE solver and a classical solver | Para. 3 (G1); C1 | Table 1 energy column; "Gaps" paragraph; Table 2 | 3.3 Energy Measurement; 3.5 baseline chosen by J and by s | 4.2 Hardware and Energy Measurement; Table 5 | H1, H6 | Para. 1 (G1); limits in para. 3 |
| G2 No physics-trained break-even with the full training cost | Para. 3 (G2); C1 | Table 1 break-even and "Tuning, failed" columns; Table 2 | 3.2 Cost Model, Eq. (3); 3.4 accuracy gate; 3.6 PINN and Training Cost | 4.1 Software (analysis charges every attempt) | H2, H3 | Para. 1 (G2), para. 2 (C1) |
| G3 No break-even map across targets, parameters, PDE and device | Para. 3 (G3); C2 | Table 2 | 3.7 Break-Even Map | Table 7 (Stage 2 row); 4.1 notes Stage 2 not implemented | H4, H5, H6 | Para. 2 (C2); next steps |
| G4 No pilot predictor checked against measurement | Para. 3 (G4); C3 | Table 2 | 3.8 Pilot Predictor, Eq. (7) | 4.1 (`crossover.py`); Table 7 (tuning and predictor row) | H7 | Para. 2 (C3); next steps |
| G5 No physics-trained warm start charged in energy | Para. 3 (G5); C4 | Table 1 (NOWS row); Table 2 | 3.9 Warm Start | 4.2 (trial script passes the PINN guess to CG) | H8 | Para. 2 (C4) |

Contributions C1 to C5 appear in the same order in Section 1 (list), Section 3 (3.2 to 3.6 for C1, 3.7 for C2, 3.8 for C3, 3.9 for C4), Section 4.3 (C5) and Section 6 (para. 2).
