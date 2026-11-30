# Wu et al. (2023): Non-adaptive and residual-based adaptive sampling for PINNs

## Source

- Title: A comprehensive study of non-adaptive and residual-based adaptive sampling for physics-informed neural networks
- Authors: Chenxi Wu, Min Zhu, Qinyang Tan, Yadhu Kartha, Lu Lu
- Year and publication or preprint version: 2023, Computer Methods in Applied Mechanics and Engineering 403:115671 (Crossref check 2026-11-30: journal article, issue dated January 2023). Version read: arXiv:2207.10289v1 (21 Jul 2022).
- DOI or source URL: https://doi.org/10.1016/j.cma.2022.115671 ; preprint https://arxiv.org/abs/2207.10289
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read; not yet independently read by a human member
- Access: full text (29 pages); all sections, Tables 1 to 3 and figure captions read
- Local file: `downloads/wu-2023-adaptive-sampling/wu-2023-adaptive-sampling.pdf`, SHA-256 d09a85ce0b317dde5911b185b2703d7dfbfe6a7f995ff8d8fbc99d0196f3801a

Page numbers below are PDF pages of the arXiv file.

## Question and setting

Compares 10 residual-point sampling methods: Grid, Random, Latin hypercube (LHS), Halton, Hammersley, Sobol, random resampling (Random-R), RAR-G, and the new RAD and RAR-D. Four forward problems (1D diffusion, Burgers, Allen-Cahn, wave) and two inverse problems (diffusion-reaction, KdV). DeepXDE, tanh. Single solves. Accuracy is relative L2 error. No runtime, hardware or energy is reported.

## Claims we may use

- Boundary conditions are enforced exactly by the network construction, so the forward loss is the PDE term only (Section 2.1, p. 5).
- Settings: Adam with learning rate 0.001; diffusion 4 x 32 with Adam only; Burgers and Allen-Cahn 4 x 64 with Adam then L-BFGS; wave 6 x 100 (Table 1, p. 11). Burgers: 15,000 Adam then 15,000 L-BFGS steps for uniform methods (Section 3.3, p. 15).
- Repeats: each case run "at least 10 times"; errors are geometric mean and standard deviation (Section 3, p. 11). The study totals more than 6,000 PINN simulations (Abstract, p. 1).
- Main findings: RAD was best in all forward and inverse problems; for smooth solutions (diffusion, diffusion-reaction) Hammersley and Random-R "also produce sufficiently low errors"; Random-R usually beats the fixed uniform methods; low-discrepancy sequences beat Random and LHS, and all beat Grid (Section 3.1, p. 11-12).
- Diffusion with 30 points: Grid 0.66 +/- 0.06%, Random 0.74 +/- 0.17%, Hammersley 0.17 +/- 0.07%, Random-R 0.12 +/- 0.06%, RAD 0.11 +/- 0.07% (Table 2, p. 12). Burgers with 2,000 points: Random 13.3%, Random-R 1.69%, RAD 0.02% (Table 2).
- Random-R depends on the resampling period; about 200 was best for the diffusion case, and resampling always beat fixed random points there (Section 3.2, p. 14).
- Defaults: RAD k = 1, c = 1; RAR-D k = 2, c = 0 (Section 2.3, p. 8; Section 4, p. 25).
- Cost is qualitative only: RAD "is more computationally costly than the RAR-D methods with the same number of residual points" (Section 3.5, p. 19); RAR-D is preferred with limited compute (Section 4, p. 25).
- Wave equation with RAD: errors stop improving after about 100,000 iterations, checked by training past 500,000 (Section 3.5, p. 21).

## Relevance to this project

- Sampling default for smooth parametric diffusion: random resampling or a low-discrepancy set; a fixed grid is the weakest choice. Adaptive sampling stays a fallback.
- Seeds: the at-least-10-run, geometric-mean protocol is a usable template for our seed reporting (GC4 context), though the paper reports no cost for those runs.
- No energy, runtime or classical comparator; no bearing on GC1 to GC3, GC5 or NC1 to NC5 beyond method choice. Our reading: adaptive sampling adds residual evaluations on a candidate pool that must be counted in S_P.

## Check status and gaps

- Old note confirmed; added the exact-BC setting, the repeat protocol and the table values.
- Not reported: hardware, precision, wall-clock time per run, cost of RAD resampling in numbers.
