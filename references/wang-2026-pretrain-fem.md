# Wang et al. (2026): Pretrain Finite Element Method (PFEM)

## Source

- Title: Pretrain Finite Element Method: A Pretraining and Warm-start Framework for PDEs via Physics-Informed Neural Operators
- Authors: Yizheng Wang, Zhongkai Hao, Mohammad Sadegh Eshaghi, Cosmin Anitescu, Xiaoying Zhuang, Timon Rabczuk, Yinghua Liu
- Year and publication or preprint version: arXiv:2601.03086v3 (8 Mar 2026), read. Crossref title search on 2026-11-30 found a journal version: Journal of the Mechanics and Physics of Solids 214 (2026) 106682, issued August 2026. The journal text was not read.
- DOI or source URL: https://doi.org/10.1016/j.jmps.2026.106682 ; https://arxiv.org/abs/2601.03086
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of arXiv v3 (main text and Appendices A to F); not yet read by a human member
- Access: full text (arXiv v3, 43 PDF pages)
- Local file: `downloads/wang-2026-pretrain-fem/wang-2026-pretrain-fem.pdf`, SHA-256 24afd88b05d6838579df6a054af9a3a3dd5967a22f0d3cd921b3373fa34ca48a

## Question and setting

PFEM trains a Transolver-based physics-informed neural operator with no labelled solutions, using FEM shape functions for the derivatives and an energy (variational) or strong-form loss. Its prediction is then used either as a fast answer or as the initial guess for the FEM solver (CG or PCG for linear problems, Newton for hyperelasticity). Problems: 2D linear elastic plate with random holes (geometry, then geometry plus material, then plus boundary traction), 2D hyperelastic beam and Cook's membrane, and 3D TPMS homogenization. Each case has hundreds of test queries (150 to 500). Cost reported: neural prediction time vs FEM direct-solver time, training time per epoch, and iteration counts. No energy. Hardware is not stated.

## Claims we may use

- Training is physics-only: "in this work we focus exclusively on purely physics-driven training" (Sec. 3.2.1, p. 8); training sets contain "no labeled solution data" (Sec. 5.1, p. 10). FEM reference solutions are generated for testing only (p. 10).
- Warm-start "speedup" is an iteration ratio, not a time ratio. Table 1 (p. 11): elastic plate (G) 6.24 = 519.88 / 83.32 CG iterations; (G+M) 6.43 = 834.84 / 129.69; (G+M+B) 9.18 = 910.08 / 99.06; hyperelastic beam 3.66 = 4.90 / 1.34 Newton iterations; Cook's membrane 5.41 = 8.38 / 1.55; 3D homogenization 2.727 = 40.9 / 15.0. All at tol = 10^-3, which the authors say corresponds to a relative error of about 10^-3.
- Table 1 "Time: s (PFEM/FEM)" compares neural prediction only (warm-start cost excluded) with the FEM direct solver: for example 0.0257 s vs 5.117 s (plate G) and 0.074 s vs 150.0 s (3D homogenization) (p. 11). Wall-clock time of the warm-started iterative solve is not reported.
- Pretraining relative error is about 1% to 9%: mean 0.0113 (plate G) up to 0.0949 (3D homogenization) (Table 1, p. 11).
- Training cost is given only per epoch: 60.41 to 197.8 s per epoch of 1000 samples, depending on depth and token count (Table 2, p. 15). The plate model "converges within approximately 100 epochs" (p. 12); the 3D case trains for 300 epochs (p. 23). Our arithmetic: about 100 × 81.36 s ≈ 8,100 s for the 3-layer, 64-token plate model. The paper does not add this up or compare it with solver savings.
- At tol = 10^-6 the warm-started solution reaches relative error "of the order of 10^-7" (Sec. 5.1, p. 13 and p. 15).
- The warm start can be skipped if the prediction residual is below a user threshold tol_fine (Sec. 3.2.2, p. 9). This is a per-query rule, not a cost rule.
- Appendix C argues that a better initial guess lowers the iteration bound, and that the gain shrinks as the tolerance tightens (Appendix C, p. 37).
- Sec. 6.6 contrasts warm start with preconditioning in words only; no preconditioner type is named for the PCG runs (p. 24 and 31).
- Stated limitations: quasi-static problems only; Transolver "may converge more slowly during training"; input sampling design is open (Sec. 7, p. 32).

## Relevance to this project

- NC5: a physics-only neural warm start for FEM exists, so "physics-only warm start" alone is not new. But no break-even, no time for the warm-started solve, no training total, no energy and no AMG baseline are given. NC5 as worded (charged training, energy, AMG-level baseline) still holds.
- GC2: no break-even of any kind. The speedups are iteration ratios at fixed tolerance.
- GC5: results at tol = 10^-3 and 10^-6 are shown for iterations, but no cost comparison at either target.
- Our reading: PFEM gives a ready example of the "physics-trained warm start" arm in our plan and shows that iteration ratios (6 to 9) are the usual reporting unit; our study needs wall-clock and energy per solve, plus training total, to turn these into N*.

## Check status and gaps

- Confirmed: physics-only training, Table 1 and Table 2 values, tolerance wording.
- Not reported: hardware, seeds or repeated training, preconditioner type for PCG, wall-clock of the warm-started solves, total training time, hyperparameter search cost.
- Journal version (JMPS 214, 106682) not read; numbers may differ from arXiv v3.
- Same author group as NOWS (Eshaghi et al. 2026); see `eshaghi-2026-nows-warm-start.md`.
