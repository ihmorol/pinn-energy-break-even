# Eshaghi et al. (2026): NOWS, neural operator warm starts for iterative solvers

## Source

- Title: NOWS: Neural Operator Warm Starts for Accelerating Iterative Solvers
- Authors: Mohammad Sadegh Eshaghi, Cosmin Anitescu, Navid Valizadeh, Yizheng Wang, Xiaoying Zhuang, Timon Rabczuk
- Year and publication or preprint version: arXiv:2511.02481v4 (7 May 2026), read. Crossref title search on 2026-11-30 found the journal version: Computer Methods in Applied Mechanics and Engineering 458 (2026) 118989, issued August 2026. The journal text was not read; it may differ from v4.
- DOI or source URL: https://doi.org/10.1016/j.cma.2026.118989 ; https://arxiv.org/abs/2511.02481
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of arXiv v4 (main text and supplementary materials); not yet read by a human member
- Access: full text (arXiv v4, 34 PDF pages: 19 main, 15 supplementary)
- Local file: `downloads/eshaghi-2026-nows-warm-start/eshaghi-2026-nows-warm-start.pdf`, SHA-256 9dd16331ff64889c4dbf81ce497e2a4edddb12ff0382c7b848049193ad8ca7fb

## Question and setting

Can a trained neural operator give a better initial guess to a Krylov solver (mostly CG), so that the solver needs fewer iterations while keeping its own stopping rule? The operator (VINO, FNO or a multi-head neural operator) is trained offline. Problems: 2D Poisson with random source (finite differences, 64x64 to 512x512), 2D Darcy flow (FEM, 64x64 to 256x256), 2D linear elastic plate with random voids (isogeometric analysis, 200x200), 1D viscous Burgers (finite differences, 1024 points), and a 2D buoyant smoke plume with a CG pressure projection (64x64 and 256x256). Each problem has many new parameter queries (2000 Poisson test fields, 100 to 2000 Darcy fields, 50 plate geometries). Cost is wall-clock time only. No energy, no FLOPs. Hardware is not stated beyond an acknowledgement of "Compute Servers of TU Ilmenau" (p. 12).

## Claims we may use

- The reported NOWS runtime "includes both the neural network inference and the subsequent CG solver execution"; database generation and training are called offline costs and are left out of the main speedups (Sec. 3 intro, p. 5).
- The supplement defines a runtime break-even: T_offline = T_database + T_training, ΔT = T_CG - T_NOWS, N_BE = T_offline / ΔT (Sec. S2.4, PDF p. 23-24).
- Break-even for Poisson trained at 64x64: "approximately 188 runs for 64 × 64, 20 runs for 128 × 128, 3 runs for 256 × 256, and only a single simulation for 512 × 512" (Sec. S2.3, PDF p. 23; Table S4, PDF p. 24). Our check of Table S3: (19.95 s + 511.33 s) / (11.92 s - 9.09 s) = 187.7, which matches 188.
- Table S4 (Poisson, train/infer at the same resolution): 188 (64x64), 68 (128x128), 33 (256x256), 14 (512x512) solves. Training at 64x64 and inferring at 256x256 gives 3 solves (PDF p. 24).
- Table S5 (Darcy, same resolution): 434 (64x64), 84 (128x128), 48 (256x256) solves; 64x64 to 256x256 gives 5 (PDF p. 24).
- Table S6: plate with voids 11 solves; Burgers 10 solves; smoke plume 144 solves at 64x64 and 32 when the 64x64 model is used at 256x256 (PDF p. 24).
- Table S3 offline costs, for example Poisson 512x512: database 143.01 s, training 26454.66 s; plate with voids: database 180335.50 s, training 8480.28 s (PDF p. 23). The "Speedup" column is a percent time saving (23.6% to 86.86%), not a ratio.
- Accuracy is matched by using the same solver tolerance: "discretizations, boundary conditions, solver tolerances, and stopping criteria are kept identical" (Sec. 2.4, p. 4). Poisson stopping rule is ‖r_k‖/‖r_0‖ < 10^-5 (Sec. S3, PDF p. 25). Final relative L2 error 1.15 × 10^-6 with NOWS vs 7.9 × 10^-7 for the converged solver (PDF p. 26); Darcy 1.7 × 10^-6 vs 8.6 × 10^-7 (PDF p. 29).
- Relative time saving shrinks as the tolerance tightens (Sec. 3 intro, p. 5).
- Preconditioners tested with CG: none, Jacobi, SSOR, ICC, ILU (Sec. 3.3, p. 6). AMG and domain decomposition were not tested; "a systematic evaluation of NOWS in combination with multilevel preconditioners is an interesting direction for future work" (p. 7).
- Training is not physics-only in the supplement: the Poisson and Darcy VINO losses include a data term λ‖u_θ - u_true‖² and the Poisson loss is called "a mixed data-PDE variational energy functional" (Eq. 31 and 33, PDF p. 25 and 28). The main text Fig. 3a compares data-only, physics-only and hybrid training for Darcy (p. 6-7).
- Hyperparameters in Table S2 are "the ones that yielded the highest accuracy in our experiments" (PDF p. 22). The search cost is not reported or charged.
- Burgers: mean time per solve 9.62 s (CG) vs 4.75 s (NOWS) (Sec. 3.5, p. 11). Smoke plume: "69,703 total iterations across 150 successful runs" without NOWS, 294.74 s vs 93.85 s mean runtime (Sec. 3.6, p. 11).
- Limitation stated by the authors: "for scenarios involving only a few simulations, this cost may not be fully amortized" (Sec. 4, p. 12).

## Relevance to this project

- GC2 and NC5: this is a warm-start break-even that charges data generation and training, so a "no warm-start break-even" claim is false as worded. It is runtime only, with no energy, no seeds and no AMG baseline, so a narrower NC5 (energy, physics-only, AMG-level baseline) still stands.
- GC5: break-even is given at one tolerance per case (10^-5 relative residual for Poisson). Runtime savings are shown at several tolerances in figures, but the break-even tables are not repeated per tolerance.
- GC4: hyperparameter search and the "150 successful runs" wording suggest tuning and possible failures are not charged. Our reading: the break-even counts are lower bounds on the real cost.
- NC2b and our design: the paper shows that break-even falls fast with inference resolution (188 to <1 solves for Poisson). Our reading: problem size can move break-even more than the method choice does, so our study should report the grid size with every N*.
- GC1: no energy measurement of any kind.

## Check status and gaps

- Confirmed from the v4 PDF: Sec. S2.3 and Table S3 (PDF p. 23), Sec. S2.4 and Tables S4 to S6 (PDF p. 23-24). The prompt's "S2.4 and Table S3" label is right; the 188 value appears in both S2.3 text and Table S4.
- Conflicts inside the paper: Table S3 gives CG 11.92 s and NOWS 9.09 s for Poisson 64x64, but Sec. S3 says the CG "average wall time of 33.89 s" and NOWS 25.83 s (PDF p. 25). The smoke plume main text gives 294.74 s vs 93.85 s (about 68% saving), while Table S7 gives 290.38 s vs 74.75 s (74.3%) at 256x256 (PDF p. 34). It is not clear whether Table S3 times are per solve or summed over a test set.
- Hardware (CPU or GPU, model) for training and for the solves is not reported. Same-hardware status is unknown.
- No seeds, no repeated training runs; spread is shown only across test inputs (violin plots).
- Journal version (CMAME 458, 118989) not read.
