# Winkler and Stoll (2026): no free lunch in flow surrogates, with break-even accounting

## Source

- Title: No Free Lunch in Flow Surrogates under Time-Varying Boundary Conditions: A Two-Regime Study
- Authors: Georg Winkler, Martin Stoll (Department of Mathematics, Chemnitz University of Technology)
- Year and publication or preprint version: arXiv:2607.23667v2 [math.NA], 24 Sep 2026. Crossref on 2026-11-30 lists a journal version with the same title: Journal of Computational Science, volume 102, article 103075, issue date 2027-01. We read only arXiv v2.
- DOI or source URL: https://arxiv.org/abs/2607.23667 ; published version https://doi.org/10.1016/j.jocs.2026.103075
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v2 PDF (all sections about cost, seeds, hardware and limits, and the result tables; figures only through their captions). No team member has read it yet.
- Access: full text of the arXiv version
- Local file: `downloads/winkler-stoll-2026-flow-surrogates/winkler-stoll-2026-flow-surrogates.pdf`, SHA-256 4159e9df895d3b3fd8d4b9825da0d9757021e6c1fb7e63439ea55b576100a677

## Question and setting

Eight surrogates trained on data (a field DeepONet, latent DeepONets with GRU, S4D and Mamba branches, latent one-shot controls, an MLP and DMDc) are compared on two time-dependent flows with boundary values that ramp over time (Sec. 4, p6-7):

- CMP slurry film: 3D unsteady Stokes, 100 cases, split 70/15/15 (Sec. 3.1 and 3.3, p4-6).
- Karman vortex street wake: 2D Navier-Stokes, 920 cases, Re 33 to 333, split 70/15/15 (Sec. 3.2 and 3.3, p5-6).
- Classical solver: finite elements (Taylor-Hood P2/P1, DOLFINx). The FE solution is also the reference (Sec. 3, p3).
- Hardware: the solver on a dual-socket AMD EPYC 9534 node (16 MPI ranks for the film, 4 for the wake), and training and inference on one NVIDIA RTX PRO 6000 GPU (Sec. 6.3, p13).
- Cost unit: wall-clock time. No energy.

## Claims we may use

- Break-even: C_FEM = Q t_FEM and C_surr = N_train t_FEM + t_train + Q t_infer cross at Q* = (N_train t_FEM + t_train)/(t_FEM - t_infer). When t_infer << t_FEM, Q* is about N_train + t_train/t_FEM (Eq. 26-27, Sec. 5.4, p11).
- Tuning is not counted: "The search that selected each configuration is not charged." The offline cost "prices the reproduction of the final pipeline, not its development" (Sec. 5.4, p11).
- The solver runs on the number of cores it would use in production, so "the reference is not artificially slow". The authors say S "compares deployments rather than devices", because the two sides use different hardware (Sec. 5.4, p11).
- Table 4 (p14): best film model, t_FEM 11.3 h, t_train 0.43 h, t_infer 0.91 s, S about 4.4x10^4, Q* about 70. Best wake models, t_FEM 0.77 h, t_train 1.59 h and 1.69 h, t_infer 0.66 s and 0.60 s, S 4.2x10^3 and 4.7x10^3, Q* about 646.
- The CMP solver time includes writing the fields to disk. The compute time alone is 9.2 h on 16 cores and 3.1 h on 128 cores, which would lower S to about 1.2x10^4 (Table 4 note, p14).
- Offline cost: 789 h for the film and 498 h for the wake. Training compute equals 0.04 solver queries (film) and 2.1 to 2.2 queries (wake) (Sec. 6.3, p13).
- "The break-even is set by the training simulations, not by the training compute" (Highlights, p1).
- Accuracy is not matched against a coarser classical solver. The surrogate error is measured against the full FE reference, whose discretization error "we have not assessed" (Sec. 8, p18).
- Seeds: results for the learned models are the mean over three seeds, with the standard deviation (Sec. 4.3, p8; Sec. 5, p11). Compute is not made equal across models, and the tuning effort was not equal (Sec. 4.3, p8).
- Failed attempts are reported but not counted: a field DeepONet that predicts step by step "never stabilised", and an FNO that predicts step by step could not be made to work "at practical training cost" (Sec. 8, p18).
- A first test with smaller training sets suggests that accuracy stops improving well before the full training-set size. The authors call this "a direction rather than a result" (Sec. 8, p18).

## Relevance to this project

- GC2 (parametric break-even): a peer-reviewed runtime break-even for surrogates trained on data. They are not trained on physics, accuracy is not matched, the hardware differs and there is no energy. Our reading: it does not close GC2.
- GC4 (tuning and failures charged): the paper states that tuning cost and failed attempts are left out. This supports our plan to count them.
- NC3 (checked predictor): the closed-form limit Q* ≈ N_train + t_train/t_FEM is an estimate that matches the reported values (70 and 646). Our reading: the paper does not test it as a predictor before training.
- Our reading: when the training data come from the classical solver, break-even can never be below N_train. A physics-trained PINN has no N_train term, so its break-even is set by training cost instead. This is one way our study differs.

## Check status and gaps

- Corrections to the earlier note: the version read is v2 (24 Sep 2026), the local file path now follows the note name, and Crossref gives volume 102 and article 103075. We added that accuracy is not matched against a coarser FE solver.
- Our reading of the training-set sizes (70 film cases, and about 644 wake cases from 70% of 920) explains Q*, but this is our arithmetic. The paper does not state it next to Table 4.
- We did not read the journal version. Check that its numbers match before citing.
