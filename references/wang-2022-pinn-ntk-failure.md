# Wang, Yu, Perdikaris (2022): When and why PINNs fail to train

## Source

- Title: When and why PINNs fail to train: A neural tangent kernel perspective
- Authors: Sifan Wang, Xinling Yu, Paris Perdikaris
- Year and publication or preprint version: 2022, Journal of Computational Physics 449:110768 (January 2022). We read the preprint arXiv:2007.14527v1 (28 Jul 2020). A Crossref search on 2026-11-30 confirmed the journal record (DOI below).
- DOI or source URL: https://doi.org/10.1016/j.jcp.2021.110768 ; preprint https://arxiv.org/abs/2007.14527
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v1 preprint. No team member has read it yet.
- Access: full text of the preprint, all 29 pages. We skimmed the proofs in Appendices A to D but did not check them.
- Local file: `downloads/wang-2022-pinn-ntk-failure/wang-2022-pinn-ntk-failure.pdf`, SHA-256 d705ee59d92d888ee0f017e30c7b10ae538f2273408597bfbe8c0ba2f670c398

Do not mix this paper up with arXiv:2001.04536 (gradient pathologies), which has some of the same authors.

## Question and setting

The paper studies how PINNs train, using the neural tangent kernel (NTK). The theory is for a network with one hidden layer on the 1D Poisson equation. The experiments use 1D Poisson (u = sin(pi x) and sin(4 pi x)) and the 1D wave equation. Each run solves one instance. Accuracy is the relative L2 error. No run time, hardware or energy is reported.

## Claims we may use

- When the network is infinitely wide, the PINN NTK stays close to its starting value during training (Theorems 4.3 and 4.4, Section 4). Experiments with widths 10, 100 and 500, over 10,000 full-batch gradient descent steps at learning rate 1e-5, show the kernel changes less as the width grows (Section 7.1, Figures 2 and 3, pp. 10 to 11).
- The residual block of the kernel, K_rr, has much larger eigenvalues than the boundary block K_uu, so the residual loss converges much faster than the boundary loss. The authors call this "one of the key fundamental reasons" that PINNs fail (Section 5, p. 8). The NTK eigenvalues fall off quickly, so high-frequency parts of the solution converge slowly (spectral bias, Section 5).
- Gradient descent is stable only if the learning rate is at most 2/lambda_max of the kernel (Section 6, p. 9).
- Algorithm 1 sets the loss weights from the traces of the kernel blocks. The weights can be updated at every step or at a chosen interval, "e.g., every 10 gradient descent steps" (Section 6, p. 9). The authors avoided changing the batch size instead, because that "may involve extra computational costs" (Section 6).
- Poisson with u = sin(4 pi x), one hidden layer of width 100, 40,000 full-batch gradient descent steps at learning rate 1e-5: the relative L2 error is 2.40e-01 with equal weights and 1.63e-03 with lambda_b = 100 from the NTK rule (Figure 4 caption, p. 13). Errors for lambda_b in [1, 500] are averaged over 10 separate trials, and a large lambda_b gives more spread (Section 7.2 and Figure 5, pp. 12 to 13).
- Wave equation, 5 hidden layers of 500 neurons, Adam, batch 300, 80,000 iterations: the relative L2 error is 4.518e-01 for the plain PINN and 1.728e-03 with Algorithm 1 (Figure 6 caption, p. 15). The weights were updated every 1,000 iterations, "hence the extra computational costs compared to a standard PINNs approach is negligible" (Section 7.3, p. 14). The paper does not measure that cost.
- Limits stated by the authors: weighting the loss "cannot change the distribution of eigenvalues of the NTK", so it does not fix spectral bias, and the weights can make the kernel indefinite and training unstable (Section 8, p. 16). The theory covers one hidden layer and linear PDEs only (Section 7.1).

## Relevance to this project

- GC4 (tuning and failures charged): seeds appear only in Figure 5 (10 trials). The main wave and Poisson results are single runs with no stated seed. Our reading: this is common in papers on PINN failure and supports reporting the spread across seeds ourselves.
- How cost grows as the problem gets harder: the theory links slow convergence to the kernel's eigenvalues and to high-frequency content, but the paper reports error after a fixed number of iterations, not the iterations or time needed to reach a target.
- Not covered: GC1 to GC3, GC5 and NC1 to NC5. There is no classical solver, run time or energy.
- Our reading: if our pilot uses NTK-based weights, computing the kernel traces adds cost at each weight update, and the update interval must be fixed and logged.

## Check status and gaps

We read the full arXiv v1 text. We did not read the JCP version, which may differ. The facts in the earlier note are confirmed (Definition 5.1, the every-10-steps example, and the infinite-width assumption). Added in this version: the exact error values, iteration counts and the 1,000-iteration update interval. Not reported: wall-clock time, hardware and the number of seeds for the main results.
