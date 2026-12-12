# Research plan

**Project:** Reaching the energy and computational break-even point between PINNs, and classical solvers.

**Course:** Green Computing. The longer goal is a journal paper.

**Status (2026-12-01):** The goal was widened on 2026-11-30 by the repository owner, after a documented novelty review. On 2026-12-01 the owner approved one real use case for the workloads: steady thermal simulation of 3D chips, taken from the DeepOHeat papers (Section 5). The goal, contributions, questions, and protocol did not change. No solver, PINN, or energy run exists yet. Nothing in this plan is a measured result.

This file holds the goal, scope, stages, and open decisions. The [methodology](methodology.md) holds the detailed protocol. The [gap analysis](literature/gap-analysis.md) holds the evidence for why this work is needed.

## 1. Goal

Measure when a physics-trained neural PDE solver pays back its full training cost against a strong classical solver, in energy and in runtime, and test whether that point can be predicted cheaply.

"Physics-trained" means a physics-informed neural network (PINN), or a physics-informed operator, trained from the PDE alone, with no solutions from a classical solver. "Full training cost" means every training attempt, the tuning search, and failed runs, not only the final run.

## 2. Why this work

Earlier work leaves a specific gap. The [gap analysis](literature/gap-analysis.md) gives the evidence with page locations. In short:

- The break-even formula itself is not new. Several 2026 papers use the same form, cost(N) = setup + N × per-query cost, and some give decision rules for choosing a learned or a classical solver.
- None of those frameworks uses energy. The only PINN energy break-even found estimates energy from chip power ratings (TDP), not from meters or counters.
- None has been tested by measurement on physics-trained models under a full cost ledger: matched accuracy, a strong classical baseline, the same machine, seeds, and failed runs.
- No study found checks whether a cheap pilot can predict the break-even point. One review reports that its own advance estimate understated the training cost.

So the contribution is a careful measurement that tests what others have proposed. It is not a new framework.

The use case makes the question concrete. Thermal-aware floorplanning of stacked 3D chips needs a temperature field for every candidate layout, and one published layout search runs 1,000 steps. DeepOHeat (Liu et al., DAC 2023) and DeepOHeat-v1 (Yu et al., 2025 preprint) train physics-only neural models to replace those solves. They report large speedups at inference, but the speedups leave out training and neither paper measures energy. Our break-even tells this group of users after how many layouts the training pays back. The evidence, with sections and code locations, is in [use-case-chip-thermal.md](literature/use-case-chip-thermal.md) and [chip-thermal-feasibility.md](literature/chip-thermal-feasibility.md).

## 3. Contributions

| ID | Contribution | What it adds |
|---|---|---|
| C1 | A measured break-even under a full cost ledger | Energy and runtime break-even for a physics-trained model against an error-matched, strong classical solver on one machine, with tuning, failed runs, and seed spread charged |
| C2 | A break-even map | How the break-even point moves across PDE types, accuracy targets, parameter dimension, and CPU or GPU placement |
| C3 | A pilot predictor, checked | Whether a short pilot (a few classical solves and a short training run) predicts the measured break-even point, and how far off it is |
| C4 | A physics-trained warm start | Whether using the PINN output as the starting guess for the classical solver pays back its training sooner than using the PINN alone |
| C5 | Open release | The measurement harness, run records, and data, so others can check or reuse them. This is a deliverable, not a novelty claim. |

## 4. Research questions

None of these is assumed to have a positive answer. A result of "no break-even in a useful range" is a valid result.

| ID | Question | Contribution |
|---|---|---|
| Q1 | For each problem and accuracy target, is there an energy break-even within a practical number of queries? | C1, C2 |
| Q2 | Do the energy and runtime break-even points agree, or differ? | C1, C2 |
| Q3 | How does the break-even point move when the accuracy target tightens from 1e-2 to 1e-3, and to 1e-4 where feasible? | C2 |
| Q4 | How wide is the uncertainty on the break-even point from seeds, failed runs, and repeated measurements? | C1 |
| Q5 | How close is the break-even point predicted from a pilot to the measured one? | C3 |
| Q6 | Which inputs move the break-even point most: PDE type, parameter dimension, accuracy target, or device placement? | C2 |
| Q7 | Does a physics-trained warm start reach break-even sooner than the standalone PINN, and in which problems? | C4 |

