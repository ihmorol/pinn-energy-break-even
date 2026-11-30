# Toscano et al. (2025): From PINNs to PIKANs

## Source

- Title: From PINNs to PIKANs: recent advances in physics-informed machine learning
- Authors: Juan Diego Toscano, Vivek Oommen, Alan John Varghese, Zongren Zou, Nazanin Ahmadi Daryakenari, Chenxi Wu, George Em Karniadakis
- Year and publication or preprint version: 2025, Machine Learning for Computational Science and Engineering 1(1), article 15 (online 2025-03-11). Read as preprint arXiv:2410.13228v2 (22 Oct 2024). Crossref search on 2026-11-30 confirmed the journal record (DOI below).
- DOI or source URL: https://doi.org/10.1007/s44379-025-00015-1 ; preprint https://arxiv.org/abs/2410.13228
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of the arXiv v2 preprint; not yet independently read by a human member
- Access: full text of the preprint, 90 pages. Sections 1, 3.2.1, 3.3, 7, 8 and Appendix A read closely; application sections 4.1 to 4.8 read for cost and comparison statements only; reference list not read
- Local file: `downloads/toscano-2025-pinns-to-pikans/toscano-2025-pinns-to-pikans.pdf`, SHA-256 345bcada08d3b0dbe2113641b7342093b19b18d5571335459ab263a30bfc9839

## Question and setting

Narrative review of PINN advances: representation models (including PIKANs), derivative calculation, loss and optimizer changes, applications, uncertainty quantification, theory, and software. No original experiments on cost. No energy figures.

## Claims we may use

- Automatic differentiation "significantly increases computational cost" and can become inaccurate for higher-order derivatives (Section 3.2.1, p. 15). Finite-difference derivatives speed up computation but rely "on a predefined grid" (Section 3.2.1, p. 15).
- Separable PINNs reached "up to 60-times speedups" on 3D Helmholtz and 4D Navier-Stokes (Section 3.1, p. 13, citing their ref. [86]); the discussion cites "a speed-up of almost two orders of magnitude" (Section 8, p. 52). The baseline for these speedups is other PINNs, not classical solvers.
- Optimizers: first-order methods are widely used for "computational efficiency and mini-batch flexibility"; quasi-Newton methods give "better performance with fewer iterations" but can get trapped at saddle points; Adam then L-BFGS is a common schedule (Section 3.3.3, pp. 23 to 24).
- On the comparison with FEM: "there is currently a debate if PINNs can compete with FEM for forward problems"; "for solving PDEs in 1D and 2D, FEM performs better both in terms of accuracy and speed" while in higher dimensions PINNs are claimed to outperform (Section 8, p. 52). No numbers or benchmark are given for the 1D/2D claim.
- High-dimensional example: PINN formulations handle "100,000 dimensions at the cost of only an hour on a single GPU" (Section 8, p. 53, citing their ref. [20]).
- Cost outlook: "The question of the high computational cost currently under debate for general neural networks also pertains to PINNs"; future work should focus on "speeding up the optimization process ... and automating hyperparameter tuning" to become "competitive with FEM" for forward problems (Section 8, p. 53).
- Several application summaries state that PINNs outperform FEM or traditional methods in speed (for example heat transfer with convective heating, Section 4.5, p. 37; robot control, Section 4.4). These are second-hand summaries without numbers in the review.
- In the full text read, no metered energy, carbon, or energy-efficiency figure appears. The only hardware-power remark is a forward look at spiking networks on neuromorphic chips such as Loihi 2 (Section 8, p. 53).

## Relevance to this project

- GC1, GC3: a leading 2025 review contains no metered energy comparison and no measured PINN-vs-FEM cost table. Our reading: this supports the gap claims, within the scope of a review's own text.
- Motivation: the review states that for 1D and 2D forward problems FEM wins in accuracy and speed. Our reading: this is the expected direction for our 2D steady-diffusion study; it is an opinion, so our study tests it rather than citing it as evidence.
- GC4: the call to automate hyperparameter tuning signals that tuning cost is a known burden, but the review gives no measure of it.
- NC1 to NC5, GC2, GC5: no break-even, predictor, decision rule or warm-start cost analysis.

## Check status and gaps

Full text of the arXiv v2 read; the journal version was not compared and may differ in page numbers and wording. Earlier note read only about 30% via PMC; its claims are confirmed, and the "no head-to-head comparison, no energy" observation now holds for the full preprint text. Cited speed-up claims were not checked against the cited papers.
