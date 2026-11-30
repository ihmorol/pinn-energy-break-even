# Sun, Gao, Pan, Wang (2020): parametric surrogate without simulation data

## Source

- Title: Surrogate Modeling for Fluid Flows Based on Physics-Constrained Deep Learning Without Simulation Data
- Authors: Luning Sun, Han Gao, Shaowu Pan, Jian-Xun Wang
- Year and publication or preprint version: 2020, Computer Methods in Applied Mechanics and Engineering 361:112732. Read as preprint arXiv:1906.02382v2 (18 Jul 2019). Crossref title search on 2026-11-30 confirms the journal record (issued 2020-04).
- DOI or source URL: https://doi.org/10.1016/j.cma.2019.112732 ; preprint https://arxiv.org/abs/1906.02382
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of the arXiv v2 PDF (Sections 1 to 5, Tables 1 to 4, Appendices A and B). Not yet read by a human member. The journal version was not read.
- Access: full text (arXiv preprint)
- Local file: `downloads/sun-2020-surrogate-no-data/sun-2020-surrogate-no-data.pdf`, SHA-256 fe779a5dc470f9578a72416f08a15c601175c0dc8c0f7be98ce4227d4f3fd685

## Question and setting

A fully connected network takes (t, x, θ) as input and is trained only on Navier-Stokes residuals, with hard-coded Dirichlet conditions, to give flow fields across a parameter range.

- **Problems:** 2D pipe (Poiseuille) flow with varying viscosity; idealized stenosis and aneurysm flows with varying viscosity or varying geometry parameter A (Sec. 3).
- **Training:** about 10^6 SGD iterations on one NVIDIA GTX 1080Ti, about 3.5 h (p13). Three sub-networks, PyTorch. 20 parameter collocation points by default (p23).
- **Classical comparator:** OpenFOAM finite-volume solver with a mesh convergence study (p13); a structured mesh of 10^4 quadrilateral cells (p25).
- **Queries:** 500 Monte Carlo samples for uncertainty propagation in each test case (p14, p25).
- **Cost measures:** GPU training seconds, CPU seconds per CFD solve and per network evaluation. No energy.

## Claims we may use

- One fully converged CFD solve takes about 40 CPU seconds; 500 MC samples take about 20,000 CPU seconds on one core (p25).
- One network evaluation takes less than 2 × 10^-2 CPU seconds; 500 samples take about 10 CPU seconds, "2000-times speedup" over CFD propagation (p25). The speedup excludes training.
- Training cost with 20 parameter points (Tables 3 and 4, p33-34): 12,977 s (stenosis, viscosity), 11,688 s (stenosis, geometry), 14,490 s (aneurysm, viscosity), 12,904 s (aneurysm, geometry). Training cost grows with the number of parameter points, for example 7,598 s at 10 to 31,996 s at 50 (Table 3).
- Data-driven training of the same network needs the same order of GPU time plus 400 s to 2,000 s of CFD (10 to 50 runs at 40 s each) (Tables 3 and 4; p29).
- Test errors are normalised by the pressure drop Δp = 0.1 (Eq. 15, p23), not relative L2 errors. With 20 points, e_u ranges from 8.18 × 10^-5 to 9.61 × 10^-4 (Table 1, p23). Data-driven training is "slightly more accurate" (p29).
- The architecture was picked by trial among "a handful" of depths; a full parameter study was out of scope (p13).
- Stated limits: "the offline training process is still costly", convergence is not guaranteed, and the method "is not expected to replace the classical CFD (numerical) solvers" (p30).
- Soft boundary penalties gave wrong flow patterns and the penalty weight is hard to choose (Sec. 4.1, Table 2, p26-27).

## Relevance to this project

- GC2: physics-only parametric training with GPU training time and CPU solve time both reported. No break-even is stated.
- Our reading (derived, not the authors' result): 12,977 s / (40 s - 0.02 s) is about 325 queries for the stenosis-viscosity case; with the round 3.5 h figure, about 315. This compares GPU seconds with single-core CPU seconds. Accuracy is not matched; CFD is the reference.
- GC4: architecture trials and the soft-versus-hard boundary study are not charged; one training run per case; no seeds.
- GC1, GC3: no energy.
- An early peer-reviewed example of our planned design (parameters as inputs, no labels, hard Dirichlet conditions).

## Check status and gaps

- Confirmed on full text: training time, CFD time, Tables 1, 3 and 4, limitations.
- Earlier note: Sections 1 to 3 facts were correct; the results, cost section and appendices are now added.
- Not reported: seeds, repeated runs, failed runs, CPU model, energy, OpenFOAM solver tolerances.
- Page numbers are PDF pages of the arXiv v2 file.
