# De Ryck et al. (2024): An operator preconditioning perspective on PINN training

## Source

- Title: An operator preconditioning perspective on training in physics-informed machine learning
- Authors: Tim De Ryck, Florent Bonnet, Siddhartha Mishra, Emmanuel de Bézenac
- Year and publication or preprint version: 2024, "Published as a conference paper at ICLR 2024" (PDF header); preprint arXiv:2310.05801v2 (3 May 2024). Crossref title search on 2026-11-30 returned no record for this paper (ICLR is not indexed there); venue taken from the PDF.
- DOI or source URL: https://arxiv.org/abs/2310.05801 (no DOI found)
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read; not yet independently read by a human member
- Access: full text, 29 pages; main text and supplement C (experiments) read; proofs in supplement A and B skimmed, not checked
- Local file: `downloads/deryck-2024-operator-preconditioning/deryck-2024-operator-preconditioning.pdf`, SHA-256 86315edbdf52795f00efa0873febda206cf4118c511ec58a75ca4967bffec102

## Question and setting

Theory of why gradient descent is slow for physics-informed losses. Under near-linear (NTK-like) training, gradient descent is governed by a matrix A whose condition number equals that of the Hermitian square of the PDE operator composed with the tangent-kernel operator. Experiments: 1D Poisson and Helmholtz, 2D linear advection; mostly linear Fourier-feature models, plus MLPs. Single-instance solves. Loss and mean squared error vs epochs; per-step time in milliseconds. Hardware not stated. No energy, no classical solver.

## Claims we may use

- Abstract: training difficulty "is closely related to the conditioning of a specific differential operator"; if ill-conditioned, "it results in slow or infeasible training".
- Theorem 2.3: with step size c/lambda_max(A), the number of gradient descent steps to reach error epsilon is N(epsilon) = O(kappa(A) ln(1/epsilon)) (Section 2, p. 4).
- Theorem 2.4: kappa(A) is at least, and under a Gram-matrix condition equal to, the condition number of the Hermitian square operator composed with the kernel operator (p. 4). Example: for D = -Laplacian, the Hermitian square is the bi-Laplacian (p. 4).
- Poisson with K Fourier features: kappa(A) >= K^4 without preconditioning; with diagonal rescaling 1/k^2 the condition number stays bounded independent of K and close to 1 (Theorem 3.1, p. 6; Figure 1). The unpreconditioned loss decays very slowly while the preconditioned one decays exponentially (Section 3, pp. 5 to 6).
- Linear advection: kappa grows as beta^2 with advection speed; preconditioned stays constant (Section 3, p. 7; Figure 2). An MLP (5 layers of 50, Adam, learning rate 1e-4, 10,000 epochs) stalls at loss about 1e-2 and fails at beta = 30 pi and 60 pi; the preconditioned Fourier model reaches loss about 1e-10 within 200 epochs (supplement C.2, pp. 24 to 25).
- Optimal boundary weight lambda* scales as K^2 for the Poisson Fourier model (Section 3, p. 7). Hard boundary conditions lower kappa in an advection example (Section 3, p. 8).
- (Quasi-)Newton methods act as automatic preconditioners of A for linear models, since the Hessian equals A (Section 3, p. 8; supplement B.4).
- Per-step cost, ms: preconditioned vs plain SGD, Poisson 1D 14.1 +/- 2.1 vs 8.9 +/- 2.2; Helmholtz 1D 15.9 +/- 3.2 vs 11.2 +/- 2.8; advection 2D 17.2 +/- 1.5 vs 10.9 +/- 0.7, with the preconditioner recomputed each step "for fairness" (Table 1, supplement C, p. 25).
- For MLPs, the optimal learning rate cannot be computed from A, so they "resort to grid search sweeping wide ranges of learning rates and lambda values" (supplement C, p. 23). Out-of-memory errors prevented computing A for the advection MLP (supplement C.2).
- Stated limits: linear PDEs only; no universal preconditioner for neural networks; analysis in the lazy-training regime (Section 4, p. 9).

## Relevance to this project

- Cost vs accuracy target: Theorem 2.3 gives the clearest a priori law in this group: iterations scale as kappa times ln(1/epsilon). Our reading: under this model, moving from a 1e-2 to a 1e-3 target adds about ln(10) times kappa steps, so the step from 1e-2 to 1e-3 costs about half again the steps from 1 to 1e-2; ill-conditioning (kappa) dominates the total. This is for a linearized model.
- Cost vs problem hardness: kappa grows as K^4 with frequency for Poisson and beta^2 with advection speed. Our reading: for steady diffusion, the bi-Laplacian structure suggests kappa grows with resolution and coefficient contrast, which predicts larger S_P. This is a hypothesis.
- NC3: kappa(A) is a candidate cheap, a priori predictor of training cost. The paper does not check it against measured wall-clock cost or break-even.
- GC1 to GC3, GC5, NC1, NC2, NC4, NC5: not addressed. Seeds not reported.

## Check status and gaps

Full text read. Earlier note facts confirmed. Added: per-step timing table, MLP failure details, K^4 and beta^2 scalings, grid-search remark. Not reported: hardware, seeds, total training time, energy. Proofs not checked.
