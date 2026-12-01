# Hao et al. (2024): PINNacle benchmark

## Source

- Title: PINNacle: A Comprehensive Benchmark of Physics-Informed Neural Networks for Solving PDEs
- Authors: Zhongkai Hao, Jiachen Yao, Chang Su, Hang Su, Ziao Wang, Fanzhi Lu, Zeyu Xia, Yichi Zhang, Songming Liu, Lu Lu, Jun Zhu
- Year and publication or preprint version: 2024, Advances in Neural Information Processing Systems 37 (NeurIPS 2024), Datasets and Benchmarks Track, pp. 76721-76774. We read arXiv:2306.08827v2 (2023-10-05, marked "Preprint, under review"), the latest arXiv version. A Crossref title search on 2026-11-30 gives DOI 10.52202/079017-2442, 11 authors, pages 76721-76774.
- DOI or source URL: https://doi.org/10.52202/079017-2442 ; preprint https://arxiv.org/abs/2306.08827
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v2 PDF (main text, Appendix B.2, C, D, the E.1 tables and the E.2 runtime note). No team member has read it yet.
- Access: full text (arXiv v2). We did not compare it with the NeurIPS camera-ready text.
- Local file: `downloads/hao-2024-pinnacle/hao-2024-pinnacle.pdf`, SHA-256 69de485e67c6e85b12057300a06004edfd7b0b0ed3bc05550a0bf266af99cf6b

## Question and setting

A benchmark of about 10 PINN variants (vanilla, PINN-w, L-BFGS, LRA, NTK, RAR, MultiAdam, gPINN, hp-VPINN, LAAF, GAAF, FBPINN) on 22 cases from more than 20 PDEs (Burgers, Poisson, heat, Navier-Stokes, wave, Gray-Scott, Kuramoto-Sivashinsky, high-dimensional Poisson and heat, and two inverse problems). Reference solutions come from COMSOL 6.0 FEM or Chebfun spectral solvers. The paper compares PINN variants with each other. It does not time any classical solver.

## Claims we may use

- Setup: 5-layer MLP of width 100, Adam (0.9, 0.999), learning rate 1e-3, 20,000 epochs. 2D problems use 8,192 collocation points and 2,048 boundary points, and 3D problems use 32,768 and 8,192 (App. C.1-C.2, p. 22). "We repeat all experiments three times and record the mean and std" (Sec. 4.1, p. 7).
- A task counts as solved if L2RE is below 10%. Vanilla PINN solves 10 of the 22 tasks (Sec. 4.1, p. 7).
- Table 3 (p. 7) gives the mean L2RE for each method and case. "NaN" means the method did not converge (for example L-BFGS on Poisson2d-C, NS2d-CG, Wave1d-C, GS and KS). Table 5 (App. E.1) adds the std. Vanilla PINN on Poisson2d-C gives 6.94E-1 and PINN-NTK gives 1.23E-2. Vanilla on Heat2d-MS gives 6.21E-2.
- Table 12 (App. E.1, p. 25) gives the mean training time in seconds over three runs of 20,000 epochs. Vanilla PINN takes 3.39E+2 s on Poisson2d-C, 1.13E+3 s on Heat2d-MS and 7.52E+2 s on NS2d-C. LRA and FBPINN are often 3 to 10 times slower than vanilla. gPINN needs "about twice the computational time" (App. E.1, p. 24).
- The GPU model and any CPU are not reported. The text only mentions a framework for training on several GPUs in parallel (Sec. 3.3.2, p. 5; App. D).
- Parametric experiments (Sec. 4.2, p. 8; App. B.2, p. 21-22): 6 PDEs with 5 parameter values each (for example the Poisson2d-C domain scale L in {1, 2, 4, 8, 16}, the NS2d-C lid speed a in {2, 4, 8, 16, 32}, and the heat dimension n in {4, 5, 6, 8, 10}). The paper reports the mean L2RE over the five cases (Table 4). The text does not describe a network that takes the parameters as inputs. Our reading: each parameter value is a separate solve.
- Ablations (Sec. 4.3, p. 8-9; App. E.2): the error stops improving beyond batch size 2,048 on GS and Poisson2d-C, and beyond 20k to 80k epochs. A learning rate of 1e-2 gives error spikes, and 1e-5 is slow.
- The MultiAdam grouping was tuned only for Wave1d-C "due to time constraints", and the gPINN weights "require further fine-tuning" (App. C.3, p. 22-23).
- Conclusion: "The overall performance of PINNs is not yet on par with traditional numerical methods", citing Grossmann et al. (Sec. 5, p. 10).

## Relevance to this project

- GC1, GC3 and NC1 (metered energy, separate energy and runtime break-even, full protocol): no classical solver timing, no energy and no break-even. Training time is reported for each method and case, which could help estimate the S_P term for similar networks, but the hardware is unknown.
- GC4 (tuning and failures charged): three repeats with std, and runs that did not converge are marked NaN. Tuning cost is not counted.
- GC5 and NC2 (several accuracy targets, break-even map): there is only one fixed threshold of 10%, which is ten times looser than a 1e-2 target.
- NC2b (parameter-dimension study): the "parametric" sets change a parameter across separate solves. They do not train a parametric model, so they tell us nothing about spreading training cost over queries.

## Check status and gaps

- Checked against arXiv v2. The setup facts in the old note are confirmed. One small mismatch in the paper: the parametric wave case is "Wave1d-C" in Sec. 4.2 but "Wave2d-C" in App. B.2.
- The NeurIPS 2024 camera-ready text may differ (hardware details, tables). We did not read all of the per-case definitions in Appendix B.
