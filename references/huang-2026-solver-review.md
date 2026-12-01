# Huang et al. (2026): Classical, machine learning, and hybrid solvers for PDEs

## Source

- Title: Classical, Machine Learning, and Hybrid Solvers for Partial Differential Equations: An Evidence-Weighted Review and Decision Framework
- Authors: Yingchao Huang, Xin Wang, Shanshan Yao, Fanhua Zeng, Wei Peng (University of Alberta, Saskatchewan Polytechnic, University of Regina)
- Year and publication or preprint version: 2026 preprint, arXiv:2610.32911v1 [eess.SY], 23 Oct 2026. A Crossref title search on 2026-11-30 found no journal or conference version (the closest match was a different paper, Nooraiepour et al., Artificial Intelligence Review 2026).
- DOI or source URL: https://arxiv.org/abs/2610.32911 (https://doi.org/10.48550/arXiv.2610.32911)
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv PDF (main text and the electronic supplement in the same PDF). No team member has read it yet.
- Access: full text
- Local file: `downloads/huang-2026-solver-review/huang-2026-solver-review.pdf`, SHA-256 9462ae52b5e606d69ac690f571c333a5acc7d52a15595648f5a78606f12e0e2f

## Question and setting

The paper is a structured review that asks when a classical, learned or hybrid PDE solver is the right choice. It sorts the choice by how much data is available, how many queries are needed and whether results must be certified (p1, Sec. 1.3). It also includes the authors' own measured work:

- A formula for break-even, in units of classical solves (Sec. 4.5, p16).
- A measured break-even study: FNO against cell-centred finite volumes with conjugate gradients and smoothed-aggregation AMG (PyAMG 5.3, relative residual 10^-6) on thresholded parametric Darcy flow, -div(a grad u) = 1, a in {3, 12} (Sec. 4.6, p17; Supplement S10, p19).
- Hardware: the classical solver ran on one core of an Intel i7-12700K, and the FNO was trained and run on one NVIDIA RTX 3090 (p17; S10 p19). These are different devices.
- Resolutions from 64^2 to 512^2, N_tr in {100, 250, 500, 1000, 2000}, three seeds and 200 test instances (S10 p19).
- A repeat of a Green's function operator network (GON) study, with a cost check on one machine (Sec. 5.1, p21-22; Table S8).
- Cost unit: wall-clock time, turned into a number of classical solves. The paper measures no energy anywhere.

The models are trained on solver data. No PINN is trained or timed. PINNs appear only in a check of published papers and in the decision tables.

## Claims we may use

