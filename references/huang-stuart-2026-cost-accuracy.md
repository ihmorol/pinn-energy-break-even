# Huang and Stuart (2026): Cost-accuracy trade-offs, neural operator vs classical solver

## Source

- Title: Cost-Accuracy Trade-offs: Neural Operator vs Classical Numerical Solver
- Authors: Daniel Zhengyu Huang (Peking University), Andrew M. Stuart (California Institute of Technology)
- Year and publication or preprint version: 2026 preprint, arXiv:2609.24021v1 [math.NA], 21 Sep 2026. Crossref title searches on 2026-11-30 found no published version.
- DOI or source URL: https://arxiv.org/abs/2609.24021 (https://doi.org/10.48550/arXiv.2609.24021)
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of the arXiv PDF (main text, supplement SM1 to SM3 where it bears on cost; flop-count derivations skimmed). Not yet read by a human member.
- Access: full text
- Local file: `downloads/huang-stuart-2026-cost-accuracy/huang-stuart-2026-cost-accuracy.pdf`, SHA-256 f9d8c715616a53f9fe325d9ace826b33409431b4875fd964b82ffab4b217024e

## Question and setting

The paper asks when neural operator inference beats a problem-matched classical solver in per-query cost at the same accuracy. It works in the post-training, many-query limit, where data and training costs are "treated as fixed and fully amortized" (abstract, p1).

- Problems: 2D Darcy flow (FEM with geometric multigrid, Firedrake/PETSc), 2D incompressible Navier-Stokes (Fourier pseudospectral with RK4, GeophysicalFlows.jl), and 3D vehicle aerodynamics on DrivAerNet++ (OpenFOAM 12 RANS with SIMPLE and GAMG) (Table 1, p6; Table 2, p9).
- Model: one modified FNO (point cloud neural operator) for all three, trained on solver data (Sec. 3.2, p6).
- Cost units: floating-point work and CPU or GPU wall-clock, reported separately (Sec. 3.3, p8). No energy.
- Hardware: Intel Xeon Platinum 8358 CPUs and NVIDIA A100 GPUs. Classical baselines use one CPU core (Darcy), one CPU core or one GPU (Navier-Stokes), or 4, 32 or 256 cores (vehicle) (Sec. 3.3, p8; Table 2, p9).

## Claims we may use

- Lifecycle cost: C_solver^life = N_q C_solver(eps); C_NO^life = C_data(N, eps) + C_NO^train(N, eps) + N_q C_NO^infer(eps). If training data come from the solver at tolerance eps, C_data is about N C_solver(eps) (Eq. 2.3-2.4, p4).
- The paper only tests the limit N_q to infinity, where the condition reduces to C_NO^infer(eps) < C_solver(eps) (Eq. 2.5, p5). It reports no training time, no data-generation time and no break-even.
- Accuracy matching is done by plotting all cost-error pairs for both methods (Sec. 3.3, p8). Error bars are one standard deviation over test samples (Fig. 2 caption, p10). No training seeds are reported.
- Darcy: multigrid needs fewer flops than the operator at all errors. In wall-clock, at low-to-moderate accuracy the operator is "slightly faster on CPUs" and about an order of magnitude faster on GPUs (Sec. 4.1.2, p11). Fitted cost-accuracy exponents: q about 1.1 for FEM and 1.2 for the operator (p11).
- Darcy accuracy plateau: operator errors range from 5x10^-3 to 10^-1 (p11). With N = 1000, 2000, 4000, 8000 the test error is 9.18, 6.82, 5.56, 4.91 (x10^-3), about N^-0.30 (Table 3, p12).
- Navier-Stokes: no clear flop advantage except possibly near eps = 2x10^-2, but about one order of magnitude wall-clock speedup on CPU and GPU, from fewer sequential time steps (Sec. 4.2.2, p15-16). Rollout errors grow with horizon (Fig. 5, p17).
- Vehicle: OpenFOAM mean runtimes 1860.1 s (256 cores, error 12.06%), 921.8 s (32 cores, 18.20%) and 547.0 s (4 cores, 25.89%) against a 6443.8 s reference (Table 4, p20). Operator errors are 13.50%, 12.66% and 12.03% at about 10,000, 20,000 and 40,000 surface points (p20).
- For stringent accuracy, "hybrid methods may offer a more promising path: the neural operator supplies an initial guess, coarse correction, or component of a preconditioner" (Sec. 4.1.3, p13). This is not tested.
- Ignoring offline training costs "is only reasonable if the trained model generalizes well" (Sec. 1.1, p3).

## Relevance to this project

- GC2, GC3, GC5: no break-even is computed, because training and data costs are left out on purpose. The paper does compare at matched accuracy across a range of error levels, in flops and wall-clock separately.
- GC1: no energy. The wall-clock gains come largely from GPU execution, not fewer flops. Our reading: energy and runtime may then rank the methods differently, which is the reason to meter energy.
- NC3: a priori classical cost scaling (Eq. 4.4, 4.8, 4.12) is checked against measured slopes, but no break-even is predicted.
- NC5: suggests a neural initial guess or preconditioner for high accuracy but does not measure one.
- The finding that classical solvers win as the target tightens supports testing two or more accuracy targets.

## Check status and gaps

- Corrected from the earlier note: access was abstract-only before; now full text. Added hardware, the absence of training cost and seeds, and the measured values.
- Most wall-clock values appear only in figures (Fig. 2, 4, 7), which were not readable as text. Exact speedups beyond the stated "order of magnitude" are not recorded.
- Unrefereed preprint.
