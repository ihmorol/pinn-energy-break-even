# Rathore et al. (2024): Challenges in training PINNs, a loss landscape perspective

## Source

- Title: Challenges in Training PINNs: A Loss Landscape Perspective
- Authors: Pratik Rathore, Weimu Lei, Zachary Frangella, Lu Lu, Madeleine Udell
- Year and publication or preprint version: 2024, Proceedings of the 41st International Conference on Machine Learning (ICML 2024), PMLR 235, as stated on p. 1 of the PDF. Preprint arXiv:2402.01868v2 (3 Jun 2024). A Crossref title search on 2026-11-30 found no record for this paper (Crossref does not index PMLR), so the venue is taken from the PDF.
- DOI or source URL: https://arxiv.org/abs/2402.01868 (no DOI found)
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full text. No team member has read it yet.
- Access: full text, 33 pages. We read Sections 1 to 9 and Appendices A to E. We skimmed the proofs in Appendices F and G but did not check them.
- Local file: `downloads/rathore-2024-loss-landscape/rathore-2024-loss-landscape.pdf`, SHA-256 2f94074f9451b22a6141478b4d25a01a57614e3e0231cac9412dbbc545244722

## Question and setting

The paper asks why the PINN loss is hard to minimize and which optimizer works. Problems: 1D convection (beta = 40), 1D reaction (rho = 5) and 1D wave (beta = 5) (Appendix A). Each run solves one instance. Accuracy is the relative L2 error (L2RE) on a 255 x 100 grid plus boundary points. The paper gives wall-clock time per iteration for L-BFGS and NNCG on one NVIDIA Titan V GPU. There is no energy and no classical solver.

## Claims we may use

- Setup: Adam learning rates tried from {1e-5, 1e-4, 1e-3, 1e-2, 1e-1}. L-BFGS with learning rate 1.0, memory 100 and a strong Wolfe line search. Adam+L-BFGS switches after 1,000, 11,000 or 31,000 iterations, with 41,000 iterations in total. tanh MLPs with three hidden layers of width 50, 100, 200 or 400, Xavier normal starting weights, and 10,000 residual points. "Each combination of PDE, optimizer, and MLP architecture is run with 5 random seeds" (Section 2.2, pp. 2 to 3).
- Hardware: PyTorch 2.0.0 on "a single NVIDIA Titan V GPU using CUDA 11.8" (Section 2.2, p. 3).
- Loss against accuracy: on convection, a loss of 1e-3 gives an L2RE of about 1e-1, and a loss of 1e-5 gives about 1e-2 (Section 4, p. 4; Figure 2). "Good solutions require near-zero loss." On reaction, some runs have an L2RE of about 1 even though their loss is near zero (Section 4; Appendix B).
- Poor conditioning: after Adam+L-BFGS, the Hessian has a few very large eigenvalues (> 1e4 for convection, > 1e3 for reaction, > 1e5 for wave) and many near 0. The residual term is the worst conditioned (Section 5, pp. 4 to 5; Figure 3). L-BFGS lowers the largest eigenvalue by 1e3 or more (Figure 3 caption).
- Best loss and L2RE after tuning, across widths (Table 1, p. 5), L2RE for convection / reaction / wave: Adam 5.96e-2 / 2.12e-2 / 3.49e-1; L-BFGS 8.26e-3 / 3.83e-2 / 3.35e-1; Adam+L-BFGS 4.19e-3 / 1.92e-2 / 5.52e-2.
- Stopping too early: L-BFGS stops early when the line search finds no step that meets the strong Wolfe conditions (Section 7; Appendix E.1, Figure 9). Adding NNCG after Adam+L-BFGS lowers the L2RE to 1.94e-3 / 9.92e-3 / 1.27e-2. Adding gradient descent instead changes nothing (Table 2, p. 8).
- Cost: time per iteration in seconds, L-BFGS against NNCG: convection 4.6e-2 against 2.5e-1, reaction 3.6e-2 against 7.2e-1, and wave 9.0e-2 against 2.9e1, ratios of 5.43, 20 and 322.22 (Table 3, Appendix E.3, p. 21). The large gap for wave comes from Hessian-vector products with second derivatives (Appendix E.3). This is why the authors run Adam+L-BFGS first and NNCG last (Section 7.4, p. 8).
- Theory: when the differential operator is linear and ill-conditioned, the condition number of the PINN loss grows as Omega(n_res^alpha) with the number of residual points (Theorem 8.4, informal, p. 9). With n_res of 1e3 to 1e4 it is "generally large", so "first-order methods will be slow to converge" (Section 8.2, p. 9). Figure 10 shows the estimated condition number growing as a power of n_res for convection (Appendix F, p. 26).
- The error bars show the min, median and max across the 5 seeds, after picking the best learning rate for each width (Figure 8 caption, Appendix D).
- The paper disagrees with itself in one place: the Adam+L-BFGS reaction loss is 3.26e-6 in Table 1 and 5.26e-6 in Table 2.

## Relevance to this project

- Cost against accuracy: the link between loss and L2RE (100x lower loss for 10x lower L2RE on convection) and the condition number that grows with n_res explain why S_P would rise as the accuracy target tightens and as the number of collocation points grows. Our reading: a 1e-3 target may need a second-order training phase that costs 5x to 300x more per step.
- GC4 (tuning and failures charged): the tuning grid and the 5 seeds are described, but the total tuning time is not reported or counted in any cost.
- Not covered: GC1 to GC3, GC5 and NC1 to NC5. There is no classical solver, no energy and no break-even.
- Our reading: our training code should log why L-BFGS stopped, and an early stop does not show that training converged.

## Check status and gaps

We read the full text and confirmed the facts in the earlier note. Added in this version: the Titan V hardware, times per iteration, the Table 1 and 2 values, Theorem 8.4 and Figure 10. Not reported: total wall-clock time per run, total tuning cost and energy. We did not check the PMLR record directly. The problems are not diffusion problems, so applying the results to our case is our own inference.
