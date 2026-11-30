# Gap analysis

**Written:** 2026-11-30, with AI assistance (Claude Code). A team member still needs to check it.
**Evidence base:** 59 papers in the [evidence table](evidence-table.csv), 56 read in full and 3 from the abstract only, found through two documented searches ([search records](../reviews/README.md)). Each claim below points to a paper ID (P01 to P59) and its note in `references/`, where the page, section, or table is recorded.
**Status of the study:** no run exists. Nothing here is our measurement.

"Not found" below always means not found in these two searches and this corpus. It does not mean no such study exists. Scopus and Web of Science were not searched.

## 1. Summary

The break-even formula, decision rules for choosing a learned or a classical solver, and fair-comparison rules all exist already. What is missing is a measurement that puts them together for physics-trained models, in energy. Five gaps remain:

| ID | Gap | Closest earlier work | What it lacks |
|---|---|---|---|
| G1 | No energy measurement of both a neural PDE solver and a classical solver | Jediný 2025 [P20] estimates energy from chip power ratings; Yoo et al. 2026 [P22] meters only the neural side | Metered energy for both methods, over one boundary, at matched accuracy |
| G2 | No break-even for a physics-trained model under a full cost ledger | Li et al. 2026 [P13]: physics-only PINN, break-even after 108 designs by wall-clock | Matched accuracy, the same hardware, energy, seeds, tuning and failed runs charged |
| G3 | No break-even map for physics-trained models across problems, accuracy targets, and parameter dimension | Zhang et al. 2026 [P02]: break-even across six PDE families, but for data-trained models | The same for physics-trained models, plus accuracy targets and parameter dimension |
| G4 | No predictor of the break-even point that is checked against measurement | Huang et al. 2026 [P01] made an advance estimate and found it too low | A cheap pilot method, proposed and then checked against measured break-even points |
| G5 | No break-even for a physics-only warm start, in energy, against a strong solver | NOWS [P32]: runtime break-even of 14 to 434 solves, data plus physics training, no AMG baseline | Physics-only training, energy, an AMG-level baseline, and seeds |

## 2. What earlier work already provides (not gaps)

These are not open questions. Our report must cite them and must not present them as new.

- **The break-even formula.** Several papers write cost as setup plus N times per-query cost and solve for the crossing point: Huang et al. 2026, Eq. 1 [P01]; McGreivy and Hakim 2024, Methods 6.1.4, Eq. 1 [P10]; Winkler and Stoll 2026, Eqs. 26 and 27 [P03]; Zhang et al. 2026, Eq. 2 [P02]; Shapovalov 2026, Sec. 5 [P04].
- **Decision rules.** Huang et al. 2026 give rules for choosing a solver, including PINNs, which they rate as "Moderate or Low confidence" options (Sec. 6, rule iv) [P01]. Shapovalov 2026 says the preferred model is "the least costly complete workflow that meets the declared accuracy" with failures included (Sec. 8) [P04]. Zhang et al. 2026 prefer the classical solver below the break-even count (Fig. 1) [P02]. All of these use runtime, compute-hours, or solve counts. None uses energy.
- **Charging failures and tuning, in principle.** Shapovalov 2026 includes architecture searches and unsuccessful runs in setup cost (Sec. 5) [P04]. Huang et al. 2026 say a hyperparameter search multiplies training cost by the number of trials (Sec. 4.5) [P01]. These are recommendations; neither measures them for a PINN.
- **Fair-comparison rules.** Compare at equal accuracy or equal runtime, and against an efficient classical method (McGreivy and Hakim 2024, Sec. 2, p. 3) [P10]. In their audit, 60 of 76 papers (79%) that claimed to beat a standard method used a weak baseline (Sec. 2, Table 1) [P10].
- **Physics-only parametric training.** Training across a parameter range without solver data is established: Sun et al. 2020 [P16], Wang, Wang and Perdikaris 2021 [P15], Li et al. 2026 [P13], Sun et al. 2026 [P14]. A parametric PINN is not our contribution.
- **Neural warm starts and hybrid solvers.** These exist and some report runtime gains: NOWS [P32], PFEM [P33], FEVessel [P14], HINTS [P35], PINN-MG [P37].

## 3. The five gaps

### G1. Energy measured for both methods

**Established evidence.** No paper in the corpus measures energy for both a neural PDE solver and a classical solver.

