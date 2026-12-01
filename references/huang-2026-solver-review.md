# Huang et al. (2026): Classical, machine learning, and hybrid solvers for PDEs

## Source

- Title: Classical, Machine Learning, and Hybrid Solvers for Partial Differential Equations: An Evidence-Weighted Review and Decision Framework
- Authors: Yingchao Huang, Xin Wang, Shanshan Yao, Fanhua Zeng, Wei Peng (University of Alberta, Saskatchewan Polytechnic, University of Regina)
- Year and publication or preprint version: 2026 preprint, arXiv:2610.32911v1 [eess.SY], 23 Oct 2026. Crossref title search on 2026-11-30 found no journal or conference version (the closest hit was a different paper, Nooraiepour et al., Artificial Intelligence Review 2026).
- DOI or source URL: https://arxiv.org/abs/2610.32911 (https://doi.org/10.48550/arXiv.2610.32911)
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of the arXiv PDF (main text and the electronic supplement bundled in the same PDF). Not yet read by a human member.
- Access: full text
- Local file: `downloads/huang-2026-solver-review/huang-2026-solver-review.pdf`, SHA-256 9462ae52b5e606d69ac690f571c333a5acc7d52a15595648f5a78606f12e0e2f

## Question and setting

The paper is a structured narrative review that asks when a classical, learned or hybrid PDE solver is justified. It sorts the choice by data availability, query volume and certification needs (p1, Sec. 1.3). It adds its own measured work:

- An amortization law for break-even, in units of classical solves (Sec. 4.5, p16).
- A measured break-even study: FNO against cell-centred finite volumes with conjugate gradients and smoothed-aggregation AMG (PyAMG 5.3, relative residual 10^-6) on thresholded parametric Darcy flow, -div(a grad u) = 1, a in {3, 12} (Sec. 4.6, p17; Supplement S10, p19).
- Hardware: classical solver on one core of an Intel i7-12700K; FNO trained and run on one NVIDIA RTX 3090 (p17; S10 p19). Different devices.
- Resolutions 64^2 to 512^2, N_tr in {100, 250, 500, 1000, 2000}, three seeds, 200 test instances (S10 p19).
- A replication of a Green's function operator network (GON) with a same-machine cost check (Sec. 5.1, p21-22; Table S8).
- Cost unit: wall-clock time converted to classical solves. No energy is measured anywhere in the paper.

The models are trained on solver data. No PINN is trained or timed. PINNs enter only through a published-paper audit and the decision tables.

## Claims we may use

