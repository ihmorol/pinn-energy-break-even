# Winkler and Stoll (2026): no free lunch in flow surrogates, with break-even accounting

## Source

- Title: No Free Lunch in Flow Surrogates under Time-Varying Boundary Conditions: A Two-Regime Study
- Authors: Georg Winkler, Martin Stoll (Department of Mathematics, Chemnitz University of Technology)
- Year and publication or preprint version: arXiv:2607.23667v2 [math.NA], 24 Sep 2026. Crossref on 2026-11-30 lists a journal version with the same title: Journal of Computational Science, volume 102, article 103075, issue date 2027-01. Only the arXiv v2 was read.
- DOI or source URL: https://arxiv.org/abs/2607.23667 ; published version https://doi.org/10.1016/j.jocs.2026.103075
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of the arXiv v2 PDF (all sections bearing on cost, seeds, hardware and limits; result tables read; figure content only through captions). Not yet read by a human member.
- Access: full text of the arXiv version
- Local file: `downloads/winkler-stoll-2026-flow-surrogates/winkler-stoll-2026-flow-surrogates.pdf`, SHA-256 4159e9df895d3b3fd8d4b9825da0d9757021e6c1fb7e63439ea55b576100a677

## Question and setting

Eight data-trained surrogates (field DeepONet, latent DeepONets with GRU, S4D and Mamba branches, latent one-shot controls, an MLP and DMDc) are compared on two transient flows under time-varying boundary ramps (Sec. 4, p6-7):

- CMP slurry film: 3D unsteady Stokes, 100 cases, 70/15/15 split (Sec. 3.1 and 3.3, p4-6).
- Karman vortex street wake: 2D Navier-Stokes, 920 cases, Re 33 to 333, 70/15/15 split (Sec. 3.2 and 3.3, p5-6).
- Classical solver: finite elements (Taylor-Hood P2/P1, DOLFINx). The FE solution is also the reference (Sec. 3, p3).
- Hardware: solver on a dual-socket AMD EPYC 9534 node (16 MPI ranks film, 4 ranks wake); training and inference on one NVIDIA RTX PRO 6000 GPU (Sec. 6.3, p13).
- Cost unit: wall-clock. No energy.

## Claims we may use

- Break-even: C_FEM = Q t_FEM and C_surr = N_train t_FEM + t_train + Q t_infer cross at Q* = (N_train t_FEM + t_train)/(t_FEM - t_infer). In the limit t_infer << t_FEM, Q* is about N_train + t_train/t_FEM (Eq. 26-27, Sec. 5.4, p11).
- Tuning is not charged: "The search that selected each configuration is not charged." The offline cost "prices the reproduction of the final pipeline, not its development" (Sec. 5.4, p11).
- The solver runs at its production core count so "the reference is not artificially slow". The authors say S "compares deployments rather than devices" because the two sides use different hardware (Sec. 5.4, p11).
- Table 4 (p14): film champion t_FEM 11.3 h, t_train 0.43 h, t_infer 0.91 s, S about 4.4x10^4, Q* about 70. Wake champions t_FEM 0.77 h, t_train 1.59 h and 1.69 h, t_infer 0.66 s and 0.60 s, S 4.2x10^3 and 4.7x10^3, Q* about 646.
- The CMP solver time includes field output. Compute-only time is 9.2 h at 16 cores and 3.1 h at 128 cores, which would lower S to about 1.2x10^4 (Table 4 note, p14).
- Offline cost: 789 h for the film and 498 h for the wake. Training compute is 0.04 solver queries (film) and 2.1 to 2.2 queries (wake) (Sec. 6.3, p13).
- "The break-even is set by the training simulations, not by the training compute" (Highlights, p1).
- Accuracy is not matched to a coarsened classical solver. The surrogate error is measured against the full FE reference, whose discretization error "we have not assessed" (Sec. 8, p18).
- Seeds: learned models are the mean over three seeds with standard deviation (Sec. 4.3, p8; Sec. 5, p11). Compute is not equalized across models, and tuning effort was unequal (Sec. 4.3, p8).
- Failed attempts are reported but not charged: an autoregressive field DeepONet "never stabilised" and an autoregressive FNO was not made to work "at practical training cost" (Sec. 8, p18).
- A first sweep over reduced training sets suggests saturation well below the full training-set sizes, "a direction rather than a result" (Sec. 8, p18).

## Relevance to this project

- GC2: a peer-reviewed break-even in runtime for data-trained surrogates. Not physics-trained, not error-matched, different hardware, no energy. Our reading: it does not close GC2.
- GC4: tuning cost and failed attempts are stated and excluded. This supports our plan to charge them.
- NC3: the closed-form limit Q* about N_train + t_train/t_FEM is an a priori estimate that matches the reported values (70 and 646). Our reading: the paper does not test it as a predictor before training.
- Our reading: when training data come from the classical solver, break-even is bounded below by N_train. A physics-trained PINN has no N_train term, so its break-even is set by training cost instead. This is a reason our study differs.

## Check status and gaps

- Corrected from the earlier note: the version read is v2 (24 Sep 2026); the local file path now follows the note name; Crossref gives volume 102 and article 103075. Added that accuracy is not matched to a coarsened FE solver.
- Our reading of training-set sizes (70 film cases; about 644 wake cases from 70% of 920) explains Q* but is our arithmetic, not stated with Table 4.
- The journal version was not read. Check that its numbers match before citing.
