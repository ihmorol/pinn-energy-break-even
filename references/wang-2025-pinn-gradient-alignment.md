# Wang, Bhartari, Li, Perdikaris (2025): gradient alignment and second-order training for PINNs

## Source

- Title: Gradient Alignment in Physics-informed Neural Networks: A Second-Order Optimization Perspective
- Authors: Sifan Wang, Ananyae Kumar Bhartari, Bowen Li, Paris Perdikaris
- Year and publication or preprint version: 2025, Advances in Neural Information Processing Systems 38 (NeurIPS 2025), pp. 186682-186732. Read as preprint arXiv:2502.00604v2 (19 Sep 2025), which carries the NeurIPS 2025 footer. Crossref search on 2026-11-30 confirmed the proceedings record and pages.
- DOI or source URL: https://doi.org/10.52202/085713-5615 ; preprint https://arxiv.org/abs/2502.00604
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read; not yet independently read by a human member
- Access: full text, 51 pages; main text, Appendix G (experimental details, cost table, benchmarks) and the NeurIPS checklist read; proofs in Appendices B to F skimmed
- Local file: `downloads/wang-2025-pinn-gradient-alignment/wang-2025-pinn-gradient-alignment.pdf`, SHA-256 3c112de95af7692fc70f9d1cae93d32d3a1daee3e5758c42fe67500abb2f5633

## Question and setting

Directional conflicts between loss-term gradients slow PINN training; quasi second-order optimizers (SOAP, Kron, Muon) reduce these conflicts. Ten benchmarks: wave, Burgers, Allen-Cahn, Korteweg-de Vries, Kuramoto-Sivashinsky, Grey-Scott, Ginzburg-Landau, lid-driven cavity (Re = 5,000), Kolmogorov flow (Re = 10,000), Rayleigh-Taylor instability (Ra = 10^6). Single-instance solves. Relative L2 error over the space-time domain. Wall-clock training hours per benchmark on one NVIDIA A6000 GPU. No energy, no classical solver cost.

## Claims we may use

