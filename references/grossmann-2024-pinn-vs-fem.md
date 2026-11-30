# Grossmann et al. (2024): Can physics-informed neural networks beat the finite element method?

## Source

- Title: Can Physics-Informed Neural Networks beat the Finite Element Method?
- Authors: Tamara G. Grossmann, Urszula Julia Komorowska, Jonas Latz, Carola-Bibiane Schönlieb
- Year and publication or preprint version: 2024, IMA Journal of Applied Mathematics 89(1), 143-174. Read version: arXiv:2302.04107v1 (2023-02-08), the only arXiv version. Crossref title search on 2026-11-30 returns DOI 10.1093/imamat/hxae011, volume 89, issue 1, pages 143-174.
- DOI or source URL: https://doi.org/10.1093/imamat/hxae011 ; preprint https://arxiv.org/abs/2302.04107
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of the arXiv v1 PDF; not yet read by a human member
- Access: full text (arXiv v1). The published journal text was not compared line by line.
- Local file: `downloads/grossmann-2024-pinn-vs-fem/grossmann-2024-pinn-vs-fem.pdf`, SHA-256 cb123e7936e5ae55bb63702d1cff30d69e940972450822afbea659ef28234a9a

## Question and setting

A computational comparison of vanilla PINNs (JAX, trained on one NVIDIA Quadro P6000 GPU) and the finite element method (FEniCS, CPU) on single solves of fixed PDEs: Poisson in 1D, 2D and 3D, Allen-Cahn in 1D, and semilinear Schrödinger in 1D and 2D. The paper measures solution time (FEM solve or PINN training), evaluation time (FEM interpolation to a new mesh or PINN inference) and relative l2 error against an exact solution or a fine-mesh FEM reference. Accuracy is not fixed at a target; both methods are swept (mesh sizes, network sizes) and plotted as time against error. No energy, no parameter family, no repeated queries.

## Claims we may use

- Hardware: "the same machine that has 12 CPU cores", with a Quadro P6000 GPU for network training; FEM runs on the CPU and PINN training on the GPU. Times are the mean of 10 runs (Sec. 3.1, p. 7-8). No spread, no seeds reported.
- FEM solvers: P1 elements; conjugate gradient with incomplete LU preconditioning for all Poisson cases (Sec. 4.1-4.3, p. 8-12); Newton solver for Allen-Cahn (Sec. 5, p. 14); GMRES for both Schrödinger cases (Sec. 6.1-6.2, p. 17, 21). No multigrid is used (our reading of the solver lists; the paper does not discuss it).
- PINN tuning: learning rate "heuristically chosen for optimal results in each PDE" (Sec. 3.1, p. 7). Architecture sweeps per PDE (for example 15 networks for 1D Poisson, 11 for 2D, 8 for 3D, 14 for Allen-Cahn). Each architecture is one point on the plots; sweep cost is not summed.
- Training budgets: 1D Poisson, Adam 15,000 epochs at 1e-4 then L-BFGS, N = 256 points per epoch (p. 8-9); 2D Poisson, Adam 20,000 epochs at 1e-3, Nf = 2000, Ng = 250 (p. 10); 3D Poisson, Adam 20,000 at 1e-3, Nf = 1000, Ng = 100 (p. 12); Allen-Cahn, 7000 Adam epochs on the initial loss, 50,000 on the full loss, then L-BFGS (p. 15); Schrödinger, Adam 50,000 epochs (p. 19, 22).
- 1D Poisson: some PINNs reach similar or lower error than some FEM runs, but training time is "2-3 orders of magnitude higher" (Sec. 4.1, p. 10).
- 2D Poisson: FEM solve is faster by 1-3 orders of magnitude and more accurate; PINN evaluation is 2-3 orders faster than FEM interpolation, but less accurate. The authors say slow FEM interpolation is "possibly due to an inefficient interpolation code" (Sec. 4.2, p. 11).
- 3D Poisson: PINN training is 1-3 orders slower than FEM solve, but PINNs reach equal or higher accuracy in most cases; PINN evaluation is 2-3 orders faster than FEM interpolation and also faster than the FEM solve (Sec. 4.3, p. 12).
- Allen-Cahn (epsilon = 0.01): FEM is 5-6 orders of magnitude faster in solution time (Sec. 5, p. 16). With epsilon = 0.001 all PINN attempts failed (Sec. 5, p. 13, 16). Networks with 20 nodes per layer did not recover the solution; a 7-layer network of 500 nodes ran out of GPU memory (p. 15-16).
- 1D Schrödinger: FEM faster by 2 orders and more accurate for |h|; results for real and imaginary parts "inconclusive" (Sec. 6.1, p. 19). 2D Schrödinger: FEM faster by 2-3 orders (solve) and 1 order (evaluation) (Sec. 6.2, p. 22).
- Conclusion: "PINNs are not able to beat the finite element method in our study" for solution time and accuracy; faster pointwise evaluation was shown only in the 3D Poisson test (Sec. 7, p. 22-23).
- Parametric PDEs not studied: the offline training time of a parametric model "has to be considered carefully" (Sec. 7, p. 23).
- PINN cost did not grow from 2D to 3D Poisson (Sec. 7, p. 23).
- No table of exact timings exists in the arXiv text; all cost results are in figures (Fig. 2, 4, 6, 8, 11, 13) and stated as orders of magnitude.

## Relevance to this project

- GC1, GC3: time only; no energy is measured anywhere. Confirms the gap.
- GC2, NC1: single solves, no parameter queries, no break-even count. The paper names parametric amortization as future work and asks that offline cost be counted (Sec. 7).
- GC4: learning rates tuned heuristically and architectures swept; neither tuning cost nor failed runs (Allen-Cahn epsilon = 0.001, out-of-memory network) enter the cost.
- GC5, NC2: time-error curves over several mesh and network sizes on six problems, but no fixed accuracy targets. Our reading: it is the closest single-solve analogue of a multi-target map, without energy or break-even.
- Our reading: the baseline is ILU-preconditioned CG, not multigrid; CPU versus GPU placement differs between methods.

## Check status and gaps

- Confirmed from the full arXiv v1 text. Corrections to the old note: the arXiv text does not name the CPU model; the earlier "Intel Xeon E5-2643 v3" may come from the journal version and was not re-checked. "No multigrid used" was listed as a stated limit; it is our observation, not the authors'. The old note said evaluation speed-up appeared only in 3D; in fact 2D Poisson and both Schrödinger cases also show faster PINN evaluation in some comparisons, but the authors judge a clear win only in 3D Poisson.
- Exact per-run times are only in figures and were not digitized.
- The published journal version may differ from arXiv v1; not compared.
