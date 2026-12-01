# Sukumar and Srivastava (2022): Exact boundary conditions with distance functions

## Source

- Title: Exact imposition of boundary conditions with distance functions in physics-informed deep neural networks
- Authors: N. Sukumar, Ankit Srivastava
- Year and publication or preprint version: 2022, Computer Methods in Applied Mechanics and Engineering 389:114333 (Crossref check on 2026-11-30: journal article, issue dated February 2022, DOI and article number confirmed). We read arXiv:2104.08426v2 (7 Nov 2021), marked "To Appear in Computer Methods in Applied Mechanics and Engineering".
- DOI or source URL: https://doi.org/10.1016/j.cma.2021.114333 ; preprint https://arxiv.org/abs/2104.08426
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full text. No team member has read it yet.
- Access: full text (50 pages). We read Sections 1, 5 to 8, the start of 9, 10.1, 10.2.1 and 11 to 12 closely. We read the R-function and mean value potential constructions (Sections 3 and 4) and the other 1D and 2D examples only for their settings and results.
- Local file: `downloads/sukumar-2022-exact-bc/sukumar-2022-exact-bc.pdf`, SHA-256 de6dcaead2eb08e773494ccc777878f34199fcd550c0d69af6da1c507a5a3a65

Page numbers below are PDF pages of the arXiv file.

## Question and setting

The paper shows how to build trial functions that meet Dirichlet, Neumann and Robin conditions exactly, so the PINN loss only needs the PDE residual inside the domain. The trial function multiplies the network output by an approximate distance function (ADF) phi(x), built from R-functions (R-equivalence, REQ) or mean value potentials (MVP), with transfinite interpolation for non-zero boundary data.

Problems: a 1D elastic rod, vibration, advection-diffusion and beam bending; 2D heat conduction (Poisson) on squares, L-shaped and curved domains, Laplace (harmonic coordinates), a Kirchhoff plate and Eikonal; and Poisson on the 4D hypercube. Both collocation and deep Ritz forms are used. Each run solves one problem, with no parametric queries. Accuracy is the normalized absolute error against exact or reference FEM solutions. No run time, energy or classical-solver cost is measured.

## Claims we may use

- For Dirichlet data u = g, any trial function of the form g + phi(x) times a network output meets the boundary condition exactly. For g = 0 the trial function is phi(x) times the network (Section 5.1.1, Eq. 22, p. 13; Section 10.2.1, p. 31).
- With exact boundary conditions, the loss is only the residual inside the domain, which "simplifies the training of the network and leads to more accurate numerical solutions" (Section 12, p. 47).
- Setup: JAX on Google Colaboratory. "Single-precision arithmetic is used in the computations" (Section 8, p. 21). Adam is the only optimizer used (Section 6.2, p. 17). The learning rate of 1e-3 is stated for the annulus example, which stopped at 10,000 epochs (Section 10.2.3, p. 36). A typical network has 2 hidden layers, d-N-N-1, with N "typically 50" (Section 8, p. 21). All collocation points go in one batch (Section 8, p. 20).
- On simple domains (square, hypercube), collocation points are placed on a uniform grid. On complex domains they are the centroids of triangles from dmsh meshes (Section 8, p. 21). In the 2D heat example the points are sampled at random, NI = 5,000 inside and NB = 400 on the boundary (Section 10.2.1, p. 32).
- 2D heat conduction on (-1, 1)^2 with u = 0: REQ and MVP trial functions give about ten times lower normalized error than a standard PINN, even though the standard PINN reaches a lower training loss (Section 10.2.1, Fig. 28, p. 32). So training loss is a poor measure of error when the boundary terms are in the loss (Section 10.2.1, p. 32; Section 12, p. 47).
- Standard PINN with a weighted boundary term: w = 0.1 (boundary weighted 9 times the PDE term) gave lower error than w = 0.5 or 0.9. The best weight depends on the problem, and the exact boundary form needs no such tuning (Section 10.2.1, Fig. 30, p. 32).
- The Laplacians of the REQ and MVP distance functions blow up at the corners of polygons. For collocation, the authors kept points away from the corners, for example in [0.01, 0.99]^2 (Section 10.1, p. 30; Section 10.2.2, p. 33). The simple product (1 - x^2)(1 - y^2) is named as the obvious choice on the square (p. 31).
- Network size needed: in one 1D case, a standard PINN needed 1-100-100-100-1 to match the exact-boundary form on 1-30-30-1 (Section 9.1.2, p. 24). On the annulus, a standard PINN needed 2-150-150-1 against 2-50-50-1 (Section 10.2.3, p. 36).
- Poisson on the 4D hypercube: 5,000 random training points inside the domain, 5,000 test points, and a 4-100-100-1 network in the text (the Fig. 46 caption says 2-100-100-1). The REQ trial function reaches about 1 percent error, while the plain product of (1 - xi^2) does not converge (O(1) error) (Section 11, p. 45-46).
- The authors say their aim is not to find the most accurate PINN by tuning hyperparameters "nor comparing its performance versus the finite element method" (Section 9, p. 22).

## Relevance to this project

- It gives the exact Dirichlet form for our square-domain problems, u = g + phi N, which removes the boundary loss weight from the settings to tune. Our reading: fewer weights to tune means fewer runs to count under GC4 (tuning and failures charged).
- It warns that the shape of the distance function matters. A plain product can fail when the input has more dimensions (Section 11), and ADF Laplacians blow up at corners. Our reading: phi must be fixed and recorded in the protocol, and the accuracy check should include a check near the corners.
- It gives no training time, hardware type, energy or classical-solver cost, so it does not directly support or weaken any of GC1 to GC5 or NC1 to NC5. It is a source for method only.
- It uses single precision and Adam only. This differs from the FP64 and quasi-Newton advice in Xu et al. 2025 and Urban et al. 2025.

## Check status and gaps

- Correction to the old note: the old note recorded abstract access only. We have now read the full text. The old note's formula u = g + d N is confirmed in Eq. 22.
- Not reported: wall-clock time, GPU or CPU type (only Colab is named), seeds or repeat counts, and energy.
- The paper disagrees with itself in one place: Section 11 says 4-100-100-1 and the Fig. 46 caption says 2-100-100-1. The input is 4D, so the value in the text is probably the right one.
- We did not find the exact network size for the 2D heat example (Section 10.2.1) in the text we read.