## 5. Scope

### Workloads

All workloads come from one use case: steady heat conduction in a stacked chip (owner decision, 2026-12-01). The exact equations are in [model-equations.md](model-equations.md). Layouts, scaling constants, and grids are frozen during the pilot. The [methodology](methodology.md#2-workloads) gives the details.

| ID | Problem | Why it is in the set | Stage |
|---|---|---|---|
| W0 | DeepOHeat (DAC 2023) cooling case: one chip cuboid with a uniform heat layer, the top and bottom heat transfer coefficients as 2 parameters. The temperature depends only on height, so it has an exact 1D solution. | Pilot. Checks the solvers, timing, energy counters, and budget on the published use case. Not a break-even result, because the classical answer is a formula. | 1 |
| W1 | DeepOHeat-v1 three-layer chip with one fixed layout of its ten heat sources; the top and bottom heat transfer coefficients (DAC 2023 range) as 2 parameters | Main Stage 1 problem. A true 3D elliptic problem with a conductivity jump between layers; classical multigrid solvers are strong here, so it is a hard test for the PINN | 1 |
| W1b | DeepOHeat-v1 floorplan case: the positions of m heat sources as 2m parameters, with m = 2, 5, and 10 (m = 10 is the published case) | The many-query use case itself (a 1,000-step layout search). Tests how parameter dimension moves the break-even point (Q6) | 2 |
| W2 | Transient form of W1 (heat equation with time derivative) | Time stepping makes each classical query more expensive. Density and heat capacity values need a source first, since DeepOHeat-v1 lists transient analysis as future work | 2 |
| W3 | Viscous Burgers' equation (Raissi et al. 2019 setup) with a viscosity parameter | Optional contrast case outside the chip use case. Kept or dropped by the owner before Stage 2 | 2, optional |

### Methods

- **PINN:** a parametric PINN in PyTorch with the parameters as extra inputs, trained once across the parameter range from the PDE alone. The training recipe follows the [training pipeline plan](training-pipeline.md). For W1b, a physics-informed DeepONet that takes the power map as input (as DeepOHeat does) is an allowed alternative; using both would be a new method choice and needs approval.
- **Classical solver:** finite differences with the strongest solver that fits each problem: a sparse direct solver, or conjugate gradient (CG) with algebraic multigrid (AMG), and Newton's method for W3. W1 and W1b use a 3D seven-point stencil with face-averaged conductivity and Robin rows on the cooled faces. For each accuracy target, the classical setting is the cheapest grid and tolerance that meets the target ("error-matched").
- **Warm start:** the PINN prediction used as the initial guess for the classical iterative solver, compared with the same solver started from zero.

### Accuracy targets

Relative L2 error on a shared output grid: 1e-2 and 1e-3 are primary; 1e-4 is a stretch target inside the fixed budget. For the chip workloads the error is measured on the temperature rise T − T_amb, not on T in kelvin, because the rise is small next to the ambient temperature (about 1 to 2 K in W0). Both methods must pass the accuracy check before full energy trials for that target.

### Hardware and measurement

One controlled machine with a CPU and a GPU. Energy comes from hardware counters over one declared measurement boundary: RAPL-style CPU counters (through Linux powercap, or the Energy Meter performance counters on Windows) and NVIDIA NVML for the GPU. The pilot machine runs Windows 11 with an AMD CPU. Its Energy Meter lists counters for the CPU package and its eight cores and none for DRAM; the package, core and GPU counters were checked in the [counter check](../experiments/records/20261209T160936Z-check-counters.json). Both methods are measured on CPU and on GPU where that is feasible. A wall-power meter, if available, checks the counters. A second machine is a Stage 2 option and needs approval.

### Out of scope

Inverse problems, changing geometry, 3D problems other than the chip cuboid of the use case, turbulence, models trained on solver data (except as context from the literature), and broad surveys of many solvers or many network types.

## 6. Stages

The vision is wide, but delivery is in two stages so that Stage 1 is a complete result on its own.

### Stage 1: course timeline (12 weeks)

| Weeks | Work | Output |
|---|---|---|
| 1-2 | Pilot on W0. Check energy counters and their noise. Confirm machine and compute budget. Freeze the W1 protocol. | Pilot record, frozen protocol |
| 3-5 | Build the error-matched classical baseline for W1 (direct and CG with AMG). Build and train the parametric PINN with full logging. | Validated solvers, training ledger |
| 6 | Accuracy gate on held-out parameters at 1e-2 and 1e-3 | Gate results, failures recorded |
| 7 | Pilot predictor run for W1, done before the full trials | Predicted break-even with its interval |
| 8-9 | Energy and runtime trials for W1, CPU and GPU placement, three or more seeds | Measured break-even with uncertainty |
| 10 | Warm-start check on W1, if time allows | First warm-start result or a recorded reason it was skipped |
| 11-12 | Analysis and course report | Report with measured results and their limits |

### Stage 2: journal version

W1b, W2, and W3 if kept, with the same protocol; the full device-placement comparison; the full warm-start study; a second machine if approved; and the open release (C5). Stage 2 starts only after Stage 1 results are checked.

## 7. Approvals and records

- The repository owner approved the wider goal on 2026-11-30, and the chip thermal use case for W0, W1, and W1b on 2026-12-01. On 2026-12-09 a project member relayed gate A approval of the pilot machine, the W0 protocol and the W0 compute budget in the working session; the names of the approvers were not stated, and the owner should add them here. W1 still needs its own approval of protocol and budget (#3); the choices a project member put forward for it on 2026-12-12 are in Sec. 8, "W1 choices relayed for #3".
- Cloud jobs, paid compute, external uploads, and large runs need explicit approval.
- The submitted proposal in `docs/proposal/` stays unchanged as the record of what was first submitted. It describes the original single-problem study. This plan is the current reference.

## 8. Decisions to freeze during the pilot

- [ ] Machine, counter access (RAPL, NVML), common measurement boundary, and whether a wall meter is available. Decided 2026-12-09 (relayed by a project member): the pilot machine is the Windows 11 PC of the [counter check](../experiments/records/20261209T160936Z-check-counters.json), read through the Windows Energy Meter and NVML; the boundary is the CPU package plus the GPU board (implementation plan decision 4); the W0 budget has no cap in hours or joules, and runs continue until the W0 work is done. Still open: whether a wall meter is available, and the per-phase budget for W1.
- [x] Use case and governing equations for W0, W1, and W1b (owner, 2026-12-01; see [model-equations.md](model-equations.md)).
- [ ] Fixed heat-source layout for W1, component shape (check against the DeepOHeat-v1 data files), source subsets for W1b, scaling constant ΔT_ref, and reference-solution grids.
- [ ] Single network across the chip layers, or one network per layer joined by interface terms (try both in the pilot and charge both).
- [ ] Keep or drop W3 before Stage 2; find a source for density and heat capacity before W2.
- [ ] Training, validation, and held-out parameter sets; output grid; accuracy acceptance rule. For W0, decided 2026-12-09 (relayed by a project member): a target passes only if every one of the 20 held-out parameter sets meets it (worst case), for both methods; the classical sweep picks its grid by the same rule on the validation set.
- [ ] Classical solver candidates and the error-matching sweep (grid sizes and tolerances).
- [ ] PINN architecture range, tuning budget, training budget, number of seeds (three or more), stopping and retry rules. For W0, decided 2026-12-09 (relayed by a project member), before any W0 training run:
  - Stop rule: a fixed budget, as `configs/w0-train.toml` sets it (Adam steps, then an L-BFGS iteration cap, with a time cap); the best L-BFGS state by validation error is kept.
  - Seeds and retries: seeds 0, 1 and 2 of one recipe per target, and no further attempts. The gate judges the seed with the lowest validation error; if it fails, that failure is the W0 result for that target.
  - Recipe rule: the pilot checks run one setting at a time against `configs/w0-train.toml` on seed 0 (Adam only, width 64, 4000 points per Adam step, 8000 L-BFGS points). Per target, the recipe is the one with the lowest training energy over the boundary (CPU package plus GPU board) among those whose validation error meets the target; if none meets it, the one with the lowest validation error, and the gate decides. The held-out set is not used to choose.
  - The check of the insulated sides by loss or input transform waits for W1: the W0 network has no x or y input, so the option changes nothing there.
  - On 2026-12-09 the five checks above all missed 1e-2 on the validation set (lowest error 0.099, from 4000 points per Adam step; [sweep and training records](../experiments/records/)). In every run the loss was dominated by the PDE residual at the heat-layer edges, where the exact θ'' jumps. A project member then asked for longer Adam and L-BFGS budgets, or Levenberg–Marquardt where it applies. Two budget checks were added (10000 and 30000 Adam steps, each with an L-BFGS cap of 10000 iterations), under the same recipe rule.
  - Both longer budgets did worse (best validation errors 0.152 and 0.132): past about 3500 Adam steps the validation error rose while the loss fell, so lowering this loss moved the network away from the solution. On 2026-12-10 the project member chose three weightings of the top and bottom Robin terms instead (100, 1000 and 10000 against 1 for the PDE), on the base budget and under the same recipe rule.
  - Weight 1000 gave the lowest validation error, 0.020, against 0.129 at weight 1 (weight 100: 0.043; weight 10000: 0.021). Before any gate run, the project member chose three more checks on the validation set: weight 1000 combined with 4000 points per Adam step, with width 64, and with both. The recipe rule then runs over all thirteen seed-0 checks.
  - None of the thirteen seed-0 checks met 1e-2 on the validation set. The lowest validation error was 0.0135, from weight 1000 with 4000 points per Adam step and width 64 (`configs/w0-train-bc1000-points4000-width64.toml`), so by the rule that recipe trains seeds 1 and 2 and goes to the gate at both targets.
  - W1's rules are set in #3; the choices relayed on 2026-12-12 are under "W1 choices relayed for #3" below.
- [ ] Query workload, batching, warm-up, repetitions, timing synchronization, idle-power treatment, and uncertainty method.
- [ ] Pilot predictor recipe and the agreement criterion, written down before the full trials.
- [ ] Run-record and ledger formats.

Record any later change and its reason. Do not change the comparison silently to favor either method.

### W0 pilot result (#2)

Run on 2026-12-09 on the pilot machine under the W0 rules above. Every attempt has a record and a ledger row: the [classical sweep](../experiments/records/20261209T172055Z-sweep-classical.json), 15 trainings (13 recipes on seed 0, then seeds 1 and 2 of the picked recipe), four gate runs and two classical trial runs. None failed or diverged; every training stopped on its budget.

What the pilot settled:

- The whole chain runs on Windows with the Energy Meter and NVML counters, and each run is committed with its record as it ends.
- The classical method passes both targets on the 20 held-out sets: LU on 22 cells at 1e-2 (worst error 1.56e-3, [gate](../experiments/records/20261209T184622Z-gate-classical.json)) and LU on 44 cells at 1e-3 (worst error 3.68e-4, [gate](../experiments/records/20261209T184625Z-gate-classical.json)).
- Its query blocks (10 blocks of 4000 queries) cost 0.384 ms and 11.7 mJ of CPU package energy per query at 1e-2 ([trial](../experiments/records/20261209T185210Z-trial-classical.json)), and 0.389 ms and 11.8 mJ at 1e-3 ([trial](../experiments/records/20261209T185313Z-trial-classical.json)). Most of that is the package's idle draw: 30.4 W during the blocks against 26.7 to 26.9 W idle. The idle GPU board adds 4.9 and 5.2 mJ per query to the whole boundary. Between blocks, the per-query time and package energy vary by 2% to 3%.
- The W0 PINN misses both targets. The recipe with the lowest validation error was Robin weight 1000, 4000 points per Adam step and width 64 (validation error 0.0135, 0.0233 and 0.0192 for seeds 0 to 2). Its seed 0 has a worst held-out error of 4.82e-2 and a mean of 1.33e-2 ([gate at 1e-2](../experiments/records/20261209T184632Z-gate-pinn.json), [gate at 1e-3](../experiments/records/20261209T184638Z-gate-pinn.json)). By the retry rule this is the W0 result, so the PINN has no query blocks.
- The cause is the strong-form loss. The exact θ'' jumps by s = 125 at the heat-layer edges. A smooth network leaves a large residual there, and at weight 1 that residual swamps the Robin terms. Longer Adam and L-BFGS phases lowered the loss but raised the validation error. Weighting the Robin terms by 1000 cut the validation error from 0.129 to 0.020 at the same budget.
- In every CPU training after #58, the GPU board stayed at its idle draw (12.7 to 13.5 W).
- Training ran in float64 on the CPU; the step-cost runs of #1 found the CPU faster than the GPU at this size. Float32 was not tried for accuracy.

What it did not settle (for #3 and the W1 pilot, #24):

- A PINN recipe that passes 1e-2 on W0. Candidates: one network on each side of the heat-layer edges joined by interface terms (the per-layer option of Sec. 8), exact Robin conditions through an output transform, adaptive loss weights, and Levenberg–Marquardt. A project member asked for Levenberg–Marquardt; it was not built, because lowering this loss did not lower the error.
- Validation coverage. The 8 validation sets span h_top 362 to 949 and h_bottom 416 to 959 W/(m² K), so they miss the box corners. The PINN's two worst held-out errors are at corners: (h_top, h_bottom) = (333, 333) gives 4.82e-2 and (1000, 333) gives 3.80e-2. Selection by validation error could not see that region, so W1's validation set should include the corners.
- Sweep windows. Each sweep window holds 8 queries, about 4 to 5 ms for the LU settings, which is less than two package counter updates. Its energy ranking of the LU grids is therefore within counter noise, and W1's sweep needs longer windows. The classical setup windows (3 to 4 ms) are also shorter than the GPU counter's update period (0.1 s), so their GPU energy reads 0 J.
- The sides check, which needs x and y inputs (W1). The GPU sampling check of the shortest stable query block, which needs a PINN that passed the gate. The warm start.
- The gate, stop, retry and recipe rules for W1 (#3).

### W1 choices relayed for #3 (2026-12-12)

On 2026-12-12 a project member answered the open #3 questions in the working session, after the W0 result above. **These are choices put forward for approval, not frozen values.** W1 still needs the owner's and supervisor's approval of its protocol and budget (Sec. 7, gate A), and the W1 values of #53. Until then, the rules elsewhere in the docs stay as they are. The edits that follow approval are listed at the end.

Accuracy and rules:

- Gate rule: the 95th percentile over the held-out sets, read as "at most one set may miss": the second-largest error must meet the target (`numpy.quantile(errors, 0.95, method="lower")`, which is the second-largest of 20 and of 12). It binds both methods, and the classical sweep uses the same rule on the validation set. The worst-case error is reported beside it. Reason (chosen by the assistant at the member's request, as the option that keeps W0 and W1 comparable): a single extreme parameter set should not decide the whole gate. The rule binds both methods equally, and the sweep under it may also give the classical solver a cheaper grid. This changes the W0 rule (worst case). In practice it mainly helps the PINN, since the classical solver passed W0 with a wide margin, so the worst-case result stays in every table.
- The code's default quantile is NumPy's linear one, which can still fail on one extreme set (second-largest 0.009 and largest 0.05 interpolate to 0.01105 > 1e-2). So the "lower" method needs a config option first.
- Seeds, stop and retries: as for W0. Each attempt has a fixed budget, seeds 0, 1 and 2 of one recipe are trained, the gate judges the seed with the lowest validation error, and there are no retries. The recipe rule was not asked; the W0 rule is the default proposal.
- Validation sets: the 8 Sobol sets plus 4 points 5% of the range in from each corner of the box, so h_top and h_bot in {366.66, 966.67} W/(m² K). Selection then sees the corner region, while the held-out set keeps the exact corners unseen. Reason: W0's two worst held-out errors were at corners that the validation sets never reached.
- Validation reference solves count in S_P for the headline break-even, and N* is also reported without them. Reason: the PINN cannot choose a recipe without them.

PINN training (#24, #26):

- The seed-0 search varies the Robin weight (1, 100, 1000 and 10000 on the top and bottom terms), one network across the layers versus one per layer, width, points and the Adam and L-BFGS phases, and both side-face options (loss and input transform). Every attempt counts in S_P.
- Layers: the published three (z = 0 to 0.10, 0.10 to 0.15 and 0.15 to 0.55 mm). With one network per layer, the interfaces then fall on both z-edges of the power layer, the kind of source edge where W0's single network failed. The components' x-y edges still lie inside the power layer. This goes with the #53 values.
- Fallbacks, declared before any W1 data: if the best plain seed-0 recipe misses the target on the validation set, first try Levenberg–Marquardt on that recipe. If it still misses, try FiLM conditioning. Each step stops as soon as a recipe meets the target, and the recipe rule then runs over every attempt. Neither method is built yet. The member asked for Levenberg–Marquardt only in this case ("if the error is large and not matching the classical solvers").
- Device and precision: a W1 step-cost check on the CPU and the GPU. Training uses the one with the lower energy per step over the boundary, and stays in float64.
- Budgets: estimate first. The W1 step-cost and timing checks give a proposed cap (seed-0 attempts and hours per attempt, then hours and kJ per W1 phase) for approval before tuning starts. These checks are themselves metered runs, so they need the W1 approval or a separate go-ahead.

Predictor, trials and analysis:

- The C3 predictor runs before full training (implementation plan task 13 before 14), so its check is blind. The agreement factor is f = 2. Not yet chosen: `predictor_model`, `predictor_fraction` and `drift_max`.
- Platform: the Windows 11 pilot machine with the Windows Energy Meter and NVML, as in #1 and W0. Reason: the counters were checked there, and W0 and W1 stay comparable. Implementation plan decision 4 still says native Linux.
- Window lengths are set by duration: each sweep window repeats solves until it lasts at least 1 s, and trial blocks last at least 1.5 s on the CPU and 5 s on the GPU, with K set from a short timing run. Reason: W0's sweep windows (4 to 5 ms) were too short to rank settings by energy.
- Warm start: only if time allows, as Sec. 6 already plans; if it is skipped, the paper marks C4 and H8 as not tested.
- Incomplete Cholesky: SciPy `spilu` stays the stand-in, and its limit is stated (its preconditioner is not symmetric, so CG theory does not strictly cover it). The member first chose a true incomplete-Cholesky package. On 2026-12-12 none installs cleanly on the pilot machine (Python 3.13 on Windows): on PyPI, `ilupp` 1.0.2 (2021-04-01) has Windows wheels only up to Python 3.7, and `petsc4py` 3.26.2 and `pyamgcl` 1.0.0.post4 have no Windows wheels.
- Outcome classes: "PINN cheaper at first, classical cheaper later" becomes a sixth class, instead of a field under `no_crossing`.
- Empty boundary: confirmed as #31 and the code have it. Verification and analysis runs may record an empty boundary as `unavailable`, and every other run kind fails on a missing counter.

Still open after these choices: approval of the #53 values (layout, ΔT_ref, output grid), the budget numbers from the estimate, the predictor settings above, whether a wall meter is available, the approvers' names for the W0 approval (Sec. 7), and the Stage 2 items (W1b source subsets, W3, the W2 material source).

Code built now, as options that are off by default so W0 is unchanged (#65):

- a `"lower"` quantile method for the gate and the sweep;
- the near-corner validation points in `parameter_sets`;
- a minimum length for each sweep window.

Trial blocks need no code: K is already a config value, set from a short timing run.

On approval, these follow:

- Code:
  - the sixth outcome class in `crossover.py` and `analyze.py`;
  - the W1 configs that switch the options on;
  - Levenberg–Marquardt and FiLM, only if a fallback is reached.
- Docs:
  - Sec. 6 moves the predictor before full training;
  - methodology Sec. 1 gets the sixth class and Sec. 3 the gate rule;
  - training-pipeline Sec. 5 item 5;
  - implementation plan decisions 3 to 8 and the task 13 note.

## 9. Deliverables

- Validated classical solvers and the parametric PINN code, with tests.
- Trained models or documented training failures within the stated budget.
- Energy and runtime break-even results with uncertainty, including cases with no reliable break-even.
- A comparison table for each problem and accuracy target that keeps accuracy failures separate from qualified measurements.
- The pilot predictor result and its error against the measurement.
- Complete run records, the study electricity ledger, and the hardware and software details.
- The course report (Stage 1) and the journal paper draft (Stage 2).

## 10. Limits of what we will claim

Results hold for the tested problems, parameter ranges, accuracy targets, machine, and software. We will not claim that PINNs win, that a break-even point exists, or that energy and runtime rankings differ, unless the measurements show it. We will cite the existing break-even frameworks and decision rules and state how our work differs from them.
