# Eshaghi et al. (2026): NOWS, neural operator warm starts for iterative solvers

## Source

- Title: NOWS: Neural Operator Warm Starts for Accelerating Iterative Solvers
- Authors: Mohammad Sadegh Eshaghi, Cosmin Anitescu, Navid Valizadeh, Yizheng Wang, Xiaoying Zhuang, Timon Rabczuk
- Year and publication or preprint version: we read arXiv:2511.02481v4 (7 May 2026). A Crossref title search on 2026-11-30 found the journal version: Computer Methods in Applied Mechanics and Engineering 458 (2026) 118989, issued August 2026. We did not read the journal text, and it may differ from v4.
- DOI or source URL: https://doi.org/10.1016/j.cma.2026.118989 ; https://arxiv.org/abs/2511.02481
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v4 text (main text and supplementary materials). No team member has read it yet.
- Access: full text (arXiv v4, 34 PDF pages: 19 main, 15 supplementary)
- Local file: `downloads/eshaghi-2026-nows-warm-start/eshaghi-2026-nows-warm-start.pdf`, SHA-256 9dd16331ff64889c4dbf81ce497e2a4edddb12ff0382c7b848049193ad8ca7fb

## Question and setting

The paper asks whether a trained neural operator can give a Krylov solver (mostly CG) a better starting guess, so that the solver needs fewer iterations while it keeps its own stopping rule. The operator (VINO, FNO or a multi-head neural operator) is trained beforehand.

The problems are: 2D Poisson with a random source (finite differences, 64x64 to 512x512), 2D Darcy flow (FEM, 64x64 to 256x256), a 2D linear elastic plate with random voids (isogeometric analysis, 200x200), 1D viscous Burgers (finite differences, 1024 points), and a 2D rising smoke plume with a CG pressure step (64x64 and 256x256). Each problem has many new parameter queries (2000 Poisson test fields, 100 to 2000 Darcy fields, 50 plate shapes). Cost is wall-clock time only, with no energy and no FLOPs. The hardware is not stated. The only hint is a thank-you to the "Compute Servers of TU Ilmenau" (p. 12).

## Claims we may use

