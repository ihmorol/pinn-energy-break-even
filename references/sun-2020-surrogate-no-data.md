# Sun, Gao, Pan, Wang (2020): parametric surrogate without simulation data

## Source

- Title: Surrogate Modeling for Fluid Flows Based on Physics-Constrained Deep Learning Without Simulation Data
- Authors: Luning Sun, Han Gao, Shaowu Pan, Jian-Xun Wang
- Year and publication or preprint version: 2020, Computer Methods in Applied Mechanics and Engineering 361:112732. We read the preprint arXiv:1906.02382v2 (18 Jul 2019). A Crossref title search on 2026-11-30 confirms the journal record (issued 2020-04).
- DOI or source URL: https://doi.org/10.1016/j.cma.2019.112732 ; preprint https://arxiv.org/abs/1906.02382
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v2 PDF (Sections 1 to 5, Tables 1 to 4, Appendices A and B). No team member has read it yet. We did not read the journal version.
- Access: full text (arXiv preprint)
- Local file: `downloads/sun-2020-surrogate-no-data/sun-2020-surrogate-no-data.pdf`, SHA-256 fe779a5dc470f9578a72416f08a15c601175c0dc8c0f7be98ce4227d4f3fd685

## Question and setting

A fully connected network takes (t, x, θ) as input. It is trained only on the Navier-Stokes residuals, with the Dirichlet conditions built into the network, to give flow fields across a parameter range.

- Problems: 2D pipe (Poiseuille) flow with varying viscosity, and simplified stenosis and aneurysm flows with varying viscosity or a varying shape parameter A (Sec. 3).
- Training: about 10^6 SGD iterations on one NVIDIA GTX 1080Ti, taking about 3.5 h (p13). Three sub-networks, in PyTorch. 20 parameter collocation points by default (p23).
- Classical solver: the OpenFOAM finite-volume solver, with a mesh convergence study (p13), on a structured mesh of 10^4 quadrilateral cells (p25).
- Queries: 500 Monte Carlo samples to propagate uncertainty in each test case (p14, p25).
- Costs measured: GPU training seconds, and CPU seconds per CFD solve and per network evaluation. No energy.

## Claims we may use

- One fully converged CFD solve takes about 40 CPU seconds, and 500 MC samples take about 20,000 CPU seconds on one core (p25).
- One network evaluation takes less than 2 × 10^-2 CPU seconds, and 500 samples take about 10 CPU seconds, a "2000-times speedup" over propagating with CFD (p25). The speed-up leaves out training.
- Training cost with 20 parameter points (Tables 3 and 4, p33-34): 12,977 s (stenosis, viscosity), 11,688 s (stenosis, geometry), 14,490 s (aneurysm, viscosity) and 12,904 s (aneurysm, geometry). Training cost grows with the number of parameter points, for example from 7,598 s at 10 to 31,996 s at 50 (Table 3).
- Training the same network on data needs about the same GPU time, plus 400 s to 2,000 s of CFD (10 to 50 runs at 40 s each) (Tables 3 and 4; p29).
- Test errors are divided by the pressure drop Δp = 0.1 (Eq. 15, p23). They are not relative L2 errors. With 20 points, e_u ranges from 8.18 × 10^-5 to 9.61 × 10^-4 (Table 1, p23). Training on data is "slightly more accurate" (p29).
- The network design was chosen by trying "a handful" of depths. A full study of the settings was out of scope (p13).
- Limits stated by the authors: "the offline training process is still costly", convergence is not guaranteed, and the method "is not expected to replace the classical CFD (numerical) solvers" (p30).
- Soft boundary penalties gave wrong flow patterns, and the penalty weight is hard to choose (Sec. 4.1, Table 2, p26-27).

## Relevance to this project

- GC2 (parametric break-even): parametric training on physics only, with both GPU training time and CPU solve time reported. The authors do not state a break-even.
- Our reading (our own calculation, not the authors' result): 12,977 s / (40 s - 0.02 s) is about 325 queries for the stenosis-viscosity case, or about 315 with the round 3.5 h figure. This compares GPU seconds with seconds on one CPU core. Accuracy is not matched, since CFD is the reference.
- GC4 (tuning and failures charged): the network design trials and the study of soft against hard boundaries are not counted. There is one training run per case and no seeds.
- GC1 and GC3 (metered energy, separate energy and runtime break-even): no energy.
- This is an early peer-reviewed example of the design we plan (parameters as inputs, no labels, Dirichlet conditions built into the network).

## Check status and gaps

- Checked against the full text: the training time, CFD time, Tables 1, 3 and 4, and the limits.
- The facts from Sections 1 to 3 in the earlier note were correct. We have now added the results, the cost section and the appendices.
- Not reported: seeds, repeat runs, failed runs, CPU model, energy and OpenFOAM solver tolerances.
- Page numbers are PDF pages of the arXiv v2 file.
