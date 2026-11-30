# Kapoor et al. (2025): EcoL2 metric for neural PDE solvers

## Source

- Title: Beyond Accuracy: EcoL2 Metric for Sustainable Neural PDE Solvers
- Authors: Taniya Kapoor, Abhishek Chandra, Anastasios Stamou, Stephen J Roberts
- Year and publication or preprint version: 2025 preprint, arXiv:2505.12556v1 [cs.LG], 18 May 2025, marked "Preprint. Under review." Crossref title search on 2026-11-30 found no published version.
- DOI or source URL: https://arxiv.org/abs/2505.12556
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read (main text and supplementary sections A to I). Not yet read by a human member.
- Access: full text (arXiv PDF, 32 pages)
- Local file: `downloads/kapoor-2025-ecol2/kapoor-2025-ecol2.pdf`, SHA-256 f868de2fd519b7c0b25d0c12264885d10a0cfa5e1231ccc0ad2c82360c31b7a0

## Question and setting

Proposes a lifecycle carbon account for neural PDE solvers and a single score, EcoL2, that combines relative L2 error with total carbon. Tested with PINN, PINNsFormer and SPINN on advection, reaction and wave equations (analytic solutions), and with DeepONet, FNO and CNO on KdV and Kuramoto-Sivashinsky (KS) data from a SciPy solver. No classical solver is run as a competitor. Carbon is estimated with CodeCarbon.

## Claims we may use

- Lifecycle carbon is split into embodied (data generation), developmental (hyperparameter tuning), operational (final training) and inference carbon: C = Ce + Cd + Co + Ci (Eq. 1, Section 2, p3).
- EcoL2 = (1 − e^(log_α R)) / (1 + β(Ce + Cd + Co + Ci · n_infer)), with R the relative L2 error and n_infer the number of inferences (Eq. 2, Section 3, p3). Defined only for R < 0.1 (Definition 1, p4).
- Carbon method: CodeCarbon, which estimates C = P × t × I, power times runtime times regional carbon intensity (Section 3, "Measuring carbon", p5). The paper does not state which components CodeCarbon covered or whether power came from counters or defaults.
- Tuning counted: three residual weights times four model configurations per method and PDE (Section 4.2, p6). Cd is the largest term in total carbon for all PINN-family runs (p6).
- Table 1 (p6), α = β = 100. Advection: PINNs R = 4.78e-4, C = 1.44e-2 kgCO2, EcoL2 0.332; PINNsFormer R = 4.25e-4, Cd = 3.27e-1, C = 3.54e-1, EcoL2 0.022; SPINN R = 4.01e-4, C = 6.97e-2, EcoL2 0.103. KdV FNO: Ce 3.81e-4, Cd 8.43e-4, Co 8.88e-5, Ci 3.21e-6, C 1.31e-3, EcoL2 0.581.
- Hardware study: FNO on KdV run five times on each of three machines (M#1 to M#3) gives different Ce, Co, Ci (Fig. 5, Section 4.3, p7). Region study uses CodeCarbon's OfflineEmissionsTracker with a country code, so the six countries are simulated by changing carbon intensity, not by running there (SM I, p31; Table 15: Switzerland 34.84, South Africa 707.69).
- Machines: M#1 i7 CPU + RTX 3080 (neural operators); M#4 Ryzen 5 5600X + RTX 3060 Ti (all PINN-family runs); M#2 i7-8700K + GTX 1080 Ti; M#3 i5-8350U, CPU only (SM C, p15-16).
- Repeats: only the hardware and region ablations were repeated five times (SM C, p16). Table 1 does not state a seed count.
- Author limitations: carbon of reused or cloud-stored datasets is often unknown, and shared data makes attribution of developmental carbon hard (Section 6, p9-10).

## Relevance to this project

- GC1: does not falsify it. No classical solver is compared at matched accuracy, and the carbon is a CodeCarbon estimate, not a metered energy reading. The only classical-solver cost is the SciPy data generation charged as Ce for the operator models (Table 1; SM G.1).
- GC4: supports that tuning cost matters. The paper charges tuning (Cd) and finds it dominant, which is evidence for our rule to charge tuning. It does not charge failed runs or seeds.
- GC2 and NC3: the n_infer term gives a cumulative cost form of the same shape as our E(N) = S + N e, but no break-even and no classical side. Our reading: EcoL2 is a single scalar, so it cannot give a break-even count.
- Our reading: the paper is the main prior for "account for data, tuning, training and inference separately" in neural PDE work, and our study can cite it for the lifecycle split.

## Check status and gaps

- Confirmed: carbon tool, lifecycle terms, metric, Table 1 values, machines, repeat counts.
- Correction to the earlier note: access was abstract-level; this pass read the full text. The emissions are tool-estimated (CodeCarbon), not metered, which the earlier note left open.
- Internal inconsistency: Table 1, reaction, PINNsFormer prints C = 2.10e-2, but Cd 2.01e-1 + Co 9.21e-3 gives about 2.10e-1, and the printed EcoL2 0.027 matches 2.10e-1. Our reading: a typo in C.
- Uncertain: what n_infer was used in Table 1. The pseudo-code sets n_infer = 1 (SM D, Fig. 11, p19), while SM G (p26) speaks of deployment carbon "per 100 inferences".
- Not read in detail: per-configuration tuning tables (SM Tables 3 to 11) beyond their totals.