- The reported NOWS run time "includes both the neural network inference and the subsequent CG solver execution". Making the database and training are called offline costs and are left out of the main speed-ups (Sec. 3 intro, p. 5).
- The supplement defines a runtime break-even: T_offline = T_database + T_training, ΔT = T_CG - T_NOWS, N_BE = T_offline / ΔT (Sec. S2.4, PDF p. 23-24).
- Break-even for Poisson trained at 64x64: "approximately 188 runs for 64 × 64, 20 runs for 128 × 128, 3 runs for 256 × 256, and only a single simulation for 512 × 512" (Sec. S2.3, PDF p. 23; Table S4, PDF p. 24). Our check with Table S3: (19.95 s + 511.33 s) / (11.92 s - 9.09 s) = 187.7, which matches 188.
- Table S4 (Poisson, trained and used at the same resolution): 188 (64x64), 68 (128x128), 33 (256x256) and 14 (512x512) solves. Training at 64x64 and using the model at 256x256 gives 3 solves (PDF p. 24).
- Table S5 (Darcy, same resolution): 434 (64x64), 84 (128x128) and 48 (256x256) solves. Training at 64x64 and using it at 256x256 gives 5 (PDF p. 24).
- Table S6: the plate with voids breaks even at 11 solves and Burgers at 10. The smoke plume breaks even at 144 solves at 64x64, and at 32 when the 64x64 model is used at 256x256 (PDF p. 24).
- Offline costs in Table S3, for example Poisson 512x512: database 143.01 s, training 26454.66 s. Plate with voids: database 180335.50 s, training 8480.28 s (PDF p. 23). The "Speedup" column is the percent of time saved (23.6% to 86.86%), not a ratio.
- Accuracy is matched by using the same solver tolerance: "discretizations, boundary conditions, solver tolerances, and stopping criteria are kept identical" (Sec. 2.4, p. 4). The Poisson stopping rule is ‖r_k‖/‖r_0‖ < 10^-5 (Sec. S3, PDF p. 25). The final relative L2 error is 1.15 × 10^-6 with NOWS against 7.9 × 10^-7 for the solver run to convergence (PDF p. 26). For Darcy it is 1.7 × 10^-6 against 8.6 × 10^-7 (PDF p. 29).
- The share of time saved gets smaller as the tolerance gets tighter (Sec. 3 intro, p. 5).
- Preconditioners tested with CG: none, Jacobi, SSOR, ICC and ILU (Sec. 3.3, p. 6). AMG and domain decomposition were not tested. The authors write that "a systematic evaluation of NOWS in combination with multilevel preconditioners is an interesting direction for future work" (p. 7).
- In the supplement, training is not physics-only. The Poisson and Darcy VINO losses include a data term λ‖u_θ - u_true‖², and the Poisson loss is called "a mixed data-PDE variational energy functional" (Eq. 31 and 33, PDF p. 25 and 28). In the main text, Fig. 3a compares training on data only, on physics only, and on both, for Darcy (p. 6-7).
- The hyperparameters in Table S2 are "the ones that yielded the highest accuracy in our experiments" (PDF p. 22). The cost of the search is not reported or counted.
- Burgers: mean time per solve is 9.62 s with CG and 4.75 s with NOWS (Sec. 3.5, p. 11). Smoke plume: "69,703 total iterations across 150 successful runs" without NOWS, and a mean run time of 294.74 s against 93.85 s (Sec. 3.6, p. 11).
- Limit stated by the authors: "for scenarios involving only a few simulations, this cost may not be fully amortized" (Sec. 4, p. 12).

## Relevance to this project

- GC2 and NC5 (parametric break-even, warm-start break-even with training charged): this is a warm-start break-even that counts data generation and training, so the claim "no warm-start break-even exists", as worded, is false. But it covers run time only, with no energy, no seeds and no AMG baseline. A narrower NC5 (energy, physics-only training, a baseline as strong as AMG) still holds.
- GC5 (two or more accuracy targets): each case gives break-even at one tolerance (10^-5 relative residual for Poisson). The figures show time savings at several tolerances, but the break-even tables are not repeated for each tolerance.
- GC4 (tuning and failures charged): the hyperparameter search and the words "150 successful runs" suggest that tuning and possible failed runs are not counted. Our reading: the break-even counts are lower than the true cost would give.
- NC2b and our design: break-even drops quickly as the resolution at use time grows (from 188 to fewer than 1 solve for Poisson). Our reading: problem size can move break-even more than the choice of method does, so our study should report the grid size next to every N*.
- GC1 (metered energy): no energy is measured at all.

## Check status and gaps

- Checked against the v4 PDF: Sec. S2.3 and Table S3 (PDF p. 23), Sec. S2.4 and Tables S4 to S6 (PDF p. 23-24). The earlier location "S2.4 and Table S3" is right. The value 188 appears both in the S2.3 text and in Table S4.
- The paper disagrees with itself in places. Table S3 gives CG 11.92 s and NOWS 9.09 s for Poisson 64x64, but Sec. S3 gives a CG "average wall time of 33.89 s" and NOWS 25.83 s (PDF p. 25). For the smoke plume, the main text gives 294.74 s against 93.85 s (about 68% saved), while Table S7 gives 290.38 s against 74.75 s (74.3%) at 256x256 (PDF p. 34). It is not clear whether the Table S3 times are per solve or summed over a test set.
- The hardware (CPU or GPU, and which model) for training and for the solves is not reported, so we do not know whether both sides ran on the same hardware.
- No seeds and no repeated training runs. Spread is shown only across test inputs (violin plots).
- We did not read the journal version (CMAME 458, 118989).
