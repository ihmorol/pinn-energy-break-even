# Hao et al. (2024): PINNacle benchmark

## Source

- Title: PINNacle: A Comprehensive Benchmark of Physics-Informed Neural Networks for Solving PDEs
- Authors: Zhongkai Hao, Jiachen Yao, Chang Su, Hang Su, Ziao Wang, Fanzhi Lu, Zeyu Xia, Yichi Zhang, Songming Liu, Lu Lu, Jun Zhu
- Year and publication or preprint version: 2024, Advances in Neural Information Processing Systems 37 (NeurIPS 2024), Datasets and Benchmarks Track, pp. 76721-76774. Read version: arXiv:2306.08827v2 (2023-10-05, marked "Preprint, under review"), the latest arXiv version. Crossref title search on 2026-11-30 returns DOI 10.52202/079017-2442, 11 authors, pages 76721-76774.
- DOI or source URL: https://doi.org/10.52202/079017-2442 ; preprint https://arxiv.org/abs/2306.08827
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of the arXiv v2 PDF (main text, Appendix B.2, C, D, E.1 tables, E.2 runtime note); not yet read by a human member
- Access: full text (arXiv v2). The NeurIPS camera-ready text was not compared.
- Local file: `downloads/hao-2024-pinnacle/hao-2024-pinnacle.pdf`, SHA-256 69de485e67c6e85b12057300a06004edfd7b0b0ed3bc05550a0bf266af99cf6b

## Question and setting

A benchmark of about 10 PINN variants (vanilla, PINN-w, L-BFGS, LRA, NTK, RAR, MultiAdam, gPINN, hp-VPINN, LAAF, GAAF, FBPINN) on 22 cases from over 20 PDEs (Burgers, Poisson, heat, Navier-Stokes, wave, Gray-Scott, Kuramoto-Sivashinsky, high-dimensional Poisson and heat, two inverse problems). Reference solutions come from COMSOL 6.0 FEM or Chebfun spectral solvers. It compares PINN variants with each other; it does not time any classical solver.

## Claims we may use

- Protocol: 5-layer MLP of width 100, Adam (0.9, 0.999), learning rate 1e-3, 20,000 epochs; 8,192 collocation and 2,048 boundary points for 2D problems, 32,768 and 8,192 for 3D (App. C.1-C.2, p. 22). "We repeat all experiments three times and record the mean and std" (Sec. 4.1, p. 7).
- Success threshold: L2RE of 10%; vanilla PINN solves 10 of 22 tasks (Sec. 4.1, p. 7).
- Table 3 (p. 7): mean L2RE per method and case; "NaN" means the method did not converge (for example L-BFGS on Poisson2d-C, NS2d-CG, Wave1d-C, GS, KS). Table 5 (App. E.1) adds std. Vanilla PINN Poisson2d-C 6.94E-1; PINN-NTK 1.23E-2; Heat2d-MS vanilla 6.21E-2.
- Table 12 (App. E.1, p. 25): mean training time in seconds over three runs of 20,000 epochs; vanilla PINN 3.39E+2 s on Poisson2d-C, 1.13E+3 s on Heat2d-MS, 7.52E+2 s on NS2d-C; LRA and FBPINN often 3 to 10 times slower than vanilla. gPINN needs "about twice the computational time" (App. E.1, p. 24).
- The GPU model and any CPU are not reported; the text mentions only a multi-GPU parallel training framework (Sec. 3.3.2, p. 5; App. D).
- Parametric experiments (Sec. 4.2, p. 8; App. B.2, p. 21-22): 6 PDEs with 5 parameter values each (for example Poisson2d-C domain scale L in {1, 2, 4, 8, 16}; NS2d-C lid speed a in {2, 4, 8, 16, 32}; heat dimension n in {4, 5, 6, 8, 10}); mean L2RE over the five cases is reported (Table 4). The text describes no network with parameters as inputs. Our reading: each parameter value is a separate solve.
- Ablations (Sec. 4.3, p. 8-9; App. E.2): error saturates beyond batch size 2,048 on GS and Poisson2d-C and beyond 20k to 80k epochs; learning rate 1e-2 gives error spikes, 1e-5 is slow.
- MultiAdam grouping was tuned only for Wave1d-C "due to time constraints"; gPINN weights "require further fine-tuning" (App. C.3, p. 22-23).
- Conclusion: "The overall performance of PINNs is not yet on par with traditional numerical methods", citing Grossmann et al. (Sec. 5, p. 10).

## Relevance to this project

- GC1, GC3, NC1: no classical solver timing, no energy, no break-even. Training runtime is reported per method and case, which could help size the S_P term for similar networks, but hardware is unknown.
- GC4: three repeats with std and non-converged runs marked NaN; tuning cost is not charged.
- GC5, NC2: a fixed 10% threshold only, ten times looser than a 1e-2 target.
- NC2b: the "parametric" sets vary a parameter across separate solves; they do not train a parametric model, so they say nothing about amortization.

## Check status and gaps

- Confirmed from arXiv v2. The old note's protocol facts are confirmed. Small inconsistency in the paper: the parametric wave case is "Wave1d-C" in Sec. 4.2 but "Wave2d-C" in App. B.2.
- The NeurIPS 2024 camera-ready may differ (hardware details, tables). Per-case appendix B definitions were not read in full.
