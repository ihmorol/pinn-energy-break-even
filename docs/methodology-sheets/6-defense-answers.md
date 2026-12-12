# Defending the research: short answers

Short answers to the questions a supervisor, examiner, or reviewer is likely to ask. For deeper questions that test each step of the method, with evidence lines, see the printable [defense questions](7-defense-questions.pdf) (75 questions in 7 parts). Each answer ends with its references. **S-numbers** are sources in the [source map](5-sources.md). Under the project's citation rule, journal and conference papers may be cited; preprints (marked *preprint, idea only*) gave ideas but are not cited.

Written 2026-12-03 with AI assistance (Claude Code) from the project's plans, code, configs and reference notes. A member still needs to check it. No W0 or W1 run, training, or energy trial exists yet, so nothing here is a measured result.

---

## Part 1 · Why this research

### 1. Why are we doing this research?
Physics-trained neural solvers (PINNs) are sold as fast, but the speed is quoted per query, after training. Nobody has measured, in energy, how many queries it takes for the training to cover its cost against a strong classical solver, with failed runs and tuning counted. We measure that.
**Refs:** [research plan Sec. 1, 2](../research-plan.md); [gap analysis Sec. 1](../literature/gap-analysis.md); DeepOHeat, DAC 2023 (S1); McGreivy & Hakim 2024, Nature Mach. Intell. (S5).

### 2. What does the research mean, in one line?
After N\* thermal queries, the PINN has used less total energy (and, separately, less time) than the classical solver. If N\* is small, the PINN is the green choice for layout search; if it is large or missing, the classical solver is.
**Refs:** [methodology Sec. 1](../methodology.md); cost-line form as in McGreivy & Hakim 2024, Eq. 1 (S5) and Winkler & Stoll, J. Comput. Sci. (S33).

