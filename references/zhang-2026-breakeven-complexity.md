# Zhang et al. (2026): breakeven complexity of neural PDE solvers

## Source

- Title: Breakeven complexity: A new perspective on neural partial differential equation solvers
- Authors: Yijing Zhang (University of Wisconsin-Madison), Nicholas Roberts (Princeton University), Tanya Marwah (Google DeepMind), Mikhail Khodak (University of Wisconsin-Madison)
- Year and publication or preprint version: arXiv:2605.15399v2 [cs.LG], 8 Nov 2026. The PDF footer reads "40th Conference on Neural Information Processing Systems (NeurIPS 2026)" (p2). Crossref title searches on 2026-11-30 found no DOI for a proceedings version.
- DOI or source URL: https://arxiv.org/abs/2605.15399 (https://doi.org/10.48550/arXiv.2605.15399)
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v2 PDF, including Appendices A to G. No team member has read it yet.
- Access: full text
- Local file: `downloads/zhang-2026-breakeven-complexity/zhang-2026-breakeven-complexity.pdf`, SHA-256 7476b72fdb19c7972079d150744b3bdc8bb2029b27f893905afdcb5e2b55cc03

## Question and setting

The paper asks when it pays to train a neural PDE surrogate instead of running a classical solver at a lower fidelity with matched error (p1). It defines the breakeven complexity N* as the number of forward solves after which the learned solver is cheaper (Eq. 1, p4).

- Models: eight solvers trained on data. Four are trained directly (FFNO, EddyFormer, DISCO, DPOT). Four are foundation models fine-tuned for each task (Poseidon T, B, L and HalfWalrus) (Sec. 6, p7). No PINN.
- Problems: Navier-Stokes, Kuramoto-Sivashinsky (1D, 2D, 3D) and Gray-Scott from APEBench, solved with the GPU pseudo-spectral code Exponax, plus BreakFlow, a new flow benchmark with several obstacles, solved with the GPU code PyFR at Re (10, 160] (Sec. 5, p6; App. A).
- Hardware: NVIDIA L40S GPUs, FP32, no other jobs running at the same time, for data generation, training and inference (App. A p13; App. B p15). Both sides run on the same type of device.
- Cost unit: wall-clock seconds (Sec. 4.1, p4). The authors dropped FLOPs after profiling (App. D, p16-17). No energy.
- Classical comparison: the cheapest coarser setting of the same solver whose error is at most the learned model's error (Eq. 2, Sec. 4.3, p5).

## Claims we may use

- Definition: B = C_gen N_data + C_train, and N* = B / max{C_deltaB - C_inf, 0}. N* is infinite when inference is no cheaper than the classical solve with matched error (Sec. 3.3, Eq. 1, p4; Sec. 4.4, p5).
- Average-case and worst-case N* match the mean or the worst test nRMSE (Sec. 4.4, p6).
- Matching error: the cheapest classical setting with error at most eps_B, found by coarsening the grid by factors of 2, 4, ... and raising the time step at a near-constant Courant number (Eq. 2, Sec. 4.3, p5).
- Tuning is not in B: "The reported budget B includes data generation and the selected training run, excluding the parameter sweeps" (App. B, p15). The pretraining cost of the foundation models is also left out (Sec. 6, p7).
- Both sides use the same hardware. The authors note that "a monetary or power usage comparison could be used" if the classical side has to run on a CPU (Sec. 4.1, p5).
- Splitting the budget: hyperparameter and budget-split sweeps at small budgets (1K to 8K s) fit a Chinchilla-style error law, which predicts how to split data and training at larger budgets. The models are then trained and their errors measured. The authors say this "does not by itself establish globally optimal allocation or validate extrapolation" (App. C, p16).
- Example: on Navier-Stokes at B = 1000 s, FFNO has an average N* of 32,158 and Poseidon-T 27,918 (Fig. 1, p4; Table 2, p18).
- APEBench tasks need "hundreds of thousands" of calls (Sec. 6.3, p8). For example, FFNO on Navier-Stokes at B = 64,000 s has an average nRMSE of 0.0014 and an average N* of 1,629,536 (Table 2, p18). BreakFlow needs a few thousand calls, for example FFNO with an average N* of 3,068 at B = 420,000 s (Table 5, p21). Some model and task pairs never break even (INF), for example EddyFormer on Kuramoto-Sivashinsky (Table 3, p19).
- Time to make one trajectory: Navier-Stokes 0.0435 s, Kuramoto-Sivashinsky 2D 0.0667 s (1D 0.0004 s, 3D 2.7110 s), Gray-Scott 0.4751 s, and BreakFlow 136.9045 s (App. A, p13-14).
- N* falls as problems get harder. Across dimension, rollout length and Reynolds number at a fixed budget, the cost of the classical solve with matched error grows faster than the inference cost (Fig. 7 and 8, p9-10). For example, FFNO at B = 64,000 s has N* 7,346,417 on Kuramoto-Sivashinsky 2D against 94,378 on 3D (Table 6, p22).
- Seeds: three seeds for FFNO and Poseidon-T on all four benchmarks. The nRMSE varies, but "all three seeds match the same classical solver configuration", so N* is the same across seeds (App. G, Table 12, p22-23).
- Sensitivity to timing: as r = C_inf/C_deltaB gets close to 1, small changes in timing give large changes in N*, and an uncertainty interval is then the better thing to report (App. E, p17).
- Limits stated by the authors: N* depends on the hardware, how well the classical solver is implemented and the cost model. There are no out-of-distribution, shock-dominated or stationary problems (Sec. 7, p10).
- The paper says comparisons against classical solvers at several fidelities "has been done for PINNs [26, 10]", citing Sacchetti et al. 2022 and Grossmann et al. 2024 (p2).

## Relevance to this project

- GC2 and GC5 (parametric break-even, two or more accuracy targets): break-even with matched error on the same hardware at many budgets (and so many accuracy levels), with three seeds. But it is for models trained on data, not physics-trained models, and it uses wall-clock time only. Our reading: it does not close GC2 or GC5 for PINN-type models.
- GC1 and GC3 (metered energy, separate energy and runtime break-even): no energy. Power is named only as a possible cost unit for later.
- GC4 (tuning and failures charged): earlier notes said tuning was counted. The full text shows that the parameter sweeps are left out of B (App. B, p15). The spread across seeds is reported but not counted as cost.
- NC3 (checked predictor): the scaling fit at small budgets predicts budget splits and errors at large budgets, which are then measured. It does not predict N* itself. Our reading: this is partial earlier work, not a checked break-even predictor.
- NC2b (parameter-dimension study): changing the PDE's dimension (1D, 2D, 3D) moves N*, but this is the space dimension, not the number of parameters.

## Check status and gaps

- Corrections to the earlier note: the full author list is now given. The version read is v2 with a NeurIPS 2026 footer. Tuning sweeps are not counted (the earlier note said they were). The benchmarks are five APEBench settings (three equations, with 1D and 3D Kuramoto-Sivashinsky) plus BreakFlow.
- We read Figures 1 to 8 only through their captions and the matching appendix tables.
- No proceedings DOI was found in Crossref on 2026-11-30. Check the NeurIPS 2026 proceedings before the final citation.
