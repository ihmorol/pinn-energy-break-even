# Sun et al. (2026): FEVessel, label-free pretrained FE operator for pressure vessels

## Source

- Title: FEVessel: Mesh-Independent Analysis of 3D Pressure Vessels with the Label-Free Pretrained Finite Element Method
- Authors: Yipin Sun, Yizheng Wang, Yuzhou Lin, Baiyang Zheng, Xiaoying Zhuang, Timon Rabczuk (same order in the PDF and on arXiv)
- Year and publication or preprint version: 2026 preprint, arXiv:2607.17318v1 (19 Jul 2026). The PDF uses the International Journal for Numerical Methods in Engineering template, with blank received and accepted dates and a placeholder DOI (10.1002/nme.0000). A Crossref title search on 2026-11-30 found no published version.
- DOI or source URL: https://doi.org/10.48550/arxiv.2607.17318
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv PDF (Sections 1 to 6, Tables 1 to 4, Figs. 1 to 8, Appendices A and B). No team member has read it yet.
- Access: full text (arXiv PDF)
- Local file: `downloads/sun-2026-fevessel/sun-2026-fevessel.pdf`, SHA-256 ee7e3addb4e5629784d469076123341bafd791a496182452f3fd23c9312cf7ef

## Question and setting

A Transolver neural operator is trained on the total potential energy (with no FEM labels) to predict the 3D linear-elastic displacement of pressure vessels for different materials, shapes and loads. Its prediction is also used as a starting guess (warm start) for iterative solvers.

- Parameters: varying E and ν fields (Gaussian random fields), inner radius R, thickness ratio t/R, length ratio L/R and internal pressure p (Table 1, p6). There are 3000 setups: 2500 for training and 500 for testing (p5).
- Models: a physics-informed Transolver (no labels), a Transolver trained on labels, and an FNO trained on labels. All are trained for 1300 epochs with Adam (p8; Table 2).
- Classical solver: for timing, CG with AMG preconditioning (smoothed aggregation with rigid-body near-null-space modes) to a relative residual of 10^-3 from a zero start (Table 2 caption, p9). The warm-start study also uses CG without a preconditioner and plain AMG (Sec. 4.3, p8).
- Reference labels: C3D8R hexahedral elements of about 0.5 mm, a check that reactions match the load to within 10^-5, and mesh convergence studies (p6-7).
- Hardware: all training and inference on one NVIDIA GeForce RTX 5090. The FEM reference solutions were made on 8 workers of an AMD Ryzen 9 9950X (p5).
- Cost measure: wall-clock seconds. No energy.

## Claims we may use

- Training time: 29.4 h for the physics-informed Transolver, 25.6 h for the Transolver trained on labels, and 18.3 h for FNO (p8; Table 2, p9).
- Making labels for the 2500 training cases took 6.6 h on 8 CPU workers. The physics-informed model needs none (Table 2).
- Inference: 0.0130 s per vessel for the physics-informed Transolver, against 2.30 s for the FEM solve (AMG-PCG at 10^-3 from a zero start), "about 177× faster" (p8; Table 2). Both are means over the 500 test cases at batch size one.
- Accuracy on the 500 test cases: displacement relative L2 error of 1.35% (physics-informed), 0.14% (Transolver trained on labels) and 0.57% (FNO). Strain (H1 semi-norm) error of 2.07%, 1.70% and 9.72% (Table 2).
- Warm start, Table 3 (p9): at 10^-3, AMG iterations fall from 195 to 17.6 (11.0× fewer iterations, 9.2× less wall-clock time). AMG-PCG falls from 19.89 to 5.33 (3.73× fewer iterations, 1.55× less wall-clock time). CG falls from 829 to 249 (3.9× less wall-clock time). The AMG-PCG wall-clock gain is 1.51× to 1.55× at all three tolerances.
- The 9.2× headline in the abstract and conclusion is for plain AMG, not for AMG-PCG, which is the fastest zero-start solver in the paper (abstract; Sec. 6, p13; Table 3).
- The warm start gives the same converged solution at the stated tolerance (p9).
- Appendix B.1 gives the wall-clock speed-up as S(tol) = 1 + Δn/(γ + n_warm), with γ = T_setup/T_iter, where the warm-start time includes one forward pass (p16).
- Only one training run is reported for each model. The reported errors are the lowest test error over the last third of training (p7). Test data come from "disjoint random seeds" (p5). The cross-resolution study averages over 3 subsampling seeds (p10).
- Limits stated by the authors: static analysis only, accuracy limited by the training distribution, and the warm start on poor-quality meshes needs more study (p13).

## Relevance to this project

- GC2 (parametric break-even): a physics-trained parametric model is compared with a strong classical solver (AMG-PCG at a stated tolerance), and training time is reported. The authors do not state a break-even. Accuracy is not matched: the model's 1.35% error is set against a solver converged to 10^-3.
- NC5 (warm-start break-even with training charged): the warm-start study is close to the warm-start part of our study and uses a baseline at the level of AMG. But training is not counted in the warm-start speed-up, and no energy is measured. Against AMG-PCG the gain is only about 1.55×.
- GC1 and GC3 (metered energy, separate energy and runtime break-even): no energy. GPU training against CPU FEM, on different devices.
- GC4 (tuning and failures charged): one training run, and no seeds, failed runs or tuning costs are reported.
- Our reading (our own calculation, not the authors' result): as a replacement solver, 29.4 h / (2.30 s - 0.013 s) is about 4.6 × 10^4 queries. As a warm start for AMG-PCG, the saving is about 2.30 s - 2.30/1.55 s, about 0.82 s per solve, so training pays back after about 1.3 × 10^5 solves. Both compare GPU time with CPU time.

## Check status and gaps

- Checked against the full text: the Table 2 and Table 3 values, hardware, solver definitions and the setup-cost model in Appendix B.
- Correction to the earlier note: the PDF lists Yipin Sun first (not Baiyang Zheng). The earlier note's numbers were correct.
- Not reported: wall-clock seconds per solve for the warm-started solvers (only ratios), the number of CPU cores used for the 2.30 s solve, the software for the iterative solvers, energy and training seeds.
- Still open: the publication status (it uses a submitted-manuscript template).
