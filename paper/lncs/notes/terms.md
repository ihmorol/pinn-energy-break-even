# Terms

One name per concept, used in every section, table and caption. "Avoid" lists names that must not appear for the same thing. Symbols match the notation table (Table 3 in the paper) and the code.

| Term in the paper | Meaning | Avoid |
|---|---|---|
| PINN | The parametric physics-informed neural network trained from the PDE alone, with the cooling parameters as extra inputs | surrogate (except when quoting other work), neural solver (for ours) |
| physics-trained | Trained from the PDE residual and boundary terms only, with no solutions from a classical solver | physics-only (allowed only when describing other papers' training mode), label-free |
| classical solver | The finite-difference solve of the same problem (LU, CG with AMG, or CG with ILU) | numerical solver, traditional solver, FEM (ours is finite differences) |
| error-matched baseline | The cheapest classical setting (grid, method, tolerance) that passes the accuracy target on the validation set, chosen once by joules and once by seconds | tuned baseline, fair baseline |
| query | One new parameter vector answered on the whole output grid G | inference, evaluation, solve (for the PINN) |
| setup cost S | Cost paid once before queries: for the PINN the full cost ledger, for the classical solver valid reusable setup | offline cost, fixed cost, overhead |
| per-query cost e | Mean cost of one query, from a metered query block divided by its query count | marginal cost, online cost |
| break-even point N* | The query count at which the two cumulative cost lines cross, N* = (S_P − S_C)/(e_C − e_P) | crossover point (only in quotations), payback point |
| energy break-even N*_J, runtime break-even N*_s | N* computed in joules and in seconds; never merged | cost break-even |
| cost line | S + N·e for one method | cost curve, cost model (allowed for the whole Section 3.1) |
| full cost ledger | Everything charged to S_P: the tuning search, every training attempt, failed runs and the final run | training budget, total training cost |
| study electricity ledger | All electricity the study used, including development, debugging, gates and repeats; kept apart from the cost ledger | carbon footprint |
| training attempt | One training run of one configuration and seed, ending with one run label | run (alone), trial (reserved for metered query trials) |
| pass rate p_pass | Fraction of training attempts that pass the accuracy gate | success rate |
| step (of the solver) | One of the five ways to run the classical solver, from 1 (fine grid) to 5 (direct). A later step has one weakness less | variant, level, baseline (only step 5 is our baseline) |
| short check | The three measurements before training that say if a PINN can cover its cost. In the code and the plan it is the pilot predictor | quick check, pilot predictor (in the paper) |
| first run, second run | The W1 main run of 23 and 24 December (PR 81), and the W1 rerun (PR 82) | main run, rerun (in the paper) |
| map | The temperature rise at all points of G for one cooling pair | field, solution, answer grid |
| cover its cost | What the PINN does at the break-even point | pay back, amortize |
| accuracy target ε* | 10^-2 and 10^-3 (primary), 10^-4 (stretch) | tolerance (reserved for solver rtol) |
| relative L2 error ε_rel | ‖θ − θ_ref‖₂ / ‖θ_ref‖₂ on G, per held-out parameter | accuracy, MAPE |
| accuracy gate | The check on the held-out set that both methods must pass before metered trials; rule "worst" (candidate) | test, validation (validation is a different set) |
| validation set, held-out set | 8 Sobol pairs for model selection and error matching; 20 pairs (4 corners + 16 Sobol) for the gate and trials | test set |
| output grid G | The shared grid on which every answer is compared | evaluation mesh |
| temperature rise θ | (T − T_amb)/ΔT_ref; errors are computed on it | temperature (when the rise is meant) |
| measurement boundary | The declared devices whose counters are read: CPU package (RAPL) plus GPU board (NVML) | system energy, whole machine |
| active-device energy, whole-boundary energy | The two reported values: devices the method uses, and every counter in the boundary | net energy, total energy |
| hardware counter | RAPL powercap zone or NVML total-energy counter, read as a difference over a window | sensor, power meter (a wall meter is a separate instrument) |
| metered window | One timed interval with counter readings at start and end (measure.Meter) | sample |
| query block | K queries inside one metered window; R counted blocks follow one uncounted warm-up block | batch (reserved for queries answered in one forward pass) |
| idle power | Mean power per counter over an idle window; recorded, not subtracted | baseline power |
| outcome class | One of five: no crossing, cheaper from the start, crossing inside the measured range, crossing that needs extrapolation, cannot tell apart | regime, verdict |
| drift check | Slope of per-query cost against block position; a single N* is quoted only when it is small | stationarity test |
| pilot predictor | The recipe that predicts N* from a short pilot (classical sweep, short training, metered forward passes), frozen before the full trials | estimator, forecast |
| agreement factor | The predicted-to-measured ratio within which the predictor counts as accurate (candidate 2, frozen before trials) | tolerance |
| warm start | The PINN prediction used as the initial guess of the same error-matched CG solver | hybrid solver, initialization |
| W0, W1, W1b, W2, W3 | Workloads: pilot cooling case, three-layer chip, moving sources (Stage 2), transient (Stage 2), Burgers (optional) | case, benchmark |
| Stage 1, Stage 2 | Course study (W0, W1) and journal extension (W1b, W2, W3, second machine) | phase |
| gate V | Verification gate: observed order at least 1.9 on manufactured solutions and the W0 exact solution, reference error at least 10 times below the tightest target | code check |
| approval gate A | Owner and supervisor approve machine, protocol and compute budget before any training or energy trial | — |
