# Dong et al. (2026): PINN-MG, a multigrid-inspired hybrid of PINNs and iterative methods

## Source

- Title: PINN-MG: A Multigrid-Inspired Hybrid Framework Combining Iterative Method and Physics-Informed Neural Networks (arXiv title); journal title "PINN-MG: a multigrid-inspired hybrid framework combining the iterative method and physics-informed neural networks"
- Authors: Daiwei Dong, Wei Suo, Jiaqing Kou, Weiwei Zhang
- Year and publication or preprint version: arXiv:2410.05744v1 (8 Oct 2024), read. Crossref title search on 2026-11-30 found Applied Mathematics and Mechanics (English Edition) 47(8), 1855-1878, published 30 July 2026. The journal text was not read; it may differ from the 2024 preprint.
- DOI or source URL: https://doi.org/10.1007/s10483-026-3419-9 ; https://arxiv.org/abs/2410.05744
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of arXiv v1; not yet read by a human member
- Access: full text (arXiv v1, 29 PDF pages)
- Local file: `downloads/dong-2026-pinn-multigrid/dong-2026-pinn-multigrid.pdf`, SHA-256 4b65bb9933419771a2e69a412177da8057813bd121e730784a826e0b1ff117c2

## Question and setting

PINN-MG (PMG) alternates a classical iterative method on a fine finite-difference grid with a PINN that is trained during the solve to remove the low-frequency error, in the spirit of a two-grid cycle. The PINN loss uses derivatives of the current iterate, interpolated to a coarse set of collocation points (25 per dimension in 2D) (Sec. 2.3, p. 12). The network is initialized once and keeps training in later cycles (p. 13). Switching uses fixed numbers of iterations and optimizer steps (p. 13). Three single-instance tests with manufactured solutions: 1D multi-frequency Poisson (2000 points, fourth-order differences, Gauss-Seidel, CPU), 2D multi-frequency Poisson (2000 × 2000 grid, restarted GMRES from cupy, GPU), 2D nonlinear Helmholtz (1000 × 1000 grid, pseudo-time iteration with step 4e-7, GPU) (Sec. 3, p. 14-24). Hardware: "an Intel Core i9 CPU and a NVIDIA 4090 GPU" (Sec. 3, p. 13). No new parameter queries.

## Claims we may use

- Training is physics-only and online, within each solve; "does not rely on training data" (abstract, p. 1; Sec. 4, p. 26).
- PINN time is counted in the PMG runtime: about 20% of PMG runtime for the 1D Gauss-Seidel case, about 40% for 2D GMRES, about 30% for 2D Helmholtz (p. 19, 21, 24).
- Reported acceleration ratios: "over 50 times" vs Gauss-Seidel alone (1D Poisson, p. 19); "nearly 3" vs GMRES alone (2D Poisson, p. 21-22); "exceeding 2 times" vs pseudo-time iteration (2D Helmholtz, p. 24-25).
- GMRES baseline uses "a near-optimal restart parameter of 250 steps", while PMG uses restart 50 (Sec. 3.2, p. 21). This is the only baseline tuning described.
- The target tolerance for the speed ratios is not stated numerically; ratios are read from error and residual vs time curves (Fig. 3.6, 3.8, 3.12).
- No multigrid or AMG baseline, no preconditioned Krylov baseline, no seeds or repeats, no energy.
- Stated limitation: "The current tests primarily focus on problems with relatively simple convergence characteristics" (Sec. 4, p. 26). Switching rule is fixed and could be made adaptive (p. 13).

## Relevance to this project

- NC5: a physics-only neural correction inside a classical iteration, with its training time charged inside the solve, exists. But the baselines are unpreconditioned stationary or Krylov methods, not AMG, and there is no energy.
- GC2: since training happens per solve, there is no amortization; break-even over queries does not apply.
- Our reading: the 50× gain is against plain Gauss-Seidel, which a multigrid solver would also beat by a wide margin. The paper does not show the method beats multigrid, the method it is modelled on.

## Check status and gaps

- Read arXiv v1 (2024); the 2026 journal version (47(8), 1855-1878) may add baselines or change numbers. Check before citing numbers as the journal result.
- Exact tolerances, iteration counts and wall-clock seconds are not printed; only ratios and percentages.
