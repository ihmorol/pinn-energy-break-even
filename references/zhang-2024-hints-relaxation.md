# Zhang et al. (2024): HINTS, blending neural operators and relaxation methods

## Source

- Title: Blending Neural Operators and Relaxation Methods in PDE Numerical Solvers
- Authors: Enrui Zhang, Adar Kahana, Alena Kopaničáková, Eli Turkel, Rishikesh Ranade, Jay Pathak, George Em Karniadakis (arXiv listing order; the PDF marks Zhang and Kahana as equal first authors)
- Year and publication or preprint version: arXiv:2208.13273v2 (2 Sep 2024), read. Crossref title search on 2026-11-30 gives Nature Machine Intelligence 6(11), 1303-1313, published 17 October 2024. The journal text was not read.
- DOI or source URL: https://doi.org/10.1038/s42256-024-00910-x ; https://arxiv.org/abs/2208.13273
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of arXiv v2 (17-page main text and 30-page Supplementary Information); not yet read by a human member
- Access: full text (arXiv v2, 47 PDF pages)
- Local file: `downloads/zhang-2024-hints-relaxation/zhang-2024-hints-relaxation.pdf`, SHA-256 d1768137c9f9a3883b07afd88a9fca26abc74299695de565fcd63d2f2b0b3d31

## Question and setting

HINTS (hybrid, iterative, numerical, transferable solver) alternates a trained DeepONet correction with a classical relaxation step (Jacobi, Gauss-Seidel, or multigrid smoothing) inside one iterative solve. The DeepONet maps (k(x), residual r(x)) to a correction and handles low-frequency error; the relaxation handles high frequencies. Problems: 1D and 2D Poisson, 1D, 2D and 3D Helmholtz (indefinite), irregular 2D domains, a 3D annular cylinder Helmholtz case in PETSc, and a 3D Poisson case up to 5.12 × 10^5 elements. Each solve is a new (k, f) query drawn from Gaussian random fields. Cost is iteration counts and some wall-clock plots. No energy.

## Claims we may use

- Training is data-driven: DeepONet is trained on pairs [k(x), f(x)] "and corresponding u(x)" (Sec. 2.2, p. 6); after sampling k and f, "we solve u(x) using standard numerical solvers" (Sec. S2.1, p. 26). Training sets of 5,000 or 10,000 cases are studied (Fig. S.3 caption, p. 30).
- Offline cost is reported but not charged in any speedup: 1D data "a few seconds", training "about a minute", "roughly 2 minutes" total (Sec. S2, p. 24). 3D: data "took 82 minutes on a CPU node, and training took 160 minutes on a NVIDIA A6000 GPU", "∼ 4 hours total offline training is manageable" (p. 24).
- The authors argue the training cost is negligible through reuse: "Such a wide applicability effectively renders the training cost nearly insignificant" (Sec. 3, p. 16). No break-even count is given.
- Convergence is run "to machine zero" (Sec. 2.2, p. 6; Sec. 3, p. 16), so final accuracy matches the classical solver by construction.
- 1D Poisson: after 400 iterations plain Jacobi still has absolute error O(10^-2); Jacobi started from one DeepONet guess has O(10^-4); HINTS-Jacobi (1/25) converges fast to machine zero (Sec. 2.2, p. 6). 1D Helmholtz: Jacobi and Jacobi with a DeepONet start diverge; HINTS-Jacobi (1/15) converges in about 300 iterations (Sec. 2.3, p. 8).
- Large-scale test in PETSc 3.20.4 and PyTorch 2.2.0, run in serial on a Xeon E5-2690 v3 (64 GB) with DeepONet inference on an NVIDIA Tesla P100 (Sec. S3.3, p. 36). So the two parts run on different devices.
- Against HYPRE AMG in default settings as an F-GMRES preconditioner (3D annular cylinder Helmholtz): HINTS-MG keeps the F-GMRES iteration count fixed with refinement, while AMG iterations grow and AMG gets worse as k rises; "HINTS-MG is more costly for small-scale problems (n < 0.5 · 10^6)" but faster for larger, harder cases (Sec. 2.5.2, p. 15; Fig. 6, up to 4,462,368 dofs). The authors note specialized Helmholtz AMG methods exist and were not used (p. 15).
- 3D Poisson: HINTS-Jacobi is faster than a direct solver for the larger systems and has a flatter scaling slope (Fig. S.4(B), p. 36). Sizes 6.4 × 10^4 to 5.12 × 10^5.
- Most HINTS preconditioner runtime goes to interpolating residuals between the unstructured FEM mesh and the DeepONet grid (Sec. S3.3, p. 36).

## Relevance to this project

- NC5: HINTS is a trained neural component inside a classical solver compared with AMG, but the network is data-trained, training is not charged, and no break-even or energy is given. NC5 still holds.
- GC2 and GC4: no break-even, no tuning or failure accounting, no seeds or repeated training.
- Our reading: the claim that wide reuse makes training "nearly insignificant" is asserted, not measured. It is the kind of statement our break-even count can test.
- Our reading: the AMG result shows the benchmark choice matters. HINTS-MG loses to default AMG below about 0.5 × 10^6 unknowns. A small 2D steady-diffusion grid like ours may fall in that regime.

## Check status and gaps

- Confirmed: data-driven training, offline times, hardware for the PETSc runs, AMG comparison wording.
- Not reported: seeds, repeats, energy, a cost total that adds training to solve time.
- Some wall-clock results are only in figures (Fig. 6(B), Fig. S.4); exact values were not extracted.
- Journal version (Nat. Mach. Intell. 6, 1303-1313) not read; the arXiv v2 says "Preprint submitted to Journal" (p. 1).
