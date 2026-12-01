# Wang, Teng, Perdikaris (2021): Understanding and mitigating gradient pathologies

## Source

- Title: Understanding and mitigating gradient pathologies in physics-informed neural networks (SIAM title: Understanding and Mitigating Gradient Flow Pathologies in Physics-Informed Neural Networks)
- Authors: Sifan Wang, Yujun Teng, Paris Perdikaris
- Year and publication or preprint version: 2021, SIAM Journal on Scientific Computing 43(5):A3055-A3081. We read the preprint arXiv:2001.04536v1 (13 Jan 2020). A Crossref search on 2026-11-30 confirmed volume 43, pages A3055-A3081.
- DOI or source URL: https://doi.org/10.1137/20M1318043 ; preprint https://arxiv.org/abs/2001.04536
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v1 preprint. No team member has read it yet.
- Access: full text of the preprint, all 28 pages. We did not check the proof in Appendix 5.1.
- Local file: `downloads/wang-2021-gradient-pathologies/wang-2021-gradient-pathologies.pdf`, SHA-256 937e4f3610d52f283e124492ec836740dba6cdb0390ff3919a583d25be2b3881

## Question and setting

The paper explains why PINN training fails: the gradients that flow back from the different loss terms are badly out of balance, and the gradient flow is stiff. It offers two fixes: a learning-rate annealing rule for the loss weights (M2) and a modified fully connected network (M3). M4 uses both. Problems: 2D Helmholtz, 1D Poisson (for the analysis), 1D Klein-Gordon and the 2D lid-driven cavity at Re = 100. Each run solves one instance. Accuracy is the relative L2 error. One table reports wall-clock training time on a laptop CPU. There is no energy.

## Claims we may use

- Helmholtz, 4 hidden layers of 50, 40,000 Adam steps at learning rate 1e-3 with decay: the text gives a relative L2 error of 15.7% (Section 2.2, p. 4), but the Figure 1 caption gives 1.81e-01 (p. 4). The paper gives two different values.
- Gradient bound for 1D Poisson with u = sin(Cx): the gradients of the residual term grow as O(C^4), against O(1) for the boundary term (eq. 15, Section 2.3, p. 5). Our reading: a higher solution frequency makes the imbalance much worse.
- Stiffness: the largest Hessian eigenvalue grows during training, more in the anisotropic case (a1 = 1, a2 = 4) than in the isotropic one (Figure 5, Section 2.4, p. 7). Many Hessian eigenvalues of the residual loss reach about 1e5 (five-layer network of 50 units, full batch; Section 2.4, p. 8). Gradient descent is stable only if the learning rate is below 2/sigma_max (Section 2.4).
- Algorithm 1: recommended learning rate 1e-3 and alpha = 0.9 (p. 10). The weights can be updated "at every iteration ... or ... every 10 gradient descent steps" (p. 11). The authors say the extra cost "is small, especially in the case of infrequent updates" (p. 11), but they did not measure it.
- Setup for all Section 3 results: tanh, mini-batch 128, single precision, Adam with default settings, Glorot starting weights, weights updated every 10 iterations for M2 and M4, and TensorFlow. "run-times are obtained on a Lenovo X1 Carbon ThinkPad laptop with an Intel Core i5 2.3GHz processor and 8Gb of RAM" (Section 3, p. 14).
- Helmholtz, 40,000 Adam iterations, averaged over 10 separate trials: M1 has a relative L2 error of 8.14e-2 to 3.10e-1 across 9 network shapes, and M4 has 1.49e-3 to 1.07e-2 (Table 2, p. 15). The text says the M4 errors are "between 0.12-0.25%" (p. 15), which does not match the table.
- Klein-Gordon, 5 layers of 50, 40,000 iterations, wall-clock time on the laptop CPU: M1 1.79e-01 error in 200 s, M2 1.06e-02 in 200 s, M3 1.97e-02 in 760 s, and M4 2.81e-03 in 1040 s (Table 3, p. 17). The Figure 15 caption gives 2.22e-03 for M4 (p. 18), a second mismatch in the paper. Each method has one run, with no seed stated.
- Lid-driven cavity at Re = 100: the velocity-pressure form fails for every model (errors 7.48e-01 to 7.84e-01, Figure 17, p. 21). The streamfunction form gives 2.71e-01 for M1 and 3.42e-02 for M4 (Figure 18, p. 22). The streamfunction form "incurs a larger computational cost since third-order derivatives" are needed (Section 3.5, p. 20). No times are given.
- The reference solution comes from a second-order finite-difference streamfunction-vorticity code on a 128 x 128 grid, with a convergence tolerance of 1e-4 (Appendix 5.2, p. 28). The time step is printed as "1 x 10^3", probably with a lost minus sign. No run time is given for the finite-difference solver.
- Overall claim: 50-100x better accuracy across the problems (Abstract; Section 4, p. 23).

## Relevance to this project

- How cost grows with accuracy: Table 3 is one of the few tables on PINN failure with measured times. Our reading: M4 took 5.2x the plain PINN's time (1040 s against 200 s) for about 64x lower error at a fixed 40,000 iterations, and M2 gave about 17x lower error for no extra time. This compares a fixed number of iterations, not the time needed to reach a target.
- GC1 and GC3 (metered energy, separate energy and runtime break-even): the finite-difference reference was run, but its cost was not reported, so there is no cost comparison of PINN against a classical solver here.
- GC4 (tuning and failures charged): Table 2 uses 10 trials, and Table 3 does not state seeds. Failed runs are not counted.
- Our reading: the O(C^4) gradient bound suggests training gets harder quickly as the solution frequency grows. For steady diffusion with sharp features, this predicts a larger S_P.

## Check status and gaps

We read the full arXiv v1 text. We did not read the SIAM version, which may differ. Corrections to the earlier note: the M4 range is 1.49e-3 to 1.07e-2 (the earlier note said about 1.6e-3 to 1.1e-2), and the M1 range is 8.14e-2 to 3.10e-1. The Hessian eigenvalue experiment used a five-layer network with full batch, not the four-layer setup. We recorded two mismatches in the paper (Helmholtz M1 15.7% against 1.81e-01, and Klein-Gordon M4 2.81e-03 against 2.22e-03). Energy and GPU runs are not reported.
