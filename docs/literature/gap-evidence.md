# Gap evidence matrix

**Written:** 2026-11-30, with AI assistance. A team member still needs to check it.
**Companion to:** the [gap analysis](gap-analysis.md). That file explains the gaps; this one shows, study by study, which conditions each closest study meets. Every cell comes from the paper note and the [evidence table](evidence-table.csv), where the page or section is recorded.

Nothing here is our measurement.

## 1. The full-protocol conditions (gap G2)

A study would close gap G2 if it met all seven conditions:

1. **Physics-trained:** the neural model is trained from the PDE, without solutions from a classical solver.
2. **Classical comparator:** the break-even or cost is against a classical solver.
3. **Matched accuracy:** the classical solver is run at the same accuracy as the neural model (error-matched), or both meet a stated target.
4. **Energy for both:** energy measured with counters or a meter, for both methods.
5. **Tuning or failures charged:** the tuning search or failed runs are included in the setup cost.
6. **Seeds:** more than one training seed or trial, with the spread reported.
7. **Break-even:** a break-even count is reported.

"Yes" means the condition is met. "Partial" means part of it is met, as explained. "No" means it is not met or not reported after reading the full text.

| Study | 1 Physics | 2 Classical | 3 Matched | 4 Energy | 5 Tuning or failures | 6 Seeds | 7 Break-even | Met |
|---|---|---|---|---|---|---|---|---|
| [P13] Li et al. 2026 (preprint) | Yes | Yes (COMSOL FEM) | No: FEM is the reference; PINN error 5.58% to 8.12% | No: runtime and rental price | No: 6 ablation runs not charged | No: one run | Yes: 108 designs (wall-clock) | 3 |
| [P20] Jediný 2025 (thesis) | Yes | Yes (finite differences) | No: compared with FDM output, no common reference | No: estimated from TDP | No: 15 sweep runs and failed runs not charged | No: one run per setting | Yes: N = 1303 (energy), over grid size, extrapolated | 3 |
| [P19] Lazareva and Tarakanov 2026 (preprint) | Yes | No: against retrained PINNs | No | No | Partial: failed seeds reported, not charged | Yes: 4 seeds | Yes: 3.5 to 58 instances | 3 |
| [P33] PFEM, Wang et al. 2026 | Yes | Yes (CG, PCG) | Yes: same solver tolerance | No | No | No | No: iteration ratios only | 3 |
| [P14] Sun et al. 2026 FEVessel (preprint) | Yes | Yes (AMG-preconditioned CG) | Partial: same tolerance for warm start only | No | No | No: one training run | No | 2 to 3 |
| [P07] Grossmann et al. 2024 | Yes | Yes (FEM with CG, Newton, GMRES) | Partial: time against error curves, no target | No | No | Partial: timing averaged over 10 runs, no seeds | No: single solves | 2 to 4 |
| [P08] Chuang and Barba 2022 | Yes | Yes (PetIBM finite differences) | Yes: PINN matched to a 16×16 grid | No | No: a failed 64-hour run reported, not charged | No | No: single solves | 3 |
| [P09] Markidis 2021 | Yes | Yes (PETSc CG) | No: the author says not compared at the same accuracy | No | No | Partial: 5 timing repeats | No | 2 |
| [P01] Huang et al. 2026 (preprint) | No: data-trained FNO | Yes (AMG-preconditioned CG) | Yes: coarsest grid at or below the FNO error | No | No: no search run | Yes: 3 seeds | Yes: at least 3.1e4 below 1% error | 4 |
| [P02] Zhang et al. 2026 (preprint) | No: data-trained | Yes (GPU solvers, coarsened) | Yes: error-matched, same hardware | No | No: sweeps excluded (App. B) | Yes: 3 seeds | Yes: about 1,600 to over 1.6 million | 4 |
| [P03] Winkler and Stoll 2026 | No: data-trained | Yes (FE solver) | No | No | No: configuration search not charged | Yes: 3 seeds | Yes: about 70 and 646 | 3 |
| [P32] NOWS, Eshaghi et al. 2026 | No: data plus physics | Yes (CG with Jacobi to ILU) | Yes: same tolerance | No | No: search cost not reported | No | Yes: 14 to 434 solves | 3 |
| [P34] Khodak et al. 2026 | No: online bandit, not neural | Yes (IC(0), AMG) | Yes: same convergence rule | No | Yes: failed solves charged | Yes: 10 trials | Yes: about a thousand timesteps | 5 |
| [P22] Yoo et al. 2026 (preprint) | No: data-trained operator | No | Not applicable | Partial: counters, neural side only | Not applicable | Partial: 3 to 4 blocks | No: build-cost payback only | 1 to 2 |

**Reading the matrix.** No study meets all seven. No physics-trained study meets more than three. Condition 4 (energy for both) is met by none.

## 2. Breadth of the closest break-even studies (gap G3)

