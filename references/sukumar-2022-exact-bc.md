# Sukumar and Srivastava (2022): Exact boundary conditions with distance functions

## Source

- Title: Exact imposition of boundary conditions with distance functions in physics-informed deep neural networks
- Authors: N. Sukumar, Ankit Srivastava
- Year and publication or preprint version: 2022, Computer Methods in Applied Mechanics and Engineering 389:114333 (Crossref check 2026-11-30: journal article, issue dated February 2022, DOI and article number confirmed). Version read: arXiv:2104.08426v2 (7 Nov 2021), marked "To Appear in Computer Methods in Applied Mechanics and Engineering".
- DOI or source URL: https://doi.org/10.1016/j.cma.2021.114333 ; preprint https://arxiv.org/abs/2104.08426
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read; not yet independently read by a human member
- Access: full text (50 pages). Sections 1, 5 to 8, 9 intro, 10.1, 10.2.1 and 11 to 12 read closely; the R-function and mean value potential constructions (Sections 3 and 4) and the remaining 1D and 2D examples read for settings and results only.
- Local file: `downloads/sukumar-2022-exact-bc/sukumar-2022-exact-bc.pdf`, SHA-256 de6dcaead2eb08e773494ccc777878f34199fcd550c0d69af6da1c507a5a3a65

Page numbers below are PDF pages of the arXiv file.

## Question and setting

How to build trial functions that satisfy Dirichlet, Neumann and Robin conditions exactly, so the PINN loss holds only the interior PDE residual. The trial function multiplies the network output by an approximate distance function (ADF) phi(x) built from R-functions (R-equivalence, REQ) or mean value potentials (MVP), with transfinite interpolation for inhomogeneous data. Problems: 1D elastic rod, vibration, advection-diffusion, beam bending; 2D heat conduction (Poisson) on squares, L-shaped and curved domains, Laplace (harmonic coordinates), Kirchhoff plate, Eikonal; Poisson on the 4D hypercube. Collocation and deep Ritz forms. Single solves, no parametric queries. Accuracy is the normalized absolute error against exact or reference FEM solutions. No runtime, energy or classical-solver cost is measured.

## Claims we may use

- For Dirichlet data u = g, any trial function of the form g + phi(x) times a network output satisfies the boundary condition exactly; for g = 0 the trial function is phi(x) times the network (Section 5.1.1, Eq. 22, p. 13; Section 10.2.1, p. 31).
- With exact boundary conditions the loss is the interior residual only, which "simplifies the training of the network and leads to more accurate numerical solutions" (Section 12, p. 47).
- Implementation: JAX on Google Colaboratory; "Single-precision arithmetic is used in the computations" (Section 8, p. 21). Adam is the only optimizer used (Section 6.2, p. 17); learning rate 1e-3 stated for the annulus example, stopped at 10,000 epochs (Section 10.2.3, p. 36). Typical network: 2 hidden layers d-N-N-1 with N "typically 50" (Section 8, p. 21). All collocation points in a single batch (Section 8, p. 20).
- Collocation points on simple domains (square, hypercube) are placed on a uniform grid; on complex domains, triangle centroids from dmsh meshes (Section 8, p. 21). In the 2D heat example points are randomly sampled, NI = 5,000 interior and NB = 400 boundary (Section 10.2.1, p. 32).
- 2D heat conduction on (-1, 1)^2 with u = 0: REQ and MVP trial functions give about an order of magnitude lower normalized error than standard PINN, even though standard PINN reaches a lower training loss (Section 10.2.1, Fig. 28, p. 32). Training loss is therefore a poor error measure when boundary terms are in the loss (Section 10.2.1, p. 32; Section 12, p. 47).
- Standard PINN with a weighted boundary term: w = 0.1 (boundary weighted 9 times the PDE term) gave lower error than w = 0.5 or 0.9; the best weight is problem dependent and the exact-BC form needs no such tuning (Section 10.2.1, Fig. 30, p. 32).
- The Laplacians of REQ and MVP distance functions blow up at polygon vertices; for collocation they kept interior points away from corners, for example in [0.01, 0.99]^2 (Section 10.1, p. 30; Section 10.2.2, p. 33). The simple product (1 - x^2)(1 - y^2) is named as the obvious choice on the square (p. 31).
- Network size needed: in one 1D case standard PINN needed 1-100-100-100-1 to match the exact-BC form on 1-30-30-1 (Section 9.1.2, p. 24); on the annulus standard PINN needed 2-150-150-1 versus 2-50-50-1 (Section 10.2.3, p. 36).
- 4D hypercube Poisson: 5,000 random interior training points, 5,000 test points, network 4-100-100-1 in the text (Fig. 46 caption says 2-100-100-1); the REQ trial function reaches about 1 percent error, while the plain product of (1 - xi^2) does not converge (O(1) error) (Section 11, p. 45-46).
- The authors state their aim is not to find the most accurate PINN by tuning hyperparameters "nor comparing its performance versus the finite element method" (Section 9, p. 22).

## Relevance to this project

- Gives the exact Dirichlet form for our square-domain problems, u = g + phi N, which removes the boundary loss weight from the tuning set. Our reading: fewer tuned weights means fewer runs to charge under GC4.
- Warns that the distance function shape matters: a plain product can fail in higher input dimension (Section 11), and ADF Laplacians are singular at corners. Our reading: phi must be fixed and recorded in the protocol, and a check near corners belongs in the accuracy gate.
- Gives no training time, hardware type, energy or classical-solver cost, so it bears on none of GC1 to GC5 or NC1 to NC5 directly; it is a method source only.
- Single precision with Adam only; this differs from the FP64 and quasi-Newton advice in Xu et al. 2025 and Urban et al. 2025.

## Check status and gaps

- Correction to the old note: the old note recorded abstract-level access; the full text has now been read. The old note's formula u = g + d N is confirmed in Eq. 22.
- Not reported: wall-clock time, GPU or CPU type (Colab only), seeds or repeat counts, energy.
- Conflict inside the paper: Section 11 says 4-100-100-1, Fig. 46 caption says 2-100-100-1; the input is 4D, so the text value is the likely one.
- The exact network size for the 2D heat example (Section 10.2.1) was not found in the text read.
