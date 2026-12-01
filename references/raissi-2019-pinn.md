# Raissi, Perdikaris, Karniadakis (2019): Physics-informed neural networks (foundational)

## Source

- Title (published): Physics-informed neural networks: A deep learning framework for solving forward and inverse problems involving nonlinear partial differential equations
- Title (version read): Physics Informed Deep Learning (Part I): Data-driven Solutions of Nonlinear Partial Differential Equations
- Authors: Maziar Raissi, Paris Perdikaris, George Em Karniadakis
- Year and publication or preprint version: published 2019, Journal of Computational Physics 378:686-707 (confirmed by a Crossref check on 2026-11-30). We read arXiv:1711.10561v1 (28 Nov 2017), the Part I preprint only. We did not read the published JCP text or Part II (arXiv:1711.10566).
- DOI or source URL: https://doi.org/10.1016/j.jcp.2018.10.045 ; preprint https://arxiv.org/abs/1711.10561
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full Part I preprint. No team member has read it yet.
- Access: full text of the Part I preprint (22 pages). We do not have access to the published version.
- Local file: `downloads/raissi-2019-pinn/raissi-2019-pinn.pdf`, SHA-256 2a8db6776a110a4f36bd1e36af79cf31a2e74baa5af8f7ee3d9286a75fdc400d (Part I preprint)

Page numbers below are PDF pages of the Part I preprint.

## Question and setting

The paper introduces PINNs for finding solutions of nonlinear PDEs from data. It has continuous-time models (Burgers, Schrödinger) and discrete-time Runge-Kutta models (Burgers, Allen-Cahn), built in TensorFlow with tanh. Each run solves one problem from initial and boundary data. Accuracy is the relative L2 error against exact solutions or Chebfun spectral solutions.

## Claims we may use

- Every loss function is minimized with full-batch L-BFGS (Section 2, p. 6).
- Burgers (continuous time): a 9-layer network with 20 neurons per layer, tanh, 3021 parameters, Nu = 100 boundary and initial points, and Nf = 10,000 Latin hypercube collocation points. The relative L2 error is 6.7e-4. "Model training took approximately 60 seconds on a single NVIDIA Titan X GPU card" (Fig. 1 caption, p. 8). This is the only training time in the paper.
- Table 1 (p. 9): the error does not fall steadily as Nu and Nf grow. For example, with Nu = 20 it is 2.9e-1, 4.4e-1, 8.9e-1, 1.2e+0, 9.9e-2 and 4.2e-2 for Nf = 2,000 to 10,000. Each cell seems to come from a single run. Seeds and repeats are not reported.
- Table 2 (p. 9): with 2 hidden layers the errors are 7.4e-2 to 1.0e-1. With 4 to 8 layers and 20 to 40 neurons, they are 5.6e-4 to 1.3e-3.
- Schrödinger: a 5 x 100 network and 20,000 collocation points give an error of 1.97e-3 (p. 10-11).
- Discrete-time Burgers with 500 Runge-Kutta stages gives 8.2e-4 (p. 15). Allen-Cahn with 4 x 200 and q = 100 gives 6.99e-3 (Fig. 4, p. 19).
- The authors say the methods "should not be viewed as replacements of classical numerical methods", which "meet the robustness and computational efficiency standards required in practice" in many cases (Section 5, p. 20).

## Relevance to this project

- It is the method reference for PINNs. It does not compare cost with a classical solver.
- The single 60 s Titan X figure is a training time with no energy, no classical solver at matched error and no repeats. It does not support or weaken GC1 to GC5.
- The errors in Table 1, which do not fall steadily, are an early sign that results vary from run to run. Our reading: this supports reporting seeds (GC4, tuning and failures charged), but the paper does not discuss it.

## Check status and gaps

- Correction to the old note: we have now read the full Part I preprint (the old note had the abstract only). The facts above come from Part I, not from the published JCP text, so page and table numbers may differ in the published version.
- Not checked: whether the published paper reports the same timing and tables.