- Pipeline: PirateNet backbone (3 residual blocks, width 256; 384 for Kolmogorov and Rayleigh-Taylor), random weight factorization, exact periodic BCs, batch 8,192 collocation points, warm-up 5,000 steps to 1e-3 then exponential decay 0.9, gradient-norm loss weighting updated every 1,000 iterations, causal training, time-marching for hard cases (Appendix G.4 and Table 6, pp. 32 to 33).
- Iterations per time window: 1e5 for most; 3e5 for Allen-Cahn; 2e5 for lid-driven cavity; 2e4 for Kolmogorov. Time windows: 10 for Kuramoto-Sivashinsky and Grey-Scott, 5 for Ginzburg-Landau, 25 for Kolmogorov, 4 for Rayleigh-Taylor (Table 6, p. 33). Window counts were "determined empirically ... guided by the loss convergence behavior observed during preliminary experiments" (Appendix G.4, p. 33). The cost of those preliminary runs is not reported.
- Hardware and cost: "all experiments on a single NVIDIA A6000 GPU" with JAX-PI (Appendix G.5, p. 33). Total training time to convergence, hours, Adam vs SOAP: wave 2.80 vs 4.35; Burgers 1.18 vs 4.05; Allen-Cahn 1.48 vs 5.83; KdV 1.61 vs 3.90; Kuramoto-Sivashinsky 19.51 vs 34.16; Grey-Scott 19.52 vs 40.01; Ginzburg-Landau 15.98 vs 23.75; lid-driven cavity 5.67 vs 8.25; Kolmogorov 9.56 vs 11.00; Rayleigh-Taylor 20.23 vs 21.73 (Table 7, p. 34).
- Relative L2 error, Adam vs SOAP: wave 5.15e-5 vs 8.05e-6; Burgers 8.20e-5 vs 4.03e-5; Allen-Cahn 2.24e-5 vs 3.48e-6; KdV 7.04e-4 vs 3.40e-4; Kuramoto-Sivashinsky 7.48e-2 vs 3.86e-2; Grey-Scott 3.61e-3 vs 1.88e-4; Ginzburg-Landau 1.49e-2 vs 4.78e-3; lid-driven cavity 3.24e-1 vs 3.99e-2; Kolmogorov 2.04e-1 vs 3.20e-2; Rayleigh-Taylor 7.32e-2 vs 5.22e-3 (Table 3, p. 9). Adam+L-BFGS was run only on the first four (5.08e-5, 8.20e-5, 2.25e-5, 7.33e-4).
- Authors' cost statement: "SOAP requires approximately 2x longer training time compared to baselines" (Section 6, p. 10). SOAP reaches about 1e-4 error "within the first 10,000 iterations", which "suggests the potential for reducing training time by up to 10x" (Section 6, p. 10). This 10x is a suggestion, not a measured result.
- SOAP preconditioner update frequency trades accuracy against cost; gains diminish beyond frequency 2, which they used (Section 6, Ablation, p. 9).
- Natural gradient descent needs float64, uses 2x memory and is "2-4x slower than float32" (Section 5, p. 6). On 2D Poisson and heat with ten seeds, "NGD exhibited some failures for some random seeds" while SOAP "reliably converged" (Section 5, p. 7). The failure count is not given. Table 2 (p. 7) reports mean plus or minus spread, e.g. Poisson [2,256,1] float32 NGD 1.56e-1 +/- 6.34e-2 vs SOAP 3.06e-6 +/- 7.12e-7, while the text says "best results across ten random seeds"; the two descriptions do not match.
- Seeds for the 10 main benchmarks (Tables 3 and 7) are not stated. The checklist answers "Yes" on statistical significance but justifies it by consistency across benchmarks, not by error bars (Checklist item 7).
- Reference solutions: Chebfun (MATLAB) and IncompressibleNavierStokes (Julia), dt = 1e-4, grids such as 200 x 512 and 50 x 512 x 512 (Appendix G.3 and Table 5, p. 32). No solver runtimes are given.
- Spectral comparison: the Kolmogorov PINN keeps more energy at high wavenumbers than "traditional numerical solvers, even those using a 1024 x 1024 grid" (Section 6, p. 9; Figure 3b). This is a spectrum comparison, not a cost comparison.

## Relevance to this project

- S_P magnitude: the most current peer-reviewed PINN pipeline needs about 1.2 to 40 GPU-hours per single solve on an A6000 (Table 7). Our reading: SOAP/Adam time ratios run from 1.07x (Rayleigh-Taylor) to 3.94x (Allen-Cahn), so "approximately 2x" is an average-type statement. Summed over the ten benchmarks, Adam took 97.54 h and SOAP 157.03 h.
- Cost vs accuracy: the convergence remark (1e-4 within 10,000 iterations, then slow gains) implies most training time buys the last factor of accuracy. Our reading: this predicts S_P rises steeply between a 1e-2 and a 1e-3 target only if the early phase does not already reach it; it should be measured, not assumed.
- GC4 and NC1: preliminary runs that set time windows, and failed NGD seeds, are not charged. Seeds are not stated for the main results.
- GC1 to GC3, GC5, NC2 to NC5: no classical solver cost, no energy, no break-even. Reference solvers were run but not timed.
- Fairness: if our pilot PINN misses the accuracy target with Adam or L-BFGS, this paper is the reason to try SOAP within a fixed budget, with its extra per-step time logged in S_P.

## Check status and gaps

Full text read. Earlier note said full text was not read; now confirmed and expanded. Table 3 Rayleigh-Taylor exponents were reconstructed from split superscripts in the text extraction (Adam 7.32e-2, Kron 5.74e-3, Muon 1.80e-2, SOAP 5.22e-3) and agree with the text's "0.52%" and "7.32%"; the Kron value should be checked on the PDF page. Not reported: energy, GPU utilization, seeds and spread for the main benchmarks, per-iteration time, reference solver runtimes.