- Amortization law: N* = (N_tr c_gen + C_train)/(c_cl - c_nn) = (gamma N_tr + tau)/(1 - 1/S) for S > 1, with gamma = c_gen/c_cl, tau = C_train/c_cl, S = c_cl/c_nn, and c_cl the cost of one classical solve "at the surrogate's accuracy". No break-even when S <= 1 (Eq. 1, Sec. 4.5, p16).
- C_train is defined as "the cost of training and tuning" (Sec. 4.5, p16). A hyperparameter search multiplies tau by the number of trials, so published break-even estimates are lower bounds (consequence iv, p17).
- With C_train = E_eff N_tr c_nn, the law becomes N*/N_tr = (gamma S + E_eff)/(S - 1) (Eq. 2, p16). Measured E_eff is 359 (64^2), 983 (128^2), 1185 (256^2) and 1310 (512^2), varying by under 1% across training-set sizes and seeds (S10 p20). The authors state that "one training run predicts N* for every training-set size through Equation (2)" (Sec. 4.6, p18).
- Accuracy matching: for each FNO model the comparator is the coarsest power-of-two grid whose error is no larger. Interpolating the classical cost to exactly the FNO error raises N* by at most 2.9 times, or 6.7 times at 512^2 with N_tr = 1000 (Sec. 4.6, p17; S10 p19).
- Measured N* (median of three seeds; Table 8, p18): at 64^2, 5.6x10^3 (N_tr 100), 1.4x10^4, 1.6x10^4, 3.1x10^4, 6.2x10^4 (N_tr 2000). At 512^2, "never" for N_tr up to 500, then 9.2x10^5 and 1.8x10^6. FNO error ranges from 4.7-6.0% (N_tr 100) to 0.44-0.60% (N_tr 2000). Seed variation of N* is below 1% except at N_tr = 100.
- Per-query times: FNO 0.68 ms (64^2) to 9.5-9.7 ms (512^2); classical solve at the full grid 8.9 ms (64^2) to 437 ms (512^2) (Table 8, p18).
- "no FNO model with an error below 1% breaks even before 3.1x10^4 queries with the coarsest-grid comparator, or 4.0x10^4 with the interpolated one" (Sec. 4.6, p18). Training is about 97% of the offline cost and data generation about 3% (p18).
- An a priori order-of-magnitude estimate gave break-even of 10^3 to 10^4 queries (Sec. 4.4, p15; Table S24, supp p26). The measured values are higher "because the estimate understated training cost" (Sec. 4.6, p18).
- With 10^3 samples, break-even rises from about 3x10^4 at 64^2 to 9x10^5 at 512^2, because the FNO error is set by the data and the matched classical grid stays coarse (Sec. 4.6, p18; finding F10, p6).
- Tuning: "No hyperparameter search was performed" (S10 p19). Failures: "all 60 trainings completed" (S10 p20). So no tuning or failed-run cost exists to charge in this study.
- Stated limits: one 2D PDE, an untuned FNO, and a single-core classical solver against a GPU surrogate (p18).
- GON replication: FEM solve 4.348 ms, GON forward pass 2.816 ms, end-to-end query 28.06 ms, training 24,698 s (6.86 h). N* is about 1.61x10^7 for the forward pass alone and never end to end (Table S8, supp p9; Sec. 5.1, p22).
- Conjecture 1: if surrogate error falls as N_tr^-alpha and classical cost at matched accuracy grows as eps^-q, then N* is proportional to eps^(q - 1/alpha) at fixed resolution, so a tighter tolerance favours learning only if alpha > p/d (Sec. 7, p27). Predicted exponents (-1.0 at 64^2, -0.6 at 128^2) match measured -0.88 and -0.54. The authors say this "checks the decomposition of N* rather than providing an independent prediction" (S10 p21).
- Decision rule (ii): a many-query recommendation "should state the query volume that justifies the offline stage, at least 3x10^4 for FNO errors below 1% in our measured Darcy study" (Sec. 6, p24-25). Rule (iv): PINN-style function learning is a Moderate or Low confidence option for data-scarce, inverse, high-dimensional or mesh-difficult settings, conditional on reference error, boundary error, multiple seeds and a classical comparison (p25).
- Table 13 (p26) and Figure 2 (p29) give the decision matrix and flowchart. The first branch is paired data, then one-off against many-query use, then certification. Table 14 (p30) lists ten review questions, including "Is the break-even query volume N* given" and failed runs.
- Evidence ladder: P0 training loss, P1 in-distribution error, P2 shift-matched error, P3 equal-accuracy cost-matched comparison against a tuned classical or ROM workflow, P4 workflow-level evidence (Sec. 4.8, p20).
- The PINN audit of Raissi et al. grades the efficiency and solver-replacement claim Weak, Not established (Table 12, p23). The review cites a controlled study where PINNs did not beat FEM on combined time and accuracy (p2; see [grossmann-2024-pinn-vs-fem.md](grossmann-2024-pinn-vs-fem.md)).
- The weak-baseline audit figure is 60 of 76 papers, about 79 percent (p2; see [mcgreivy-hakim-2024-weak-baselines.md](mcgreivy-hakim-2024-weak-baselines.md)).

## Relevance to this project

- GC2, GC5: the closest measured break-even at matched accuracy with seeds, at several error levels (from N_tr 100 to 2000). It is for a data-trained FNO, not a physics-trained model, and in runtime only. Our reading: it does not close GC2 or GC5 for physics-trained models.
- GC1, GC3: no energy at all. The two sides run on different devices (single CPU core against GPU), so the runtime N* cannot stand in for an energy N*.
- GC4: the law charges tuning in C_train and names the search multiplier, but the measured study had no search and no failures to charge.
- NC3: Eq. 2 with E_eff from one run predicts N* for other training-set sizes, and the Sec. 4.4 estimate was checked against measurement (it was too low by about 3 to 30 times). Our reading: this is the nearest prior to a checked break-even predictor. It is for a data-trained operator and predicts across training-set sizes, not from a cheap pilot before full training.
- NC4: gives a decision matrix that covers PINNs, but it uses no energy.
- Our E(N) = S + N e model is the same structure as Eq. 1 with S_C = 0. The paper's 3x10^4 Darcy value is a prior, not a prediction, for our 2D steady-diffusion study.

## Check status and gaps

- Corrected from the earlier note: the full author names are now taken from the PDF, and the category is eess.SY. Added that no tuning was run, that all 60 trainings finished, and that the two sides used different devices.
- Confirmed from full text: Eq. 1 and 2, Table 8, Table S20, Table S8 and the decision rules.
- Figures (Fig. 1, 2, S3) were not readable as text. Supplement S4 to S8 was read only where it bears on cost and seeds.
- Unrefereed preprint, one month old at check date. Recheck for a published version before final citation.
