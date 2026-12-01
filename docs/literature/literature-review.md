# Literature review

**Written:** 2026-11-30, with AI assistance (Claude Code), from full-text reads of the corpus. A team member still needs to check it.
**Purpose:** to motivate the study in the [research plan](../research-plan.md) and to set out what earlier work already shows. The gaps that follow from it are in the [gap analysis](gap-analysis.md).
**Corpus:** 59 papers in the [evidence table](evidence-table.csv), 56 read in full and 3 from the abstract only. They come from two documented searches ([search records](../reviews/README.md)), which searched titles and abstracts in OpenAlex, Semantic Scholar, and arXiv and followed citations. Scopus and Web of Science were not searched. This is a narrative review of that corpus, not a systematic review.

Paper IDs (P01 to P59) link to the paper notes, which record the page, section, or table for each claim.

## 1. PINNs against classical solvers on a single solve

On a single forward problem, classical solvers are faster at the same accuracy in every full comparison we read.

- Grossmann et al. 2024 compare PINNs with the finite element method (FEM) on Poisson, Allen-Cahn, and Schrödinger problems. On 1D Poisson, PINN training was two to three orders of magnitude slower at similar error; on 2D Poisson, the FEM solve was one to three orders faster (Sec. 4.1 and 4.2). A trained PINN evaluated faster than FEM interpolation, but was less accurate [P07].
- Chuang and Barba 2022 needed about 32 hours of PINN training to match a 16×16 finite-difference run that took under 20 seconds (abstract). At an error of 1e-3, the classical run took under 1 second and the PINN over 8 hours (Sec. 3.3) [P08].
- Markidis 2021 reports 6,380 seconds of PINN training against 92.28 seconds for CG on a 128×128 Poisson grid, on the same CPU, but says the two were not compared at the same accuracy (Sec. 2.1 and 5) [P09].
- Reviews agree. Karniadakis et al. 2021 state that for forward, well-posed problems "the existing numerical grid-based solvers currently outperform PINNs" (p. 8) [P59]. Toscano et al. 2025 say that in 1D and 2D, FEM does better on both accuracy and speed (Sec. 8, p. 52) [P44].
- In the PINNacle benchmark, a plain PINN reached under 10% relative error on 10 of 22 tasks (Sec. 4.1) [P12].

These are single solves, timed on different hardware in most cases, and none measures energy. They do not answer the many-query question, where one trained model serves many new parameter values. They do show that the PINN starts far behind, so any break-even point depends on the per-query saving being large.

## 2. Fair comparison

McGreivy and Hakim 2024 reviewed papers that claim a machine-learning method beats a standard numerical method for fluid-related PDEs. Of 76, 60 (79%) used a weak baseline (Sec. 2, Table 1). They set two rules: compare at equal accuracy or equal runtime, and compare against an efficient numerical method (Sec. 2, p. 3). They left PINN papers out of the count because standard methods already outperform PINNs on forward problems (Methods 6.1.2) [P10]. In their supplement, a direct LU solve beat multigrid-preconditioned CG on small 2D Poisson grids [P10]. So the strongest baseline depends on problem size and has to be checked, not assumed.

Zhang et al. 2026 apply equal accuracy by running the classical solver at the cheapest coarsened setting that reaches the learned model's error, on the same hardware (Eq. 2, p. 5) [P02]. Huang et al. 2026 do the same with the coarsest grid at or below the FNO error (Sec. 4.6) [P01]. This "error-matched" baseline is the standard our methodology follows.

## 3. Break-even for many queries

