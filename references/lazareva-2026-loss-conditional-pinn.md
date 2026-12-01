# Lazareva and Tarakanov (2026): loss-conditional PINNs for parametric PDE families

## Source

- Title: Loss-Conditional PINNs for Parametric PDE Families
- Authors: Anna Lazareva, Alexander Tarakanov (HSE University; VK)
- Year and publication or preprint version: 2026 preprint, arXiv:2606.04420v1 (3 Jun 2026). A Crossref title search on 2026-11-30 found no published version.
- DOI or source URL: https://doi.org/10.48550/arxiv.2606.04420
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv PDF (Sections 1 to 6, Tables 1 to 10, Appendices A to E). No team member has read it yet.
- Access: full text (arXiv PDF)
- Local file: `downloads/lazareva-2026-loss-conditional-pinn/lazareva-2026-loss-conditional-pinn.pdf`, SHA-256 5cb31e8941aacfc8df98d583404a22c690526d110f0559e0c81f29623ebb86dc

## Question and setting

LC-PINN takes either the loss weights or one PDE coefficient as an extra input and picks a new value of it at each training step. In this way one network is trained for a whole family of problems. It is compared with PINNs that are trained again for each instance.

- Problems: parametric Helmholtz in 1D (k in [1, 10]), 2D and 3D; 1D Schrödinger (α in [0.5, 10]); and viscous Burgers and viscous Buckley-Leverett, where the loss weights are the input (Sec. 5).
- Queries: grids of 3 or 5 parameter values for the error tables, a 20-point grid in Fig. 3, and K = 100 or 25 loss-weight samples for Burgers and Buckley-Leverett.
- Training: physics only (residual, boundary and initial-condition losses). Helmholtz and Schrödinger use manufactured solutions. Spectral Radau and finite-volume references are used only for checking accuracy (App. B, p17).
- Comparisons: SA-PINN, ReLoBRaLo and Causal-PINN (one training per instance), and PI-DeepONet and FNO (one network). No classical solver is timed.
- Hardware: one Apple M4 Max GPU with the PyTorch 2.9 MPS backend. Wall time per seed covers everything from building the model to training and evaluation (p5; App. B, p17).
- Seeds: four seeds {0, 1, 2, 3} for the main results, and two for some per-instance baselines and ablations (p7; App. B, p17).

## Claims we may use

- Break-even is defined as K* = T_LC / T_base: the number of instances at which training one LC-PINN takes as long as training the strongest per-instance baseline K times (Sec. 5.6, p10).
- Table 8 (p11): K* ≈ 3.5 (Burgers, 24.8 min against Causal-PINN 7.1 min), ≈ 8.3 (Helmholtz 1D, 65.9 against 7.9 min), ≈ 15 (Helmholtz 2D, 85.9 against 5.6 min), ≈ 19 (Helmholtz 3D, 228.9 against 11.9 min) and ≈ 58 (Schrödinger, 46.6 against 0.8 min).
- The text gives the Burgers break-even as "K⋆ ≈ 3.5–5.4" and the saving as "roughly 19–29× at K = 100" (p10).
- Accuracy is not matched in the break-even. Helmholtz 1D mean relative L2 error over the grid: 9.39 × 10^-4 (LC-PINN) against 3.87 × 10^-3 (ReLoBRaLo) (Table 1, p7). Burgers: 3.47 × 10^-3 (LC-PINN) against 2.21 × 10^-3 (Causal-PINN) (Table 6, p10).
- The per-instance baselines vary a lot across the grid. ReLoBRaLo reaches 5.75 × 10^-6 at k = 1 and 1.57 × 10^-2 at k = 10 (Table 2, p8).
- Failures reported: PI-DeepONet seed 1 diverged in L-BFGS on 1D Helmholtz and was set back to its Adam weights (App. B, p16). In a FiLM re-run of Burgers, two of four seeds got stuck near 10^-1 (App. D, p17).
- The authors say the picture "is deliberately not uniformly favourable" (p10).

## Relevance to this project

- GC2 (parametric break-even): the break-even is against PINNs trained again, not against a classical solver, so it does not test our gap claim about classical solvers.
- GC4 (tuning and failures charged): seeds are reported (4 seeds, mean ± std) and some failed runs are disclosed. Tuning cost (the concat against FiLM ablation, and the n_λ and sampling ablations) is not counted in K*.
- GC1 and GC3 (metered energy, separate energy and runtime break-even): wall time only, no energy.
- GC5 and NC2 (several accuracy targets, break-even map): K* is given for five problem families, but at one training budget each, not at matched accuracy targets.
- Our reading: when the loss weights are the input, the "instances" are different weightings of one PDE, not new physical queries.

## Check status and gaps

- Checked against the full text: the K* table, timings, seeds, hardware and failure notes.
- Small conflicts in the paper: Sec. 5 says results are over four seeds, while App. B mentions a "5-seed mean of Table 1" for PI-DeepONet. Also, the "strongest" baseline in Table 8 for Helmholtz 1D is ReLoBRaLo, which has a higher mean error over the grid than SA-PINN in Table 1.
- In the text we extracted, Table 9 (collocation budgets) shows only the Burgers and Buckley-Leverett rows.
- Not reported: energy and classical solver times.
