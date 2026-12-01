# Grossmann et al. (2024): Can physics-informed neural networks beat the finite element method?

## Source

- Title: Can Physics-Informed Neural Networks beat the Finite Element Method?
- Authors: Tamara G. Grossmann, Urszula Julia Komorowska, Jonas Latz, Carola-Bibiane Schönlieb
- Year and publication or preprint version: 2024, IMA Journal of Applied Mathematics 89(1), 143-174. We read arXiv:2302.04107v1 (2023-02-08), the only arXiv version. A Crossref title search on 2026-11-30 gives DOI 10.1093/imamat/hxae011, volume 89, issue 1, pages 143-174.
- DOI or source URL: https://doi.org/10.1093/imamat/hxae011 ; preprint https://arxiv.org/abs/2302.04107
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v1 PDF. No team member has read it yet.
- Access: full text (arXiv v1). We did not compare it line by line with the published journal text.
- Local file: `downloads/grossmann-2024-pinn-vs-fem/grossmann-2024-pinn-vs-fem.pdf`, SHA-256 cb123e7936e5ae55bb63702d1cff30d69e940972450822afbea659ef28234a9a

## Question and setting

The paper compares plain PINNs (JAX, trained on one NVIDIA Quadro P6000 GPU) with the finite element method (FEniCS, CPU) on single solves of fixed PDEs: Poisson in 1D, 2D and 3D, Allen-Cahn in 1D, and semilinear Schrödinger in 1D and 2D. It measures solution time (the FEM solve or the PINN training), evaluation time (FEM interpolation onto a new mesh, or PINN inference) and the relative l2 error against an exact solution or a fine-mesh FEM reference. Accuracy is not fixed at a target. Instead, both methods are run over a range of mesh sizes and network sizes and plotted as time against error. There is no energy, no parameter family and no repeated queries.

## Claims we may use

- Hardware: "the same machine that has 12 CPU cores", with a Quadro P6000 GPU for training the networks. FEM runs on the CPU and PINN training on the GPU. Times are the mean of 10 runs (Sec. 3.1, p. 7-8). The paper reports no spread and no seeds.
- FEM solvers: P1 elements, conjugate gradient with incomplete LU preconditioning for all Poisson cases (Sec. 4.1-4.3, p. 8-12), a Newton solver for Allen-Cahn (Sec. 5, p. 14), and GMRES for both Schrödinger cases (Sec. 6.1-6.2, p. 17, 21). No multigrid is used. This is our reading of the solver lists; the paper does not discuss it.
- PINN tuning: the learning rate was "heuristically chosen for optimal results in each PDE" (Sec. 3.1, p. 7). Several network shapes were tried for each PDE (for example 15 networks for 1D Poisson, 11 for 2D, 8 for 3D and 14 for Allen-Cahn). Each shape is one point on the plots, and the cost of trying them all is not added up.
- Training budgets: 1D Poisson, Adam for 15,000 epochs at 1e-4 and then L-BFGS, N = 256 points per epoch (p. 8-9). 2D Poisson, Adam for 20,000 epochs at 1e-3, Nf = 2000, Ng = 250 (p. 10). 3D Poisson, Adam for 20,000 at 1e-3, Nf = 1000, Ng = 100 (p. 12). Allen-Cahn, 7000 Adam epochs on the initial-condition loss, 50,000 on the full loss, and then L-BFGS (p. 15). Schrödinger, Adam for 50,000 epochs (p. 19, 22).
- 1D Poisson: some PINNs reach an error similar to or lower than some FEM runs, but their training time is "2-3 orders of magnitude higher" (Sec. 4.1, p. 10).
- 2D Poisson: the FEM solve is 1-3 orders of magnitude faster and more accurate. PINN evaluation is 2-3 orders faster than FEM interpolation, but less accurate. The authors say the slow FEM interpolation is "possibly due to an inefficient interpolation code" (Sec. 4.2, p. 11).
- 3D Poisson: PINN training is 1-3 orders slower than the FEM solve, but in most cases the PINNs reach the same or higher accuracy. PINN evaluation is 2-3 orders faster than FEM interpolation and also faster than the FEM solve (Sec. 4.3, p. 12).
- Allen-Cahn (epsilon = 0.01): FEM is 5-6 orders of magnitude faster in solution time (Sec. 5, p. 16). With epsilon = 0.001, every PINN attempt failed (Sec. 5, p. 13, 16). Networks with 20 nodes per layer did not find the solution, and a 7-layer network with 500 nodes ran out of GPU memory (p. 15-16).
- 1D Schrödinger: FEM is 2 orders faster and more accurate for |h|. Results for the real and imaginary parts are "inconclusive" (Sec. 6.1, p. 19). 2D Schrödinger: FEM is 2-3 orders faster for the solve and 1 order faster for evaluation (Sec. 6.2, p. 22).
- Conclusion: "PINNs are not able to beat the finite element method in our study" on solution time and accuracy. Faster evaluation at points was shown only in the 3D Poisson test (Sec. 7, p. 22-23).
- Parametric PDEs were not studied. The authors say the offline training time of a parametric model "has to be considered carefully" (Sec. 7, p. 23).
- PINN cost did not grow from 2D to 3D Poisson (Sec. 7, p. 23).
- The arXiv text has no table of exact times. All cost results are in figures (Fig. 2, 4, 6, 8, 11, 13) and are stated as orders of magnitude.

## Relevance to this project

- GC1 and GC3 (metered energy, separate energy and runtime break-even): the paper measures time only and never energy. This confirms the gap.
- GC2 and NC1 (parametric break-even, full protocol): single solves only, no parameter queries and no break-even count. The paper names spreading the training cost over a parametric family as future work and asks that offline cost be counted (Sec. 7).
- GC4 (tuning and failures charged): learning rates were tuned by rule of thumb and several network shapes were tried. Neither the tuning cost nor the failed runs (Allen-Cahn with epsilon = 0.001, the network that ran out of memory) are counted in the cost.
- GC5 and NC2 (several accuracy targets, break-even map): the paper gives time-error curves over several mesh and network sizes on six problems, but no fixed accuracy targets. Our reading: it is the closest single-solve version of a map over several targets, but without energy or break-even.
- Our reading: the baseline is CG with ILU preconditioning, not multigrid, and the two methods run on different hardware (CPU against GPU).

## Check status and gaps

- Checked against the full arXiv v1 text. Corrections to the old note: the arXiv text does not name the CPU model. The earlier "Intel Xeon E5-2643 v3" may come from the journal version and was not checked again. The old note listed "No multigrid used" as a limit stated by the authors, but it is our own observation. The old note also said the evaluation speed-up appeared only in 3D. In fact 2D Poisson and both Schrödinger cases also show faster PINN evaluation in some comparisons, but the authors call it a clear win only in 3D Poisson.
- Exact times per run are only in figures and were not read off.
- The published journal version may differ from arXiv v1. We did not compare them.
