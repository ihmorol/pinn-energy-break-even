# Sacchetti (2026): physics-informed extreme learning machines against finite elements

## Source

- Title: When Random Features Beat the Mesh: Benchmarking Physics-Informed Extreme Learning Machines Against Finite Elements
- Authors: Andrea Sacchetti (one author according to Crossref; affiliation FHNW, Windisch, Switzerland)
- Year and publication or preprint version: 2026, IEEE Access 14, pp. 32069-32079 (Crossref, checked 2026-11-30; licence listed as CC BY 4.0). We found no arXiv version (arXiv API searches by title and author on 2026-11-30 returned nothing).
- DOI or source URL: https://doi.org/10.1109/access.2026.3668048 (IEEE Xplore article number 11411808)
- Date checked: 2026-11-30
- Reader: Claude Code AI agent; abstract only
- Access: abstract only. The IEEE Xplore stamp page returned a JavaScript bot-check page on both tries, so we did not get the full text. The abstract comes from OpenAlex metadata; Crossref has no abstract.
- Local file: not downloaded

## Question and setting

From the abstract: the paper compares a physics-informed extreme learning machine with one layer (PIELM: random hidden features, output weights found by one linear solve, no gradient training) with FEM on four elliptic test problems with random collocation points. The problems are 2D Poisson, 2D heat conduction with an inner cavity, a 2D hyperbolic PDE with steep gradients, and a 3D version of the cavity case. More than 4 x 10^3 random hyperparameter settings were run. Costs are wall-clock time and RMS error. The abstract does not give the hardware, FEM software or solver.

## Claims we may use

- On the two smooth 2D cases, the PIELM reaches RMS errors below 1e-8 while being "at least an order of magnitude faster than equally accurate FEM" (abstract).
- On the hyperbolic case it stays faster and has ten times lower error than FEM (abstract).
- In 3D the PIELM gets within a factor of 4 of the best FEM RMS error in "a fraction of the wall-time" (abstract).
- The paper offers a near-straight log-log link between the collocation residual and the RMS error as a stopping rule to apply after solving (abstract).
- The hidden width M and the weight scale R_m are the main hyperparameters, and the ratio of interior to boundary points controls stability (abstract).

## Relevance to this project

- GC1 and GC3 (metered energy, separate energy and runtime break-even): from the abstract, time only. Energy is not mentioned.
- GC2 and NC1 (parametric break-even, full protocol): single solves. Parameter queries and break-even are not mentioned.
- GC4 (tuning and failures charged): more than 4,000 hyperparameter runs are reported as a search. We do not know whether the search cost is counted.
- NC3 (checked predictor): the link between residual and error is an accuracy check after solving, not a predictor of break-even. Our reading: it may help as an accuracy check for PIELM-type models.
- Our reading: a PIELM is trained by one least-squares solve, not by gradient descent, so its costs behave differently from a PINN's. Treat it as a separate kind of model.

## Check status and gaps

- We read only the abstract. We do not know how strong the FEM solver is, how accuracy was matched, the hardware, the exact times, the seeds or the failures. Read the open-access full text when it can be reached without a bot check.