- Jediný 2025 compares PINN and finite-difference energy, but estimates it as utilization times chip power rating (TDP) (p. 25), on a GPU against one CPU core [P20].
- Yoo et al. 2026 meter energy with hardware counters (Jetson module input, NVML), but only for neural-operator inference, with no classical solver [P22].
- Kapoor et al. 2025 use CodeCarbon estimates [P21]; Wilson et al. 2025 use Carbontracker estimates [P23]; Tandale and Stoffel 2024 model per-forward-pass energy with KerasSpiking [P24]. None meters a classical solver.
- Every PINN-against-classical comparison read in full uses runtime only: Grossmann et al. 2024 [P07], Chuang and Barba 2022 [P08], Markidis 2021 [P09], Li et al. 2026 [P13].

**Why it matters.** Estimates can be far off. One published carbon estimate was 88 times too high compared with the measured value (284 against 3.2 tCO2e) (Patterson et al. 2022) [P56]. Software power tools also differ: tools built on RAPL and NVML miss part of wall power, with a slope of about 1.17 to 1.18 against a wall meter, and CodeCarbon's CPU energy was about twice that of other RAPL tools (Jay et al. 2023) [P31].

**What our study adds.** Counter-measured energy for both methods, over one declared boundary, at matched accuracy ([methodology, Section 6](../methodology.md#6-measurement-protocol)).

### G2. Break-even for a physics-trained model under a full cost ledger

**Established evidence.**

- Li et al. 2026 report that a physics-only parametric PINN pays back its training "after approximately 108 design evaluations" by wall-clock time against COMSOL FEM, and after 24 by rental price (p. 17, Table II) [P13]. The PINN error is 8.12% (velocity) and 5.58% (temperature) against FEM as the reference (Table I), so accuracy is not matched. The PINN ran on a GPU and FEM on a 56-core CPU. No energy, no seeds.
- Zhang et al. 2026 match accuracy with the cheapest coarsened classical setting that reaches the learned model's error, on the same hardware (Eq. 2, p. 5) [P02]. Their models are trained on solver data, not physics-only, and the hyperparameter sweeps are not charged in the break-even (App. B, p. 15).
- Winkler and Stoll 2026 report break-even counts of about 70 and 646 queries (Table 4, p. 14) with training simulations charged, but the configuration search is not charged and accuracy is not matched [P03].
- Lazareva and Tarakanov 2026 report physics-only break-even counts of 3.5 to 58 instances with 4 seeds on the same hardware, but against retrained PINNs, not a classical solver (Table 8, p. 11) [P19].
- Several papers disclose failed or tuning runs without charging them: Chuang and Barba 2022 report a failed run of 64 hours on 8 A100 GPUs [P08]; Mishra and Molinaro 2022 report 360 configurations times 5 retrains [P50]; Wang et al. 2025 do not charge preliminary tuning runs or failed seeds [P41]; Kapoor et al. 2025 find tuning carbon is the largest term in their accounting [P21].

**What is missing.** A break-even for a physics-trained model that combines matched accuracy, a strong baseline, the same machine, energy, and seed spread, with tuning and failures charged. No physics-trained study in the corpus meets more than three of the seven conditions. The data-trained studies of Huang et al. [P01] and Zhang et al. [P02] meet four, and the non-neural online method of Khodak et al. [P34] meets five ([gap evidence](gap-evidence.md)).

**What our study adds.** Contribution C1 in the [research plan](../research-plan.md#3-contributions).

### G3. A break-even map for physics-trained models

**Established evidence.**

- For data-trained models, Zhang et al. 2026 report break-even points across six PDE families and several training budgets, from about 1,600 to over 1.6 million calls, and "INF" for some pairs (Tables 2 to 5) [P02].
- Huang et al. 2026 report break-even points that grow with resolution, from 5.6e3 to 6.2e4 at 64² to "never" at 512², for one PDE (2D Darcy) and an FNO (Table 8, p. 18) [P01].
- Huang and Stuart 2026 show neural operators are competitive at low to moderate accuracy and classical solvers win as the target tightens, but leave training cost out, so they give no break-even [P05].
- NOWS reports runtime break-even points across several problems and grid sizes for a warm start [P32].
- For physics-trained models against a classical solver, the only break-even found is Li et al. 2026, for one problem at one accuracy level [P13].

**What is missing.** How the break-even point of a physics-trained model moves across PDE types and accuracy targets. No study found varies parameter dimension.

**Why it matters.** PINN training is known to get harder with problem difficulty: on convection, Krishnapriyan et al. 2021 report the error rising from 1.08e-2 to 9.61e-1 as the convection coefficient goes from 10 to 40 [P38]. Training time per single solve ranged from 1.18 to 20.23 GPU-hours across benchmarks in Wang et al. 2025 (Table 7) [P41]. So one problem cannot stand for all.

**What our study adds.** Contribution C2.

### G4. A pilot predictor checked against measurement

**Established evidence.**

- Huang et al. 2026 made an advance, order-of-magnitude estimate of 1e3 to 1e4 queries (Sec. 4.4), then measured a higher value "because the estimate understated training cost" (Sec. 4.6) [P01]. Their Eq. 2 predicts N* for other training-set sizes, but only after one full training run.
- Zhang et al. 2026 fit small-budget runs to predict the best data allocation at larger budgets. They predict allocation, not the break-even point, and say the extrapolation is not validated (App. C, p. 16) [P02].
- Winkler and Stoll 2026 give a closed-form limit for the break-even count (Eq. 27), not tested as an advance prediction [P03].
- De Ryck et al. 2024 show that training steps to reach a tolerance grow with the condition number and with ln(1/ε) in a linear model [P43]. This suggests a cheap input for a predictor, but they do not check it for break-even.

**What is missing.** A predictor of N* from a short pilot, proposed before the full runs and then checked against the measured value.

**What our study adds.** Contribution C3, with the recipe and the agreement criterion fixed before the full trials ([methodology, Section 8](../methodology.md#8-pilot-predictor-test-c3)). The Huang et al. result shows the prediction may come out poor. That would still be a useful result.

### G5. A physics-only warm start, charged in an energy break-even

**Established evidence.**

- NOWS charges data generation and training in a runtime break-even: 188 solves for Poisson at 64×64, falling to 14 at 512×512, and 434 for Darcy (Sec. S2.3, Tables S3 and S4) [P32]. Training uses data plus physics. Baselines are CG with Jacobi, SSOR, incomplete Cholesky, or ILU; no AMG. No energy, no seeds, hardware not stated. The note records a conflict between Table S3 and the text.
- PFEM trains physics-only and reports iteration ratios of 6.24 to 9.18 at a tolerance of 1e-3, with no break-even and training cost given only per epoch [P33].
- FEVessel's 9.2 times warm-start gain is against plain AMG iterations; against AMG-preconditioned CG the gain is 1.55 times. Training takes 29.4 hours and is not charged in a break-even [P14].
- HINTS is slower than default HYPRE AMG below about 0.5 million unknowns, and its offline cost (82 minutes of data plus 160 minutes of training in 3D) is not charged [P35].
- Khodak et al. 2026 charge the learning cost of an online preconditioner choice and break even "around a thousand timesteps" against IC(0) and AMG, with ten trials. It is not a neural model [P34].

**What is missing.** A warm start trained from physics only, charged in a break-even, in energy, against an AMG-level solver, with seeds.

**What our study adds.** Contribution C4 ([methodology, Section 9](../methodology.md#9-warm-start-c4)).

## 4. How the earlier claims were resolved

The first search (2026-11-23) tested claims GC1 to GC5; the second (2026-11-30) tested NC1 to NC5. This table shows where each one went.

| Earlier claim | Outcome after full-text reading | Now part of |
|---|---|---|
| GC1 No metered-energy PINN against classical comparison | Holds only with the word "metered": Jediný 2025 estimates energy [P20] | G1 |
| GC2 No break-even for a parametric PINN | Broad form false: Li et al. 2026 report one [P13]. Narrow form holds | G2 |
| GC3 Energy and runtime break-even never separate | Broad form false: Jediný 2025 gives both, over grid size, from estimates [P20]. Narrow form holds | G1, G2 |
| GC4 Tuning and failures not charged | Holds; strengthened by P08, P21, P41, P50 | G2 |
| GC5 No PINN break-even at two or more accuracy targets | Holds | G3 |
| NC1 No full protocol for a PINN | Holds; no physics-trained study meets more than three of seven conditions | G2 |
| NC2, NC2b No break-even map; no parameter-dimension study | Holds for physics-trained models; partly met for data-trained models [P02] | G3 |
| NC3 No checked predictor | Partly met [P01], [P02] | G4 |
| NC4 No decision procedure with energy | Partly met: rules exist without energy [P01], [P02], [P04] | Not a gap on its own; covered by G1 and G2 |
| NC5 No warm-start break-even with training charged | Worded broadly, false: NOWS reports one [P32]. Narrow form holds | G5 |

## 5. Facts that shape the design

These are not gaps, but they set rules for the [methodology](../methodology.md).

- **Baseline choice.** In McGreivy and Hakim's supplement, a direct LU solve beat multigrid-preconditioned CG on small 2D Poisson grids [P10]. So the baseline check includes a direct solver, not only AMG.
- **GPU counters.** NVML readings were within about ±5% per card, but on A100 and H100 the sensor sampled only 25% of runtime; their measurement practice cut the error from 39.27% to 4.89% (Yang et al. 2024) [P27].
- **CPU counters.** RAPL was 1.7% to 4.3% from plug power, needed about 2 minutes of warm-up, and its counter wraps about every 52 minutes (Khan et al. 2018) [P28]. On shared nodes RAPL counts other jobs too (Henderson et al. 2020) [P26].
- **Measurement window.** MLPerf Power uses a full-system boundary and a minimum 60-second window (Tschand et al. 2025) [P29]. Chung et al. 2025 measure the GPU only [P30]. Our reading: a GPU-only boundary would leave out the CPU work of a classical solver and so favour the PINN.
- **Carbon.** Carbon is energy times a stated grid factor, not a measurement on its own (Dodge et al. 2022) [P58].
- **PINN training.** In FP32, PyTorch L-BFGS can stop early; FP64 cost 1.1 to 1.3 times more per iteration on an H100 (Xu et al. 2025) [P48]. Small networks of 2 to 3 layers reached errors of 1e-5 to 1e-7 with quasi-Newton optimizers (Urbán et al. 2025) [P46]. The [training pipeline plan](../training-pipeline.md) uses these.

## 6. Limits

- One AI reader extracted all records. A team member should check the deciding passages (P01, P02, P13, P20, P32, and P14).
- Three papers are abstract-only: Sacchetti 2026 [P11], Wang et al. 2026 ePPINNs [P17], and Wang, Chen and Du 2024 [P36]. Their claims are not used to decide a gap.
- Several deciding papers are preprints (P01, P02, P04, P05, P13, P14, P19). Recheck them for published versions before submission.
- Some published versions were not read; the notes say which version was read.
- Two SSRN papers could not be read at all (see the [2026-11-30 search record](../reviews/2026-11-30-novelty-review/results.md)). One, on choosing a neural PDE solver with a decision tree, could bear on decision rules.

[P01]: ../../references/huang-2026-solver-review.md
[P02]: ../../references/zhang-2026-breakeven-complexity.md
[P03]: ../../references/winkler-stoll-2026-flow-surrogates.md
[P04]: ../../references/shapovalov-2026-selecting-pinns-operators.md
[P05]: ../../references/huang-stuart-2026-cost-accuracy.md
[P07]: ../../references/grossmann-2024-pinn-vs-fem.md
[P08]: ../../references/chuang-barba-2022-pinn-pitfalls.md
[P09]: ../../references/markidis-2021-pinn-linear-solvers.md
[P10]: ../../references/mcgreivy-hakim-2024-weak-baselines.md
[P11]: ../../references/sacchetti-2026-pielm-vs-fem.md
[P13]: ../../references/li-2026-parametric-pinn-microfluidic.md
[P14]: ../../references/sun-2026-fevessel.md
[P15]: ../../references/wang-wang-perdikaris-2021-pi-deeponet.md
[P16]: ../../references/sun-2020-surrogate-no-data.md
[P17]: ../../references/wang-2026-eppinns-heat-flow.md
[P19]: ../../references/lazareva-2026-loss-conditional-pinn.md
[P20]: ../../references/jediny-2025-pinn-fdm-plasma-thesis.md
[P21]: ../../references/kapoor-2025-ecol2.md
[P22]: ../../references/yoo-2026-energy-inference.md
[P23]: ../../references/wilson-2025-carbon-forecasting.md
[P24]: ../../references/tandale-2024-spiking-fem.md
[P26]: ../../references/henderson-2020-energy-reporting.md
[P27]: ../../references/yang-2024-nvml-power-sensor.md
[P28]: ../../references/khan-2018-rapl-in-action.md
[P29]: ../../references/mlperf-power-2024.md
[P30]: ../../references/chung-2025-ml-energy-benchmark.md
[P31]: ../../references/jay-2023-software-power-meters.md
[P32]: ../../references/eshaghi-2026-nows-warm-start.md
[P33]: ../../references/wang-2026-pretrain-fem.md
[P34]: ../../references/khodak-2026-online-preconditioners.md
[P35]: ../../references/zhang-2024-hints-relaxation.md
[P36]: ../../references/wang-2024-label-free-hints.md
[P37]: ../../references/dong-2026-pinn-multigrid.md
[P38]: ../../references/krishnapriyan-2021-failure-modes.md
[P41]: ../../references/wang-2025-pinn-gradient-alignment.md
[P43]: ../../references/deryck-2024-operator-preconditioning.md
[P46]: ../../references/urban-2025-optimization.md
[P48]: ../../references/xu-2025-fp64.md
[P50]: ../../references/mishra-molinaro-2022-generalization.md
[P56]: ../../references/patterson-2022-carbon-plateau.md
[P58]: ../../references/dodge-2022-carbon-cloud.md
