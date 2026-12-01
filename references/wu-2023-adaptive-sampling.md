# Wu et al. (2023): Non-adaptive and residual-based adaptive sampling for PINNs

## Source

- Title: A comprehensive study of non-adaptive and residual-based adaptive sampling for physics-informed neural networks
- Authors: Chenxi Wu, Min Zhu, Qinyang Tan, Yadhu Kartha, Lu Lu
- Year and publication or preprint version: 2023, Computer Methods in Applied Mechanics and Engineering 403:115671 (Crossref check on 2026-11-30: journal article, issue dated January 2023). We read arXiv:2207.10289v1 (21 Jul 2022).
- DOI or source URL: https://doi.org/10.1016/j.cma.2022.115671 ; preprint https://arxiv.org/abs/2207.10289
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full text. No team member has read it yet.
- Access: full text (29 pages). We read all sections, Tables 1 to 3 and the figure captions.
- Local file: `downloads/wu-2023-adaptive-sampling/wu-2023-adaptive-sampling.pdf`, SHA-256 d09a85ce0b317dde5911b185b2703d7dfbfe6a7f995ff8d8fbc99d0196f3801a

Page numbers below are PDF pages of the arXiv file.

## Question and setting

The paper compares 10 ways to choose residual points: Grid, Random, Latin hypercube (LHS), Halton, Hammersley, Sobol, random resampling (Random-R), RAR-G, and the new methods RAD and RAR-D. It uses four forward problems (1D diffusion, Burgers, Allen-Cahn, wave) and two inverse problems (diffusion-reaction, KdV), with DeepXDE and tanh. Each run solves one problem. Accuracy is the relative L2 error. No run time, hardware or energy is reported.

## Claims we may use

- Boundary conditions are built into the network exactly, so the forward loss has only the PDE term (Section 2.1, p. 5).
- Settings: Adam with learning rate 0.001. Diffusion uses 4 x 32 with Adam only. Burgers and Allen-Cahn use 4 x 64 with Adam and then L-BFGS. Wave uses 6 x 100 (Table 1, p. 11). Burgers: 15,000 Adam steps and then 15,000 L-BFGS steps for the uniform methods (Section 3.3, p. 15).
- Repeats: each case is run "at least 10 times", and the errors are reported as a geometric mean and standard deviation (Section 3, p. 11). The study runs more than 6,000 PINN simulations in total (Abstract, p. 1).
- Main findings: RAD was best in every forward and inverse problem. For smooth solutions (diffusion, diffusion-reaction), Hammersley and Random-R "also produce sufficiently low errors". Random-R usually beats the fixed uniform methods. Low-discrepancy sequences beat Random and LHS, and all of them beat Grid (Section 3.1, p. 11-12).
- Diffusion with 30 points: Grid 0.66 +/- 0.06%, Random 0.74 +/- 0.17%, Hammersley 0.17 +/- 0.07%, Random-R 0.12 +/- 0.06% and RAD 0.11 +/- 0.07% (Table 2, p. 12). Burgers with 2,000 points: Random 13.3%, Random-R 1.69% and RAD 0.02% (Table 2).
- How well Random-R works depends on how often the points are redrawn. About every 200 steps was best for the diffusion case, and redrawing always beat fixed random points there (Section 3.2, p. 14).
- Defaults: RAD k = 1, c = 1; RAR-D k = 2, c = 0 (Section 2.3, p. 8; Section 4, p. 25).
- Cost is described in words only: RAD "is more computationally costly than the RAR-D methods with the same number of residual points" (Section 3.5, p. 19), and RAR-D is preferred when compute is limited (Section 4, p. 25).
- Wave equation with RAD: the error stops improving after about 100,000 iterations, which the authors checked by training past 500,000 (Section 3.5, p. 21).

## Relevance to this project

- Default sampling for smooth parametric diffusion: random resampling or a low-discrepancy point set. A fixed grid is the weakest choice. Adaptive sampling stays as a fallback.
- Seeds: running each case at least 10 times and reporting the geometric mean is a usable template for how we report seeds (background for GC4, tuning and failures charged). But the paper gives no cost for those runs.
- No energy, run time or classical solver. The paper matters for method choices only and does not support or weaken GC1 to GC3, GC5 or NC1 to NC5. Our reading: adaptive sampling adds residual evaluations on a pool of candidate points, and these must be counted in S_P.

## Check status and gaps

- The old note is confirmed. We added the built-in boundary conditions, the repeat method and the table values.
- Not reported: hardware, precision, wall-clock time per run, and the cost of RAD resampling in numbers.
