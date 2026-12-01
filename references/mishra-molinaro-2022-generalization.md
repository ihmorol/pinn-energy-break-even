# Mishra and Molinaro (2022): Generalization error estimates for PINNs

## Source

- Title: Estimates on the generalization error of Physics Informed Neural Networks (PINNs) for approximating PDEs
- Authors: Siddhartha Mishra, Roberto Molinaro
- Year and publication or preprint version: IMA Journal of Numerical Analysis 43(1):1-43 (2023 volume; published online 2022-01-14). A Crossref check on 2026-11-30 confirmed the volume, issue, pages and DOI. We read arXiv:2006.16144v3 (6 Dec 2023).
- DOI or source URL: https://doi.org/10.1093/imanum/drab093 ; preprint https://arxiv.org/abs/2006.16144
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full text. No team member has read it yet.
- Access: full text (36 pages). We read Sections 1 to 6. We read the proofs of Theorems 3.1, 4.1 and 5.1 only for their structure.
- Local file: `downloads/mishra-molinaro-2022-generalization/mishra-molinaro-2022-generalization.pdf`, SHA-256 84da9984f824c52b3e3eb73b0ff925a7d501d938d58ceb87cd0f5874e9a791a9

The companion paper on inverse problems is IMA JNA 42(2):981-1022 (Crossref lists issue 2; the old note said issue 3), DOI 10.1093/imanum/drab032. We did not read it.

Page numbers below are PDF pages of the arXiv file.

## Question and setting

A theory paper with experiments. It gives upper bounds on the generalization error of PINNs trained on the residual for forward problems, using the stability of the PDE and the error of the quadrature rule. Examples: semilinear parabolic (heat) equations in up to 100 space dimensions, viscous Burgers, and incompressible Euler (Taylor vortex, double shear layer). PyTorch, tanh, L-BFGS. Each run solves one problem. Accuracy is the relative L2 generalization error. There is no run time, hardware or energy.

## Claims we may use

- Theorem 2.6 (p. 7): E_G <= C_pde E_T + C_pde C_quad^(1/p) N^(-alpha/p), where E_T is the training error, N is the number of training (quadrature) points, C_pde is a stability constant, and C_quad and alpha come from the quadrature rule. Both constants depend on the trained PINN and can depend on N (p. 7-8).
- Choice of training points (Section 2.2, p. 4): Gauss rules on a grid for up to about 4 dimensions, low-discrepancy points (Sobol, Halton) for "4 ⩽ d ≈ 20", and Monte Carlo for more dimensions.
- ReLU "might not be admissible" because the residual needs smoothness, while tanh and logistic are allowed (Remark 2.5, p. 7).
- 1D heat: tanh, 4 hidden layers x 20 neurons (1761 parameters), L2 regularization 1e-6, L-BFGS, averaged over K = 30 random training sets (Section 3.4.1, p. 15-16). The bound that can be computed is "almost three orders to magnitude" above the actual error (p. 16).
- Ensemble training (1D heat): 360 hyperparameter settings, each "retrained five times" from different starting weights, keeping the run with the smallest training loss (Section 3.4.2, p. 18). The generalization error often varies by two to three orders of magnitude across settings. The boundary-loss weight lambda is the setting that matters most (p. 18).
- Across settings, the generalization error grows as the square root of the training error (Fig. 5, p. 18-19).
- Heat equation in n dimensions with 65,536 interior points and a 4 x 20 network: error 0.0035% (n = 1), 0.03% (n = 10) and 2.6% (n = 100) (Table 2, p. 19).
- Burgers with a shock: 1.0% (nu = 0.01/pi), rising to 11.0% (0.001/pi) and 23.0% (nu = 0), with 8,192 Sobol interior points (Table 3, p. 27). The rarefaction case stays below 2.2% (Table 4, p. 27). The reference is an upwind finite-volume solution with 2 x 10^6 space-time points (p. 24).
- Euler: Taylor vortex 0.012% with 12 x 24, and double shear layer 3.8% with 24 x 48 and 65,536 points (Table 5, p. 31).
- Limit stated by the authors: the bound contains the training error, which they "are not able to estimate" rigorously (Section 6, p. 33).

## Relevance to this project

- It supports fixing and reporting the number of collocation points N and the training error as inputs to our protocol, since the bound depends on both.
- NC3 (checked predictor): the bound links training error and N to the final error, but its constants cannot be worked out in advance, and here it is about a thousand times too high. Our reading: it does not give a usable break-even predictor.
- GC4 (tuning and failures charged): the 360 x 5 ensemble, with the best run chosen by training loss, is a large tuning cost that is not counted. No time or energy is given for it.
- For our 4D input (x, y, theta1, theta2), the paper's advice puts us right at the point where grid rules give way to low-discrepancy points.

## Check status and gaps

- Corrections to the old note: the form of the bound is now written out (Theorem 2.6), the companion paper is issue 2, not 3, according to Crossref, and the note now comes from a full-text read.
- Not reported: hardware, wall-clock time, number of L-BFGS iterations and precision.
