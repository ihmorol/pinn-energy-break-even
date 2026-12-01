# Zhang et al. (2024): HINTS, blending neural operators and relaxation methods

## Source

- Title: Blending Neural Operators and Relaxation Methods in PDE Numerical Solvers
- Authors: Enrui Zhang, Adar Kahana, Alena Kopaničáková, Eli Turkel, Rishikesh Ranade, Jay Pathak, George Em Karniadakis (arXiv listing order; the PDF marks Zhang and Kahana as equal first authors)
- Year and publication or preprint version: we read arXiv:2208.13273v2 (2 Sep 2024). A Crossref title search on 2026-11-30 gives Nature Machine Intelligence 6(11), 1303-1313, published 17 October 2024. We did not read the journal text.
- DOI or source URL: https://doi.org/10.1038/s42256-024-00910-x ; https://arxiv.org/abs/2208.13273
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v2 text (17-page main text and 30-page Supplementary Information). No team member has read it yet.
- Access: full text (arXiv v2, 47 PDF pages)
- Local file: `downloads/zhang-2024-hints-relaxation/zhang-2024-hints-relaxation.pdf`, SHA-256 d1768137c9f9a3883b07afd88a9fca26abc74299695de565fcd63d2f2b0b3d31

## Question and setting

HINTS (hybrid, iterative, numerical, transferable solver) switches between a correction from a trained DeepONet and a classical relaxation step (Jacobi, Gauss-Seidel or multigrid smoothing) within one iterative solve. The DeepONet maps (k(x), residual r(x)) to a correction and removes the low-frequency error. The relaxation step removes the high-frequency error.

Problems: 1D and 2D Poisson; 1D, 2D and 3D Helmholtz (indefinite); irregular 2D domains; a 3D Helmholtz case on an annular cylinder in PETSc; and a 3D Poisson case with up to 5.12 × 10^5 elements. Each solve is a new (k, f) query drawn from Gaussian random fields. Cost is given as iteration counts and some wall-clock plots. No energy.

## Claims we may use

- Training uses data. The DeepONet is trained on pairs [k(x), f(x)] "and corresponding u(x)" (Sec. 2.2, p. 6). After drawing k and f, "we solve u(x) using standard numerical solvers" (Sec. S2.1, p. 26). Training sets of 5,000 or 10,000 cases are studied (Fig. S.3 caption, p. 30).
- The offline cost is reported but is not counted in any speed-up. In 1D, making the data takes "a few seconds", training "about a minute", and "roughly 2 minutes" in total (Sec. S2, p. 24). In 3D, the data "took 82 minutes on a CPU node, and training took 160 minutes on a NVIDIA A6000 GPU", and "∼ 4 hours total offline training is manageable" (p. 24).
- The authors argue that reuse makes the training cost negligible: "Such a wide applicability effectively renders the training cost nearly insignificant" (Sec. 3, p. 16). They give no break-even count.
- Solves are run "to machine zero" (Sec. 2.2, p. 6; Sec. 3, p. 16), so the final accuracy matches the classical solver by design.
- 1D Poisson: after 400 iterations, plain Jacobi still has an absolute error of O(10^-2). Jacobi started from one DeepONet guess has O(10^-4). HINTS-Jacobi (1/25) quickly converges to machine zero (Sec. 2.2, p. 6). 1D Helmholtz: Jacobi, and Jacobi started from a DeepONet guess, both diverge. HINTS-Jacobi (1/15) converges in about 300 iterations (Sec. 2.3, p. 8).
- The large test uses PETSc 3.20.4 and PyTorch 2.2.0, run in serial on a Xeon E5-2690 v3 (64 GB), with DeepONet inference on an NVIDIA Tesla P100 (Sec. S3.3, p. 36). So the two parts run on different devices.
- Against HYPRE AMG with default settings as an F-GMRES preconditioner (3D Helmholtz on the annular cylinder): with HINTS-MG, the number of F-GMRES iterations stays the same as the mesh is refined, while AMG needs more iterations and gets worse as k rises. "HINTS-MG is more costly for small-scale problems (n < 0.5 · 10^6)" but faster for larger, harder cases (Sec. 2.5.2, p. 15; Fig. 6, up to 4,462,368 dofs). The authors note that special AMG methods for Helmholtz exist and were not used (p. 15).
- 3D Poisson: HINTS-Jacobi is faster than a direct solver for the larger systems, and its cost grows more slowly with size (Fig. S.4(B), p. 36). Sizes run from 6.4 × 10^4 to 5.12 × 10^5.
- Most of the HINTS preconditioner's run time goes to moving residuals between the unstructured FEM mesh and the DeepONet grid (Sec. S3.3, p. 36).

## Relevance to this project

- NC5 (warm-start break-even with training charged): HINTS puts a trained neural part inside a classical solver and compares it with AMG. But the network is trained on data, training is not counted, and there is no break-even or energy. NC5 still holds.
- GC2 and GC4 (parametric break-even, tuning and failures charged): no break-even, no accounting for tuning or failures, and no seeds or repeat training.
- Our reading: the claim that wide reuse makes training "nearly insignificant" is stated, not measured. It is the kind of claim our break-even count can test.
- Our reading: the AMG result shows that the choice of baseline matters. HINTS-MG loses to default AMG below about 0.5 × 10^6 unknowns, and a small 2D steady-diffusion grid like ours may be in that range.

## Check status and gaps

- Checked: training on data, the offline times, the hardware for the PETSc runs and the wording of the AMG comparison.
- Not reported: seeds, repeats, energy, and a total cost that adds training to solve time.
- Some wall-clock results are only in figures (Fig. 6(B), Fig. S.4), and we did not read off exact values.
- We did not read the journal version (Nat. Mach. Intell. 6, 1303-1313). The arXiv v2 says "Preprint submitted to Journal" (p. 1).
