# Research plan

**Project:** Reaching the energy and computational break-even point between PINNs, and classical solvers.

**Course:** Green Computing. The longer goal is a journal paper.

**Status (2026-12-12):** The goal was widened on 2026-11-30 by the repository owner, after a documented novelty review. On 2026-12-01 the owner approved one real use case for the workloads: steady thermal simulation of 3D chips, taken from the DeepOHeat papers (Section 5). The W0 pilot ran on 2026-12-09: the classical solver passed both targets and the PINN missed both (Sec. 8). On 2026-12-12 the owner approved the W1 protocol with changes and started the W1 runs; the supervisor has not approved it yet (Sec. 7 and 8). Only the W0 pilot records in Sec. 8 are measured results.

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
| 6 | Pilot predictor run for W1, after the seed-0 tuning and before full training (implementation plan task 13 before 14), so its check is blind | Predicted break-even with its interval |
| 7 | Full training of three seeds and the accuracy gate on held-out parameters at 1e-2 and 1e-3 | Gate results, failures recorded |
| 8-9 | Energy and runtime trials for W1, CPU and GPU placement, three or more seeds | Measured break-even with uncertainty |
| 10 | Warm-start check on W1, if time allows | First warm-start result or a recorded reason it was skipped |
| 11-12 | Analysis and course report | Report with measured results and their limits |

### Stage 2: journal version

W1b, W2, and W3 if kept, with the same protocol; the full device-placement comparison; the full warm-start study; a second machine if approved; and the open release (C5). Stage 2 starts only after Stage 1 results are checked.

## 7. Approvals and records

- The repository owner approved the wider goal on 2026-11-30, and the chip thermal use case for W0, W1, and W1b on 2026-12-01. On 2026-12-09 a project member relayed gate A approval of the pilot machine, the W0 protocol and the W0 compute budget in the working session; the names of the approvers were not stated, and the owner should add them here. On 2026-12-12 the owner approved the W1 protocol with changes, approved the W1 values of #53, and started the W1 runs before the supervisor's approval, as an owner decision. The W1 budget cap waits for the estimate runs. Details are in Sec. 8, "W1 protocol, approved 2026-12-12".
- Cloud jobs, paid compute, external uploads, and large runs need explicit approval.
- The submitted proposal in `docs/proposal/` stays unchanged as the record of what was first submitted. It describes the original single-problem study. This plan is the current reference.

## 8. Decisions to freeze during the pilot

