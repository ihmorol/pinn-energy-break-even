# Kapoor et al. (2025): EcoL2 metric for neural PDE solvers

## Source

- Title: Beyond Accuracy: EcoL2 Metric for Sustainable Neural PDE Solvers
- Authors: Taniya Kapoor, Abhishek Chandra, Anastasios Stamou, Stephen J Roberts
- Year and publication or preprint version: 2025 preprint, arXiv:2505.12556v1 [cs.LG], 18 May 2025, marked "Preprint. Under review." A Crossref title search on 2026-11-30 found no published version.
- DOI or source URL: https://arxiv.org/abs/2505.12556
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full text (main text and supplementary sections A to I). No team member has read it yet.
- Access: full text (arXiv PDF, 32 pages)
- Local file: `downloads/kapoor-2025-ecol2/kapoor-2025-ecol2.pdf`, SHA-256 f868de2fd519b7c0b25d0c12264885d10a0cfa5e1231ccc0ad2c82360c31b7a0

## Question and setting

The paper counts the carbon of a neural PDE solver over its whole life of use and proposes one score, EcoL2, that combines relative L2 error with total carbon. It tests PINN, PINNsFormer and SPINN on advection, reaction and wave equations (with exact solutions), and DeepONet, FNO and CNO on KdV and Kuramoto-Sivashinsky (KS) data from a SciPy solver. No classical solver is run as a competitor. Carbon is estimated with CodeCarbon.

## Claims we may use

- Carbon over the whole life is split into embodied carbon (making the data), development carbon (hyperparameter tuning), operational carbon (final training) and inference carbon: C = Ce + Cd + Co + Ci (Eq. 1, Section 2, p3).
- EcoL2 = (1 − e^(log_α R)) / (1 + β(Ce + Cd + Co + Ci · n_infer)), where R is the relative L2 error and n_infer is the number of inferences (Eq. 2, Section 3, p3). It is defined only for R < 0.1 (Definition 1, p4).
- Carbon method: CodeCarbon, which estimates C = P × t × I, that is power times run time times the regional carbon intensity (Section 3, "Measuring carbon", p5). The paper does not say which parts of the machine CodeCarbon covered, or whether power came from counters or default values.
- Tuning is counted: three residual weights times four model setups for each method and PDE (Section 4.2, p6). Cd is the largest part of total carbon for every PINN-family run (p6).
- Table 1 (p6), α = β = 100. Advection: PINNs R = 4.78e-4, C = 1.44e-2 kgCO2, EcoL2 0.332. PINNsFormer R = 4.25e-4, Cd = 3.27e-1, C = 3.54e-1, EcoL2 0.022. SPINN R = 4.01e-4, C = 6.97e-2, EcoL2 0.103. KdV FNO: Ce 3.81e-4, Cd 8.43e-4, Co 8.88e-5, Ci 3.21e-6, C 1.31e-3, EcoL2 0.581.
- Hardware study: FNO on KdV, run five times on each of three machines (M#1 to M#3), gives different Ce, Co and Ci (Fig. 5, Section 4.3, p7). The region study uses CodeCarbon's OfflineEmissionsTracker with a country code. So the six countries are simulated by changing the carbon intensity, not by running there (SM I, p31; Table 15: Switzerland 34.84, South Africa 707.69).
- Machines: M#1 i7 CPU + RTX 3080 (neural operators); M#4 Ryzen 5 5600X + RTX 3060 Ti (all PINN-family runs); M#2 i7-8700K + GTX 1080 Ti; M#3 i5-8350U, CPU only (SM C, p15-16).
- Repeats: only the hardware and region studies were repeated five times (SM C, p16). Table 1 does not give a seed count.
- Limits stated by the authors: the carbon of reused datasets, or datasets stored in the cloud, is often unknown, and shared data make it hard to assign development carbon (Section 6, p9-10).

## Relevance to this project

- GC1 (metered energy): the paper does not disprove this gap. It compares no classical solver at matched accuracy, and its carbon is a CodeCarbon estimate, not a measured energy reading. The only classical-solver cost is the SciPy data generation, counted as Ce for the operator models (Table 1; SM G.1).
- GC4 (tuning and failures charged): the paper supports that tuning cost matters. It counts tuning (Cd) and finds it is the largest part, which supports our rule to count tuning. It does not count failed runs or seeds.
- GC2 and NC3 (parametric break-even, checked predictor): the n_infer term gives a running total of cost with the same form as our E(N) = S + N e, but there is no break-even and no classical side. Our reading: EcoL2 is one number, so it cannot give a break-even count.
- Our reading: this paper is the main earlier example of counting data, tuning, training and inference separately in neural PDE work. Our study can cite it for that split.

## Check status and gaps

- Checked: the carbon tool, the life-cycle terms, the score, the Table 1 values, the machines and the repeat counts.
- Correction to the earlier note: the earlier note had abstract access only, and this pass read the full text. The emissions are estimated by a tool (CodeCarbon), not measured, which the earlier note had left open.
- The paper disagrees with itself in one place. In Table 1, for reaction with PINNsFormer, it prints C = 2.10e-2, but Cd 2.01e-1 + Co 9.21e-3 gives about 2.10e-1, and the printed EcoL2 of 0.027 matches 2.10e-1. Our reading: C has a typo.
- Not clear: which n_infer was used in Table 1. The pseudo-code sets n_infer = 1 (SM D, Fig. 11, p19), while SM G (p26) talks about deployment carbon "per 100 inferences".
- Not read in detail: the tuning tables for each setup (SM Tables 3 to 11), beyond their totals.
