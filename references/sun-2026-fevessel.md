# Sun et al. (2026): FEVessel, label-free pretrained FE operator for pressure vessels

## Source

- Title: FEVessel: Mesh-Independent Analysis of 3D Pressure Vessels with the Label-Free Pretrained Finite Element Method
- Authors: Yipin Sun, Yizheng Wang, Yuzhou Lin, Baiyang Zheng, Xiaoying Zhuang, Timon Rabczuk (same order in the PDF and on arXiv)
- Year and publication or preprint version: 2026 preprint, arXiv:2607.17318v1 (19 Jul 2026). The PDF uses the International Journal for Numerical Methods in Engineering template with blank received and accepted dates and a placeholder DOI (10.1002/nme.0000). Crossref title search on 2026-11-30 found no published version.
- DOI or source URL: https://doi.org/10.48550/arxiv.2607.17318
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of the arXiv PDF (Sections 1 to 6, Tables 1 to 4, Figs. 1 to 8, Appendices A and B). Not yet read by a human member.
- Access: full text (arXiv PDF)
- Local file: `downloads/sun-2026-fevessel/sun-2026-fevessel.pdf`, SHA-256 ee7e3addb4e5629784d469076123341bafd791a496182452f3fd23c9312cf7ef

## Question and setting

A Transolver neural operator is trained on the total potential energy (no FEM labels) to predict 3D linear-elastic displacement of pressure vessels across material, geometry and load. The prediction is also used as a warm start for iterative solvers.

- **Parameter space:** heterogeneous E and ν fields (Gaussian random fields), inner radius R, thickness ratio t/R, length ratio L/R, internal pressure p (Table 1, p6). 3000 configurations: 2500 train, 500 test (p5).
- **Models:** physics-informed Transolver (label-free), supervised Transolver, supervised FNO; all 1300 epochs, Adam (p8; Table 2).
- **Classical comparator:** for timing, AMG-preconditioned CG (smoothed aggregation with rigid-body near-null-space modes) at relative residual 10^-3 from a zero start (Table 2 caption, p9). Warm-start study also uses unpreconditioned CG and plain AMG (Sec. 4.3, p8).
- **Reference labels:** C3D8R hexahedral elements, element size about 0.5 mm, reaction-to-load check below 10^-5, mesh convergence studies (p6-7).
- **Hardware:** all training and inference on one NVIDIA GeForce RTX 5090; FEM reference generation on 8 workers of an AMD Ryzen 9 9950X (p5).
- **Cost measure:** wall-clock seconds. No energy.

## Claims we may use

- Training time: 29.4 h for the physics-informed Transolver, 25.6 h for the supervised Transolver, 18.3 h for FNO (p8; Table 2, p9).
- Label generation for the 2500 training cases: 6.6 h on 8 CPU workers; the physics-informed model needs none (Table 2).
- Inference: 0.0130 s per vessel for the physics-informed Transolver against 2.30 s for the FEM solve (AMG-PCG at 10^-3, zero start), "about 177× faster" (p8; Table 2). Both are means over 500 test cases at batch size one.
- Accuracy on the 500 test cases: displacement relative L2 error 1.35% (physics-informed), 0.14% (supervised Transolver), 0.57% (FNO); strain (H1 semi-norm) error 2.07%, 1.70%, 9.72% (Table 2).
- Warm start, Table 3 (p9): at 10^-3, AMG iterations fall from 195 to 17.6 (11.0× iterations, 9.2× wall clock); AMG-PCG from 19.89 to 5.33 (3.73× iterations, 1.55× wall clock); CG from 829 to 249 (3.9× wall clock). AMG-PCG wall-clock gain is 1.51× to 1.55× at all three tolerances.
- The abstract and conclusion headline (9.2×) is for plain AMG, not for AMG-PCG, the fastest zero-start solver in the paper (abstract; Sec. 6, p13; Table 3).
- Warm start keeps the same converged solution at the stated tolerance (p9).
- Appendix B.1 gives the wall-clock speedup S(tol) = 1 + Δn/(γ + n_warm), with γ = T_setup/T_iter, where the warm-start time includes one forward pass (p16).
- Only one training run per model is reported; reported errors are the lowest test error over the final third of training (p7). Test data are drawn from "disjoint random seeds" (p5); the cross-resolution study averages over 3 subsampling seeds (p10).
- Limitations stated: static analysis only; accuracy bounded by the training distribution; warm start on degenerate meshes needs more study (p13).

## Relevance to this project

- GC2: a physics-trained parametric model compared with a strong classical solver (AMG-PCG at a stated tolerance), training time reported. No break-even is stated by the authors. Accuracy is not matched: the model's 1.35% error is set against a solver converged to 10^-3.
- NC5: the warm-start study is close to our warm-start arm and uses an AMG-level baseline, but training is not charged in the warm-start speedup, and no energy is measured. Against AMG-PCG the gain is only about 1.55×.
- GC1, GC3: no energy. GPU training against CPU FEM, different devices.
- GC4: single training run; no seeds, failed runs or tuning costs reported.
- Our reading (derived, not the authors' result): as a replacement solver, 29.4 h / (2.30 s - 0.013 s) is about 4.6 × 10^4 queries. As a warm start for AMG-PCG, the saving is about 2.30 s - 2.30/1.55 s, about 0.82 s per solve, so training pays back after about 1.3 × 10^5 solves. Both compare GPU with CPU time.

## Check status and gaps

- Confirmed on full text: Table 2 and Table 3 values, hardware, solver definitions, setup-cost model in Appendix B.
- Correction to the earlier note: the PDF lists Yipin Sun first (not Baiyang Zheng). The earlier note's numbers were correct.
- Not reported: per-solve wall-clock seconds for the warm-started solvers (only ratios), the CPU core count used for the 2.30 s solve, the software for the iterative solvers, energy, seeds of training.
- Unresolved: the publication status (submitted manuscript template).
