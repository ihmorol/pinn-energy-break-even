# Huang and Stuart (2026): Cost-accuracy trade-offs, neural operator vs classical solver

## Source

- Title: Cost-Accuracy Trade-offs: Neural Operator vs Classical Numerical Solver
- Authors: Daniel Zhengyu Huang (Peking University), Andrew M. Stuart (California Institute of Technology)
- Year and publication or preprint version: 2026 preprint, arXiv:2609.24021v1 [math.NA], 21 Sep 2026. Crossref title searches on 2026-11-30 found no published version.
- DOI or source URL: https://arxiv.org/abs/2609.24021 (https://doi.org/10.48550/arXiv.2609.24021)
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv PDF (the main text, and supplements SM1 to SM3 where they deal with cost). We skimmed the flop-count derivations. No team member has read it yet.
- Access: full text
- Local file: `downloads/huang-stuart-2026-cost-accuracy/huang-stuart-2026-cost-accuracy.pdf`, SHA-256 f9d8c715616a53f9fe325d9ace826b33409431b4875fd964b82ffab4b217024e

## Question and setting

The paper asks when running a trained neural operator costs less per query than a classical solver suited to the problem, at the same accuracy. It looks only at the case after training with very many queries, where data and training costs are "treated as fixed and fully amortized" (abstract, p1).

- Problems: 2D Darcy flow (FEM with geometric multigrid, Firedrake/PETSc), 2D incompressible Navier-Stokes (Fourier pseudospectral with RK4, GeophysicalFlows.jl), and 3D car aerodynamics on DrivAerNet++ (OpenFOAM 12 RANS with SIMPLE and GAMG) (Table 1, p6; Table 2, p9).
- Model: one modified FNO (point cloud neural operator) for all three problems, trained on solver data (Sec. 3.2, p6).
- Cost units: floating-point work and CPU or GPU wall-clock time, reported separately (Sec. 3.3, p8). No energy.
- Hardware: Intel Xeon Platinum 8358 CPUs and NVIDIA A100 GPUs. The classical baselines use one CPU core (Darcy), one CPU core or one GPU (Navier-Stokes), or 4, 32 or 256 cores (car) (Sec. 3.3, p8; Table 2, p9).

## Claims we may use

- Cost over the whole life of use: C_solver^life = N_q C_solver(eps); C_NO^life = C_data(N, eps) + C_NO^train(N, eps) + N_q C_NO^infer(eps). If the training data come from the solver at tolerance eps, C_data is about N C_solver(eps) (Eq. 2.3-2.4, p4).
- The paper tests only the limit N_q to infinity, where the condition becomes C_NO^infer(eps) < C_solver(eps) (Eq. 2.5, p5). It reports no training time, no data-generation time and no break-even.
- Accuracy is matched by plotting every cost-error pair for both methods (Sec. 3.3, p8). Error bars are one standard deviation over the test samples (Fig. 2 caption, p10). No training seeds are reported.
- Darcy: multigrid needs fewer flops than the operator at every error level. In wall-clock time, at low to moderate accuracy, the operator is "slightly faster on CPUs" and about ten times faster on GPUs (Sec. 4.1.2, p11). Fitted cost-accuracy exponents: q is about 1.1 for FEM and 1.2 for the operator (p11).
- Darcy, where operator accuracy levels off: operator errors range from 5x10^-3 to 10^-1 (p11). With N = 1000, 2000, 4000 and 8000, the test error is 9.18, 6.82, 5.56 and 4.91 (x10^-3), about N^-0.30 (Table 3, p12).
- Navier-Stokes: no clear advantage in flops, except perhaps near eps = 2x10^-2. But wall-clock time is about ten times faster on CPU and GPU, because the operator needs fewer time steps one after another (Sec. 4.2.2, p15-16). Rollout errors grow with the time horizon (Fig. 5, p17).
- Car: mean OpenFOAM run times are 1860.1 s (256 cores, error 12.06%), 921.8 s (32 cores, 18.20%) and 547.0 s (4 cores, 25.89%), against a reference run of 6443.8 s (Table 4, p20). Operator errors are 13.50%, 12.66% and 12.03% at about 10,000, 20,000 and 40,000 surface points (p20).
- For strict accuracy, "hybrid methods may offer a more promising path: the neural operator supplies an initial guess, coarse correction, or component of a preconditioner" (Sec. 4.1.3, p13). This is not tested.
- Leaving out offline training costs "is only reasonable if the trained model generalizes well" (Sec. 1.1, p3).

## Relevance to this project

- GC2, GC3 and GC5 (parametric break-even, separate energy and runtime break-even, several accuracy targets): the paper computes no break-even, because it leaves out training and data costs on purpose. It does compare at matched accuracy over a range of error levels, in flops and in wall-clock time separately.
- GC1 (metered energy): no energy. Most of the wall-clock gain comes from running on a GPU, not from fewer flops. Our reading: energy and run time may then rank the two methods differently, which is why we measure energy.
- NC3 (checked predictor): the classical cost scaling worked out in advance (Eq. 4.4, 4.8, 4.12) is checked against the measured slopes, but no break-even is predicted.
- NC5 (warm-start break-even): the paper suggests a neural starting guess or preconditioner for high accuracy but does not measure one.
- The finding that classical solvers win as the target gets tighter supports testing two or more accuracy targets.

## Check status and gaps

- Corrections to the earlier note: the earlier note had abstract access only, and we have now read the full text. We added the hardware, the fact that training cost and seeds are missing, and the measured values.
- Most wall-clock values appear only in figures (Fig. 2, 4, 7), which could not be read as text. We did not record exact speed-ups beyond the stated "order of magnitude".
- This is a preprint that has not been peer-reviewed.
