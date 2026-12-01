# De Ryck et al. (2024): An operator preconditioning perspective on PINN training

## Source

- Title: An operator preconditioning perspective on training in physics-informed machine learning
- Authors: Tim De Ryck, Florent Bonnet, Siddhartha Mishra, Emmanuel de Bézenac
- Year and publication or preprint version: 2024, "Published as a conference paper at ICLR 2024" (PDF header). Preprint arXiv:2310.05801v2 (3 May 2024). A Crossref title search on 2026-11-30 found no record for this paper (Crossref does not index ICLR), so the venue is taken from the PDF.
- DOI or source URL: https://arxiv.org/abs/2310.05801 (no DOI found)
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full text. No team member has read it yet.
- Access: full text, 29 pages. We read the main text and supplement C (experiments). We skimmed the proofs in supplements A and B but did not check them.
- Local file: `downloads/deryck-2024-operator-preconditioning/deryck-2024-operator-preconditioning.pdf`, SHA-256 86315edbdf52795f00efa0873febda206cf4118c511ec58a75ca4967bffec102

## Question and setting

The paper explains in theory why gradient descent is slow on physics-informed losses. When training is close to linear (NTK-like), gradient descent is controlled by a matrix A. The condition number of A equals that of the Hermitian square of the PDE operator combined with the tangent-kernel operator. Experiments use 1D Poisson and Helmholtz and 2D linear advection, mostly with linear Fourier-feature models and some MLPs. Each run solves one problem instance. The paper reports loss and mean squared error against epochs, and the time per step in milliseconds. It does not state the hardware. There is no energy and no classical solver.

## Claims we may use

- Abstract: training difficulty "is closely related to the conditioning of a specific differential operator". If that operator is ill-conditioned, "it results in slow or infeasible training".
- Theorem 2.3: with step size c/lambda_max(A), the number of gradient descent steps needed to reach error epsilon is N(epsilon) = O(kappa(A) ln(1/epsilon)) (Section 2, p. 4).
- Theorem 2.4: kappa(A) is at least the condition number of the Hermitian square operator combined with the kernel operator, and equals it under a Gram-matrix condition (p. 4). For example, for D = -Laplacian the Hermitian square is the bi-Laplacian (p. 4).
- Poisson with K Fourier features: kappa(A) >= K^4 without preconditioning. With a diagonal rescaling of 1/k^2, the condition number stays bounded no matter what K is, and stays close to 1 (Theorem 3.1, p. 6; Figure 1). Without preconditioning the loss falls very slowly. With it, the loss falls exponentially (Section 3, pp. 5 to 6).
- Linear advection: kappa grows as beta^2 with the advection speed, while the preconditioned value stays constant (Section 3, p. 7; Figure 2). An MLP (5 layers of 50, Adam, learning rate 1e-4, 10,000 epochs) gets stuck at a loss of about 1e-2 and fails at beta = 30 pi and 60 pi. The preconditioned Fourier model reaches a loss of about 1e-10 within 200 epochs (supplement C.2, pp. 24 to 25).
- The best boundary weight lambda* grows as K^2 for the Poisson Fourier model (Section 3, p. 7). In an advection example, hard boundary conditions lower kappa (Section 3, p. 8).
- For linear models, (quasi-)Newton methods precondition A automatically, because the Hessian equals A (Section 3, p. 8; supplement B.4).
- Time per step in ms, preconditioned against plain SGD: Poisson 1D 14.1 +/- 2.1 against 8.9 +/- 2.2; Helmholtz 1D 15.9 +/- 3.2 against 11.2 +/- 2.8; advection 2D 17.2 +/- 1.5 against 10.9 +/- 0.7. The preconditioner is recomputed at every step "for fairness" (Table 1, supplement C, p. 25).
- For MLPs the best learning rate cannot be worked out from A, so the authors "resort to grid search sweeping wide ranges of learning rates and lambda values" (supplement C, p. 23). For the advection MLP, out-of-memory errors stopped them from computing A (supplement C.2).
- Limits stated by the authors: linear PDEs only, no single preconditioner that works for all neural networks, and the analysis assumes the lazy-training regime (Section 4, p. 9).

## Relevance to this project

- Cost against accuracy target: Theorem 2.3 is the clearest law in this group of papers that predicts cost before training. The number of iterations grows as kappa times ln(1/epsilon). Our reading: under this model, tightening the target from 1e-2 to 1e-3 adds about ln(10) times kappa steps. That is about half the number of steps it took to go from 1 to 1e-2. Poor conditioning (kappa) sets most of the total. This holds for a linearized model.
- Cost against problem difficulty: kappa grows as K^4 with frequency for Poisson and as beta^2 with advection speed. Our reading: for steady diffusion, the bi-Laplacian form suggests that kappa grows with resolution and with the contrast in the coefficient, which would predict a larger S_P. This is a hypothesis.
- NC3 (checked predictor): kappa(A) could be a cheap predictor of training cost that is known before training. The paper does not check it against measured wall-clock cost or against break-even.
- The paper does not cover GC1 to GC3, GC5, NC1, NC2, NC4 or NC5. Seeds are not reported.

## Check status and gaps

We read the full text and confirmed the facts in the earlier note. Added in this version: the table of time per step, the MLP failure details, the K^4 and beta^2 growth, and the grid-search remark. The paper does not report hardware, seeds, total training time or energy. We did not check the proofs.