| Study | Physics-trained | Problems | Accuracy levels | Parameter dimension varied |
|---|---|---|---|---|
| [P13] Li et al. 2026 | Yes | 1 | 1 | No (4 geometry inputs, fixed) |
| [P20] Jediný 2025 | Yes | 1 | 0 (no target) | No |
| [P19] Lazareva and Tarakanov 2026 | Yes | 6 | 1 per family | No |
| [P02] Zhang et al. 2026 | No | 4 main (6 settings) | Set by 7 or 4 training budgets | No |
| [P01] Huang et al. 2026 | No | 1 (Darcy) plus 1 cost check | 5 error bands set by training size | No |
| [P32] NOWS | No | 5 | Several tolerances; break-even at one | No |

No physics-trained break-even study varies more than one of: problem (against a classical solver), accuracy target, and parameter dimension.

## 3. Predictors (gap G4)

| Study | What is predicted | From what | Checked against measurement? |
|---|---|---|---|
| [P01] Huang et al. 2026 | N* | An order-of-magnitude advance estimate (Sec. 4.4); then Eq. 2 from one full training run | Advance estimate: yes, and it was too low (Sec. 4.6). Eq. 2: needs a full run first |
| [P02] Zhang et al. 2026 | Best data allocation | Small-budget scaling fit | Trained and measured; authors say extrapolation is not validated (App. C) |
| [P03] Winkler and Stoll 2026 | Limit of Q* | Closed form, Eq. 27 | No |
| [P43] De Ryck et al. 2024 | Training steps to a tolerance | Condition number and ln(1/ε), linear model | Not for break-even |
| [P34] Khodak et al. 2026 | Benefit when timesteps are much larger than the number of options | Regret bound | Not as a predictor |

## 4. Warm starts (gap G5)

| Study | Training | Baseline | Training charged in a break-even | Energy | Seeds |
|---|---|---|---|---|---|
| [P32] NOWS | Data plus physics | CG with Jacobi, SSOR, IC, ILU; no AMG | Yes, runtime: 14 to 434 solves | No | No |
| [P33] PFEM | Physics only | CG, PCG (preconditioner not stated) | No | No | No |
| [P14] FEVessel | Physics only | Plain AMG and AMG-preconditioned CG; 9.2× against plain AMG, 1.55× against AMG-PCG | No | No | No |
| [P35] HINTS | Data | Relaxation and default HYPRE AMG; slower than AMG below about 0.5 million unknowns | No | No | No |
| [P37] PINN-MG | Physics, trained in each solve | Gauss-Seidel, GMRES; no multigrid | Not applicable: no reuse | No | No |
| [P36] Label-free HINTS | Physics only | Abstract only | Not accessible | Not accessible | Not accessible |
| [P34] Khodak et al. 2026 (not neural) | Online | IC(0), AMG | Yes, runtime: about a thousand timesteps | No | 10 trials |

## 5. Energy methods in the corpus (gap G1)

| Study | Energy method | Classical solver measured the same way? |
|---|---|---|
| [P20] Jediný 2025 | Utilization × TDP, integrated (p. 25) | Yes, but also estimated, on different hardware |
| [P22] Yoo et al. 2026 | Counters: Jetson module input, NVML | No solver |
| [P21] Kapoor et al. 2025 | CodeCarbon estimate | No classical competitor |
| [P23] Wilson et al. 2025 | Carbontracker estimate | No solver |
| [P24] Tandale and Stoffel 2024 | KerasSpiking per-operation model | FEM compared on runtime only |
| [P57] Luccioni et al. 2024 | CodeCarbon for inference; training from logs | Not a PDE study |
| All PINN-against-classical studies read (P07, P08, P09, P13) | None: runtime only | Not applicable |

[P01]: ../../references/huang-2026-solver-review.md
[P02]: ../../references/zhang-2026-breakeven-complexity.md
[P03]: ../../references/winkler-stoll-2026-flow-surrogates.md
[P07]: ../../references/grossmann-2024-pinn-vs-fem.md
[P08]: ../../references/chuang-barba-2022-pinn-pitfalls.md
[P09]: ../../references/markidis-2021-pinn-linear-solvers.md
[P13]: ../../references/li-2026-parametric-pinn-microfluidic.md
[P14]: ../../references/sun-2026-fevessel.md
[P19]: ../../references/lazareva-2026-loss-conditional-pinn.md
[P20]: ../../references/jediny-2025-pinn-fdm-plasma-thesis.md
[P21]: ../../references/kapoor-2025-ecol2.md
[P22]: ../../references/yoo-2026-energy-inference.md
[P23]: ../../references/wilson-2025-carbon-forecasting.md
[P24]: ../../references/tandale-2024-spiking-fem.md
[P32]: ../../references/eshaghi-2026-nows-warm-start.md
[P33]: ../../references/wang-2026-pretrain-fem.md
[P34]: ../../references/khodak-2026-online-preconditioners.md
[P35]: ../../references/zhang-2024-hints-relaxation.md
[P36]: ../../references/wang-2024-label-free-hints.md
[P37]: ../../references/dong-2026-pinn-multigrid.md
[P43]: ../../references/deryck-2024-operator-preconditioning.md
[P57]: ../../references/luccioni-2024-power-hungry.md
