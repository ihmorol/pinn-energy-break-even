# Mishra and Molinaro (2022): Generalization error estimates for PINNs

## Source

- Title: Estimates on the generalization error of Physics Informed Neural Networks (PINNs) for approximating PDEs
- Authors: Siddhartha Mishra, Roberto Molinaro
- Year and publication or preprint version: IMA Journal of Numerical Analysis 43(1):1-43 (2023 volume; published online 2022-01-14). Crossref check 2026-11-30 confirmed volume, issue, pages and DOI. Version read: arXiv:2006.16144v3 (6 Dec 2023).
- DOI or source URL: https://doi.org/10.1093/imanum/drab093 ; preprint https://arxiv.org/abs/2006.16144
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read; not yet independently read by a human member
- Access: full text (36 pages); Sections 1 to 6 read, proofs of Theorems 3.1, 4.1, 5.1 read for structure only
- Local file: `downloads/mishra-molinaro-2022-generalization/mishra-molinaro-2022-generalization.pdf`, SHA-256 84da9984f824c52b3e3eb73b0ff925a7d501d938d58ceb87cd0f5874e9a791a9

Companion paper on inverse problems: IMA JNA 42(2):981-1022 (Crossref lists issue 2; the old note said issue 3), DOI 10.1093/imanum/drab032. Not read.

Page numbers below are PDF pages of the arXiv file.

## Question and setting

Theory with experiments: bounds on the generalization error of residual-trained PINNs for forward problems, using PDE stability and quadrature error. Examples: semilinear parabolic (heat) equations up to 100 space dimensions, viscous Burgers, incompressible Euler (Taylor vortex, double shear layer). PyTorch, tanh, L-BFGS. Single solves. Accuracy is relative L2 generalization error. No runtime, hardware or energy.

## Claims we may use

- Theorem 2.6 (p. 7): E_G <= C_pde E_T + C_pde C_quad^(1/p) N^(-alpha/p), where E_T is the training error, N the number of training (quadrature) points, C_pde a stability constant and C_quad, alpha from the quadrature rule. Both constants depend on the trained PINN and can depend on N (p. 7-8).
- Training-point choice (Section 2.2, p. 4): grid Gauss rules for dimension up to about 4; low-discrepancy (Sobol, Halton) for "4 ⩽ d ≈ 20"; Monte Carlo for higher dimensions.
- ReLU "might not be admissible" because residuals need smoothness; tanh and logistic are admissible (Remark 2.5, p. 7).
- 1D heat: tanh, 4 hidden layers x 20 neurons (1761 parameters), L2 regularization 1e-6, L-BFGS; averages over K = 30 random training sets (Section 3.4.1, p. 15-16). The computable bound is "almost three orders to magnitude" above the actual error (p. 16).
- Ensemble training (1D heat): 360 hyperparameter configurations, each "retrained five times" from different initial weights, keeping the run with the smallest training loss (Section 3.4.2, p. 18). Generalization error spread across configurations is often two to three orders of magnitude; the boundary-loss weight lambda is the most sensitive setting (p. 18).
- Generalization error scales as the square root of the training error across configurations (Fig. 5, p. 18-19).
- Heat equation in n dimensions with 65,536 interior points, 4 x 20 network: error 0.0035% (n = 1), 0.03% (n = 10), 2.6% (n = 100) (Table 2, p. 19).
- Burgers with shock: 1.0% (nu = 0.01/pi) rising to 11.0% (0.001/pi) and 23.0% (nu = 0), 8,192 Sobol interior points (Table 3, p. 27); rarefaction case stays below 2.2% (Table 4, p. 27). Reference: upwind finite volume with 2 x 10^6 space-time points (p. 24).
- Euler: Taylor vortex 0.012% with 12 x 24; double shear layer 3.8% with 24 x 48 and 65,536 points (Table 5, p. 31).
- Stated limitation: the bound contains the training error, which they "are not able to estimate" rigorously (Section 6, p. 33).

## Relevance to this project

- Supports fixing and reporting the collocation count N and the training error as protocol inputs, since the bound depends on both.
- NC3: the bound is an a priori form linking training error and N to error, but its constants are not computable in advance and it overestimates by about three orders of magnitude here. Our reading: it does not give a usable break-even predictor.
- GC4: the 360 x 5 ensemble with selection by training loss is a large uncharged tuning cost; no time or energy is given for it.
- For our 4D input (x, y, theta1, theta2), the paper's guidance puts us at the grid-to-low-discrepancy boundary.

## Check status and gaps

- Corrections to the old note: the bound's form is now transcribed (Theorem 2.6); the companion paper is issue 2, not 3, per Crossref; the reader is now a full-text read.
- Not reported: hardware, wall-clock time, number of L-BFGS iterations, precision.
