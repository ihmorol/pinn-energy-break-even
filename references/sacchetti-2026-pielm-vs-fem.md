# Sacchetti (2026): physics-informed extreme learning machines against finite elements

## Source

- Title: When Random Features Beat the Mesh: Benchmarking Physics-Informed Extreme Learning Machines Against Finite Elements
- Authors: Andrea Sacchetti (single author per Crossref; affiliation FHNW, Windisch, Switzerland)
- Year and publication or preprint version: 2026, IEEE Access 14, pp. 32069-32079 (Crossref, checked 2026-11-30; CC BY 4.0 license listed). No arXiv version found (arXiv API title and author searches on 2026-11-30 returned none).
- DOI or source URL: https://doi.org/10.1109/access.2026.3668048 (IEEE Xplore article number 11411808)
- Date checked: 2026-11-30
- Reader: Claude Code AI agent; abstract only
- Access: abstract only. The IEEE Xplore stamp page returned a JavaScript bot-check page on two tries, so the full text was not fetched. Abstract taken from OpenAlex metadata; Crossref has no abstract.
- Local file: not downloaded

## Question and setting

From the abstract: a head-to-head study of a single-layer physics-informed extreme learning machine (PIELM, random hidden features, output weights found by a linear solve, no gradient training) against FEM on four elliptic benchmarks with random collocation points: 2D Poisson, 2D heat conduction with an internal cavity, a 2D hyperbolic PDE with steep gradients, and a 3D version of the cavity case. More than 4 x 10^3 random hyperparameter settings were run. Costs are wall-clock time and RMS error. Hardware, FEM software and solver are not known from the abstract.

## Claims we may use

- On the two smooth 2D cases the PIELM reaches RMS errors below 1e-8 while being "at least an order of magnitude faster than equally accurate FEM" (abstract).
- On the hyperbolic case it keeps its speed edge and lowers the FEM error by one order of magnitude (abstract).
- In 3D the PIELM reaches RMS error within a factor 4 of the best FEM result using "a fraction of the wall-time" (abstract).
- A near-linear log-log link between collocation residual and RMS error is offered as an a-posteriori stopping rule (abstract).
- Hidden width M and weight scale R_m are the main hyperparameters; the interior-to-boundary point ratio governs stability (abstract).

## Relevance to this project

- GC1, GC3: from the abstract, time only; no energy mentioned.
- GC2, NC1: single solves, no parameter queries or break-even mentioned.
- GC4: over 4,000 hyperparameter runs are reported as a sweep; whether sweep cost is charged is unknown.
- NC3: the residual-to-error link is an a-posteriori accuracy check, not a predictor of break-even. Our reading: it may help an accuracy gate for PIELM-type models.
- Our reading: a PIELM is trained by one least-squares solve, not by gradient descent, so its cost profile differs from a PINN; treat it as a separate model class.

## Check status and gaps

- Only the abstract was read. FEM solver strength, accuracy-matching method, hardware, exact timings, seeds and failures are unknown. Read the open-access full text when it can be reached without a bot check.
