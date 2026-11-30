# Lazareva and Tarakanov (2026): loss-conditional PINNs for parametric PDE families

## Source

- Title: Loss-Conditional PINNs for Parametric PDE Families
- Authors: Anna Lazareva, Alexander Tarakanov (HSE University; VK)
- Year and publication or preprint version: 2026 preprint, arXiv:2606.04420v1 (3 Jun 2026). Crossref title search on 2026-11-30 found no published version.
- DOI or source URL: https://doi.org/10.48550/arxiv.2606.04420
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of the arXiv PDF (Sections 1 to 6, Tables 1 to 10, Appendices A to E). Not yet read by a human member.
- Access: full text (arXiv PDF)
- Local file: `downloads/lazareva-2026-loss-conditional-pinn/lazareva-2026-loss-conditional-pinn.pdf`, SHA-256 5cb31e8941aacfc8df98d583404a22c690526d110f0559e0c81f29623ebb86dc

## Question and setting

LC-PINN takes either the loss weights or a scalar PDE coefficient as an extra input, samples it at each step, and so trains one network for a whole family. It is compared with PINNs retrained per instance.

- **Problems:** parametric Helmholtz in 1D (k in [1, 10]), 2D and 3D; 1D Schrödinger (α in [0.5, 10]); viscous Burgers and viscous Buckley-Leverett in loss-weight mode (Sec. 5).
- **Queries:** grids of 3 or 5 parameter values for the error tables; 20-point grid in Fig. 3; K = 100 or 25 loss-weight samples for Burgers and Buckley-Leverett.
- **Training:** physics only (residual, boundary, initial losses); manufactured solutions for Helmholtz and Schrödinger; spectral Radau and finite-volume references only for evaluation (App. B, p17).
- **Comparators:** SA-PINN, ReLoBRaLo, Causal-PINN (per instance), PI-DeepONet and FNO (one network). No classical solver is timed.
- **Hardware:** one Apple M4 Max GPU, PyTorch 2.9 MPS backend; wall time per seed is end to end (model build, training, evaluation) (p5; App. B, p17).
- **Seeds:** four seeds {0, 1, 2, 3} for headline results; two for some per-instance baselines and ablations (p7; App. B, p17).

## Claims we may use

- Break-even is defined as K* = T_LC / T_base, the number of instances at which one LC-PINN training equals retraining the strongest per-instance baseline K times (Sec. 5.6, p10).
- Table 8 (p11): K* ≈ 3.5 (Burgers, 24.8 min against Causal-PINN 7.1 min), ≈ 8.3 (Helmholtz 1D, 65.9 against 7.9 min), ≈ 15 (Helmholtz 2D, 85.9 against 5.6 min), ≈ 19 (Helmholtz 3D, 228.9 against 11.9 min), ≈ 58 (Schrödinger, 46.6 against 0.8 min).
- Text gives the Burgers break-even as "K⋆ ≈ 3.5–5.4" and the amortisation factor as "roughly 19–29× at K = 100" (p10).
- Accuracy is not matched in the break-even. Helmholtz 1D grid-mean relative L2 error: 9.39 × 10^-4 (LC-PINN) against 3.87 × 10^-3 (ReLoBRaLo) (Table 1, p7). Burgers: 3.47 × 10^-3 (LC-PINN) against 2.21 × 10^-3 (Causal-PINN) (Table 6, p10).
- Per-instance baselines vary strongly across the grid: ReLoBRaLo reaches 5.75 × 10^-6 at k = 1 and 1.57 × 10^-2 at k = 10 (Table 2, p8).
- Failure reporting: PI-DeepONet seed 1 diverged in L-BFGS on 1D Helmholtz and was reverted to Adam weights (App. B, p16); a FiLM re-run of Burgers had two of four seeds trapped near 10^-1 (App. D, p17).
- The authors state the picture "is deliberately not uniformly favourable" (p10).

## Relevance to this project

- GC2: the break-even is against retrained PINNs, not a classical solver. It does not test our gap claim about classical solvers.
- GC4: seeds are reported (4 seeds, mean ± std) and some failed runs are disclosed. Tuning cost (concat versus FiLM ablation, n_λ and sampling ablations) is not charged in K*.
- GC1, GC3: wall time only; no energy.
- GC5, NC2: K* is given for five problem families, but at one training budget each and not at matched accuracy targets.
- Our reading: in the loss-weight mode the "instances" are loss weightings of one PDE, not new physical queries.

## Check status and gaps

- Confirmed on full text: K* table, timings, seeds, hardware, failure notes.
- Minor conflict in the paper: Sec. 5 says results are over four seeds, while App. B speaks of a "5-seed mean of Table 1" for PI-DeepONet. Also "strongest" baseline in Table 8 for Helmholtz 1D is ReLoBRaLo, which has a higher grid-mean error than SA-PINN in Table 1.
- Table 9 (collocation budgets) shows only Burgers and Buckley-Leverett rows in the text extraction.
- Not reported: energy, classical solver timings.
