# Rathore et al. (2024): Challenges in training PINNs, a loss landscape perspective

## Source

- Title: Challenges in Training PINNs: A Loss Landscape Perspective
- Authors: Pratik Rathore, Weimu Lei, Zachary Frangella, Lu Lu, Madeleine Udell
- Year and publication or preprint version: 2024, Proceedings of the 41st International Conference on Machine Learning (ICML 2024), PMLR 235, as stated on p. 1 of the PDF; preprint arXiv:2402.01868v2 (3 Jun 2024). Crossref title search on 2026-11-30 returned no record for this paper (PMLR is not indexed there); venue taken from the PDF.
- DOI or source URL: https://arxiv.org/abs/2402.01868 (no DOI found)
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read; not yet independently read by a human member
- Access: full text, 33 pages; Sections 1 to 9 and Appendices A to E read; theory proofs in Appendices F and G skimmed, not checked
- Local file: `downloads/rathore-2024-loss-landscape/rathore-2024-loss-landscape.pdf`, SHA-256 2f94074f9451b22a6141478b4d25a01a57614e3e0231cac9412dbbc545244722

## Question and setting

Why the PINN loss is hard to minimize and which optimizer works. Problems: 1D convection (beta = 40), 1D reaction (rho = 5), 1D wave (beta = 5) (Appendix A). Single-instance solves. Relative L2 error (L2RE) on a 255 x 100 grid plus boundary points. Per-iteration wall-clock times for L-BFGS and NNCG on one NVIDIA Titan V GPU. No energy, no classical solver.

## Claims we may use

- Setup: Adam learning rate grid {1e-5, 1e-4, 1e-3, 1e-2, 1e-1}; L-BFGS learning rate 1.0, memory 100, strong Wolfe line search; Adam+L-BFGS switch after 1,000, 11,000 or 31,000 iterations; 41,000 total iterations; tanh MLPs with three hidden layers of width 50, 100, 200 or 400; Xavier normal init; "Each combination of PDE, optimizer, and MLP architecture is run with 5 random seeds"; 10,000 residual points (Section 2.2, pp. 2 to 3).
- Hardware: PyTorch 2.0.0, "a single NVIDIA Titan V GPU using CUDA 11.8" (Section 2.2, p. 3).
- Loss vs accuracy: on convection, loss 1e-3 gives L2RE around 1e-1, and loss 1e-5 gives around 1e-2 (Section 4, p. 4; Figure 2). "Good solutions require near-zero loss." On reaction, some runs have L2RE around 1 despite near-zero loss (Section 4; Appendix B).
- Ill-conditioning: large outlier Hessian eigenvalues (> 1e4 convection, > 1e3 reaction, > 1e5 wave) with much density near 0 after Adam+L-BFGS; the residual term is the worst conditioned (Section 5, pp. 4 to 5; Figure 3). L-BFGS reduces the top eigenvalue by 1e3 or more (Figure 3 caption).
- Best loss and L2RE after tuning, across widths (Table 1, p. 5): Adam 5.96e-2 / 2.12e-2 / 3.49e-1 L2RE for convection / reaction / wave; L-BFGS 8.26e-3 / 3.83e-2 / 3.35e-1; Adam+L-BFGS 4.19e-3 / 1.92e-2 / 5.52e-2.
- Under-optimization: L-BFGS stops early when the line search finds no step meeting the strong Wolfe conditions (Section 7; Appendix E.1, Figure 9). Adding NNCG after Adam+L-BFGS lowers L2RE to 1.94e-3 / 9.92e-3 / 1.27e-2; gradient descent instead gives no change (Table 2, p. 8).
- Cost: per-iteration time in seconds, L-BFGS vs NNCG: convection 4.6e-2 vs 2.5e-1; reaction 3.6e-2 vs 7.2e-1; wave 9.0e-2 vs 2.9e1; ratios 5.43, 20, 322.22 (Table 3, Appendix E.3, p. 21). The wave gap comes from Hessian-vector products with second derivatives (Appendix E.3). This is why they run Adam+L-BFGS first and NNCG last (Section 7.4, p. 8).
- Theory: when the differential operator is linear and ill-conditioned, the PINN loss condition number grows as Omega(n_res^alpha) with the number of residual points (Theorem 8.4, informal, p. 9); n_res of 1e3 to 1e4 makes it "generally large", so "first-order methods will be slow to converge" (Section 8.2, p. 9). Figure 10 shows the estimated condition number growing polynomially in n_res for convection (Appendix F, p. 26).
- Min, median and max across the 5 seeds are shown as error bars after picking the best learning rate per width (Figure 8 caption, Appendix D).
- An in-source mismatch: Adam+L-BFGS reaction loss is 3.26e-6 in Table 1 and 5.26e-6 in Table 2.

## Relevance to this project

- Cost vs accuracy: the loss-to-L2RE relation (100x lower loss for 10x lower L2RE on convection) and the n_res-dependent condition number give a mechanism for S_P to rise as the accuracy target tightens and as collocation resolution grows. Our reading: a 1e-3 target may need a second-order phase whose per-step cost is 5x to 300x higher.
- GC4: tuning grid and 5 seeds are described, but the total tuning time is not reported. Not charged to any cost.
- GC1 to GC3, GC5, NC1 to NC5: no classical comparator, no energy, no break-even.
- Our reading: our training code should log why L-BFGS stopped, and an early stop is not evidence of convergence.

## Check status and gaps

Full text read. Earlier note facts confirmed. Added: Titan V hardware, per-iteration times, Table 1 and 2 values, Theorem 8.4 and Figure 10. Not reported: total wall-clock time per run, total tuning cost, energy. The PMLR record was not checked directly. Problems are not diffusion problems; transfer to our case is our inference.
