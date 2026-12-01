# Dong et al. (2026): PINN-MG, a multigrid-inspired hybrid of PINNs and iterative methods

## Source

- Title: PINN-MG: A Multigrid-Inspired Hybrid Framework Combining Iterative Method and Physics-Informed Neural Networks (arXiv title). Journal title: "PINN-MG: a multigrid-inspired hybrid framework combining the iterative method and physics-informed neural networks"
- Authors: Daiwei Dong, Wei Suo, Jiaqing Kou, Weiwei Zhang
- Year and publication or preprint version: we read arXiv:2410.05744v1 (8 Oct 2024). A Crossref title search on 2026-11-30 found Applied Mathematics and Mechanics (English Edition) 47(8), 1855-1878, published 30 July 2026. We did not read the journal text, and it may differ from the 2024 preprint.
- DOI or source URL: https://doi.org/10.1007/s10483-026-3419-9 ; https://arxiv.org/abs/2410.05744
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v1 text. No team member has read it yet.
- Access: full text (arXiv v1, 29 PDF pages)
- Local file: `downloads/dong-2026-pinn-multigrid/dong-2026-pinn-multigrid.pdf`, SHA-256 4b65bb9933419771a2e69a412177da8057813bd121e730784a826e0b1ff117c2

## Question and setting

PINN-MG (PMG) switches back and forth between a classical iterative method on a fine finite-difference grid and a PINN. The PINN is trained during the solve to remove the low-frequency error, much like a two-grid cycle. The PINN loss uses derivatives of the current iterate, interpolated onto a coarse set of collocation points (25 per dimension in 2D) (Sec. 2.3, p. 12). The network is set up once and keeps training in later cycles (p. 13). The switch happens after a fixed number of iterations and optimizer steps (p. 13).

There are three tests, each solving one instance with a manufactured solution: 1D multi-frequency Poisson (2000 points, fourth-order differences, Gauss-Seidel, CPU), 2D multi-frequency Poisson (2000 × 2000 grid, restarted GMRES from cupy, GPU), and 2D nonlinear Helmholtz (1000 × 1000 grid, pseudo-time iteration with step 4e-7, GPU) (Sec. 3, p. 14-24). Hardware: "an Intel Core i9 CPU and a NVIDIA 4090 GPU" (Sec. 3, p. 13). There are no new parameter queries.

## Claims we may use

- Training uses physics only and happens during each solve. The method "does not rely on training data" (abstract, p. 1; Sec. 4, p. 26).
- PINN time is counted inside the PMG run time. It is about 20% of the PMG run time for the 1D Gauss-Seidel case, about 40% for 2D GMRES and about 30% for 2D Helmholtz (p. 19, 21, 24).
- Reported speed-ups: "over 50 times" against Gauss-Seidel alone (1D Poisson, p. 19), "nearly 3" against GMRES alone (2D Poisson, p. 21-22), and "exceeding 2 times" against pseudo-time iteration (2D Helmholtz, p. 24-25).
- The GMRES baseline uses "a near-optimal restart parameter of 250 steps", while PMG uses a restart of 50 (Sec. 3.2, p. 21). This is the only tuning of a baseline that the paper describes.
- The paper gives no number for the error target behind the speed-ups. The ratios are read from curves of error and residual against time (Fig. 3.6, 3.8, 3.12).
- There is no multigrid or AMG baseline, no preconditioned Krylov baseline, no seeds or repeat runs, and no energy.
- Limits stated by the authors: "The current tests primarily focus on problems with relatively simple convergence characteristics" (Sec. 4, p. 26). The switching rule is fixed and could be made adaptive (p. 13).

## Relevance to this project

- NC5 (warm-start break-even with training charged): the paper shows that a physics-only neural correction inside a classical iteration, with its training time counted inside the solve, has been done. But the baselines are stationary or Krylov methods without a preconditioner, not AMG, and there is no energy.
- GC2 (parametric break-even): training happens again for every solve, so its cost is never spread over many queries, and break-even over queries does not apply.
- Our reading: the 50× gain is against plain Gauss-Seidel, which a multigrid solver would also beat by a wide margin. The paper does not show that the method beats multigrid, the method it copies.

## Check status and gaps

- We read arXiv v1 (2024). The 2026 journal version (47(8), 1855-1878) may add baselines or change numbers. Check it before citing numbers as the journal result.
- The paper does not print exact tolerances, iteration counts or wall-clock seconds, only ratios and percentages.
