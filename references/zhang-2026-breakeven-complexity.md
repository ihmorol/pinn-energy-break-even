# Zhang et al. (2026): breakeven complexity of neural PDE solvers

## Source

- Title: Breakeven complexity: A new perspective on neural partial differential equation solvers
- Authors: Yijing Zhang (University of Wisconsin-Madison), Nicholas Roberts (Princeton University), Tanya Marwah (Google DeepMind), Mikhail Khodak (University of Wisconsin-Madison)
- Year and publication or preprint version: arXiv:2605.15399v2 [cs.LG], 8 Nov 2026. The PDF footer reads "40th Conference on Neural Information Processing Systems (NeurIPS 2026)" (p2). Crossref title searches on 2026-11-30 found no DOI for a proceedings version.
- DOI or source URL: https://arxiv.org/abs/2605.15399 (https://doi.org/10.48550/arXiv.2605.15399)
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of the arXiv v2 PDF including Appendices A to G. Not yet read by a human member.
- Access: full text
- Local file: `downloads/zhang-2026-breakeven-complexity/zhang-2026-breakeven-complexity.pdf`, SHA-256 7476b72fdb19c7972079d150744b3bdc8bb2029b27f893905afdcb5e2b55cc03

## Question and setting

The paper asks when it pays to train a neural PDE surrogate rather than run a classical solver at a lower, error-matched fidelity (p1). It defines breakeven complexity N* as the number of forward solves before the learned solver is cheaper (Eq. 1, p4).

- Models: eight data-trained solvers. Four are supervised (FFNO, EddyFormer, DISCO, DPOT). Four are foundation models fine-tuned per task (Poseidon T, B, L and HalfWalrus) (Sec. 6, p7). No PINN.
- Problems: Navier-Stokes, Kuramoto-Sivashinsky (1D, 2D, 3D) and Gray-Scott from APEBench, solved with the GPU pseudo-spectral Exponax code, plus BreakFlow, a new multi-obstacle flow benchmark solved with the GPU code PyFR at Re (10, 160] (Sec. 5, p6; App. A).
- Hardware: NVIDIA L40S GPUs, FP32, no concurrent jobs, for data generation, training and inference (App. A p13; App. B p15). Both sides on the same device type.
- Cost unit: wall-clock seconds (Sec. 4.1, p4). FLOPs were rejected after profiling (App. D, p16-17). No energy.
- Classical comparator: the cheapest coarsened configuration of the same solver whose error is at most the learned error (Eq. 2, Sec. 4.3, p5).

## Claims we may use

- Definition: B = C_gen N_data + C_train, and N* = B / max{C_deltaB - C_inf, 0}, infinite when inference is no cheaper than the error-matched classical solve (Sec. 3.3, Eq. 1, p4; Sec. 4.4, p5).
- Average-case and worst-case N* match on mean or worst test nRMSE (Sec. 4.4, p6).
- Error matching: the cheapest classical configuration with error at most eps_B, built by coarsening the grid by factors 2, 4, ... and raising the time step at near-constant Courant number (Eq. 2, Sec. 4.3, p5).
- Tuning is not in B: "The reported budget B includes data generation and the selected training run, excluding the parameter sweeps" (App. B, p15). Pretraining cost of foundation models is also excluded (Sec. 6, p7).
- Same hardware for both sides. The authors note that "a monetary or power usage comparison could be used" if the classical side must run on CPU (Sec. 4.1, p5).
- Budget allocation: hyperparameter and allocation sweeps at small budgets (1K to 8K s) fit a Chinchilla-style error law, which predicts the data allocation at larger budgets. The models are then trained and their errors measured. The authors say this "does not by itself establish globally optimal allocation or validate extrapolation" (App. C, p16).
- Example: on Navier-Stokes at B = 1000 s, FFNO average N* = 32,158 and Poseidon-T 27,918 (Fig. 1, p4; Table 2, p18).
- APEBench tasks need "hundreds of thousands" of calls (Sec. 6.3, p8). For example, FFNO on Navier-Stokes at B = 64,000 s has average nRMSE 0.0014 and average N* 1,629,536 (Table 2, p18). BreakFlow needs a few thousand calls, for example FFNO average N* 3,068 at B = 420,000 s (Table 5, p21). Some model-task pairs never break even (INF), for example EddyFormer on Kuramoto-Sivashinsky (Table 3, p19).
- Per-trajectory generation times: Navier-Stokes 0.0435 s, Kuramoto-Sivashinsky 2D 0.0667 s (1D 0.0004 s, 3D 2.7110 s), Gray-Scott 0.4751 s, BreakFlow 136.9045 s (App. A, p13-14).
- N* falls as problems get harder: across dimension, rollout length and Reynolds number at a fixed budget, the error-matched classical cost grows faster than inference cost (Fig. 7 and 8, p9-10). Example: FFNO at B = 64,000 s, Kuramoto-Sivashinsky 2D N* 7,346,417 against 3D N* 94,378 (Table 6, p22).
- Seeds: three seeds for FFNO and Poseidon-T on all four benchmarks. nRMSE varies but "all three seeds match the same classical solver configuration", so N* is identical across seeds (App. G, Table 12, p22-23).
- Timing sensitivity: as r = C_inf/C_deltaB approaches 1, small timing changes give large changes in N*, and an uncertainty interval is then more appropriate (App. E, p17).
- Stated limits: N* depends on hardware, the quality of the classical implementation, and the cost model. No out-of-distribution, shock-dominated or stationary problems (Sec. 7, p10).
- The paper says varying-fidelity classical comparison "has been done for PINNs [26, 10]", citing Sacchetti et al. 2022 and Grossmann et al. 2024 (p2).

## Relevance to this project

- GC2, GC5: error-matched break-even on the same hardware at many budgets (so many accuracy levels) with three seeds. It is for data-trained models, not physics-trained ones, and in wall-clock only. Our reading: it does not close GC2 or GC5 for PINN-type models.
- GC1, GC3: no energy. Power is named only as a possible future cost unit.
- GC4: earlier notes said tuning was counted. The full text shows the parameter sweeps are excluded from B (App. B, p15). Seed spread is reported but not charged.
- NC3: the small-budget scaling fit predicts allocations and errors at large budgets, which are then measured. It is not a predictor of N* itself. Our reading: partial prior work, not a checked break-even predictor.
- NC2b: dimension changes of the PDE (1D, 2D, 3D) move N*, but this is spatial dimension, not parameter dimension.

## Check status and gaps

- Corrected from the earlier note: the full author list is now given; the version read is v2 with a NeurIPS 2026 footer; tuning sweeps are not charged (the earlier note said they were); the benchmarks are five APEBench settings (three equations, with 1D and 3D Kuramoto-Sivashinsky) plus BreakFlow.
- Figures 1 to 8 were read only through captions and the matching appendix tables.
- No proceedings DOI was found in Crossref on 2026-11-30. Check the NeurIPS 2026 proceedings before final citation.
