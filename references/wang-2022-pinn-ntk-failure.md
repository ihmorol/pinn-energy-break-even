# Wang, Yu, Perdikaris (2022): When and why PINNs fail to train

## Source

- Title: When and why PINNs fail to train: A neural tangent kernel perspective
- Authors: Sifan Wang, Xinling Yu, Paris Perdikaris
- Year and publication or preprint version: 2022, Journal of Computational Physics 449:110768 (January 2022). Read as preprint arXiv:2007.14527v1 (28 Jul 2020). Crossref search on 2026-11-30 confirmed the journal record (DOI below).
- DOI or source URL: https://doi.org/10.1016/j.jcp.2021.110768 ; preprint https://arxiv.org/abs/2007.14527
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of the arXiv v1 preprint; not yet independently read by a human member
- Access: full text of the preprint, all 29 pages; proofs in Appendices A to D skimmed, not checked
- Local file: `downloads/wang-2022-pinn-ntk-failure/wang-2022-pinn-ntk-failure.pdf`, SHA-256 d705ee59d92d888ee0f017e30c7b10ae538f2273408597bfbe8c0ba2f670c398

Do not confuse with arXiv:2001.04536 (gradient pathologies), by overlapping authors.

## Question and setting

Training dynamics of PINNs through the neural tangent kernel (NTK). Theory for a one-hidden-layer network on the 1D Poisson equation; experiments on 1D Poisson (u = sin(pi x) and sin(4 pi x)) and the 1D wave equation. Single-instance solves. Accuracy is relative L2 error. No runtime, hardware or energy is reported.

## Claims we may use

- In the infinite-width limit the PINN NTK stays near its initial value during training (Theorems 4.3 and 4.4, Section 4). Experiments with widths 10, 100, 500 over 10,000 full-batch gradient descent steps at learning rate 1e-5 show the kernel change shrinks with width (Section 7.1, Figures 2 and 3, pp. 10 to 11).
- The residual kernel block K_rr has much larger eigenvalues than the boundary block K_uu, so the residual loss converges much faster than the boundary loss; the authors call this "one of the key fundamental reasons" PINNs fail (Section 5, p. 8). NTK eigenvalues decay fast, so high-frequency parts converge slowly (spectral bias, Section 5).
- Stable gradient descent needs learning rate at most 2/lambda_max of the kernel (Section 6, p. 9).
- Algorithm 1 sets loss weights from traces of the kernel blocks; updates can run every step or at a user interval, "e.g., every 10 gradient descent steps" (Section 6, p. 9). Changing batch size instead was avoided because it "may involve extra computational costs" (Section 6).
- Poisson, u = sin(4 pi x), one hidden layer of width 100, 40,000 full-batch gradient descent steps at learning rate 1e-5: relative L2 error 2.40e-01 with equal weights and 1.63e-03 with lambda_b = 100 from the NTK rule (Figure 4 caption, p. 13). Errors for lambda_b in [1, 500] are averaged over 10 independent trials; large lambda_b gives larger spread (Section 7.2 and Figure 5, pp. 12 to 13).
- Wave equation, 5 hidden layers of 500 neurons, Adam, batch 300, 80,000 iterations: relative L2 error 4.518e-01 for the plain PINN and 1.728e-03 with Algorithm 1 (Figure 6 caption, p. 15). Weights updated every 1,000 iterations, "hence the extra computational costs compared to a standard PINNs approach is negligible" (Section 7.3, p. 14). That cost claim is not measured in the paper.
- Limitation stated: loss weighting "cannot change the distribution of eigenvalues of the NTK" and so does not cure spectral bias; weighting can make the kernel indefinite and training unstable (Section 8, p. 16). Theory covers one hidden layer and linear PDEs (Section 7.1).

## Relevance to this project

- GC4: seeds appear only in Figure 5 (10 trials); the main wave and Poisson results are single runs with no stated seed. Our reading: this is typical of the failure literature and supports reporting seed spread ourselves.
- How cost grows with problem hardness: the theory links slow convergence to the kernel spectrum and to high-frequency content, but the paper reports error at fixed iteration counts, not iterations or time needed to reach a target.
- GC1 to GC3, GC5, NC1 to NC5: not addressed. No classical comparator, no runtime, no energy.
- Our reading: if our pilot uses NTK-based weights, the kernel-trace computation is an extra per-update cost and its interval must be fixed and logged.

## Check status and gaps

Full text of the arXiv v1 read; the JCP version was not read and may differ. Earlier note facts confirmed (Definition 5.1, every-10-steps example, infinite-width assumption). Added: exact error values, iteration counts and the 1,000-iteration update interval. Not reported: wall-clock time, hardware, number of seeds for the main results.