The idea that a learned solver pays back its training after enough queries is written down in several places, in the same form: setup cost plus N times per-query cost ([gap analysis, Section 2](gap-analysis.md#2-what-earlier-work-already-provides-not-gaps)).

**Data-trained models.** Measured break-even points are large. Huang et al. 2026 find that no FNO with error below 1% breaks even before 3.1e4 queries on 2D Darcy flow, and that the break-even point grows with resolution until it is "never" at 512² (Table 8, p. 18) [P01]. Zhang et al. 2026 report break-even points from about 1,600 to over 1.6 million calls across six settings, and none for some pairs (Tables 2 to 5) [P02]. Winkler and Stoll 2026 report about 70 and 646 queries for two flow problems, without matched accuracy (Table 4) [P03]. Huang and Stuart 2026 find neural operators competitive at low to moderate accuracy and classical solvers ahead as the target tightens, with training left out of the count [P05]. De Hoop et al. 2022 study error against data and evaluation cost for neural operators, without a classical comparator [P06].

**Physics-trained models.** Parametric training from the PDE alone is well established (Sun et al. 2020 [P16]; Wang, Wang and Perdikaris 2021 [P15]). These papers report training times (3.5 hours in Sun et al. 2020, p. 13; 0.15 to 9.25 hours in Wang, Wang and Perdikaris 2021, Table 8) and fast queries, but no break-even point. Only one paper in the corpus reports a break-even point for a physics-trained model against a classical solver: Li et al. 2026, after about 108 design evaluations by wall-clock time (p. 17) [P13]. That comparison uses FEM as the accuracy reference rather than matching accuracy, runs the two methods on different hardware, and uses one training run. Lazareva and Tarakanov 2026 report break-even points of 3.5 to 58 instances for a physics-trained parametric model, but against retraining a PINN for each instance, not against a classical solver (Table 8) [P19].

**What is charged.** Most break-even studies charge the final training run and leave out the search that found it. Zhang et al. 2026 exclude parameter sweeps (App. B) [P02]; Winkler and Stoll 2026 state the configuration search is not charged (Sec. 5.4) [P03]; Li et al. 2026 do not charge six ablation runs [P13]. Failed runs are often reported but not costed: a 64-hour failed run on 8 GPUs in Chuang and Barba 2022 [P08], failed ReLU runs in Jediný 2025 [P20]. Shapovalov 2026 argues that setup cost should include searches, failed runs, and fallbacks, but gives only hypothetical numbers (Sec. 5) [P04].

## 4. Energy in neural PDE work

Energy is rarely measured in this field, and when it is, the classical side is missing or estimated.

- Jediný 2025 gives the only PINN-against-classical energy break-even found: N = 1303 points per dimension, from power-law fits to finite-difference runs at N = 100 to 300 (p. 38). Energy is utilization times chip power rating (TDP) (p. 25), on a GPU against one CPU core [P20]. The note records that the printed time break-even (N = 1253) does not follow from the printed fit, which gives about 1452, and that the 15 tuning runs (about 1,994 kJ) are not charged.
- Yoo et al. 2026 meter energy with hardware counters for neural-operator inference on three devices, but train nothing and run no solver [P22].
- Kapoor et al. 2025 use CodeCarbon estimates across data, training, and use for PINN-type and operator models; tuning is the largest term, and there is no classical competitor [P21]. Wilson et al. 2025 use Carbontracker estimates and find runtime does not track carbon [P23]. Tandale and Stoffel 2024 model per-forward-pass energy with KerasSpiking [P24].

The wider green-computing literature explains why estimates are not enough. Patterson et al. 2022 show one published estimate was 88 times too high against the measured value [P56]. Strubell et al. 2019 show the full research and development cost was far larger than the cost of training one final model (Table 4) [P53]. Schwartz et al. 2020 argue for reporting efficiency alongside accuracy [P54]. Luccioni et al. 2024 compute the number of inferences at which a model's deployment energy equals its training energy, which is the same idea in another field (Table 5) [P57]. Dodge et al. 2022 and Lacoste et al. 2019 show that carbon depends on the grid region and time, so it should be reported as energy times a stated factor [P58], [P55].

## 5. How to measure energy

Counter-based measurement works but has known limits, and the papers give concrete rules.

- **GPU (NVML):** readings within about ±5% per card, but on A100 and H100 the sensor sampled only about 25% of runtime. Repeating short kernels for longer windows and several trials cut the error from 39.27% to 4.89% (Yang et al. 2024) [P27].
- **CPU (RAPL):** 1.7% to 4.3% from plug power, with about 2 minutes of warm-up, and a counter that wraps about every 52 minutes (Khan et al. 2018) [P28]. On shared machines RAPL counts other jobs (Henderson et al. 2020) [P26].
- **Software tools:** tools built on RAPL and NVML miss part of wall power, with a slope of about 1.17 to 1.18 against a wall meter; CodeCarbon's CPU energy was about twice that of other RAPL tools. Their protocol fixes CPU frequency, turns off turbo and hyper-threading, and repeats each run 10 times (Jay et al. 2023) [P31].
- **Boundary and window:** MLPerf Power measures the full system over a window of at least 60 seconds (Tschand et al. 2025) [P29]. Chung et al. 2025 measure the GPU only [P30].

None of these papers tests a CPU sparse solver against a GPU-trained network. Applying their rules to that case is our design choice, recorded in the [methodology](../methodology.md#6-measurement-protocol).

## 6. What drives PINN training cost

Training cost is the largest and least predictable term in the PINN setup cost.

- **Failure modes.** On convection, the error rose from 1.08e-2 to 9.61e-1 as the convection coefficient went from 10 to 40 (Krishnapriyan et al. 2021) [P38]. Gradient imbalance (Wang et al. 2021) [P40] and kernel-based analysis (Wang et al. 2022) [P39] explain why training can stall or fail. Wang et al. 2021 report that their combined fix took 1,040 seconds against 200 seconds for a plain PINN, for about 64 times lower error (Table 3) [P40].
- **Optimizers and conditioning.** The loss is poorly conditioned because of the differential operator; Adam followed by L-BFGS works better than either alone (Rathore et al. 2024) [P42]. Steps to reach a tolerance grow with the condition number and with ln(1/ε) in a linear model (De Ryck et al. 2024) [P43]. Second-order SOAP training took 1.07 to 3.94 times longer than Adam per benchmark, with Adam runs of 1.18 to 20.23 GPU-hours (Wang et al. 2025, Table 7) [P41].
- **Precision and size.** In FP32, PyTorch L-BFGS can stop early on rounding noise; FP64 costs 1.1 to 1.3 times more per iteration on an H100 (Xu et al. 2025) [P48]. Small networks of 2 to 3 layers reached errors of 1e-5 to 1e-7 with quasi-Newton optimizers (Urbán et al. 2025) [P46].
- **Boundaries and sampling.** Exact boundary conditions through a distance function (Sukumar and Srivastava 2022) [P45] remove a loss term. Resampled or low-discrepancy points are enough for smooth problems (Wu et al. 2023) [P47].
- **Tuning.** Large searches are common and uncharged: 360 configurations times 5 retrains in Mishra and Molinaro 2022 [P50]; preliminary tuning runs in Wang et al. 2025 [P41]; recipe tuning in Wang et al. 2023 [P49].

These findings shape the [training pipeline plan](../training-pipeline.md). They also suggest that the break-even point should move with problem difficulty and accuracy target, which no paper measures for physics-trained models (gap G3).

## 7. Warm starts and hybrid solvers

A middle option is to use the network's output as the starting guess for a classical iterative solver, which then guarantees the accuracy.

- NOWS reports a runtime break-even, with data generation and training charged, of 188 solves for Poisson at 64×64, falling to 14 at 512×512, and 434 for Darcy (Sec. S2.3) [P32]. Its baselines are CG with simple preconditioners, not AMG, and it uses data as well as physics in training.
- PFEM trains from physics only and reports 6.24 to 9.18 times fewer iterations at a tolerance of 1e-3, without charging training [P33]. FEVessel reports a 9.2 times gain against plain AMG, but 1.55 times against AMG-preconditioned CG [P14]. HINTS is slower than default HYPRE AMG below about 0.5 million unknowns [P35]. PINN-MG trains inside each solve and compares with Gauss-Seidel and GMRES only [P37].
- Khodak et al. 2026, with a non-neural online method, show the protocol we want for this option: learning cost charged, failed solves charged, ten trials, strong baselines, and a break-even around a thousand timesteps [P34].

The gain of a warm start shrinks against a strong solver (FEVessel), and the only warm-start break-even found used data, weak baselines, and runtime only (NOWS). That is gap G5.

## 8. What the corpus supports, and what it does not

**Supported:**

- On single solves, classical solvers are faster at equal accuracy (Section 1).
- Measured break-even points for data-trained models are large and grow with accuracy and resolution (Section 3).
- Break-even formulas, decision rules, and fair-comparison rules exist (Sections 2 and 3).

**Not supported by the corpus:**

- Any measured energy comparison of both methods (Section 4).
- A physics-trained break-even point under a full cost ledger, or across problems and accuracy targets (Section 3).
- A checked way to predict the break-even point before full training (gap G4).
- A physics-only warm start charged in an energy break-even (Section 7).

These are the five gaps in the [gap analysis](gap-analysis.md).

## 9. Limits

- One AI reader extracted every record; a second reader has not checked them.
- Three papers are abstract-only (P11, P17, P36) and are not used for any conclusion here.
- Many of the closest papers are 2026 preprints. They are cited as preprints and need rechecking before submission.
- Some notes record conflicts inside a paper (for example Jediný 2025, NOWS, Wang et al. 2021). Those numbers should be checked on the page before they are quoted.

[P01]: ../../references/huang-2026-solver-review.md
[P02]: ../../references/zhang-2026-breakeven-complexity.md
[P03]: ../../references/winkler-stoll-2026-flow-surrogates.md
[P04]: ../../references/shapovalov-2026-selecting-pinns-operators.md
[P05]: ../../references/huang-stuart-2026-cost-accuracy.md
[P06]: ../../references/dehoop-2022-cost-accuracy.md
[P07]: ../../references/grossmann-2024-pinn-vs-fem.md
[P08]: ../../references/chuang-barba-2022-pinn-pitfalls.md
[P09]: ../../references/markidis-2021-pinn-linear-solvers.md
[P10]: ../../references/mcgreivy-hakim-2024-weak-baselines.md
[P12]: ../../references/hao-2024-pinnacle.md
[P13]: ../../references/li-2026-parametric-pinn-microfluidic.md
[P14]: ../../references/sun-2026-fevessel.md
[P15]: ../../references/wang-wang-perdikaris-2021-pi-deeponet.md
[P16]: ../../references/sun-2020-surrogate-no-data.md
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
[P37]: ../../references/dong-2026-pinn-multigrid.md
[P38]: ../../references/krishnapriyan-2021-failure-modes.md
[P39]: ../../references/wang-2022-pinn-ntk-failure.md
[P40]: ../../references/wang-2021-gradient-pathologies.md
[P41]: ../../references/wang-2025-pinn-gradient-alignment.md
[P42]: ../../references/rathore-2024-loss-landscape.md
[P43]: ../../references/deryck-2024-operator-preconditioning.md
[P44]: ../../references/toscano-2025-pinns-to-pikans.md
[P45]: ../../references/sukumar-2022-exact-bc.md
[P46]: ../../references/urban-2025-optimization.md
[P47]: ../../references/wu-2023-adaptive-sampling.md
[P48]: ../../references/xu-2025-fp64.md
[P49]: ../../references/wang-2023-expert-guide.md
[P50]: ../../references/mishra-molinaro-2022-generalization.md
[P53]: ../../references/strubell-2019-energy-policy.md
[P54]: ../../references/schwartz-2020-green-ai.md
[P55]: ../../references/lacoste-2019-carbon-emissions.md
[P56]: ../../references/patterson-2022-carbon-plateau.md
[P57]: ../../references/luccioni-2024-power-hungry.md
[P58]: ../../references/dodge-2022-carbon-cloud.md
[P59]: ../../references/karniadakis-2021-physics-informed-ml.md
