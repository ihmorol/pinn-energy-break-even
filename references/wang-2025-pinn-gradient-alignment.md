# Wang, Bhartari, Li, Perdikaris (2025): gradient alignment and second-order training for PINNs

## Source

- Title: Gradient Alignment in Physics-informed Neural Networks: A Second-Order Optimization Perspective
- Authors: Sifan Wang, Ananyae Kumar Bhartari, Bowen Li, Paris Perdikaris
- Year and publication or preprint version: 2025, Advances in Neural Information Processing Systems 38 (NeurIPS 2025), pp. 186682-186732. We read the preprint arXiv:2502.00604v2 (19 Sep 2025), which has the NeurIPS 2025 footer. A Crossref search on 2026-11-30 confirmed the proceedings record and pages.
- DOI or source URL: https://doi.org/10.52202/085713-5615 ; preprint https://arxiv.org/abs/2502.00604
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full text. No team member has read it yet.
- Access: full text, 51 pages. We read the main text, Appendix G (experiment details, cost table, benchmarks) and the NeurIPS checklist. We skimmed the proofs in Appendices B to F.
- Local file: `downloads/wang-2025-pinn-gradient-alignment/wang-2025-pinn-gradient-alignment.pdf`, SHA-256 3c112de95af7692fc70f9d1cae93d32d3a1daee3e5758c42fe67500abb2f5633

## Question and setting

The gradients of the different loss terms point in conflicting directions, which slows PINN training. Optimizers that are close to second order (SOAP, Kron, Muon) reduce these conflicts. There are ten test problems: wave, Burgers, Allen-Cahn, Korteweg-de Vries, Kuramoto-Sivashinsky, Grey-Scott, Ginzburg-Landau, lid-driven cavity (Re = 5,000), Kolmogorov flow (Re = 10,000) and Rayleigh-Taylor instability (Ra = 10^6). Each run solves one instance. Accuracy is the relative L2 error over the whole space-time domain. The paper gives wall-clock training hours for each problem on one NVIDIA A6000 GPU. There is no energy and no classical solver cost.

## Claims we may use

