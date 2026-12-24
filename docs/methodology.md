# Methodology

**Project:** Reaching the energy and computational break-even point between PINNs, and classical solvers.

**Status (2026-12-01):** Design only. Workloads changed to the chip thermal use case on 2026-12-01 (owner decision). No run has been done. Items marked "candidate" are proposals to confirm or replace during the pilot. The [research plan](research-plan.md) holds the goal, stages, and approvals. The [gap analysis](literature/gap-analysis.md) explains which earlier results each design choice responds to.

## 1. Cost model and break-even

For one problem, one accuracy target, one machine, and one device placement, the cumulative cost of answering N new parameter queries is:

```text
E_P(N) = S_P + N · e_P        (PINN)
E_C(N) = S_C + N · e_C        (classical solver)
E_W(N) = S_W + N · e_W        (classical solver with a PINN warm start)
```

- `S` is setup cost. For the PINN it is the whole training ledger: the tuning search, every training attempt, failed runs, and the final run. For the classical solver it is any reusable setup, such as building the sparsity pattern or an AMG hierarchy when it can be reused across queries.
- `e` is the mean cost of one query: everything needed to return the solution on the output grid for one new parameter setting. For the classical solver this includes matrix assembly and the solve. For the PINN it includes the forward pass and output sampling.
- Costs are measured twice, once in joules (energy) and once in seconds (runtime). The two give two separate break-even points.

When `e_C > e_P`, the break-even point is:

```text
N* = (S_P − S_C) / (e_C − e_P)
```

Each result is put into one of six classes: no crossing (the PINN never becomes cheaper); one method cheaper from the start; a crossing inside the measured range; a crossing that needs extrapolation beyond the measured range; a crossing that cannot be told apart from no crossing within the uncertainty; or the PINN cheaper at first and the classical solver cheaper later (the reverse crossing, a class of its own since the W1 approval on 2026-12-12).

**Charging failures and tuning.** With a declared retry policy, the expected PINN setup cost is:

```text
S_P = T_tune + T_attempt / p
```

where `T_tune` is the tuning search, `T_attempt` is the mean cost of one training attempt, and `p` is the measured fraction of attempts that pass the accuracy gate. All attempts are logged, so both the measured ledger total and this expected value can be reported. This form follows the accounting that recent frameworks recommend but do not measure for PINNs (see the [gap analysis](literature/gap-analysis.md)).

The linear model assumes each query costs about the same. The analysis checks this (Section 10). If the per-query cost drifts, we report that the linear model does not fit, instead of quoting N*.

## 2. Workloads

All workloads come from the chip thermal use case ([use-case-chip-thermal.md](literature/use-case-chip-thermal.md)), except the optional W3. All keep geometry and boundary type fixed. Parameters enter through boundary coefficients or source positions. Each query is one new parameter vector drawn from a recorded distribution; the answer is the temperature rise on a fixed output grid. The final held-out parameters are never used for training or tuning.

The governing equation is steady heat conduction with layered conductivity, `∇·(k(z)∇T) + q_V = 0`, with convection `−k ∂T/∂n = h(T − T_amb)` on the top and bottom faces and insulated sides (DeepOHeat-v1 Eqs. (2) to (5)). Lengths are in mm on the chip `[0, 1] × [0, 1] × [0, 0.55]`.

| ID | Problem | Parameters | Stage |
|---|---|---|---|
| W0 | DeepOHeat (DAC 2023) cooling case: k = 0.1 W/(m K), heat layer 0.25 ≤ z ≤ 0.30 over the whole area, total 0.000625 W. Reduces to a 1D problem in z with an exact solution | `h_top, h_bot ∈ [333.33, 1000] W/(m² K)` | 1 (pilot) |
| W1 | DeepOHeat-v1 three-layer chip (k = 20, 1, 1 W/(m K) from the bottom; layers 0.1, 0.05, 0.4 mm), one fixed layout of components C0 to C9 in the middle layer | `h_top, h_bot ∈ [333.33, 1000] W/(m² K)` | 1 |
| W1b | Same chip, `h = 500 W/(m² K)` on both faces, positions of m components | 2m, with m = 2, 5, 10 | 2 |
| W2 | Transient form of W1, `ρ c_p ∂T/∂t = ∇·(k∇T) + q_V` (DeepOHeat Eq. (1)), fixed initial state; query returns the rise at a final time | 2 | 2 |
| W3 (optional) | Viscous Burgers' equation, `u_t + u u_x = ν u_xx` on (−1, 1), `u(x, 0) = −sin(πx)`, zero boundary values | ν in a range that includes steep fronts | 2 |

