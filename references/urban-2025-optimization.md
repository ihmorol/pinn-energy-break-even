# Urbán, Stefanou, Pons (2025): How accurate and competitive can PINNs be?

## Source

- Title: Unveiling the optimization process of Physics Informed Neural Networks: How accurate and competitive can PINNs be?
- Authors: Jorge F. Urbán, Petros Stefanou, José A. Pons
- Year and publication or preprint version: 2025, Journal of Computational Physics 523:113656 (Crossref check 2026-11-30: journal article, issue dated February 2025). Version read: arXiv:2405.04230v3 (13 Dec 2024), "Preprint submitted to Journal of Computational Physics".
- DOI or source URL: https://doi.org/10.1016/j.jcp.2024.113656 ; preprint https://arxiv.org/abs/2405.04230
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read; not yet independently read by a human member
- Access: full text (63 pages, including appendices A to C); reference list skimmed
- Local file: `downloads/urban-2025-optimization/urban-2025-optimization.pdf`, SHA-256 021cf5fd6850a13eddaa91a9785392f545d93f36ce2f4d2ef255402a4e7642a2

Page numbers below are PDF pages of the arXiv file.

## Question and setting

How much PINN accuracy improves when BFGS is replaced by self-scaled BFGS (SSBFGS) or self-scaled Broyden (SSBroyden), or when the loss is passed through sqrt or log. Main case: force-free neutron star magnetosphere (Grad-Shafranov, linear and nonlinear). Section 5: 2D Helmholtz, nonlinear Poisson, nonlinear Schrödinger, KdV, 1D Burgers, Allen-Cahn, 3D Beltrami Navier-Stokes, lid-driven cavity. Small tanh MLPs. Single solves, no parametric queries. Accuracy is relative L2 error against exact or spectral (Chebfun) solutions, or an FD-residual error estimate eps_NN (Appendix C). No energy measured; one training-time comparison is shown only as a figure.

## Claims we may use

- Boundary conditions: Dirichlet and periodic conditions are hard-enforced, u = f_b + h_b N, with h_b vanishing on the boundary (Section 2, Eq. 3, p. 6). For the nonlinear Poisson problem on the unit square, h_b = xy(1 - x)(1 - y) (Eq. 46, p. 27). Neumann and Robin conditions are left soft (p. 7).
- Training schedule: Adam first, then a quasi-Newton method (Section 2, p. 7; Section 4.1.1, p. 13). Random training points are refreshed every 500 iterations (Table 1 caption and Section 4.1.1, p. 12-13).
- Network sizes (tanh): CFGS 1 x 30, 5k iterations (2k Adam), batch 1k; NLGS 2 x 30, 20k iterations (10k Adam), batch 8k (Table 1, p. 12). Section 5 problems use 2 to 3 layers of 20 to 40 neurons, 10k to 50k quasi-Newton iterations after 5k to 10k Adam iterations, batches of 8k to 25k points; lid-driven cavity uses 6 x 20 (Table 4, p. 22).
- Optimizer effect, CFGS: BFGS reaches a loss six orders of magnitude below Adam; SSBFGS and SSBroyden lower it by a further two and three orders (Section 4.1.1, p. 13-14). Relative error of P: BFGS (2.8 +/- 1.3)e-6, SSBroyden (1.0 +/- 0.2)e-7 (Table 2, p. 18).
- To reach loss about 1e-13, standard BFGS needed about 40,000 iterations and the self-scaled variants about 1,000 (Section 4.1.1, p. 15).
- NLGS: eps_NN is (1.8 +/- 0.2)e-3 with BFGS, (4.0 +/- 1.2)e-5 with SSBFGS and (1.5 +/- 0.2)e-5 with SSBroyden (Table 3, p. 20).
- Loss change: training on log J or sqrt J during the BFGS phase gives about two orders of magnitude lower loss than J with BFGS (Section 4.1.2, p. 16); a one-line code change (p. 22).
- FD comparison is an estimate, not a timed solver run: reaching below 1e-4 with a second-order FD scheme "would require a grid comprising at least 1000×1000 points" for the 2D NLGS problem (Section 4.2, p. 21).
- L-BFGS versus BFGS (NLS problem): for identical networks "L-BFGS runs about four times faster" per iteration but converges more slowly; to a given accuracy BFGS is more efficient in iterations and in total training time (Section 5.1, Fig. 24, p. 43). Time values are only in the figure.
- Errors in Tables 2, 3 and 5 are mean +/- standard deviation over "multiple training runs" with different random initializations; the run count is not stated (p. 18, 20, 43).
- Table 5 (p. 44): SSBroyden reaches, for example, Burgers (2.9 +/- 0.4)e-6 with 3 x 20 versus a cited 4.8e-4 with 6 x 128 Adam, and Allen-Cahn (2.2 +/- 0.7)e-6 with 3 x 30.
- Hardware: "a standard PC or, in some cases, on a regular laptop" (Section 6, p. 47). Model, precision and wall-clock values are not given.

## Relevance to this project

- Network size and optimizer: small networks (2 to 3 hidden layers, 20 to 40 neurons) can reach 1e-5 to 1e-7 relative error on smooth problems with BFGS-type optimizers. Our reading: a small network lowers the PINN query energy e_P, but full BFGS memory grows with the square of the parameter count.
- Hard Dirichlet form with h_b = xy(1 - x)(1 - y) on the unit square matches our square domain.
- GC1 and GC2: the classical comparison is a grid-size estimate, with no runtime or energy for an FD solver, so the paper does not weaken GC1 or GC2.
- GC4: hyperparameters are reported per problem but tuning runs and run counts are not charged.
- Self-scaled BFGS and Broyden are not in standard PyTorch; using them is a protocol decision with extra code.

## Check status and gaps

- Correction to the old note: the Adam-then-quasi-Newton schedule is in Section 2 (p. 6-7) and Section 4.1.1, not Section 3.1. The old note's "about 1e-3 versus 1e-5" comes from Table 3 (NLGS), confirmed.
- Floating-point precision is not stated anywhere in the text (checked); CPU or GPU model not stated; training times are only plotted (Fig. 24, 25).
- Number of repeated runs behind the mean +/- sd values is not stated.
