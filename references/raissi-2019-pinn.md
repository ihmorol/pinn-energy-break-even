# Raissi, Perdikaris, Karniadakis (2019): Physics-informed neural networks (foundational)

## Source

- Title (published): Physics-informed neural networks: A deep learning framework for solving forward and inverse problems involving nonlinear partial differential equations
- Title (version read): Physics Informed Deep Learning (Part I): Data-driven Solutions of Nonlinear Partial Differential Equations
- Authors: Maziar Raissi, Paris Perdikaris, George Em Karniadakis
- Year and publication or preprint version: published 2019, Journal of Computational Physics 378:686-707 (Crossref check 2026-11-30 confirmed). Version read: arXiv:1711.10561v1 (28 Nov 2017), Part I preprint only. The published JCP text and Part II (arXiv:1711.10566) were not read.
- DOI or source URL: https://doi.org/10.1016/j.jcp.2018.10.045 ; preprint https://arxiv.org/abs/1711.10561
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of the Part I preprint; not yet independently read by a human member
- Access: full text of the Part I preprint (22 pages); published version not accessible to us
- Local file: `downloads/raissi-2019-pinn/raissi-2019-pinn.pdf`, SHA-256 2a8db6776a110a4f36bd1e36af79cf31a2e74baa5af8f7ee3d9286a75fdc400d (Part I preprint)

Page numbers below are PDF pages of the Part I preprint.

## Question and setting

Introduces PINNs for data-driven solutions of nonlinear PDEs: continuous-time models (Burgers, Schrödinger) and discrete-time Runge-Kutta models (Burgers, Allen-Cahn). TensorFlow, tanh. Single solves with initial and boundary data. Accuracy is relative L2 error against exact or Chebfun spectral solutions.

## Claims we may use

- All loss functions are optimized with full-batch L-BFGS (Section 2, p. 6).
- Burgers (continuous time): 9-layer network, 20 neurons per layer, tanh, 3021 parameters, Nu = 100 boundary and initial points, Nf = 10,000 Latin hypercube collocation points; relative L2 error 6.7e-4; "Model training took approximately 60 seconds on a single NVIDIA Titan X GPU card" (Fig. 1 caption, p. 8). This is the only training time in the paper.
- Table 1 (p. 9): error versus Nu and Nf is not monotone, for example Nu = 20 gives 2.9e-1, 4.4e-1, 8.9e-1, 1.2e+0, 9.9e-2, 4.2e-2 for Nf = 2,000 to 10,000. Each cell appears to be a single run; seeds or repeats are not reported.
- Table 2 (p. 9): with 2 hidden layers errors are 7.4e-2 to 1.0e-1; with 4 to 8 layers and 20 to 40 neurons, 5.6e-4 to 1.3e-3.
- Schrödinger: 5 x 100 network, 20,000 collocation points, error 1.97e-3 (p. 10-11).
- Discrete-time Burgers with 500 Runge-Kutta stages: 8.2e-4 (p. 15); Allen-Cahn with 4 x 200 and q = 100: 6.99e-3 (Fig. 4, p. 19).
- The authors state the methods "should not be viewed as replacements of classical numerical methods", which "meet the robustness and computational efficiency standards required in practice" in many cases (Section 5, p. 20).

## Relevance to this project

- The method reference for PINNs; no cost comparison with a classical solver.
- The single 60 s Titan X figure is a training-time report without energy, error-matched comparator or repeats; it does not bear on GC1 to GC5.
- Table 1's non-monotone errors are an early sign of run-to-run variability. Our reading: supports reporting seeds (GC4), but the paper does not discuss it.

## Check status and gaps

- Correction to the old note: the Part I preprint has now been read in full (old note: abstract only). Facts above come from Part I, not the published JCP text; page and table numbers may differ in the published version.
- Not checked: whether the published paper reports the same timing and tables.