The exact problems the model learns (inputs, scaling, interface conditions, residuals, and loss) are in [model-equations.md](model-equations.md). W2 needs a source for ρ and c_p before Stage 2. The owner decides before Stage 2 whether W3 stays.

## 3. Accuracy check and reference solutions

- **Error measure:** relative L2 error on the shared output grid, per held-out parameter, computed on the temperature rise θ = T − T_amb (not on T in kelvin, where the ambient offset would hide almost any error):

  ```text
  ε_rel = ‖θ − θ_ref‖₂ / ‖θ_ref‖₂
  ```

- **Targets:** 1e-2 and 1e-3 primary; 1e-4 a stretch target inside the fixed budget.
- **Reference:** an exact or manufactured solution where possible (W0 has an exact 1D solution; manufactured cases check the 3D code). Otherwise a fine-grid solution with a grid-refinement check, so that the reference error is at least ten times smaller than the tightest target. The classical solver under test is never its own reference.
- **Acceptance rule:** the worst case. A method passes a target only when every held-out parameter set meets it, for W0 and for W1 ([research plan, Sec. 8](research-plan.md#w1-protocol-approved-2026-12-12-3)). The second-largest error and the mean are reported beside it. The rule is fixed before the gate is run.
- **Gate:** full energy trials for a target start only when both methods pass it. A method that fails is recorded with its errors and its full cost. A failing PINN is a result, not missing work.

## 4. Classical baseline

The baseline must be strong, because a weak baseline creates a false break-even. The W1 rerun measures how large this effect is: it compares the same networks with five ways to run the solver, from an unmatched one that keeps nothing to the strongest one we know. Only the last one is our baseline ([research plan, Sec. 8](research-plan.md#w1-rerun-79)). McGreivy and Hakim found that most papers claiming a neural speedup used a weak baseline (see [their note](../references/mcgreivy-hakim-2024-weak-baselines.md)).

- **Discretization:** second-order finite differences. For W1 and W1b, a 3D seven-point stencil with harmonic face-averaged conductivity, layer interfaces on cell faces, and Robin rows on the cooled faces (the matrix stays symmetric positive definite). A z spacing of 0.01 mm puts five cells across the 0.05 mm heat layer. W0 uses the 1D form.
- **Solvers to compare (candidates):** a sparse direct solver (a direct LU solve beat multigrid-preconditioned CG on small 2D Poisson grids in [McGreivy and Hakim 2024](../references/mcgreivy-hakim-2024-weak-baselines.md); in 3D its fill-in grows quickly, so this must be measured); CG with AMG (for example PyAMG; multigrid is an established full-chip thermal solver, Li et al. 2006, and DeepOHeat-v1 uses GMRES with AMG as its reference); CG with incomplete Cholesky. For W2, an implicit time stepper with the same linear solvers. For W3, Newton's method inside an implicit time stepper. The fastest option that reaches the target becomes the baseline, and the choice is recorded.
- **Error matching:** for each target, sweep grid size and solver tolerance on validation parameters, then use the cheapest setting that passes. This follows the error-matched comparison in [Zhang et al. 2026](../references/zhang-2026-breakeven-complexity.md), rather than comparing against one fixed fine grid.
- **Valid reuse:** keep the sparsity pattern and any setup that stays valid for a new parameter. In W1 a new pair of heat transfer coefficients changes only the Robin rows, but that still changes the matrix, so a factorization or AMG hierarchy is not reused unless that is shown to be valid. In W1b only the source vector changes, so the matrix, its factorization, and the AMG hierarchy are valid reuse and count as setup `S_C`. Do not reuse cached answers for repeated identical queries. A solution stored at setup may start the iterative solver, because every query still checks the residual of its own system. For W1 this is measured as a variant of its own, since it answers most of a query ([research plan, Sec. 8](research-plan.md#w1-rerun-79)).
- **Cost split:** measure assembly, setup, solve, and output sampling separately.

## 5. PINN training and the cost ledger

The [training pipeline plan](training-pipeline.md) gives the training stages, failure checks, candidate settings, and stopping rules. The points that matter for cost are:

- **Strong PINN, too.** A weak PINN is the same error as a weak baseline in the other direction. Use the stronger training methods in the training plan (exact boundary conditions, Adam then a quasi-Newton optimizer, precision checks), and charge their cost.
- **Tuning budget:** declare the tuning search (which settings, how many trials) before it starts. Every trial is charged to `S_P`.
- **No more work than the target needs:** the solver is matched to each target, so the training is too. It stops when the validation target is met, the best model is kept, and recipes are tried in a declared order for each target ([W1 rerun](research-plan.md#w1-rerun-79)).
- **Seeds:** at least three training seeds for each problem and target; more if the spread is wide.
- **Retry policy:** declare when a run is stopped and restarted. Keep failed runs in the ledger.
- **Separate ledgers:** the deployment cost (`S_P` under the retry policy) is kept apart from the study's total electricity, which also includes development, debugging, and repeated measurements.

## 6. Measurement protocol

- **Counters:** RAPL-style CPU energy counters, read through Linux powercap or, on Windows, the Energy Meter performance counters (picowatt-hours); NVIDIA NVML for the GPU. The pilot machine (Windows 11, AMD CPU) lists counters for the CPU package and its cores, and none for DRAM. Check access and resolution on the pilot machine first. If a counter is missing, any replacement estimate must be approved and labeled "modeled".
- **Known counter limits:** on some NVIDIA GPUs the built-in power sensor samples only part of the runtime, so short runs can be badly measured ([Yang et al. 2024](../references/yang-2024-nvml-power-sensor.md)). Use long enough measurement blocks and the mitigations from that paper. RAPL was within 1.7% to 4.3% of plug power in [Khan et al. 2018](../references/khan-2018-rapl-in-action.md), after about 2 minutes of warm-up. That study measured Intel CPUs from 2013 to 2015. On AMD Zen CPUs, RAPL comes from a model and can be inconsistent ([Jay et al. 2023](../references/jay-2023-software-power-meters.md)); the pilot machine's CPU is AMD, so its CPU readings carry that limit, and a wall-meter check matters more there. In Khan et al. the 32-bit counter wrapped about every 52 minutes at 84 W, so long runs through powercap must handle the wrap; the Windows Energy Meter gives 64-bit totals. State its coverage (package, DRAM). On a shared machine RAPL also counts other jobs ([Henderson et al. 2020](../references/henderson-2020-energy-reporting.md)), so no other jobs run during a trial.
- **Energy value:** the integral of power over the measured window, from counter differences. Not a single power reading.
- **One boundary for both methods:** declare which components are covered. Report two values for every result: the energy of the active devices, and the energy of the whole declared boundary including the idle draw of devices the method does not use. Never present one device's reading as whole-machine electricity. In a CPU placement the GPU must stay idle: torch's Adam step would otherwise start CUDA and move the idle GPU to a higher power state, so the scripts hide the GPU from CUDA for CPU runs (`measure.fix_device`, #58).
- **Wall meter (if available):** use it to check the counter totals on the pilot.
- **Block protocol:** a warm-up block that is not counted; K queries per block; R repeated blocks; K large enough that block energy is well above counter noise (sized on the pilot). For W1, each block lasts at least 5 s on both placements, because the whole-boundary energy includes the GPU board counter, which updates every 0.1 s ([research plan, Sec. 8](research-plan.md#w1-protocol-approved-2026-12-12-3)). Synchronize the GPU before stopping a timer. Fix the query order, batch size, thread count, and device placement. Fix GPU clocks where the hardware allows it.
- **The GPU belongs to the run (rule of the owner, 2026-12-24):** from the first step to the last one, no other program and no other user may use the GPU. This holds for training and for every other measured step, the classical trials included, because the boundary counts the GPU board for both methods. After the last step the GPU is free again. In the W1 main run the trainings of one recipe agreed within 2%, but other programs raised the board from about 15 W to 25 to 43 W in 7 of 40 classical blocks, and the energy result was lost.
  - *What the script does:* with `[measure] reserve_gpu` it asks the driver to admit one compute process at a time and gives the GPU back at the end, also after an error. With `quiet_w` every step waits until the idle board is below a limit before its metered window opens. If a counter that a method does not use rises above the limit in a block, the record names the block and the programs that the driver lists on the GPU. The block is kept.
  - *What the script cannot do:* fully block other programs. The driver mode covers compute programs such as CUDA. We found no statement that it stops programs that draw on the screen, and NVIDIA's own sample code says that setting it is not supported under the Windows display driver model, the one GeForce cards use. So the person at the PC must close the other programs, and should connect the monitor to the motherboard if the CPU has its own graphics.
- **Energy of our own devices (asked for by the owner, 2026-12-24):** the cost of other programs should not count as ours. The counters allow this per device and not per program: the driver gives one energy total for the whole GPU board, and RAPL gives no value per process ([Khan et al. 2018](../references/khan-2018-rapl-in-action.md), Sec. 6.6, who also report errors of about 10% for models that share the energy out). So every energy result has two rows:
  - *our devices:* only the devices that the method uses. For a method on the CPU this is the CPU package, so nothing that another program does on the GPU is in it. This is measured, not modeled. It also leaves out the idle GPU board, which makes a CPU query cheaper.
  - *whole boundary:* the CPU package and the GPU board for both methods, as before.

  When both methods share a device, its counter cannot be split, and we do not estimate a split. That is why the GPU is kept free for a run on the GPU, and other programs are closed.
- **Idle power:** record it once per session. Do not add it silently to either method.
- **Device placement:** measure both methods on CPU, and the PINN on GPU. Measure the classical solver on GPU only if a well-tuned GPU solver is available, so the GPU option is not a weak baseline.

## 7. Fairness rules for queries

- Both methods get the same held-out parameters, the same output grid, and the same accuracy target.
- Either method may compute its answer on a coarser grid and fill in the output grid, if the filled answer meets the target. Both use the same fill, the same list of grids and the same margin, and each uses its cheapest passing grid (since the [W1 rerun](research-plan.md#w1-rerun-79); in the W1 main run only the classical solver did this).
- Batching is allowed for both methods if the workload allows it, and the batch size is recorded.
- Neither method is charged twice for the same answer, and neither gets credit for cached answers.
- The PINN is not credited for points or quantities it does not produce on the output grid.

## 8. Pilot predictor test (C3)

The question is whether N* can be known before the training is paid for. The recipe is written down and frozen before any training, so the test is honest. The W1 settings are in the [research plan, Sec. 8](research-plan.md#w1-main-run-settings-79).

1. **Classical side:** the error-matching sweep gives `S_C` and `e_C` at each target directly.
2. **Query test:** the cost of a PINN query does not depend on the values of the weights. A metered block of queries of the untrained network gives `e_P`. If `e_P >= e_C`, there is no break-even point at any N, and no training is needed to know it.
3. **Training cost:** every attempt has a fixed budget of steps, so `S_P` is a sum of counted parts. A short probe gives the cost of one Adam step, one L-BFGS iteration and one validation check.
4. **Predicted N*:** from the formula in Section 1, at the pass rates 1, 2/3 and 1/3. It holds if the PINN reaches the target; the predictor does not claim to know the accuracy.
5. **Check:** after the trials, compare the answer (a break-even point or none) and N*, within a factor of 2 (f = 2, approved 2026-12-12), and each part (`S_P`, `S_C`, `e_P`, `e_C`), so that a wrong prediction can be explained.

An earlier version fitted the error against the cost and extrapolated to the target. It was dropped before any W1 training, because a fixed-budget attempt does not stop at the target, so the fitted cost is not the cost that is measured. A candidate extra input is the conditioning of the discrete problem, since training steps to a tolerance grow with the condition number in a linear model ([De Ryck et al. 2024](../references/deryck-2024-operator-preconditioning.md)).

A known risk: one earlier review reported that its own advance estimate understated the training cost ([Huang et al. 2026](../references/huang-2026-solver-review.md)). A poor prediction is still a useful result.

## 9. Warm start (C4)

- The trained PINN predicts the solution for a new parameter. The classical iterative solver (CG with AMG, or Newton for W3) starts from that prediction instead of zero, and runs to the same stopping rule as the error-matched baseline. DeepOHeat-v1 already uses this idea (network output as the GMRES initial guess, Sec. V-C), but compares against an unpreconditioned solver started from a random guess. We compare against the error-matched preconditioned solver started from zero, and charge training in energy.
- Accuracy is then set by the classical solver, so the PINN does not need to pass the gate itself. A shorter, cheaper training run may be enough. Whether it is enough is a question to test, not an assumption.
- Costs: `S_W` is the PINN training ledger used for the warm start; `e_W` is the forward pass plus the warm-started solve. Report iterations, runtime, and energy per query, and the break-even against the plain solver.

## 10. Analysis and reporting

- **Estimates:** `S` and `e` for each method, problem, target, and placement, in joules and seconds, with intervals from seeds and repeated blocks (bootstrap over both, or a stated alternative).
- **Linear-model check:** compare per-query cost across block positions and block sizes. If it drifts, say so and do not quote a single N*.
- **Break-even:** N* with an interval, and the outcome class from Section 1. Energy and runtime are reported side by side, never merged.
- **Sensitivity (Q6):** report how N* changes with PDE type, parameter dimension, target, and placement. These are descriptive comparisons over the tested cases, not general laws.
- **Tables:** one per problem and target, with accuracy failures kept separate from qualified measurements.
- **Ledgers:** the deployment-cost ledger and the study electricity ledger stay separate ([experiment records](../experiments/README.md)).

## 11. Threats to validity

The W1 rerun was designed after the result of the W1 main run was known. Its rules are fixed before it runs, both methods are improved by the same rules, and both results are reported.

| Threat | What we do about it |
|---|---|
| Weak classical baseline creates a false break-even | Compare direct, CG with AMG, and incomplete Cholesky; error-match the grid and tolerance; record the choice |
| Weak PINN hides a real break-even | Use the stronger training methods in the training plan and charge their cost |
| Picking the best seed | Report all seeds and failed runs; use the expected-cost form for `S_P` |
| GPU energy and CPU energy are not the same system total | One declared boundary; report active-device and whole-boundary values |
| GPU power sensor samples only part of the runtime | Long blocks; mitigations from Yang et al. 2024; wall-meter check if available |
| Reference error decides a close comparison | Reference error at least ten times below the tightest target |
| Results depend on one machine | State this limit; a second machine is a Stage 2 option |
| Closest earlier results are preprints | Cite them as preprints and recheck for published versions before submission |

## 12. Which result answers which gap

The gap IDs are defined in the [gap analysis](literature/gap-analysis.md).

| Gap | Result that answers it |
|---|---|
| G1 Measured energy for both methods at matched accuracy | Energy per query and setup energy for both methods on W1 (Stage 1), then W1b, W2, W3 |
| G2 Physics-trained break-even under a full cost ledger | N* with tuning, failures, and seed spread charged, error-matched baseline, one machine |
| G3 Break-even across problems, targets, and parameter dimension | The N* table over W1, W1b, W2 (and W3 if kept), two or three targets, and W1b with m = 2, 5, 10 |
| G4 A pilot predictor checked against measurement | Predicted against measured N*, with the ratio and the pre-set criterion |
| G5 Physics-trained warm start charged in a break-even, in energy | N* for the warm start against the plain error-matched solver |