- Setup: a PirateNet network (3 residual blocks of width 256, or 384 for Kolmogorov and Rayleigh-Taylor), random weight factorization, periodic boundary conditions built in, a batch of 8,192 collocation points, a warm-up of 5,000 steps to 1e-3 followed by exponential decay of 0.9, loss weights from gradient norms updated every 1,000 iterations, causal training, and time-marching for the hard cases (Appendix G.4 and Table 6, pp. 32 to 33).
- Iterations per time window: 1e5 for most problems, 3e5 for Allen-Cahn, 2e5 for the lid-driven cavity and 2e4 for Kolmogorov. Number of time windows: 10 for Kuramoto-Sivashinsky and Grey-Scott, 5 for Ginzburg-Landau, 25 for Kolmogorov and 4 for Rayleigh-Taylor (Table 6, p. 33). The window counts were "determined empirically ... guided by the loss convergence behavior observed during preliminary experiments" (Appendix G.4, p. 33). The cost of those trial runs is not reported.
- Hardware and cost: "all experiments on a single NVIDIA A6000 GPU" with JAX-PI (Appendix G.5, p. 33). Total training time to convergence in hours, Adam against SOAP: wave 2.80 against 4.35, Burgers 1.18 against 4.05, Allen-Cahn 1.48 against 5.83, KdV 1.61 against 3.90, Kuramoto-Sivashinsky 19.51 against 34.16, Grey-Scott 19.52 against 40.01, Ginzburg-Landau 15.98 against 23.75, lid-driven cavity 5.67 against 8.25, Kolmogorov 9.56 against 11.00, and Rayleigh-Taylor 20.23 against 21.73 (Table 7, p. 34).
- Relative L2 error, Adam against SOAP: wave 5.15e-5 against 8.05e-6, Burgers 8.20e-5 against 4.03e-5, Allen-Cahn 2.24e-5 against 3.48e-6, KdV 7.04e-4 against 3.40e-4, Kuramoto-Sivashinsky 7.48e-2 against 3.86e-2, Grey-Scott 3.61e-3 against 1.88e-4, Ginzburg-Landau 1.49e-2 against 4.78e-3, lid-driven cavity 3.24e-1 against 3.99e-2, Kolmogorov 2.04e-1 against 3.20e-2, and Rayleigh-Taylor 7.32e-2 against 5.22e-3 (Table 3, p. 9). Adam+L-BFGS was run only on the first four (5.08e-5, 8.20e-5, 2.25e-5, 7.33e-4).
- The authors' statement on cost: "SOAP requires approximately 2x longer training time compared to baselines" (Section 6, p. 10). SOAP reaches an error of about 1e-4 "within the first 10,000 iterations", which "suggests the potential for reducing training time by up to 10x" (Section 6, p. 10). This 10x is a suggestion, not a measured result.
- How often the SOAP preconditioner is updated trades accuracy against cost. The gains get small beyond a frequency of 2, which is the value they used (Section 6, Ablation, p. 9).
- Natural gradient descent needs float64, uses 2x the memory and is "2-4x slower than float32" (Section 5, p. 6). On 2D Poisson and heat with ten seeds, "NGD exhibited some failures for some random seeds", while SOAP "reliably converged" (Section 5, p. 7). The number of failures is not given. Table 2 (p. 7) reports a mean plus or minus a spread, for example Poisson [2,256,1] float32 NGD 1.56e-1 +/- 6.34e-2 against SOAP 3.06e-6 +/- 7.12e-7, while the text says "best results across ten random seeds". The two descriptions do not match.
- Seeds for the 10 main problems (Tables 3 and 7) are not stated. The checklist answers "Yes" on statistical significance, but supports this by consistency across problems, not by error bars (Checklist item 7).
- Reference solutions: Chebfun (MATLAB) and IncompressibleNavierStokes (Julia), with dt = 1e-4 and grids such as 200 x 512 and 50 x 512 x 512 (Appendix G.3 and Table 5, p. 32). No solver run times are given.
- Spectrum comparison: the Kolmogorov PINN keeps more energy at high wavenumbers than "traditional numerical solvers, even those using a 1024 x 1024 grid" (Section 6, p. 9; Figure 3b). This compares spectra, not costs.

## Relevance to this project

- Size of S_P: the most recent peer-reviewed PINN setup needs about 1.2 to 40 GPU-hours on an A6000 for one solve (Table 7). Our reading: the SOAP/Adam time ratios range from 1.07x (Rayleigh-Taylor) to 3.94x (Allen-Cahn), so "approximately 2x" is a rough average. Over the ten problems, Adam took 97.54 h in total and SOAP 157.03 h.
- Cost against accuracy: the remark on convergence (1e-4 within 10,000 iterations, then slow gains) means most of the training time buys the last bit of accuracy. Our reading: this predicts that S_P rises steeply between a 1e-2 and a 1e-3 target only if the early phase does not already reach it. We should measure this, not assume it.
- GC4 and NC1 (tuning and failures charged, full protocol): the trial runs that set the time windows and the failed NGD seeds are not counted. Seeds are not stated for the main results.
- Not covered: GC1 to GC3, GC5 and NC2 to NC5. There is no classical solver cost, no energy and no break-even. The reference solvers were run but not timed.
- Fairness: if our pilot PINN misses the accuracy target with Adam or L-BFGS, this paper is the reason to try SOAP within a fixed budget, with its extra time per step logged in S_P.

## Check status and gaps

We read the full text. The earlier note said the full text had not been read; it is now read and the note is expanded. The Rayleigh-Taylor exponents in Table 3 were pieced together from superscripts that were split in the text extraction (Adam 7.32e-2, Kron 5.74e-3, Muon 1.80e-2, SOAP 5.22e-3). They agree with the "0.52%" and "7.32%" in the text, but the Kron value should be checked on the PDF page. Not reported: energy, GPU utilization, seeds and spread for the main problems, time per iteration, and reference solver run times.