### 3. Is it actually useful?
Yes, to a concrete user group. DeepOHeat reports about 2 h of training against about 2 min per commercial solver run. That is roughly 60 runs before training covers its cost in time (our arithmetic, ignoring the PINN's own query time). A published layout search runs 1 000 steps, so the break-even falls inside a real workload. Our measurement says whether that still holds in energy, against a tuned solver, with all training costs.
**Refs:** DeepOHeat Sec. V-B (S1); [chip-thermal-feasibility.md](../literature/chip-thermal-feasibility.md); the 1 000-step search is from DeepOHeat-v1 (S2, *preprint, idea only*).

### 4. Do people really care?
Yes, from three sides:
- ML energy cost is a recognised problem. Strubell et al. 2019 (ACL), Schwartz et al. 2020 "Green AI" (CACM), Henderson et al. 2020 (JMLR) and Patterson et al. 2022 (IEEE Computer) all call for reporting it.
- Fair comparison is a live concern: 79 % of ML-for-PDE papers that claimed to do better than a standard solver used a weak baseline (McGreivy & Hakim 2024).
- Chip designers already build physics-only thermal surrogates (DeepOHeat, DAC 2023).

**Refs:** S28, S30, S5, S1; Strubell 2019 and Schwartz 2020 notes in [references/](../../references/README.md).

### 5. Will other researchers get something they can use?
Yes, three things:
- Measured S and e values (setup cost and per-query cost) for both methods, so others can plug in their own query counts.
- A tested way to count tuning and failed runs, which Schwartz et al. 2020 ask for but few report.
- The open harness and run records (C5), so others can rerun the measurement on their machine.

A "no break-even" result is useful too, because it stops wasted training.
**Refs:** [research plan Sec. 3, 9](../research-plan.md); Schwartz et al. 2020, Sec. 3.1 (tuning work should be reported); Chuang & Barba 2022 (S21: a 64-hour failed run was not counted).

### 6. Is the problem valid?
Yes:
- The question is well posed. Both methods solve the same published equation, are judged on the same held-out cases and grid, and are costed on the same machine.
- The gaps were checked in two documented searches (59 papers). No paper meters energy for both a PINN and a classical solver. The closest PINN energy comparison estimated energy from chip power ratings, and that work is a thesis.
- **Limit:** Scopus and Web of Science were not searched, so "not found" means not found in our two searches.

**Refs:** [gap analysis Sec. 3 (G1 to G5)](../literature/gap-analysis.md); [reviews/](../reviews/README.md); Patterson et al. 2022 (S30: an estimate 88 times off a measurement).

### 7. Is the scope complex enough to publish?
- **Stage 1 alone** (W0 pilot, W1, one machine): a full course result and possibly a short or workshop paper. W1 may turn out easy for the PINN, since DeepOHeat reports the cooling values make only slight differences.
- **Stage 2** (W1b with 2, 5 and 10 moving sources, the transient W2, device placement, the warm-start study, and the predictor check) gives a break-even map. That is a journal-level measured contribution.
- The scope is wide enough because it varies PDE type, accuracy target (10⁻² and 10⁻³), parameter count and device. It is also narrow enough to finish, because one use case and one protocol cover all of it.

**Refs:** [research plan Sec. 4 to 6](../research-plan.md); DeepOHeat Sec. V-B (S1); a similar map exists only for data-trained models (Zhang et al. 2026, S6, *preprint, idea only*).

---

## Part 2 · Are we doing it right?

### 8. Are we going the right way?
Yes, the order is right: pilot, then freeze, then measure.
1. Verify the solver.
2. Pilot the whole chain on W0, where the answer is a formula.
3. Freeze and approve the W1 protocol.
4. Build both methods apart.
5. Gate both on the same held-out cases.
6. Meter.

Results cannot change the rules, because the protocol and the predictor are written down before any trial.
**Refs:** [overview](1-overview.pdf); [implementation plan Sec. 5 (gates A and V)](../implementation-plan.md); [step notes](../methodology-steps/README.md).

### 9. Is the process best practice?
Mostly yes, by the published standards in each area:

| Area | What we do | Published practice |
|---|---|---|
| Fair comparison | Equal accuracy, cheapest passing classical setting | McGreivy & Hakim 2024, rules 1 and 2 (S5) |
| Solver correctness | Manufactured solutions, observed order ≥ 1.9, GCI reference error | Roache 2002; Roache 1994 (page 8 of the source map) |
| PINN training | Adam then L-BFGS, float64, frozen stop rule, ≥ 3 seeds, failures labelled | Rathore et al. ICML 2024 (S12); Xu et al. NeurIPS 2025 (S13); PINNacle, NeurIPS 2024 (S20); Chuang & Barba 2022 (S21) |
| Energy | Counters, not estimates; 2 min warm-up; wrap handling; GPU blocks ≥ 5 s with random gaps; no other jobs | Khan et al. 2018 (S25); Yang et al. SC24 (S26); Jay et al. CCGrid 2023 (S27); Henderson et al. 2020 (S28) |
| Reporting | Tuning counted, energy and time kept apart, intervals, failed targets kept | Schwartz et al. 2020; McGreivy & Hakim 2024 (reporting bias) |

The weak points are listed in the next answer.

### 10. Are we missing something?
Yes. These are the open risks, most important first:
1. **Classical solver speed.** CG + AMG runs through SciPy and PyAMG from Python. McGreivy & Hakim count "a slow implementation of a good method" as a weak baseline. We should check our solve time on the pilot against a compiled solver (for example hypre or PETSc), or at least show where the time goes. *Not in the plan yet.*
2. **No GPU classical solver.** The plan measures the classical solver on CPU only, which is allowed when no well-tuned GPU solver exists. A reviewer may still ask for one (for example a GPU AMG), so the PINN-on-GPU comparison needs this stated.
3. **FP64 on an RTX 3070.** Consumer Ampere GPUs run float64 far slower than float32. Training in float64 may make S_P (the PINN setup cost) very large. The planned FP32 against FP64 step-cost check (step 19) must run before freezing.
4. **Approval and pilot.** The machine, protocol and budget are not approved, and no counter check or W0 pilot has run.
5. **Energy coverage.** AMD RAPL is model-based, and DRAM is not covered. No wall meter has been found yet to check the counters (Jay et al. 2023, S27).
6. **W1 may be too easy.** If the PINN does better on W1 too easily, the paper rests on Stage 2 (W1b).
7. **Citations.** The W1 chip values come only from DeepOHeat-v1, a preprint, so W1 must be described as our own test chip. The closest works for gaps G3 and G4 are preprints too, so those gaps are stated without citations. There is no note yet for DeepOHeat, DeepOHeat-v1 or Li et al. 2006.
8. **Seeds and intervals.** With 3 seeds the bootstrap interval is coarse; more seeds may be needed if the spread is wide.
9. **Batching.** A GPU PINN can answer many queries in one batch. The protocol must fix one batch rule for both methods before trials.
10. **Carbon.** We report electricity, not CO₂. Schwartz et al. 2020 argue electricity is the better measure because it does not depend on location; say so explicitly.

**Refs:** S5, S27, [methodology Sec. 6, 11](../methodology.md), [implementation plan Sec. 7](../implementation-plan.md), [source map, page 8](5-sources.pdf).

---

## Part 3 · "Why this?" questions on specific choices

### 11. Why this equation?
Steady heat conduction, ∇·(k∇T) + q_V = 0, with convection on the top and bottom faces and insulated sides. It is the published equation of the use case (DeepOHeat, Eqs. 1, 2, 4, 5). It is elliptic and has a 20 to 1 jump in conductivity between layers. Classical multigrid is strong on it and a smooth network finds the joint hard, so it is a hard, fair test for the PINN rather than one chosen to favour it.
**Refs:** DeepOHeat, DAC 2023 (S1); [model-equations Sec. 2, 4](../model-equations.md).

### 12. Why rescale to θ (temperature rise) and p = k/h?
In W0 the rise is only 0.3 to 1.8 K on top of 298.15 K. An error measured on T in kelvin would hide almost any mistake. Dividing by k turns each cooled face into θ ± p ∂θ/∂z = 0, with one length p per face. The rescaled problem is equivalent to the published one. This is our choice, and an equivalent rescaling, not a new equation.
**Refs:** [model-equations Sec. 3](../model-equations.md); equation sheet, answer 2.

### 13. Why a PINN, and why this architecture?
- **Physics-only parametric PINN:** the question is about physics-trained models. Training once over all cooling pairs is established practice (Sun et al. 2020, S8; Wang, Wang & Perdikaris 2021, S9).
- **tanh MLP, 3 hidden layers of 32 (pilot):**
  - tanh is smooth, so its second derivatives exist; the residual needs them.
  - Small networks reach high accuracy with a good optimizer (Urbán et al. 2025, S15).
  - A small network also keeps the per-query cost e_P low, which is fair to the PINN.
- **Inputs mapped to [−1, 1] inside the network, Glorot start:** standard practice (Glorot & Bengio 2010).
- **Plain inputs, not FiLM or DeepONet:** this is what the research plan fixes. Alternatives come in only if the plain network fails the gate.

**Refs:** S8, S9, S15, S10; [training pipeline Sec. 1, 4](../training-pipeline.md).

### 14. Why Adam, then L-BFGS, in float64?
Adam copes with a rough random start but stops improving. On 2D Poisson it reached about 5 × 10⁻³ to 10⁻², and L-BFGS-B then reached 2.79 × 10⁻⁵ (Markidis 2021). Adam followed by L-BFGS does better than either alone (Rathore et al. 2024). In float32, PyTorch L-BFGS stops on rounding noise (Xu et al. 2025), so we train in float64 unless the step-cost check shows that is too costly.
**Refs:** S14, S12, S13.

### 15. Why these physical values?
- **W0:** the published DeepOHeat cooling case. 1 × 1 × 0.55 mm, k = 0.1 W/(m K), heat layer 0.25 to 0.30 mm, 0.000625 W, h from 333.33 to 1000 W/(m² K).
- **W1:** three layers with k = 20, 1, 1, and ten sources of 0.5 to 2 mW. These come from DeepOHeat-v1 (*preprint, idea only*), so W1 is described as our own test chip.
- **T_amb = 298.15 K;** ΔT_ref = 1 K, which keeps θ equal to the rise in kelvin (a pilot setting).

**Refs:** S1, S2; [configs/w0-problem.toml](../../configs/w0-problem.toml); [model-equations Sec. 4](../model-equations.md).

### 16. Why accuracy targets of 10⁻² and 10⁻³, measured as a relative L2 error?
- **10⁻²** is near where Adam-trained PINNs often stop improving (Markidis 2021, S14).
- **10⁻³** tests whether tightening the target moves N\* a lot, as the conditioning argument of De Ryck et al. 2024 (S23) suggests.
- **Two targets** show how N\* moves as the target tightens (research question Q3). 10⁻⁴ is a stretch goal.
- **Relative L2 error on one shared grid** is the standard measure (Grossmann et al. 2024).
- **The gate uses the worst held-out case,** the stricter rule (still to be confirmed), applied to both methods.

**Refs:** S7, S14, S23; [methodology Sec. 3](../methodology.md); [evaluate.py](../../src/pinn_energy_break_even/evaluate.py).

### 17. Why 8 validation and 20 held-out cooling pairs, with the 4 corners?
- **Corners:** PINN error grows toward the hard edge of the parameter range (Krishnapriyan et al. 2021), so the 4 corners are always tested.
- **Sobol points:** they spread the rest evenly (Sobol' 1967).
- **Separate seeds and hashes:** no pair can leak from validation into the held-out set.
- **Counts:** 8 and 20 are W0 pilot values, set again when the W1 protocol is frozen.

**Refs:** S19; [problems.py](../../src/pinn_energy_break_even/problems.py); configs [params].

### 18. Why Adam for 2 000 steps, rate 10⁻³ decaying 0.9 every 1 000 steps, and these point counts?
- **Learning rate 10⁻³:** stable, while 10⁻² spikes (PINNacle, S20).
- **Decay 0.9 per 1 000 steps:** the schedule of Wang, Wang & Perdikaris 2021 (S9).
- **Step and point counts:** inside the ranges of published studies. They are W0 candidates, **not tuned**, and the declared tuning search may change them, with its cost counted.

**Refs:** S20, S9; [configs/w0-train.toml](../../configs/w0-train.toml); training pipeline Sec. 4.

### 19. Why finite differences with harmonic face conductivity, and why LU, CG + AMG and CG + ILU?
- **Cell-centred grid with layer joints on cell faces:** the harmonic (series) conductance keeps the heat flux right across the 20 to 1 jump (Patankar 1980).
- **Symmetric positive definite matrix:** this lets us use CG (Hestenes & Stiefel 1952).
- **Three solvers:**
  - LU is fastest on small problems.
  - AMG-preconditioned CG is fastest on large ones (McGreivy & Hakim 2024; Vaněk et al. 1996).
  - ILU is the usual cheaper preconditioner.
- **The sweep picks** the cheapest setting that passes each target, so we do not guess.

**Refs:** S5; [classical.py](../../src/pinn_energy_break_even/classical.py); [methodology Sec. 4](../methodology.md).

### 20. Why "error-matched" instead of one fine classical grid?
A finer grid than needed makes the classical solver look slow and creates a false break-even. Comparing at equal accuracy is rule 1 of McGreivy & Hakim 2024. We choose the cheapest passing setting twice, once by joules and once by seconds.
**Refs:** S5; [sweep_classical.py](../../scripts/sweep_classical.py).

### 21. Why must the reference error be 10 times below the target, and why order ≥ 1.9?
- **10×:** a reference that is itself 10⁻³ wrong cannot judge a 10⁻³ target. The margin is our rule. The error is estimated by Richardson extrapolation with the GCI safety factor 1.25 (Roache 1994). On W0 the estimate (2.8 × 10⁻⁵) was above the true error (1.9 × 10⁻⁵), so it errs on the safe side.
- **Order ≥ 1.9:** the scheme is second order, so error should fall about 4 times when the cells halve. 1.9 leaves room for rounding. The check runs on manufactured solutions (Roache 2002).

**Refs:** [make_reference.py](../../scripts/make_reference.py); [verify_classical.py](../../scripts/verify_classical.py); quick checks in the [sheets README](README.md).

### 22. Why hardware counters, this energy boundary, and these block sizes?
- **Counters, not estimates:** estimates can be badly off (Patterson et al. 2022, S30). Software tools also disagree (Jay et al. 2023, S27).
- **RAPL:** close to plug power after a 2 min warm-up (Khan et al. 2018, S25).
- **GPU blocks:** the GPU sensor samples only part of the time, so blocks last ≥ 5 s with random gaps (Yang et al. 2024, S26).
- **Boundary = CPU package + GPU board:** fair to a CPU solver and a GPU network. We report active devices and the whole boundary (our proposal, still to be confirmed).
- **10 blocks × 100 queries:** placeholders, sized on the pilot to sit well above counter noise.

**Refs:** S25 to S30; [measure.py](../../src/pinn_energy_break_even/measure.py); [methodology Sec. 6](../methodology.md).

### 23. Why count tuning and failed runs, and why S_P = T_tune + T_att / p_pass?
Here S_P is the PINN setup cost, T_tune the tuning cost, T_att the mean cost of one training attempt, and p_pass the share of attempts that pass. A real user pays for failed tries too. Earlier work reported failed runs and tuning without counting them (Chuang & Barba 2022; Mishra & Molinaro 2022). Schwartz et al. 2020 ask for tuning to be reported. Dividing by p_pass gives the expected cost: with p_pass = 0.5 a user needs 2 attempts. The form is ours; the accounting idea is published.
**Refs:** S21, S22; Schwartz et al. 2020; [crossover.py](../../src/pinn_energy_break_even/crossover.py).

### 24. Why keep energy and runtime apart?
They can rank the methods differently: a GPU run can be fast and still use more energy. Merging them would hide exactly what research question Q2 asks. Schwartz et al. 2020 also treat electricity and time as separate measures.
**Refs:** [research plan Q2](../research-plan.md); Schwartz et al. 2020, Sec. 3.1.

### 25. Why a bootstrap interval, five outcome classes, and a drift check?
- **Bootstrap:** N\* comes from noisy seeds and blocks, so we report an interval (Efron 1979) rather than one number.
- **Five outcome classes:** "no crossing" and "cannot tell" are honest results that need a name.
- **Drift check:** the cost-line model assumes each query costs about the same, so if per-query cost drifts we quote no single N\*. Both the classes and the drift rule are ours.

**Refs:** [crossover.py](../../src/pinn_energy_break_even/crossover.py); [methodology Sec. 1, 10](../methodology.md).

### 26. Why predict N\* before training, and why a power-law fit?
A prediction made after the result is not a test, so the recipe and the agreement factor are frozen first. Error falling as a power of cost toward a floor is a simple three-number shape. Whether it fits our curves is checked on the pilot runs. It is our candidate, still to be confirmed.

One earlier review found its own advance estimate 3 to 30 times too low. That source is a preprint (S31, *idea only*), so in the paper we state the risk without citing it. Running the predictor before full training is also still to be confirmed (decision 3).
**Refs:** [methodology Sec. 8](../methodology.md); [predict_break_even.py](../../scripts/predict_break_even.py).

### 27. Why the warm start, and why compare it with the error-matched solver?
Using a network's answer as the solver's first guess is published (NOWS, CMAME 2026, S37). Earlier comparisons did not include training energy, or used weak, unpreconditioned solvers. We use the same AMG solver and the same tolerance with and without the PINN start, and count the training, so any gain is real.
**Refs:** S37; [methodology Sec. 9](../methodology.md).

### 28. Why W0 first, if it gives no break-even?
Its answer is an exact formula. That lets us test the code, timing, counters and budgets on the published case before spending on W1. A formula costs nearly nothing to evaluate, so a W0 break-even would mean nothing, and we do not report one.
**Refs:** DeepOHeat Sec. V-B (S1); [model-equations Sec. 4.1](../model-equations.md).

---

**What is new, if asked directly.** We did not invent the break-even formula, the decision rules, the parametric PINN or the warm start, and we cite their published sources. What is new is the measurement: both methods metered in joules over one boundary, for a physics-trained model, at matched accuracy, with tuning, failed runs and seeds counted. It is extended across problems and a checked predictor in Stage 2.
**Refs:** [gap analysis Sec. 2, 3](../literature/gap-analysis.md); [source map, page 9](5-sources.pdf).
