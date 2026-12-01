# Urbán, Stefanou, Pons (2025): How accurate and competitive can PINNs be?

## Source

- Title: Unveiling the optimization process of Physics Informed Neural Networks: How accurate and competitive can PINNs be?
- Authors: Jorge F. Urbán, Petros Stefanou, José A. Pons
- Year and publication or preprint version: 2025, Journal of Computational Physics 523:113656 (Crossref check on 2026-11-30: journal article, issue dated February 2025). We read arXiv:2405.04230v3 (13 Dec 2024), "Preprint submitted to Journal of Computational Physics".
- DOI or source URL: https://doi.org/10.1016/j.jcp.2024.113656 ; preprint https://arxiv.org/abs/2405.04230
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full text. No team member has read it yet.
- Access: full text (63 pages, including Appendices A to C). We skimmed the reference list.
- Local file: `downloads/urban-2025-optimization/urban-2025-optimization.pdf`, SHA-256 021cf5fd6850a13eddaa91a9785392f545d93f36ce2f4d2ef255402a4e7642a2

Page numbers below are PDF pages of the arXiv file.

## Question and setting

The paper asks how much PINN accuracy improves when BFGS is replaced by self-scaled BFGS (SSBFGS) or self-scaled Broyden (SSBroyden), or when the loss is passed through sqrt or log. The main case is a force-free neutron star magnetosphere (Grad-Shafranov, linear and nonlinear). Section 5 covers 2D Helmholtz, nonlinear Poisson, nonlinear Schrödinger, KdV, 1D Burgers, Allen-Cahn, 3D Beltrami Navier-Stokes and the lid-driven cavity. The networks are small tanh MLPs. Each run solves one problem, with no parametric queries. Accuracy is the relative L2 error against exact or spectral (Chebfun) solutions, or an error estimate eps_NN from finite-difference residuals (Appendix C). No energy is measured. One training-time comparison is shown, but only as a figure.

## Claims we may use

- Boundary conditions: Dirichlet and periodic conditions are built into the network, u = f_b + h_b N, where h_b is zero on the boundary (Section 2, Eq. 3, p. 6). For the nonlinear Poisson problem on the unit square, h_b = xy(1 - x)(1 - y) (Eq. 46, p. 27). Neumann and Robin conditions stay as loss terms (p. 7).
- Training schedule: Adam first, then a quasi-Newton method (Section 2, p. 7; Section 4.1.1, p. 13). The random training points are drawn again every 500 iterations (Table 1 caption and Section 4.1.1, p. 12-13).
- Network sizes (tanh): CFGS 1 x 30, 5k iterations (2k Adam), batch 1k; NLGS 2 x 30, 20k iterations (10k Adam), batch 8k (Table 1, p. 12). The Section 5 problems use 2 to 3 layers of 20 to 40 neurons, 10k to 50k quasi-Newton iterations after 5k to 10k Adam iterations, and batches of 8k to 25k points. The lid-driven cavity uses 6 x 20 (Table 4, p. 22).
- Effect of the optimizer on CFGS: BFGS reaches a loss six orders of magnitude below Adam, and SSBFGS and SSBroyden lower it by a further two and three orders (Section 4.1.1, p. 13-14). Relative error of P: BFGS (2.8 +/- 1.3)e-6, SSBroyden (1.0 +/- 0.2)e-7 (Table 2, p. 18).
- To reach a loss of about 1e-13, standard BFGS needed about 40,000 iterations and the self-scaled versions about 1,000 (Section 4.1.1, p. 15).
- NLGS: eps_NN is (1.8 +/- 0.2)e-3 with BFGS, (4.0 +/- 1.2)e-5 with SSBFGS and (1.5 +/- 0.2)e-5 with SSBroyden (Table 3, p. 20).
- Changing the loss: training on log J or sqrt J during the BFGS phase gives a loss about a hundred times lower than training on J with BFGS (Section 4.1.2, p. 16). It is a one-line code change (p. 22).
- The comparison with finite differences is an estimate, not a timed solver run: for the 2D NLGS problem, getting below 1e-4 with a second-order FD scheme "would require a grid comprising at least 1000×1000 points" (Section 4.2, p. 21).
- L-BFGS against BFGS (NLS problem): for the same network, "L-BFGS runs about four times faster" per iteration but converges more slowly. To reach a given accuracy, BFGS needs fewer iterations and less total training time (Section 5.1, Fig. 24, p. 43). The time values are only in the figure.
- Errors in Tables 2, 3 and 5 are mean +/- standard deviation over "multiple training runs" with different random starting weights. The number of runs is not stated (p. 18, 20, 43).
- Table 5 (p. 44): SSBroyden reaches, for example, (2.9 +/- 0.4)e-6 on Burgers with 3 x 20, against a cited 4.8e-4 with 6 x 128 and Adam, and (2.2 +/- 0.7)e-6 on Allen-Cahn with 3 x 30.
- Hardware: "a standard PC or, in some cases, on a regular laptop" (Section 6, p. 47). The model, precision and wall-clock values are not given.

## Relevance to this project

- Network size and optimizer: small networks (2 to 3 hidden layers of 20 to 40 neurons) can reach 1e-5 to 1e-7 relative error on smooth problems with BFGS-type optimizers. Our reading: a small network lowers the PINN query energy e_P, but full BFGS memory grows with the square of the number of parameters.
- The built-in Dirichlet form with h_b = xy(1 - x)(1 - y) on the unit square matches our square domain.
- GC1 and GC2 (metered energy, parametric break-even): the classical comparison is an estimate of grid size, with no run time or energy for an FD solver, so the paper does not weaken GC1 or GC2.
- GC4 (tuning and failures charged): hyperparameters are reported for each problem, but tuning runs and run counts are not counted.
- Self-scaled BFGS and Broyden are not in standard PyTorch. Using them is a protocol decision that needs extra code.

## Check status and gaps

- Correction to the old note: the schedule of Adam followed by quasi-Newton is in Section 2 (p. 6-7) and Section 4.1.1, not Section 3.1. The old note's "about 1e-3 versus 1e-5" comes from Table 3 (NLGS) and is confirmed.
- The text never states the floating-point precision (we checked), or the CPU or GPU model. Training times are only plotted (Fig. 24, 25).
- The number of repeat runs behind the mean +/- sd values is not stated.
