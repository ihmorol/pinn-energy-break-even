# Toscano et al. (2025): From PINNs to PIKANs

## Source

- Title: From PINNs to PIKANs: recent advances in physics-informed machine learning
- Authors: Juan Diego Toscano, Vivek Oommen, Alan John Varghese, Zongren Zou, Nazanin Ahmadi Daryakenari, Chenxi Wu, George Em Karniadakis
- Year and publication or preprint version: 2025, Machine Learning for Computational Science and Engineering 1(1), article 15 (online 2025-03-11). We read the preprint arXiv:2410.13228v2 (22 Oct 2024). A Crossref search on 2026-11-30 confirmed the journal record (DOI below).
- DOI or source URL: https://doi.org/10.1007/s44379-025-00015-1 ; preprint https://arxiv.org/abs/2410.13228
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v2 preprint. No team member has read it yet.
- Access: full text of the preprint, 90 pages. We read Sections 1, 3.2.1, 3.3, 7, 8 and Appendix A closely. We read the application sections 4.1 to 4.8 only for statements about cost and comparisons. We did not read the reference list.
- Local file: `downloads/toscano-2025-pinns-to-pikans/toscano-2025-pinns-to-pikans.pdf`, SHA-256 345bcada08d3b0dbe2113641b7342093b19b18d5571335459ab263a30bfc9839

## Question and setting

A written review of recent PINN work: network types (including PIKANs), how derivatives are computed, changes to the loss and optimizer, applications, uncertainty, theory and software. It has no experiments of its own on cost and no energy figures.

## Claims we may use

- Automatic differentiation "significantly increases computational cost" and can become inaccurate for higher-order derivatives (Section 3.2.1, p. 15). Finite-difference derivatives are faster but depend "on a predefined grid" (Section 3.2.1, p. 15).
- Separable PINNs reached "up to 60-times speedups" on 3D Helmholtz and 4D Navier-Stokes (Section 3.1, p. 13, citing their ref. [86]). The discussion cites "a speed-up of almost two orders of magnitude" (Section 8, p. 52). These speed-ups are measured against other PINNs, not classical solvers.
- Optimizers: first-order methods are widely used for "computational efficiency and mini-batch flexibility". Quasi-Newton methods give "better performance with fewer iterations" but can get stuck at saddle points. Adam followed by L-BFGS is a common schedule (Section 3.3.3, pp. 23 to 24).
- On FEM: "there is currently a debate if PINNs can compete with FEM for forward problems", and "for solving PDEs in 1D and 2D, FEM performs better both in terms of accuracy and speed", while in higher dimensions PINNs are claimed to do better (Section 8, p. 52). No numbers or benchmark are given for the 1D/2D claim.
- High-dimensional example: PINN methods handle "100,000 dimensions at the cost of only an hour on a single GPU" (Section 8, p. 53, citing their ref. [20]).
- Cost outlook: "The question of the high computational cost currently under debate for general neural networks also pertains to PINNs". Future work should focus on "speeding up the optimization process ... and automating hyperparameter tuning" to become "competitive with FEM" for forward problems (Section 8, p. 53).
- Several application summaries say PINNs are faster than FEM or traditional methods (for example heat transfer with convective heating, Section 4.5, p. 37, and robot control, Section 4.4). These are summaries of other papers, with no numbers in the review.
- In the full text we read, there is no measured energy, carbon or energy-efficiency figure. The only remark on hardware power is a look ahead to spiking networks on neuromorphic chips such as Loihi 2 (Section 8, p. 53).

## Relevance to this project

- GC1 and GC3 (metered energy, separate energy and runtime break-even): a leading review from 2025 has no measured energy comparison and no measured table of PINN against FEM cost. Our reading: this supports the gap claims, as far as the review's own text goes.
- Motivation: the review says FEM wins on accuracy and speed for 1D and 2D forward problems. Our reading: this is the result we would expect for our 2D steady-diffusion study. But it is an opinion, so our study should test it, not cite it as evidence.
- GC4 (tuning and failures charged): the call to automate hyperparameter tuning shows that tuning cost is a known burden, but the review does not measure it.
- NC1 to NC5, GC2 and GC5: no break-even, predictor, decision rule or warm-start cost analysis.

## Check status and gaps

We read the full arXiv v2 text. We did not compare it with the journal version, which may differ in page numbers and wording. The earlier note read only about 30% of the paper through PMC. Its claims are confirmed, and the finding "no head-to-head comparison, no energy" now holds for the whole preprint. We did not check the cited speed-up claims against the papers they come from.