- [ ] Machine, counter access (RAPL, NVML), common measurement boundary, and whether a wall meter is available. Decided 2026-12-09 (relayed by a project member): the pilot machine is the Windows 11 PC of the [counter check](../experiments/records/20261209T160936Z-check-counters.json), read through the Windows Energy Meter and NVML; the boundary is the CPU package plus the GPU board (implementation plan decision 4); the W0 budget has no cap in hours or joules, and runs continue until the W0 work is done. For W1 (2026-12-12): the same machine and boundary; the budget cap is proposed from the estimate runs and needs the owner's approval before tuning. Still open: whether a wall meter is available, and that W1 cap.
- [x] Use case and governing equations for W0, W1, and W1b (owner, 2026-12-01; see [model-equations.md](model-equations.md)).
- [ ] Fixed heat-source layout for W1, component shape (check against the DeepOHeat-v1 data files), source subsets for W1b, scaling constant ΔT_ref, and reference-solution grids. W1 values approved 2026-12-12 (#53, [w1-protocol-proposal.md](w1-protocol-proposal.md), `configs/w1-problem.toml`); the W1 reference grids come from the refinement check (#22). Open: the W1b source subsets (Stage 2).
- [x] Single network across the chip layers, or one network per layer joined by interface terms (try both in the pilot and charge both). For W1, approved 2026-12-12: one network per layer is the start, and one network across the layers is tried once on seed 0 ("W1 protocol, approved 2026-12-12" below).
- [ ] Keep or drop W3 before Stage 2; find a source for density and heat capacity before W2.
- [ ] Training, validation, and held-out parameter sets; output grid; accuracy acceptance rule. For W0, decided 2026-12-09 (relayed by a project member): a target passes only if every one of the 20 held-out parameter sets meets it (worst case), for both methods; the classical sweep picks its grid by the same rule on the validation set. For W1, approved 2026-12-12: the same worst-case rule, with four near-corner validation points ("W1 protocol, approved 2026-12-12" below).
- [x] Classical solver candidates and the error-matching sweep (grid sizes and tolerances). For W1: a sparse direct solver, CG with AMG, and CG with `spilu`; the sweep config of #23 sets the grids and tolerances, with windows of at least 1 s ("W1 protocol, approved 2026-12-12" below).
- [ ] PINN architecture range, tuning budget, training budget, number of seeds (three or more), stopping and retry rules. For W0, decided 2026-12-09 (relayed by a project member), before any W0 training run:
  - Stop rule: a fixed budget, as `configs/w0-train.toml` sets it (Adam steps, then an L-BFGS iteration cap, with a time cap); the best L-BFGS state by validation error is kept.
  - Seeds and retries: seeds 0, 1 and 2 of one recipe per target, and no further attempts. The gate judges the seed with the lowest validation error; if it fails, that failure is the W0 result for that target.
  - Recipe rule: the pilot checks run one setting at a time against `configs/w0-train.toml` on seed 0 (Adam only, width 64, 4000 points per Adam step, 8000 L-BFGS points). Per target, the recipe is the one with the lowest training energy over the boundary (CPU package plus GPU board) among those whose validation error meets the target; if none meets it, the one with the lowest validation error, and the gate decides. The held-out set is not used to choose.
  - The check of the insulated sides by loss or input transform waits for W1: the W0 network has no x or y input, so the option changes nothing there.
  - On 2026-12-09 the five checks above all missed 1e-2 on the validation set (lowest error 0.099, from 4000 points per Adam step; [sweep and training records](../experiments/records/)). In every run the loss was dominated by the PDE residual at the heat-layer edges, where the exact θ'' jumps. A project member then asked for longer Adam and L-BFGS budgets, or Levenberg–Marquardt where it applies. Two budget checks were added (10000 and 30000 Adam steps, each with an L-BFGS cap of 10000 iterations), under the same recipe rule.
  - Both longer budgets did worse (best validation errors 0.152 and 0.132): past about 3500 Adam steps the validation error rose while the loss fell, so lowering this loss moved the network away from the solution. On 2026-12-10 the project member chose three weightings of the top and bottom Robin terms instead (100, 1000 and 10000 against 1 for the PDE), on the base budget and under the same recipe rule.
  - Weight 1000 gave the lowest validation error, 0.020, against 0.129 at weight 1 (weight 100: 0.043; weight 10000: 0.021). Before any gate run, the project member chose three more checks on the validation set: weight 1000 combined with 4000 points per Adam step, with width 64, and with both. The recipe rule then runs over all thirteen seed-0 checks.
  - None of the thirteen seed-0 checks met 1e-2 on the validation set. The lowest validation error was 0.0135, from weight 1000 with 4000 points per Adam step and width 64 (`configs/w0-train-bc1000-points4000-width64.toml`), so by the rule that recipe trains seeds 1 and 2 and goes to the gate at both targets.
  - W1's rules were approved on 2026-12-12, under "W1 protocol, approved 2026-12-12" below.
- [x] Query workload, batching, warm-up, repetitions, timing synchronization, idle-power treatment, and uncertainty method. As in the W0 trials (methodology Sec. 6 and 7), with W1 trial blocks of at least 5 s on both placements ("W1 protocol, approved 2026-12-12" below).
- [x] Pilot predictor recipe and the agreement criterion, written down before the full trials. Replaced on 2026-12-23, before any W1 training ("W1 main run settings" below). Approved 2026-12-12: `power_law_floor`, `predictor_fraction = 0.1`, f = 2 ("W1 protocol, approved 2026-12-12" below).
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

### W1 protocol, approved 2026-12-12 (#3)

On 2026-12-12 a project member put forward W1 choices in the working session (#66, with the code options of #67). The same day the owner (@ihmorol) reviewed them with an AI agent (Claude Code) and approved them with the changes marked **Changed** below. The owner also approved the W1 values of #53 (layout, ΔT_ref, output grid G). The supervisor has not approved the W1 protocol yet. The owner chose to start the W1 runs before that approval, and this is recorded here as an owner decision (gate A, implementation plan Sec. 5). The W0 rules above stay as they are.

Accuracy and rules:

- **Gate rule (Changed): the worst case, as in W0.** A target passes only if every one of the 20 held-out sets meets it, for both methods. The classical sweep picks its grid by the same rule on the validation set. The second-largest error and the mean are reported beside the worst case in every table. The member's proposal was "at most one set may miss" (the 95th percentile with NumPy's `"lower"` method). Reasons for keeping the worst case:
  - The proposed rule mainly helps the PINN, since the classical solver passed W0 with a wide margin, and it was put forward after the W0 PINN failed. Sec. 8 says not to change the comparison to favor either method.
  - The sets that miss first are the low-cooling corners (W0: (333, 333) and (1000, 333) W/(m² K)). Those give the hottest chips, the case a thermal designer must get right.
  - W0 used the worst case, so keeping it keeps W0 and W1 comparable.
  - Twenty sets support only a rough claim about how often the method misses. With no miss in 20, the one-sided 95% upper bound on the miss rate is 13.9%; with one miss it is 21.6% (Clopper-Pearson, our arithmetic).
  - It would not have changed W0: the PINN's second-largest held-out error was 3.80e-2, above 1e-2.
  - The `"lower"` option of #67 stays in the code and stays off. The analysis can use it for the "at most one miss" column.
- Seeds, stop and retries: as for W0. Each attempt has a fixed budget, seeds 0, 1 and 2 of one recipe are trained, the gate judges the seed with the lowest validation error, and there are no retries.
- Recipe rule: as for W0. Per target, the recipe with the lowest training energy over the boundary among those that meet the target on the validation set; if none meets it, the one with the lowest validation error, and the gate decides. The held-out set is not used to choose.
- Validation sets: the 8 Sobol sets plus 4 points 5% of the range in from each corner of the box, so h_top and h_bot in {366.66, 966.67} W/(m² K) (`val_near_corner_frac = 0.05` in `configs/w1-problem.toml`). Selection then sees the corner region, while the held-out set keeps the exact corners unseen. Reason: W0's two worst held-out errors were at corners that the validation sets never reached.
- Validation reference solves count in S_P for the headline break-even, and N* is also reported without them. Reason: the PINN cannot choose a recipe without them (training pipeline, C18).

PINN training (#24, #26):

- **Changed: a recipe check on W0 comes first.** The W0 miss came from one smooth network across the heat-layer faces, where the exact θ'' jumps by s = 125. The check splits the W0 network at those faces (`[pinn] split_z_m`): `configs/w0-train-split-bc1000-width64.toml` and `configs/w0-train-split-bc1000-width32.toml`, seed 0 each, then the gate at both targets on the one with the lower validation error. Each W0 training took about 2 minutes. These runs are charged to the W1 tuning ledger, are reported apart, and do not replace the W0 result. Reason: W0 has an exact answer and costs minutes, so it is the cheap place to test the fix before W1 runs that may take hours. Its result guides the W1 search but does not stop it.
- Layers: the published three (z = 0 to 0.10, 0.10 to 0.15 and 0.15 to 0.55 mm) with one network per layer, so the splits fall on both z-faces of the heat sources, the kind of edge where W0's single network failed. The components' x-y edges still lie inside the power layer. One network across the layers is tried once on seed 0 and charged, as the interface item of Sec. 8 asks.
- **Changed: the seed-0 search starts from the W0 lessons.** The starting recipe is one network per layer, Robin and interface weights 1000 against 1 for the PDE, width 64, depth 3, and Adam then L-BFGS in float64. Then one change at a time: weights 100 and 10000; one network across the layers; width 32; more points per step; a longer L-BFGS phase; and the input transform for the sides. Weight 1 is left out, because in W0 it gave a validation error of 0.129 against 0.020 for weight 1000. Every attempt counts in S_P.
- **Changed: fallbacks, declared before any W1 data, in this order.** Each is used only if the best plain seed-0 recipe misses the target on the validation set, and each stops as soon as a recipe meets it. The recipe rule then runs over every attempt.
  1. Exact Robin conditions through an output transform ([Sukumar and Srivastava 2022](../references/sukumar-2022-exact-bc.md): on 2D heat conduction, exact boundary conditions gave about ten times lower error than a standard PINN with boundary loss terms, even though that PINN reached a lower training loss). This removes the boundary weights that the W0 search had to tune, and methodology Sec. 5 already names exact boundary conditions as part of a strong PINN. Cost: each query also needs θ and ∂θ/∂z of the network on the top and bottom faces, so e_P rises a little.
  2. The loss in log form in the quasi-Newton phase ([Urbán et al. 2025](../references/urban-2025-optimization.md): about a hundred times lower loss than training on the loss itself with BFGS; a one-line change).
  3. Levenberg–Marquardt, as the member asked. Limit (our arithmetic): it keeps a P × P matrix, about 5.5 GB in float64 for three width-64 networks (P = 26,307 parameters) and about 0.4 GB at width 32, so it fits only width 32 or less on the pilot machine. No source note covers it yet.
  4. FiLM conditioning ([training pipeline](training-pipeline.md), C14; preprint evidence only).

  None of these is built yet. A fallback that is reached needs its own code PR, with tests, before its runs.
- Device and precision: a W1 step-cost check on the CPU and the GPU. Training uses the one with the lower energy per step over the boundary, and stays in float64.
- **Changed: budget.** The owner chose "estimate first, then approve". Before the W1 seed-0 search, the run agent runs only the W0 recipe check above, the W1 references and the classical sweep, and the W1 step-cost and timing checks. From these it proposes a cap (seed-0 attempts, hours per attempt, then hours and kJ per W1 phase) and waits for the owner's approval before tuning starts. Every run goes into the study ledger.

Predictor, trials and analysis:

- The C3 predictor runs before full training (implementation plan task 13 before 14), so its check is blind. **Changed: its settings are now chosen.** `predictor_model = "power_law_floor"`, the only model built (methodology Sec. 8). `predictor_fraction = 0.1`, the upper end of the 5% to 10% in methodology Sec. 8, for a longer pilot curve. Agreement factor f = 2. `drift_max = 0.01` per block: in the two W0 classical trials the per-query cost varied by 2% to 3% between blocks and the fitted slopes were at most 0.004 per block, so 0.01 (about three times the slope's standard error from that spread, our arithmetic) flags a trend of about 9% over ten blocks.
- Platform: the Windows 11 pilot machine with the Windows Energy Meter and NVML, as in #1 and W0. Reason: the counters were checked there, and W0 and W1 stay comparable. Whether a wall meter is available is still open.
- Window lengths are set by duration. Each sweep window repeats solves until it lasts at least 1 s (`[sweep] min_window_s = 1.0`). **Changed:** trial blocks last at least 5 s on both placements, not 1.5 s on the CPU, with K set from a short timing run. Reason: the whole-boundary energy includes the GPU board counter, which updates every 0.1 s ([counter check](../experiments/records/20261209T160936Z-check-counters.json)), and in the W0 classical trials (blocks of about 1.5 s) its per-query value varied by about 3% between blocks.
- Warm start: only if time allows, as Sec. 6 already plans; if it is skipped, the paper marks C4 and H8 as not tested.
- Incomplete Cholesky: SciPy `spilu` stays the stand-in, and its limit is stated (its preconditioner is not symmetric, so CG theory does not strictly cover it). The member first chose a true incomplete-Cholesky package. On 2026-12-12 none installs cleanly on the pilot machine (Python 3.13 on Windows): on PyPI, `ilupp` 1.0.2 (2021-04-01) has Windows wheels only up to Python 3.7, and `petsc4py` 3.26.2 and `pyamgcl` 1.0.0.post4 have no Windows wheels.
- Outcome classes: "PINN cheaper at first, classical cheaper later" becomes a sixth class, instead of a field under `no_crossing`.
- Empty boundary: as #31 and the code have it. Verification and analysis runs may record an empty boundary as `unavailable`, and every other run kind fails on a missing counter.

Run settings chosen by a project member on 2026-12-12, before the W1 runs they govern. The approved protocol leaves them to the run configs, and the run agent put each one with the evidence of a setup probe (a few unrecorded solves on `configs/w1-problem.toml`, not a study result):

- **Values on G at layer interfaces (#70).** Under the earlier `classical.on_grid`, no reference grid sequence that fits on the pilot machine passed the reference check. The cause was the linear interpolation between cell centres across the z = 0.10 mm interface, where k jumps from 20 to 1: it is first order on that plane of G. `on_grid` now uses the scheme's flux-continuity face value there, which also keeps coarse classical grids from looking less accurate than they are. W0 has one layer and is unchanged.
- **Reference grids (#22).** 50 × 50 × 44, 100 × 100 × 88 and 200 × 200 × 176 cells (ratio 2 on every axis), CG with a fixed smoothed-aggregation AMG hierarchy at rtol 1e-10, in `configs/w1-reference.toml`. The finest grid has 7.04 million cells and needs about 6 GB.
- **Sweep grids (#23).** 25 × 25 × 11, 25 × 25 × 22, 50 × 50 × 22, 50 × 50 × 44, 100 × 100 × 44 and 100 × 100 × 88 cells, with LU, CG with AMG (fixed and per query) and CG with `spilu` at rtol 1e-3 and 1e-6, as in W0. LU runs only up to 110,000 cells (`[sweep] max_cells`, #70), because one LU solve took 43 s at 110,000 cells and 97 s at 220,000 in the probe. The settings above the cap are listed in the record as skipped.
- **PINN points and side weight (#24).** The approved starting recipe does not fix them. Per Adam step and in the fixed L-BFGS set: 1334 interior points per layer (about 4000, as in the W0 best recipe), and 400 each on the top face, the bottom face, each interface and each pair of side faces. The side term has weight 1000, like the Robin and interface terms. The W1 step-cost runs use these values.

### W1 estimate runs, 2026-12-12 (steps 1 to 4 of the hand-off on #3)

All runs went through `configs/queues/w1-estimate.toml` on the pilot machine. Each record is in `experiments/records/` and in the study ledger. Energies are the CPU package counter plus the GPU board counter, the boundary of implementation plan decision 4.

- **W0 recipe check (#24).** The W0 network split at the heat-layer faces reached a validation error of 1.34e-3 at width 64 (`20261212T142025Z-train-pinn-seed-0`, 126 s, 13.6 kJ) and 2.07e-3 at width 32 (`20261212T142236Z-train-pinn-seed-0`, 84 s, 8.9 kJ). The same recipe and seed without the split, the W0 pick, had 0.0135 (`20261209T182427Z-train-pinn-seed-0`). The width-64 model passes the worst-case gate at 1e-2 and misses 1e-3 (`20261212T142737Z-gate-pinn`, `20261212T142741Z-gate-pinn`): the worst held-out error is 3.64e-3 at h = (333.33, 333.33), the second-largest 3.03e-3 at (1000, 333.33), the mean 1.06e-3. The two worst sets are again the low-cooling corners. These runs count in the W1 tuning ledger. The W0 result stays as it was.
- **W1 references (#22).** `20261212T145428Z-make-reference` passed its check. The estimated reference error on G is 2.36e-5, about 42 times below 1e-3. The observed order is 2.094 for every one of the 32 sets, and a solve at rtol / 10 changes the result by 2.0e-13. Its solves took 326 s for the validation sets and 528 s for the held-out sets.
- **W1 classical sweep (#23).** `20261212T151312Z-sweep-classical` ran 40 settings and skipped LU on the two largest grids. The cheapest passing setting is the same by energy and by runtime: CG with a fixed AMG hierarchy at rtol 1e-3, on 25 × 25 × 11 cells for 1e-2 (worst validation error 2.07e-3, 73.8 ms and 4.57 J of package energy per query) and on 25 × 25 × 22 cells for 1e-3 (8.68e-4, 79.1 ms, 5.07 J). CG with `spilu` stalled at its 1000-iteration cap on every grid, so it failed every target. Of the 79.1 ms, 69.7 ms is the interpolation to G (`on_grid` finds the cell and weights of every point of G again in every query); the solve takes 8.5 ms.
- **W1 step cost (step 4).** Per Adam step, as the Adam window over 200 steps: 0.107 s and 11.0 J on the CPU at width 64 (`20261212T153615Z-train-pinn-seed-0`), 0.063 s and 6.5 J on the CPU at width 32 (`20261212T153648Z`), 0.103 s and 13.7 J on the GPU at width 64 (`20261212T153709Z`), 0.080 s and 10.5 J on the GPU at width 32 (`20261212T153738Z`). The Adam window also holds three validation passes; without them (our arithmetic from the same records) a step takes 0.061 s and 6.2 J, 0.043 s and 4.3 J, 0.089 s and 11.2 J, and 0.074 s and 9.5 J. Both readings rank the CPU first at both widths, so W1 training runs on the CPU.
- **Query timing (step 4).** The validation window of each step-cost run holds 12 queries on G. Per query: 0.256 s and 26.6 J (CPU, width 64), 0.114 s and 12.0 J (CPU, width 32), 0.081 s and 13.7 J (GPU, width 64), 0.034 s and 5.8 J (GPU, width 32). These windows also compute the error against the references, so they are upper estimates of a query, not trial results. For blocks of at least 5 s with some margin, K would be 40, 60, 80 and 200 for the PINN in that order, and 80 for both classical settings (multiples of the 20 held-out sets). K is set again for the recipe the search picks, and for the classical settings after the interpolation change below.

Proposed W1 cap, waiting for the owner's approval (#3). Arithmetic from the records above. The W1 starting recipe uses the W0 best budget, 2000 Adam steps and up to 2000 L-BFGS iterations (2500 evaluations), with a validation pass every 100. On the CPU at width 64 that is about 7 minutes and 40 to 45 kJ per attempt, against 2.1 minutes and 13.6 kJ for the W0 split check.

| Phase | Cap |
|---|---|
| One seed-0 attempt | `budget_s = 3600` (1 h), about 9 times the estimate, so the longer L-BFGS and more-points variants fit |
| Seed-0 search (#24) | 12 attempts: the starting recipe, the 7 one-at-a-time changes, and up to 4 fallback attempts; at most 12 h and 4,540 kJ |
| C3 predictor (#25) | pilot training at 10% of one attempt per pilot; at most 1 h and 400 kJ |
| Seeds 1 and 2, gate (#26) | at most 2.5 h and 950 kJ |
| Trials (#27) | at most 1 h and 500 kJ |
| Warm start (#28), if time allows | at most 1 h and 500 kJ |
| W1 in all | at most 17.5 h and 6,890 kJ (about 1.9 kWh), with the expected use far lower |

The kJ caps use 105 W, the package plus GPU board power of the CPU step-cost run at width 64 (2197 J over 21.4 s, about 103 W) rounded up, and 135 W for the trials and the warm start, the same power of the GPU step-cost run at width 64 (2737 J over 20.7 s, about 132 W) rounded up.

Points for the owner before the next steps:

- **The classical query cost is inflated by the interpolation (blocking before the predictor and the trials).** The PINN builds its query input on G once at setup, while `classical.on_grid` finds the cell and the linear weights of each of the 571,256 points of G again in every query: 69.7 of 79.1 ms. G and the grid are fixed, so the weights can be built once at setup, charged to S_C, and applied as one sparse product per query, a valid reuse. In a setup probe (not a recorded run) on the 25 × 25 × 22 grid, such a product gave the same values as `on_grid` in 2.9 ms against 71 ms. Without that, e_C is several times too high, and the predictor reads e_C from the sweep. Proposed: that code change with tests, then the sweep again (about 25 minutes), before step 7.
- **An early signal, not a result.** The sweep metered only the CPU package. Adding the idle GPU board (about 16 W in the CPU step-cost runs, our arithmetic) puts a classical query at about 5.8 J for 1e-2 and 6.3 J for 1e-3 on the same boundary as the PINN figures above. Three of the four PINN placements then cost about 2 to 5 times as much per query, and the GPU at width 32 (5.8 J) about the same. The classical cost will fall after the change above. If the trials confirm this, W1 may have no crossing whatever the training cost.
- The 1e-3 classical setting passed the validation set with a worst error of 8.68e-4, close to the target. The held-out gate decides.
- PR #70 (the `on_grid` interface fix and the LU cap) was not merged into `main` when these runs were made; they used it from the run branch.

### W1 main run settings (#79)

Written on 2026-12-23, before any W1 tuning, training or trial. The owner approves this part by merging the PR that adds it, and no W1 run starts before that. `scripts/run_w1.py` runs every step from `configs/w1-run.toml` and makes the choices between runs by the rules above and here. This file must not change while the run is on, because `analyze.py` refuses records made under different versions of it.

- **Cap.** At most 12 h and 4,800 kJ for all of W1, and 1 h for one attempt. This replaces the 17.5 h and 6,890 kJ proposed above. The cap is a stop limit: the script starts no step beyond it, and only time inside a run counts. The expected time is about 2 to 4 h (our estimate). The new training step has not been timed on the RTX 3070 yet. The prediction step measures it, and the log then gives the expected training time.
- **Power cuts and other stops.** The state is the saved records, so the same command carries on after any stop. Only the step that was cut off is lost and starts again from its beginning, with the same seed and settings. The longest steps are the references (about 15 minutes) and the residual recipe (at most about 22 minutes at the step costs of 2026-12-12). A run that was cut off gets a `stopped` record with its energy up to the last saved reading, so up to about 10 s can be missing. It counts in the study ledger and in the cap, but not in S_P, because a power cut is not a cost of the method. The report lists every such run.
- **Trial groups.** The trials of one target run in one go. If a stop cuts a group in two, the whole group runs again, so that both methods are measured in one session. The trials of the cut group stay in the records and are not used.
- **LU cap in the sweep (#76).** LU runs only up to 20,000 cells instead of 110,000. At 110,000 cells one LU solve took 43 s, so it cannot be the cheapest setting. The skipped settings are listed in the record.
- **What is saved for figures.** Every run keeps a power trace (`power.csv`: energy per counter about once a second, with marks where each window starts and ends). Trainings also keep each loss term at every step and the error of each validation pair at every check, and trials keep the time of every query. Models are saved, so temperature fields and error maps can be made later without a new run.
- **No fallbacks in this run (a change to the approved protocol).** The search has the 5 recipes below. If none is good enough at a target on the validation set, the recipe with the lowest validation error goes to the gate, and a miss is the result for that target. The four fallbacks of 2026-12-12 were made for the residual loss and are not built. The paper must state this as a limit.
- **No warm start in this run.** It was planned only if time allows. The paper marks C4 and H8 as not tested.
- **Device (changed, owner decision of 2026-12-23): all PINN work on the RTX 3070.** The probe, the training, the validation, the gate and the queries run on the GPU. This replaces the rule "train on the device with the lower energy per step", which had picked the CPU on 2026-12-12 (11.0 J per Adam step against 13.7 J at width 64). That measurement was made with a step of about 4,800 small operations, for which a GPU mostly waits. The step now computes the same residuals with forward derivatives in about 800 larger operations. Tests compare it with nested autograd, on the GPU too when there is one.
- **The classical solver stays on the CPU.** Its systems are small (1,100 to 13,750 cells for the settings that passed in the setup probe), no tuned GPU solver is available here, and methodology Sec. 6 allows a GPU solver only if it is not a weak baseline. The CPU package and the GPU board are counted for both methods.
- **Not tested because of this:** the effect of the PINN device (H6). The PINN on the CPU is not measured in this run.
- **Accuracy targets: 1e-2 is the main one, 1e-3 the strict one (unchanged).** The same trained models are judged at both, so the order costs nothing. Both are needed: a classical query gets more expensive when the target is tighter, while a PINN query costs the same, so the tighter target is where a PINN query can save something, if the PINN reaches it. A lower target (1e-4) cannot be tested now, because the reference error is 2.4e-5 and must be ten times below the target. A looser one (5e-2) would not make the classical solver cheaper, since its coarsest grids already do better.
- **Closed-form mean, for both methods (new).** With insulated sides and one cooling coefficient per face, the mean of the temperature rise over x and y obeys a 1D problem that has a closed-form solution for every layout (`problems.lateral_mean`). On its own, without a network, it is within 1.3% to 3.2% of the W1 validation fields (relative L2, setup probe). With `mean_part`, the PINN learns only the rest. The classical solver starts CG from the same closed form. A query adds it at almost no cost, because its parts on G are fixed. Two consequences: the PINN is still trained from the equation alone, but it is a PINN with a known part taken out, and the paper must say so; and a target of 1e-2 is close to what the 1D formula gives for free, so 1e-3 is the target that tests a method. The error of the formula alone is reported beside both.
- **A limit to state.** W1 is a box with flat layers and even cooling. For exactly this shape there are special solvers (cosine series in x and y) that would be faster than CG with AMG, which works for any layout and shape. We do not test one. So the result compares a PINN with a strong general solver, not with the fastest possible method for this shape.
- **Safety in the recipe choice (changed).** The rule takes the cheapest recipe that meets the target on the validation set. Such a recipe can meet it only just and then miss the held-out gate: in W0 the worst held-out error was 2.7 and 3.6 times the worst validation error. A recipe now counts as good enough only at half the target. The gate itself is unchanged.
- **Training loss (changed): the energy of the field.** Steady heat conduction has a minimum principle: the solution is the function with the lowest energy E(θ) = ∫ κ/2 |∇θ|² − s θ dV + ∫ κ/(2p) θ² dA over the cooled faces. The network is trained to lower E. It is still trained from the physics alone, without any solution. This is the energy form of a PINN, also called deep Ritz. [Sukumar and Srivastava 2022](../references/sukumar-2022-exact-bc.md) use it on heat conduction problems beside the residual form, and [Wang et al. 2026](../references/wang-2026-pretrain-fem.md) train a physics-only model with an energy loss. The original Deep Ritz paper has no source note yet, so it must be checked before it is cited. Reasons:
  - The usual loss needs second derivatives, and s jumps at the 40 vertical edges of the ten sources. A smooth network cannot follow a jump, which is what stopped the W0 pilot. The energy needs first derivatives only.
  - The insulated sides, the cooling conditions and the heat flow between layers hold at the minimum by themselves. So there are no loss terms to weigh against each other, and the question of how the weights were chosen does not arise for the main recipe.
  - It was tested on a development chip, not on W1: the same materials and cooling range, another layout of 7 sources. After 2,000 Adam steps each, the worst validation error was 54% for the usual loss, 7% for the usual loss with the closed-form mean, and 0.5% for the energy loss with the inputs below (0.5% on 20 held-out pairs). A larger network reached 0.2% after 4,000 steps. The closed-form mean alone gives 2.2% there. These runs were made on another PC, on the CPU, and were not metered. They are method development, not study results, and their electricity is not in the ledger. The settings were fixed from these runs. After that, an end-to-end check of the code trained three very small networks for a few seconds each on the W1 layout with a small output grid. Its validation errors were seen, and no setting was changed because of them.
- **Network inputs (changed).** One network for the whole chip. x and y enter as cosines, which have no slope at the insulated sides and let the network form small hot spots. z enters as one coordinate per layer, so the field is continuous and can bend where two layers meet. On the development chip the error stayed above 1.1% without either of them. The output is scaled by 0.1, because the part that is left after the mean is of order 1 K and ΔT_ref is 10 K.
- **Training length and precision (changed).** The start has 10,000 Adam steps in float32, with a learning rate that falls from 3e-3 to 3e-5. Published work on similar problems uses 5,000 (DeepOHeat, cooling case) to 20,000 (PINNacle; Grossmann et al. 2024, 3D Poisson). L-BFGS is left out for the energy loss: on a fixed set of points the energy has no minimum between the points. Validation runs every 500 steps.
- **Loss weights of the comparison recipe.** The usual loss has weights. The PDE residual has the size of the scaled heat source s, and every other residual has the size of θ. For equal shares the other terms need the weight mean(s²) / mean(θ²), which is 683 for W1 with equal points per layer, so 700 is used. The same rule gives 1,496 for the W0 pilot, whose search had found 1,000 to be the best of 1, 100, 1,000 and 10,000 before the rule was written down.
- **Search recipes.** Every recipe is charged to S_P, so the list is short and each one answers a question. *start*: width 96, 12 cosines, 10,000 steps. *small*: width 48, 8 cosines, for cheaper queries; is it enough for 1e-2? *long*: three times the steps; does more training help? *large*: width 160, 16 cosines, twice the steps; what does 1e-3 need? *residual*: the usual PINN with the weighted residual loss, one network per layer, Adam then L-BFGS (10,000 each) in float64, without the closed-form mean; how much does the new loss change? The one-network, width-32, more-points and side-transform variants of 2026-12-12 were changes to the residual recipe and are left out.
- **Query precision and speed, both methods (changed).** Both methods return the answer on G in float32, which changes it by about 3e-7. PINN queries run in float32, because the RTX 3070 has 1/64 of its speed in float64, and in blocks that fit the CPU cache. In a timing check on another PC this made a PINN query on the CPU about 3 to 4 times faster; on the GPU it is not timed yet. The classical solve stays in float64. A float32 solve was not tried, which is a limit on the classical side.
- **Classical candidates (changed).** The sweep adds 5 × 5 × 11, 10 × 10 × 11 and 15 × 15 × 11 cells and rtol 1e-1, 3e-2 and 1e-2, and drops the two 100 × 100 grids and rtol 1e-6, which were never close to the cheapest on 2026-12-12. The old list started at a grid that is about four times more accurate than 1e-2 needs. In a setup probe (not a recorded run) 10 × 10 × 11 cells met 1e-2 in about a quarter of the time of the old choice. Interpolation to G is done axis by axis. Sweep windows last at least 5 s.
- **Interpolation (#76).** `classical.interpolation` builds its weights once per grid, at setup, and a query applies one small matrix per axis. The solver check (gate V), the references and the sweep run again on this code.
- **Boundary.** The references and the sweep now meter the GPU board too. Without it, the predictor could not read e_C and the validation references could not be added to S_P over the same boundary as the training.
- **What S_P holds.** The seed-0 search, the W0 recipe check of 2026-12-12 and the validation references, plus the mean cost of the three attempts over their pass rate. The seed-0 run of the picked recipe counts once, as an attempt. N* without the validation references is reported beside it. The step-cost runs, the prediction and the held-out references stay in the study ledger only.
- **Gate.** All three seeds are gated, because the pass rate needs them. The seed with the lowest validation error is the deployed one, and it alone decides whether the PINN passes the target.
- **Predictor (replaces `power_law_floor`).** The old method extrapolated the cost to reach a target. But every attempt has a fixed budget, so that number is not what S_P holds, and the prediction could not be compared with the measurement. The new one runs after the sweep and before any training:
  1. *Query test.* The cost of a PINN query does not depend on the weights, so the untrained network gives e_P, from a window of at least 5 s. If e_P is not below e_C, the prediction is "no break-even", whatever the training costs.
  2. *Training cost.* A probe of 500 Adam steps and 500 L-BFGS iterations per recipe gives the cost of one step, one iteration and one validation check. S_P is the sum over the planned steps of all recipes, plus the parts that are already measured.
  3. *Answer.* N* for each recipe, target and device, in J and in s, at pass rates 1, 2/3 and 1/3. It also says whether N* is below 1,000, the length of the layout search in DeepOHeat-v1. Query costs within 5% of each other are "too close to call".

  It is conditional: it says where the break-even point is if the PINN reaches the target. It does not predict the accuracy. The check compares the row of the recipe that the search later picks: the same answer to "is there a break-even point?", and N* within a factor of 2 (unchanged). It also gives predicted over measured for S_P, S_C, e_P and e_C, so a miss can be traced.
- **Trials (changed).** Each method and device gets two trials of 10 blocks per target, in mirrored order: classical, PINN, PINN, classical. A slow drift of the PC then adds the same to both methods. The blocks of the W0 trials varied by 2% to 3%, so 20 blocks give a standard error of about 0.6% of a mean, and a difference of about 2% between two query costs can be seen (our arithmetic). Blocks are sized for about 10 s, so that none falls below 5 s, the minimum of [Yang et al. 2024](../references/yang-2024-nvml-power-sensor.md). The classical solver uses 1 thread. On the GPU, 1.25 s of uncounted queries come before each block. A PINN query on the GPU includes the copy of its answer to host memory, where the classical answer already is.
- **Classical trials at a missed target.** The classical solver is measured wherever it passed, as in W0, also when the PINN missed. No N* is given there.

Still open: the supervisor's approval, whether a wall meter is available, the approvers' names for the W0 approval (Sec. 7), and the Stage 2 items (W1b source subsets, W3, the W2 material source).

Code and configs:

- Built: the `"lower"` quantile method, the near-corner validation points and the minimum sweep window (#67, off by default, so W0 is unchanged), and `[pinn] split_z_m` with the two W0 recipe-check configs (#68).
- Set by the run agent in the W1 configs it writes: `[gate] rule = "worst"`, `[sweep] min_window_s = 1.0`, and trial blocks of at least 5 s. `configs/w1-problem.toml` holds `val_near_corner_frac`, and `configs/w1-analyze.toml` holds the boundary counters and the predictor and drift settings.
- Built for the main run (#79): `scripts/run_w1.py` with `configs/w1-run.toml`, the interpolation weights, the sixth outcome class (`cheaper_at_first`), the second-largest error in `analysis.json`, and the S_P parts named above.
- A fallback's code only if it is reached.

### W1 rerun (#79)

Written on 2026-12-24, after the W1 main run (PR #81) and before any run of this part. No run starts before the owner approves it: the owner merges the PR that adds it, or writes the approval on #79 if someone else merges. `scripts/run_w1_rerun.py` runs every step from `configs/w1-rerun.toml`. This file must not change while the run is on. The supervisor has not approved W1. The owner decided on 2026-12-24 to go ahead with the team's own choices.

**Why.** In the main run no target had a break-even point in runtime, and energy had no outcome because of drift. A check of that run (2026-12-24) found that the records are complete and that the accuracy results hold against a separate series solution of W1. It also found that our own choices decided part of the result, on both sides:

- **The PINN was trained far too long at 1e-2.** All eight trainings with the energy loss had a validation error of 5e-3 or less after 500 to 1,000 steps. For the recipe `small` that took about 16 s and 1.8 kJ, but each attempt ran on to about 265 s and 32 kJ. The solver was matched to its target, and the training was not.
- **The PINN paid for recipes that its target did not need.** At 1e-2 the four other recipes were 80% of S_P. At 1e-3 failed seeds were 31%.
- **The best model was thrown away.** At 1e-3 the last state was worse than the best one in 5 of 8 trainings. Seed 2 of `large` had 7.5e-4 at one check, ended at 1.26e-3 and missed the gate.
- **The two methods did not answer in the same way.** The solver answered from 1,100 cells (1e-2) and 13,750 cells (1e-3) and filled in the 571,256 points of G. The PINN was evaluated at every point of G.
- **The solver was not the best one for this chip.** A direct solver for even layers was named as a limit and not tested. It is about eight times faster at 1e-3 (setup check below).
- **Other programs used the GPU** during 7 of 40 classical blocks, which made the energy check fail.
- **The energy of our own devices was not reported.** Methodology Sec. 6 asks for it beside the whole boundary. When the saved records of the main run are read that way (our calculation on 2026-12-24, after the result was known), all four classical trials meet the drift limit (0.004 at most), and energy has an outcome: no break-even at either target. e_C is then 0.070 J at 1e-2 and 0.351 J at 1e-3, against 0.107 J and 0.563 J with the idle GPU board.
- **The classical sweep was not charged to S_C,** although [training-pipeline.md](training-pipeline.md) Sec. 5 asks for it.

**This is a change after seeing a result, and the paper must say so.** The aim is not to find a break-even point. It is that neither method does more work than its target needs, by the same rules, and then to report what comes out. The results of the main run stay in the records and in the paper as the first measurement.

What stays the same: the workload, G, the parameter sets, the targets, the worst-case gate, the machine, the boundary, the drift limit, the bootstrap, and the network and energy loss of the main run.

Rules for both methods:

- **Grid.** Each method may answer on any grid of one shared list and fills in G from it. The list for the PINN has two larger grids, because its error falls more slowly with the grid.
- **Fill.** Both use the same function, `classical.interpolation`: cubic splines in x and y, and the closed-form mean at every height of G, so only the rest is interpolated. In z the PINN may also use a cubic inside each layer. The solver may not, because on the validation set that made it less accurate on every grid we tried.
- **Margin.** A setting counts as good enough only if its worst validation error is at most 0.9 of the target. In the 8 gates of the main run the worst held-out error was 1.03 to 1.11 times the worst validation error.
- **Choice.** Per target, the cheapest passing setting on the validation set, once by energy over the whole boundary and once by runtime. J is read from the first and s from the second. Then the held-out gate decides.
- **Threads.** One CPU thread for both in every query.
- **Sweep cost (changed on 2026-12-24, before any run of this part).** The headline leaves out the search for the cheapest query setting of both methods. `with_sweeps` charges both, the PINN sweep to S_P and the classical sweep to S_C, and is reported beside it, as training-pipeline Sec. 5 asks. The first version of this plan had it the other way round. A dry run with fake counters showed the problem: every setting is timed for at least 5 s, so a sweep costs mostly the length of our measurement. With 68 settings the solver would then have had a higher setup cost than a short PINN training, and the PINN would have looked cheaper from the first query. The search for PINN recipes stays in S_P, because its cost is real training.

Training of the PINN:

- **Stop at the target.** A training ends when two validation checks in a row are at or below 0.7 of the target. The rest is left for the error of the query grid.
- **Keep the best model** of all checks, not the last one.
- **Recipes in order, for each target on its own.** Seed 0 of each recipe is trained in this order until one has a best validation error of at most 0.85 of the target: `small`, `start` at 1e-2, and `long`, `large` at 1e-3. Seeds 1 and 2 of that recipe follow. If no recipe gets there, the best one goes to the gate. A target pays only for its own search.
- The residual recipe is not trained again. Its result (37.5%) is in the main run.
- **References** are made again by the direct solver on the same three grids, with the same refinement check. In a setup check the 12 validation cases took 5 s instead of 538 s, with the same error estimate (2.3e-5) and an error of 1.7e-5 against the series solution.

**What S_P holds, in two readings.** The recipe lists were written after we had seen the main run. So `analysis.json` gives the headline, which is what someone pays who follows the lists (search, attempts over the pass rate, validation references), and `with_earlier_search`, which adds every W1 training of the main run and the W0 recipe check. The paper must give both. The first answers "what does it cost with a known recipe?", the second "what did it cost us?".

**The solver ladder (added on 2026-12-24, before any run of this part; owner decision to strengthen W1 instead of building W2).** The same trained networks are compared with five ways to run the classical solver. Each step has one weakness less than the one before, and the networks stay the same, so the change of N* from step to step comes from the solver alone. Each step chooses its own cheapest grid, method and tolerance. A step does not have to be faster than the one before: in a dry run, steps 3 and 4 cost the same at 1e-2. All five meet the accuracy target, and each one is swept, gated and measured apart.

The reason: a weak baseline is known to make a learned solver look better ([McGreivy and Hakim 2024](../references/mcgreivy-hakim-2024-weak-baselines.md) redid ten studies with stronger solvers, for speed), and [Zhang et al. 2026](../references/zhang-2026-breakeven-complexity.md) match the error before they count a break-even point, for models trained on solver data and in time. In the papers we read and in two searches on 2026-12-24, we did not find a study that changes the solver step by step for one network trained from physics only and measures how far the break-even point moves, in energy. That is what the ladder adds. It also tests the quick check where the answer should be "yes", which the main run could not do.

- **`fine`** (step 1) solves on cells of 0.01 mm (100 x 100 x 55), the spacing of G and of the published test grid of this chip, and builds its matrix and AMG hierarchy again for every query. This is what happens when a solver is called afresh for each design on the grid of the wanted answer. Its error is about 100 times below 1e-2, so accuracy is not matched.
- **`matched`** (step 2) uses the cheapest grid, method and tolerance that meet the target, and still builds everything again for every query.
- **`solver`** (step 3) builds once what does not change with the cooling. It starts CG from the closed-form mean, as in the main run. A query now changes only the diagonal of the matrix, and `cg_lu` can reuse one LU factor made at the centre of the h box. It works for any shape of chip.
- **`stored`** (step 4) also keeps one solution from setup and starts CG from its pattern. Each query still checks the residual of its own system. It also works for any shape.
- **`transform`** (step 5) is a direct solver for a box with insulated sides and even layers. Cosines in x and y split the matrix into one small system in z per mode, and h changes only two entries of each. It gives the solution of the same equations as LU up to rounding, without iterations. It does not work for other shapes. This is the strongest solver we know for W1, so the main statement of the paper is made against it. Steps 3 and 4 show what holds for a general solver. Steps 1 and 2 are not our baseline, and no result against them may be given without the result against step 5 beside it.

One pass over the 20 held-out pairs takes more than a minute with `fine`. Its blocks therefore hold only as many queries as 10 s need. Every block draws its own random order of the pairs.

**An important finding from the setup checks.** With one stored solution, 25 × 25 × 22 cells reach a worst validation error of 9.4e-4 without a single CG iteration. After the mean is taken out, the temperature pattern of W1 changes very little with the two cooling values. So a W1 query is almost answered by one stored solution and a formula. This limits what any trained model can save on W1, and the paper must say so. Moving heat sources (W1b) would break this shortcut, but it would not make the solver slow, because the matrix stays the same.

Setup check on another PC (AMD Ryzen 5 5600G, one CPU thread, validation set only, against the series solution; not metered, not a study result). The errors repeat exactly. The times are rough and must not go into the paper as results.

| Target | Method | Points per answer | Worst validation error | Whole answer |
|---|---|---:|---:|---:|
| 1e-2 | main run, solver | 1,100 | 3.81e-3 | 1.4 ms |
| 1e-2 | rerun, `solver`, 5 × 5 × 11 | 275 | 8.87e-3 | 0.6 ms |
| 1e-2 | rerun, `transform`, 5 × 5 × 11 | 275 | 8.84e-3 | 0.5 ms |
| 1e-2 | rerun, PINN on the CPU, 5 × 5 × 11 | 275 | 8.97e-3 | 0.6 ms |
| 1e-3 | main run, solver | 13,750 | 9.42e-4 | 7.6 ms |
| 1e-3 | rerun, `solver`, 25 × 25 × 22 | 13,750 | 7.14e-4 | 7.3 ms |
| 1e-3 | rerun, `stored`, 25 × 25 × 22 | 13,750 | 7.47e-4 | 3.2 ms |
| 1e-3 | rerun, `transform`, 20 × 20 × 22 | 8,800 | 8.57e-4 | 0.9 ms |
| 1e-3 | rerun, PINN, 30 × 30 × 22 | 19,800 | 8.85e-4 | GPU not timed |
| both | rerun, `fine`, 100 × 100 × 55 | 550,000 | 8.8e-5 | 2,700 ms |
| 1e-2 | rerun, `matched`, 5 × 5 × 11, LU | 275 | 8.84e-3 | 1.6 ms |
| 1e-3 | rerun, `matched`, 20 × 20 × 22, CG with AMG | 8,800 | 8.63e-4 | 33 ms |

From step 1 to step 5 one answer gets about 5,000 times faster at 1e-2 and about 3,000 times at 1e-3 (our arithmetic from this table).

**The quick check.** After the solver sweeps and before any training, `predict_break_even.py` times queries of untrained networks on the grid that `transform` uses, and a short probe of each recipe. It gives one answer per target for each step of the ladder, once with the PINN on the GPU and once on the CPU, because the trials use the cheaper device. The recipes are probed once per target, on the GPU. This is the best case for the PINN, because it assumes that the network itself makes no error. It says whether a PINN answer can be cheaper at all. In the main run this check said "no break-even" before training, and the measured runtime agreed at both targets. We judge it on two points: does it give the same "yes" or "no" as the measurement, and, where both say yes, how far is the predicted break-even point from the measured one? The fixed rule stays: right means the same answer and within a factor of 2. We expect it to be too high, because trainings may now stop early and the check counts every recipe with its full budget. Two things work the other way. The check assumes that every attempt passes the gate, and that the PINN can use the grid of the solver. So `ratio_at_pass_rate` gives the comparison again at the measured pass rate.

What we expect, written down before the run so that it can be checked (estimates, not results):

- Against `fine`: a break-even point at both targets, after some tens to a few hundred queries at 1e-2 and some hundreds to about 2,000 at 1e-3. The planned layout search has 1,000 queries.
- Against `matched`: a break-even point at both targets, after some tens of thousands to a few hundred thousand queries.
- Against `transform`: no break-even point at 1e-3. At 1e-2 the two queries cost about the same, so none, or one that cannot be told apart from none.
- Against `solver` at 1e-3: the PINN on the GPU may be cheaper in time. Then a break-even point exists, probably after hundreds of thousands of queries.
- S_P at 1e-2 falls from 408 kJ to a few tens of kJ or less.

How to read the outcome:

| Outcome | What the paper says |
|---|---|
| Break-even against all five steps | N* with its interval for each, how it grows from step to step, and how far it is above the 1,000 queries of the layout search |
| Break-even against the first steps only | The step where it disappears, and that the answer depends on the solver. Whether a PINN pays back on W1 is answered with step 5: it does not |
| No break-even at any step | None on W1, even against a solver that is run without care for its cost |
| The PINN misses the gate | A miss at that target. No other grid or recipe is tried after the gate |

Measurement:

- **The GPU belongs to this run** from its first step to its last one, and nobody else uses it ([methodology, Sec. 6](methodology.md#6-measurement-protocol)). The script asks the driver to reserve it and gives it back at the end. If the driver refuses, the log says so and the run goes on.
- Every step first waits, for 10 minutes at most, until the idle GPU board draws 20 W or less. The wait is outside the metered window, so it is in no cost, and it uses idle readings only, so it cannot choose between results. A step that starts anyway has a warning in its record.
- If the GPU board goes above 20 W in a block of a method that does not use it, the record names the block, its power and the programs on the GPU. The block is kept.
- All settings of one target run in one group, there and back, so a slow drift adds the same to each.
- Energy has two rows for every result: our own devices (`active_devices` in `analysis.json`), and the whole boundary. Neither replaces the other. If only the whole boundary drifts because another program used the GPU, the row of our own devices still has an outcome.
- `analysis.json` also gives the result with the sweeps of both methods, and the result with the training attempts only (no search or references).
- The drift limit of 0.01 stays. If a trial drifts again, that is reported and the trial is not repeated.
- **Cap:** 5 h and 1,800 kJ. The expected time is about 3 to 3.5 hours (our estimate from the steps of the main run and the setup check; up to 45 minutes of it are the three trainings at 1e-3, and about 40 minutes are steps 1 and 2 of the ladder).

Limits to state:

- The held-out set is the same as in the main run. Its errors were seen there, and the check of 2026-12-24 also looked at held-out errors of coarse PINN answers with the linear fill. The settings here are chosen on the validation set, but the margins and the recipe lists come from the main run.
- `transform` also makes the references, on a much finer grid with a refinement check. The series solution, which shares no code with it, agrees with them.
- A reduced model from several stored solutions is not tested. It could make a classical query cheaper still.
- The PINN levels off near 1e-3. Longer training or a larger network did not change that much in the main run.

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