- Break-even formula: N* = (N_tr c_gen + C_train)/(c_cl - c_nn) = (gamma N_tr + tau)/(1 - 1/S) for S > 1, with gamma = c_gen/c_cl, tau = C_train/c_cl, S = c_cl/c_nn, and c_cl the cost of one classical solve "at the surrogate's accuracy". There is no break-even when S <= 1 (Eq. 1, Sec. 4.5, p16).
- C_train is defined as "the cost of training and tuning" (Sec. 4.5, p16). A hyperparameter search multiplies tau by the number of trials, so published break-even estimates are lower than the true value (consequence iv, p17).
- If C_train = E_eff N_tr c_nn, the formula becomes N*/N_tr = (gamma S + E_eff)/(S - 1) (Eq. 2, p16). Measured E_eff is 359 (64^2), 983 (128^2), 1185 (256^2) and 1310 (512^2). It changes by less than 1% across training-set sizes and seeds (S10 p20). The authors write that "one training run predicts N* for every training-set size through Equation (2)" (Sec. 4.6, p18).
- Matching accuracy: each FNO model is compared with the coarsest power-of-two grid whose error is no larger. Interpolating the classical cost to exactly the FNO error raises N* by at most 2.9 times, or 6.7 times at 512^2 with N_tr = 1000 (Sec. 4.6, p17; S10 p19).
- Measured N* (median of three seeds; Table 8, p18): at 64^2, 5.6x10^3 (N_tr 100), 1.4x10^4, 1.6x10^4, 3.1x10^4 and 6.2x10^4 (N_tr 2000). At 512^2, "never" for N_tr up to 500, then 9.2x10^5 and 1.8x10^6. FNO error goes from 4.7-6.0% (N_tr 100) to 0.44-0.60% (N_tr 2000). N* varies by less than 1% between seeds, except at N_tr = 100.
- Time per query: FNO 0.68 ms (64^2) to 9.5-9.7 ms (512^2). A classical solve on the full grid takes 8.9 ms (64^2) to 437 ms (512^2) (Table 8, p18).
- "no FNO model with an error below 1% breaks even before 3.1x10^4 queries with the coarsest-grid comparator, or 4.0x10^4 with the interpolated one" (Sec. 4.6, p18). Training is about 97% of the offline cost and making the data about 3% (p18).
- A rough estimate made before the runs gave break-even at 10^3 to 10^4 queries (Sec. 4.4, p15; Table S24, supp p26). The measured values are higher "because the estimate understated training cost" (Sec. 4.6, p18).
- With 10^3 samples, break-even rises from about 3x10^4 at 64^2 to 9x10^5 at 512^2. This is because the data sets the FNO error, so the matching classical grid stays coarse (Sec. 4.6, p18; finding F10, p6).
- Tuning: "No hyperparameter search was performed" (S10 p19). Failures: "all 60 trainings completed" (S10 p20). So this study has no tuning cost or failed-run cost to count.
- Limits stated by the authors: one 2D PDE, an FNO that was not tuned, and a classical solver on one CPU core against a model on a GPU (p18).
- GON repeat: the FEM solve takes 4.348 ms, the GON forward pass 2.816 ms, a full query from start to end 28.06 ms, and training 24,698 s (6.86 h). N* is about 1.61x10^7 when only the forward pass is counted, and there is no break-even when the full query is counted (Table S8, supp p9; Sec. 5.1, p22).
- Conjecture 1: if the surrogate error falls as N_tr^-alpha and the classical cost at matched accuracy grows as eps^-q, then N* is proportional to eps^(q - 1/alpha) at a fixed resolution. A tighter tolerance then favours learning only if alpha > p/d (Sec. 7, p27). The predicted exponents (-1.0 at 64^2, -0.6 at 128^2) match the measured -0.88 and -0.54. The authors say this "checks the decomposition of N* rather than providing an independent prediction" (S10 p21).
- Decision rule (ii): a recommendation for many queries "should state the query volume that justifies the offline stage, at least 3x10^4 for FNO errors below 1% in our measured Darcy study" (Sec. 6, p24-25). Rule (iv): PINN-style function learning is an option with Moderate or Low confidence for cases with little data, inverse problems, high dimensions or hard meshes. This holds only if reference error, boundary error, several seeds and a classical comparison are reported (p25).
- Table 13 (p26) and Figure 2 (p29) give the decision matrix and the flowchart. The first question is whether paired data exist, then whether the use is one-off or many-query, then whether certification is needed. Table 14 (p30) lists ten review questions, including "Is the break-even query volume N* given" and one on failed runs.
- Levels of evidence: P0 training loss, P1 error on data like the training data, P2 error under a matched shift, P3 a comparison at equal accuracy and matched cost against a tuned classical or ROM workflow, and P4 evidence at the level of a whole workflow (Sec. 4.8, p20).
- The check of Raissi et al. grades the claim about efficiency and replacing solvers as Weak, Not established (Table 12, p23). The review cites a controlled study in which PINNs did not beat FEM on time and accuracy together (p2; see [grossmann-2024-pinn-vs-fem.md](grossmann-2024-pinn-vs-fem.md)).
- The weak-baseline figure is 60 of 76 papers, about 79 percent (p2; see [mcgreivy-hakim-2024-weak-baselines.md](mcgreivy-hakim-2024-weak-baselines.md)).

## Relevance to this project

- GC2 and GC5 (parametric break-even, two or more accuracy targets): this is the closest measured break-even at matched accuracy with seeds, at several error levels (from N_tr 100 to 2000). But it is for an FNO trained on data, not a physics-trained model, and it covers run time only. Our reading: it does not close GC2 or GC5 for physics-trained models.
- GC1 and GC3 (metered energy, separate energy and runtime break-even): there is no energy at all. The two sides ran on different devices (one CPU core against a GPU), so the runtime N* cannot stand in for an energy N*.
- GC4 (tuning and failures charged): the formula counts tuning inside C_train and names the factor for the number of search trials, but the measured study had no search and no failures to count.
- NC3 (checked predictor): Eq. 2, with E_eff from one run, predicts N* for other training-set sizes, and the Sec. 4.4 estimate was checked against the measurement (it was about 3 to 30 times too low). Our reading: this is the closest earlier work to a checked break-even predictor. But it is for an operator trained on data, and it predicts across training-set sizes, not from a cheap pilot run before full training.
- NC4 (decision procedure with energy): the paper gives a decision matrix that includes PINNs, but it does not use energy.
- Our model E(N) = S + N e has the same form as Eq. 1 with S_C = 0. The paper's 3x10^4 Darcy value is a rough prior for our 2D steady-diffusion study, not a prediction.

## Check status and gaps

- Corrections to the earlier note: the full author names now come from the PDF, and the category is eess.SY. We added that no tuning was done, that all 60 trainings finished, and that the two sides used different devices.
- Checked against the full text: Eq. 1 and 2, Table 8, Table S20, Table S8 and the decision rules.
- The figures (Fig. 1, 2, S3) could not be read as text. In Supplement S4 to S8 we read only the parts about cost and seeds.
- This is a preprint that has not been peer-reviewed, and it was one month old when we checked it. Look again for a published version before the final citation.
