# Penwarden, Zhe, Narayan, Kirby (2023): metalearning PINN initializations for parameterized PDEs

## Source

- Title: A metalearning approach for Physics-Informed Neural Networks (PINNs): Application to parameterized PDEs
- Authors: Michael Penwarden, Shandian Zhe, Akil Narayan, Robert M. Kirby (University of Utah)
- Year and publication or preprint version: 2023, Journal of Computational Physics 477:111912. We read the preprint arXiv:2110.13361v2 (19 Jan 2023), marked "Published in the Journal of Computational Physics". A Crossref DOI lookup on 2026-11-30 confirms volume 477, article 111912, issued 2023-03. The DOI in the arXiv metadata (10.1016/j.jcp.2023.11191211912) is broken.
- DOI or source URL: https://doi.org/10.1016/j.jcp.2023.111912 ; preprint https://arxiv.org/abs/2110.13361
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v2 text (Sections 1 to 5, Tables 1 to 8, Appendices A, B and D; Appendix C, a survey, was skimmed). No team member has read it yet.
- Access: full text (arXiv preprint, the authors' version of the journal paper)
- Local file: `downloads/penwarden-2023-metalearning-pinn/penwarden-2023-metalearning-pinn.pdf`, SHA-256 fab8e0ddab52485756ffe73281ae74c5e064b2d2d4ac9f02c8c114ad9272f30f

## Question and setting

Each parameter value is a separate PINN task. The method first trains K PINNs at sampled parameter values (each one started from a PINN trained at the centre of the parameter range). It then fits a model that maps a parameter value to trained weights (splines, RBF, polynomials or Gaussian processes). For a new parameter value, it uses the predicted weights to start a new PINN, which is then trained with Adam (500 iterations) and L-BFGS.

- Problems: 1D Burgers (ν in [0.005, 0.05]), 1D nonlinear heat (2 parameters), 2D Allen-Cahn (1 parameter), 2D diffusion-reaction (2 parameters), and 6D and 10D parametric diffusion-type equations (Sec. 4).
- Queries: 32, 64 or 100 test parameter values per problem (Tables 1 to 8).
- Offline set: K = 16, 22, 13, 16, 22 or 17 PINNs (hyperbolic cross or Latin hypercube) (Sec. 4).
- Comparisons: random starting weights, MAML, and starting from the centre PINN. No classical solver is timed. Exact or manufactured solutions are the reference.
- Hardware: Intel Core i7-5930K, Windows 10 (p7).
- Cost measure: L-BFGS wall time per query in seconds. No energy.

## Claims we may use

- Burgers, small network: L-BFGS takes 146 ± 68 s from random weights, against 26 ± 29 s with RBF multiquadric and 63 ± 51 s from the centre PINN, at a similar final error of about 5 × 10^-3 (Table 1, p8).
- Burgers, larger network: 105 ± 29 s from random weights against 7 ± 8 s with RBF multiquadric (Table 2, p9).
- 10D problem: 1762 ± 516 s from random weights, against 1095 ± 466 s from the centre PINN and 973 ± 468 s with polynomials (Table 8, p12). The gains get smaller as the number of parameters grows (p11-12).
- MAML training takes about 1,000 s of wall time for Burgers and makes the L-BFGS time worse (184 ± 66 s) than random weights (p7-8).
- "Finding a balance of cost associated with solving K PINNs to construct the models with and the cost savings of the models during testing is the main decision complexity in our approach" (p6). No break-even number is given.
- Failed runs: "bad" PINNs happen with random starting weights and with Gaussian-RBF weights. Random-start failures "can be identified with a large loss and re-run", and Gaussian-RBF failures "were identified via loss and removed" (p7).
- Effect of the seed: the random weights of the centre run affect the results, and the authors advise running it "a few times" and keeping the best (p8). Appendix D shows that other single-point choices change the L-BFGS time (Table D.10, p17).
- Motivation: PINNs "often are far more expensive to train than" classical solver kernels (p1).

## Relevance to this project

- GC2 (parametric break-even): break-even is framed only against PINNs trained again, and no number is computed. No classical solver is timed.
- GC4 (tuning and failures charged): one of the few papers that says failed runs were run again or removed. The cost of those runs is not counted in the tables.
- NC2b (parameter-dimension study): the series from 1D to 10D shows the saving per query falling as the number of parameters grows, which matters for how the number of parameters moves break-even.
- NC3 (checked predictor): there is no break-even predictor.
- Our reading: the offline cost (the centre run plus K PINN trainings) is not reported in seconds, so the break-even against training again cannot be worked out from the paper.

## Check status and gaps

- Checked against the full text: the tables, hardware, handling of failures and the statement about the cost trade-off.
- Not reported: offline training time for the K PINNs, time for the Adam phase, seeds per test, energy and any classical solver cost.
- Appendix C (a survey of interpolation methods) was skimmed, not read line by line. It has no cost data.
