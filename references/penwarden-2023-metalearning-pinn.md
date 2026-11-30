# Penwarden, Zhe, Narayan, Kirby (2023): metalearning PINN initializations for parameterized PDEs

## Source

- Title: A metalearning approach for Physics-Informed Neural Networks (PINNs): Application to parameterized PDEs
- Authors: Michael Penwarden, Shandian Zhe, Akil Narayan, Robert M. Kirby (University of Utah)
- Year and publication or preprint version: 2023, Journal of Computational Physics 477:111912. Read as preprint arXiv:2110.13361v2 (19 Jan 2023), marked "Published in the Journal of Computational Physics". Crossref DOI lookup on 2026-11-30 confirms volume 477, article 111912, issued 2023-03. The arXiv metadata DOI field (10.1016/j.jcp.2023.11191211912) is malformed.
- DOI or source URL: https://doi.org/10.1016/j.jcp.2023.111912 ; preprint https://arxiv.org/abs/2110.13361
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of arXiv v2 (Sections 1 to 5, Tables 1 to 8, Appendices A, B, D; Appendix C survey skimmed). Not yet read by a human member.
- Access: full text (arXiv preprint, author version of the journal paper)
- Local file: `downloads/penwarden-2023-metalearning-pinn/penwarden-2023-metalearning-pinn.pdf`, SHA-256 fab8e0ddab52485756ffe73281ae74c5e064b2d2d4ac9f02c8c114ad9272f30f

## Question and setting

Each parameter value is a separate PINN task. The method trains K PINNs offline at sampled parameters (each initialized from a PINN trained at the parameter-domain center), fits a model from parameter to trained weights (splines, RBF, polynomial, Gaussian processes), and uses the predicted weights to initialize a new PINN, which is then trained with Adam (500 iterations) and L-BFGS.

- **Problems:** 1D Burgers (ν in [0.005, 0.05]), 1D nonlinear heat (2 parameters), 2D Allen-Cahn (1 parameter), 2D diffusion-reaction (2 parameters), 6D and 10D parametric diffusion-type equations (Sec. 4).
- **Queries:** 32, 64 or 100 test parameter values per problem (Tables 1 to 8).
- **Offline set:** K = 16, 22, 13, 16, 22 or 17 PINNs (hyperbolic cross or Latin hypercube) (Sec. 4).
- **Comparator:** random initialization, MAML, and center initialization. No classical solver timing. Exact or manufactured solutions are the reference.
- **Hardware:** Intel Core i7-5930K, Windows 10 (p7).
- **Cost measure:** L-BFGS wall time per query in seconds. No energy.

## Claims we may use

- Burgers, small net: L-BFGS time 146 ± 68 s (random init) against 26 ± 29 s (RBF multiquadric) and 63 ± 51 s (center init), at similar final error about 5 × 10^-3 (Table 1, p8).
- Burgers, larger net: 105 ± 29 s (random) against 7 ± 8 s (RBF multiquadric) (Table 2, p9).
- 10D problem: 1762 ± 516 s (random) against 1095 ± 466 s (center) and 973 ± 468 s (polynomial) (Table 8, p12). Gains shrink with parameter dimension (p11-12).
- MAML training takes about 1,000 s wall time for Burgers and worsens L-BFGS time (184 ± 66 s) relative to random init (p7-8).
- "Finding a balance of cost associated with solving K PINNs to construct the models with and the cost savings of the models during testing is the main decision complexity in our approach" (p6). No break-even number is given.
- Failed runs: "bad" PINNs occur with random and Gaussian-RBF initialization; random-init failures "can be identified with a large loss and re-run"; Gaussian-RBF failures "were identified via loss and removed" (p7).
- Seed effect: the center run's random weights affect results; the authors recommend running it "a few times" and keeping the best (p8). Appendix D shows other single-point choices change L-BFGS time (Table D.10, p17).
- Motivation: PINNs "often are far more expensive to train than" classical solver kernels (p1).

## Relevance to this project

- GC2: break-even is framed only against retrained PINNs, and no number is computed. No classical solver is timed.
- GC4: one of few papers that states failed runs were re-run or removed; the cost of those runs is not counted in the tables.
- NC2b: the 1D to 10D series shows the per-query saving falling with parameter dimension, which bears on how dimension moves break-even.
- NC3: no predictor of break-even.
- Our reading: the offline cost (center run plus K PINN trainings) is not reported in seconds, so the break-even against retraining cannot be computed from the paper.

## Check status and gaps

- Confirmed on full text: tables, hardware, failure handling, cost trade-off statement.
- Not reported: offline training time for the K PINNs, Adam-phase time, seeds per test, energy, any classical solver cost.
- Appendix C (survey of interpolation methods) was skimmed, not read line by line; it holds no cost data.
