# Wang et al. (2026): Pretrain Finite Element Method (PFEM)

## Source

- Title: Pretrain Finite Element Method: A Pretraining and Warm-start Framework for PDEs via Physics-Informed Neural Operators
- Authors: Yizheng Wang, Zhongkai Hao, Mohammad Sadegh Eshaghi, Cosmin Anitescu, Xiaoying Zhuang, Timon Rabczuk, Yinghua Liu
- Year and publication or preprint version: we read arXiv:2601.03086v3 (8 Mar 2026). A Crossref title search on 2026-11-30 found a journal version: Journal of the Mechanics and Physics of Solids 214 (2026) 106682, issued August 2026. We did not read the journal text.
- DOI or source URL: https://doi.org/10.1016/j.jmps.2026.106682 ; https://arxiv.org/abs/2601.03086
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v3 text (main text and Appendices A to F). No team member has read it yet.
- Access: full text (arXiv v3, 43 PDF pages)
- Local file: `downloads/wang-2026-pretrain-fem/wang-2026-pretrain-fem.pdf`, SHA-256 24afd88b05d6838579df6a054af9a3a3dd5967a22f0d3cd921b3373fa34ca48a

## Question and setting

PFEM trains a physics-informed neural operator based on Transolver with no labelled solutions. It uses FEM shape functions for the derivatives and an energy (variational) or strong-form loss. Its prediction is then used either as a fast answer or as the starting guess for the FEM solver (CG or PCG for linear problems, Newton for hyperelasticity).

Problems: a 2D linear elastic plate with random holes (first varying the shape, then shape plus material, then also the boundary traction), a 2D hyperelastic beam and Cook's membrane, and 3D TPMS homogenization. Each case has hundreds of test queries (150 to 500). Costs reported: neural prediction time against FEM direct-solver time, training time per epoch, and iteration counts. No energy. The hardware is not stated.

## Claims we may use

- Training uses physics only: "in this work we focus exclusively on purely physics-driven training" (Sec. 3.2.1, p. 8), and the training sets contain "no labeled solution data" (Sec. 5.1, p. 10). FEM reference solutions are made only for testing (p. 10).
- The warm-start "speedup" is a ratio of iteration counts, not of times. Table 1 (p. 11): elastic plate (G) 6.24 = 519.88 / 83.32 CG iterations; (G+M) 6.43 = 834.84 / 129.69; (G+M+B) 9.18 = 910.08 / 99.06; hyperelastic beam 3.66 = 4.90 / 1.34 Newton iterations; Cook's membrane 5.41 = 8.38 / 1.55; 3D homogenization 2.727 = 40.9 / 15.0. All are at tol = 10^-3, which the authors say matches a relative error of about 10^-3.
- The Table 1 column "Time: s (PFEM/FEM)" compares the neural prediction alone (without the warm-started solve) with the FEM direct solver, for example 0.0257 s against 5.117 s (plate G) and 0.074 s against 150.0 s (3D homogenization) (p. 11). The wall-clock time of the warm-started iterative solve is not reported.
- The relative error of the pretrained model alone is about 1% to 9%: a mean of 0.0113 (plate G) up to 0.0949 (3D homogenization) (Table 1, p. 11).
- Training cost is given only per epoch: 60.41 to 197.8 s per epoch of 1000 samples, depending on depth and number of tokens (Table 2, p. 15). The plate model "converges within approximately 100 epochs" (p. 12), and the 3D case trains for 300 epochs (p. 23). Our arithmetic: about 100 × 81.36 s ≈ 8,100 s for the plate model with 3 layers and 64 tokens. The paper does not add this up or compare it with the time saved in the solver.
- At tol = 10^-6, the relative error of the warm-started solution "reaches the order of 10^-7" (Sec. 5.1, p. 13 and p. 15).
- The warm start can be skipped if the residual of the prediction is below a threshold tol_fine set by the user (Sec. 3.2.2, p. 9). This is a rule for each query, not a rule about cost.
- Appendix C argues that a better starting guess lowers the bound on the number of iterations, and that the gain gets smaller as the tolerance gets tighter (Appendix C, p. 37).
- Sec. 6.6 compares warm starts with preconditioning in words only. No preconditioner type is named for the PCG runs (p. 24 and 31).
- Limits stated by the authors: quasi-static problems only, Transolver "may converge more slowly during training", and how to sample the inputs is still an open question (Sec. 7, p. 32).

## Relevance to this project

- NC5 (warm-start break-even with training charged): a physics-only neural warm start for FEM already exists, so "physics-only warm start" alone is not new. But the paper gives no break-even, no time for the warm-started solve, no training total, no energy and no AMG baseline. NC5 as worded (training counted, energy, a baseline at the level of AMG) still holds.
- GC2 (parametric break-even): no break-even of any kind. The speed-ups are iteration ratios at a fixed tolerance.
- GC5 (two or more accuracy targets): iteration results are shown at tol = 10^-3 and 10^-6, but there is no cost comparison at either target.
- Our reading: PFEM is a ready example of the "physics-trained warm start" part of our plan, and it shows that iteration ratios (6 to 9) are the usual way such results are reported. To turn them into N*, our study needs wall-clock time and energy per solve, plus the total training cost.

## Check status and gaps

- Checked: training on physics only, the Table 1 and Table 2 values, and the wording about tolerance.
- Not reported: hardware, seeds or repeat training, the preconditioner type for PCG, the wall-clock time of the warm-started solves, total training time and the cost of the hyperparameter search.
- We did not read the journal version (JMPS 214, 106682). Its numbers may differ from arXiv v3.
- Same author group as NOWS (Eshaghi et al. 2026); see `eshaghi-2026-nows-warm-start.md`.
