# Implementation plan

**Status (2026-12-01):** plan of record for building the study code. No code, training, or energy run exists yet, and nothing here is a measured result. The [research plan](research-plan.md) holds the goal, scope, and approvals; the [methodology](methodology.md) holds the protocol; [model-equations.md](model-equations.md) holds the equations. Where this file and those differ, they win, and this file is corrected. Progress is tracked in the tracking issue [#15](https://github.com/ihmorol/pinn-energy-break-even/issues/15).

This version replaces the earlier proposal of the same name. It is written for the chip thermal workloads the owner approved on 2026-12-01 (W0 cooling case, W1 three-layer chip, W1b floorplan). It was written by an AI agent (Claude Code) and needs a member's review before work starts.

## 1. Scope and stages

| Item | Stage | Design level here | Research plan link |
|---|---|---|---|
| W0, cooling case (exact 1D solution) | 1 | Full | [Sec. 5](research-plan.md#5-scope) |
| W1, three-layer chip, two HTC parameters | 1 | Full | Sec. 5 |
| C3, pilot predictor on W1 | 1 | Full | Sec. 3, Q5 |
| C4, warm start on W1 (one check) | 1 | Full | Sec. 3, Q7 |
| W1b, floorplan with m component positions | 2 | Interface notes | Sec. 5 |
| W2, transient W1 | 2 | Interface notes | Sec. 5 |
| W3, Burgers (optional, owner decides) | 2 | Interface notes | Sec. 5 |
| Full warm-start study, second machine, open release (C5) | 2 | Interface notes | Sec. 6 |

Stage 2 work starts only after the Stage 1 results are checked (research plan, Sec. 6).

### Stage 2 interface notes

These say only what Stage 1 code must not block. No Stage 2 code is written now.

- **W1b.** `problems.heat_source` gains a `centres_m` argument of shape `(m, 2)`. The matrix no longer changes between queries, so `classical.prepare` may factor once or build one AMG hierarchy (valid reuse, counted in `S_C`), and several queries can share one `splu(...).solve(B)` call with `B` of shape `(N, k)`. The PINN input grows to `3 + 2m` columns; a physics-informed DeepONet input needs owner approval ([research plan, Sec. 5](research-plan.md#methods)).
- **W2.** `classical` adds one implicit time stepper that reuses `assemble_parts`; load the [time-stepping](../.agents/skills/time-stepping/SKILL.md) and [numerical-stability](../.agents/skills/numerical-stability/SKILL.md) skills then. The PINN adds `t` as an input and an initial-condition loss term. Density and heat capacity need a source first.
- **W3.** A separate problem with Newton steps in the classical solver; the known PINN failure on steep fronts applies ([Krishnapriyan et al. 2021](../references/krishnapriyan-2021-failure-modes.md)).

## 2. Module design

Layout from the [coding rules](coding-rules.md#layout). All settings come from one TOML file per run in `configs/`, read with the standard library `tomllib`. Arrays are NumPy `float64` in SI units unless a row says otherwise: lengths in m, conductivity in W/(m K), heat transfer coefficient h in W/(m² K), heat source q in W/m³, temperature rise in K, energy in J, time in s. The PINN works internally in the scaled units of [model-equations.md, Sec. 3](model-equations.md#3-scaling-ours) and converts at its edges.

Cost phases stay apart in code: every script wraps setup, training, and each query block in its own `measure.Meter` window, and the record stores them in the separate `setup`, `training`, and `query_block` fields of the [run template](../experiments/run-template.json). Reference solves for the validation set get their own window, so they can be charged to `S_P` or left out under open decision 5; held-out references are study electricity only.

### 2.1 `problems.py` (about 130 lines; W0, W1)

Job: define the chip, its layers and heat sources, the parameter sets, the shared output grid, and the exact W0 solution.

| Function | Inputs and outputs |
|---|---|
| `load_problem(cfg: dict) -> dict` | Returns `workload`, `size_m (3,)`, `layer_z_m (L+1,)`, `k_w_per_mk (L,)`, `sources (S, 7)` as rows `x0, x1, y0, y1, z0, z1` in m and `q` in W/m³, `t_amb_k`, `dt_ref_k`, and `h_box (2, 2)` with rows (top, bottom) and columns (`h_min`, `h_max`) from `[params]`. Raises `ValueError` naming the workload for a missing key, a NaN or infinite value, layers that do not rise strictly from 0 to the chip height (an empty layer included), a k count that does not match the layers, a source outside the chip or of zero size, or a box that breaks 0 < `h_min` < `h_max`. |
| `conductivity(z_m: (N,), problem) -> (N,)` | k at each height, W/(m K). A point exactly on an interface takes the layer above. |
| `heat_source(xyz_m: (N, 3), problem) -> (N,)` | q at each point, W/m³, summed over any number S of sources; source boxes are closed. |
| `source_cell_power(edges, problem) -> (nx, ny, nz)` | Exact power in W per cell from the overlap volume of every source box with the cell. `edges` holds the x, y, and z cell faces in m, shapes `(nx+1,)`, `(ny+1,)`, `(nz+1,)`. The total is exact on any grid, even when a source edge falls inside a cell. |
| `p_from_h(h: (n, 2), problem) -> (n, 2)` | `p = k_face / h` in m with columns (top, bottom); the top face uses the top layer's k, the bottom face the bottom layer's k. The only place this conversion happens. |
| `w0_exact(z_m: (N,), h: (2,), problem) -> (N,)` | Exact temperature rise for W0 in K, `h = (h_top, h_bot)`. Raises unless the problem has one layer and one source over the whole area. |
| `parameter_sets(cfg) -> dict` | `val (n_val, 2)` and `heldout (n_heldout, 2)` float64 rows `(h_top, h_bot)`, with `val_sha256` and `heldout_sha256`, the SHA-256 of `np.ascontiguousarray(a, dtype="<f8").tobytes()`, so the hash is the same on every OS. Each set is scrambled `scipy.stats.qmc.Sobol` points scaled to the box, with `rng` set to its own seed (`seed_val`, `seed_heldout`). `heldout` starts with the four box corners, so `n_heldout` counts them and draws `n_heldout - 4` Sobol points. With `val_near_corner_frac` set (0 < f < 0.5), `val` gets four more rows after its Sobol points: the points f of the range in from each corner (#65). Without it, `val` and its hash are as before. Raises if any row appears in both sets. |
| `output_grid(cfg, problem) -> (M, 3)` | The shared grid G in m: `n_xyz` points per axis with `numpy.linspace` including both faces; an axis with one point uses the mid-plane. Rows run with z fastest, so `reshape(nx, ny, nz, 3)` gives the grid. |

Config keys: `[problem] workload, size_m, layer_z_m, k_w_per_mk, t_amb_k, dt_ref_k, sources`; `[params] h_min, h_max, n_val, n_heldout, seed_val, seed_heldout`, and optional `val_near_corner_frac`; `[grid_out] n_xyz`.

Test, `tests/test_problems.py`: conductivity per layer and on an interface; `heat_source` inside and outside each source; `source_cell_power` sums to the total power on aligned and misaligned grids; `w0_exact` meets both Robin conditions and flux continuity, its outflow equals the input power, and it matches a SymPy solution; parameter sets are disjoint, contain the corners, stay in the box, and give the same hash for the same seed; without `val_near_corner_frac` they keep the hash of the W0 records, and with it the four near-corner rows follow the Sobol rows; `load_problem` rejects bad configs; `p_from_h` uses the right layer per face. W1 behaviour is tested with `tests/fixtures/w1-like.toml` (three layers, two sources) until #3 adds `configs/w1-problem.toml`. `tests/test_configs.py` checks the W0 values and that every `configs/<workload>-*.toml` copies `[problem]`, `[params]`, and `[grid_out]` from `configs/<workload>-problem.toml`.

### 2.2 `classical.py` (about 160 lines; W0, W1)

Job: second-order finite differences on a cell-centred 3D grid with harmonic face conductivity and Robin faces, with reusable parts and the candidate solvers.

| Function | Inputs and outputs |
|---|---|
| `make_grid(problem, n_cells: (3,)) -> dict` | `edges`, the cell faces in m per axis with shapes `(nx+1,)`, `(ny+1,)`, `(nz+1,)`, and `centres`, the cell centres in m. Uniform per axis; z faces are built per layer, so each interface is exactly a face. Raises unless every layer interface lies on a cell face. W0 uses `n_cells = (1, 1, n_z)`, so one code path serves both workloads. |
| `assemble_parts(problem, grid) -> dict` | `A0` (CSR, `(N, N)`, W/K) for conduction, with series resistance of the two half cells across each face and nothing on the insulated sides; `robin`, for the top and then the bottom face, the cell indices, face areas (m²), and half-cell resistances (m² K/W); `b (N,)`, the cell powers in W from `problems.source_cell_power`; `h_box` for `prepare`. Cells run with z fastest. Built once per grid: setup cost `S_C`. |
| `system(parts, h: (2,)) -> csr (N, N)` | `A0` plus the two Robin diagonals for `h = (h_top, h_bot)`, each `area / (r_half + 1/h)`, so the matrix stays symmetric positive definite. Raises on an h that is not positive and finite. Per-query cost. |
| `prepare(parts, method, cfg) -> function or None` | `cfg` is the `[classical]` table. Returns a function `A -> preconditioner` for CG, or None for `"lu"`. With `amg_reuse = "fixed"` the AMG hierarchy is built here once at the box centre and counted in `S_C`. This reuse is valid because CG still solves the system for the new h to `rtol`; only the iteration count can change, and the accuracy gate checks the result. With `amg_reuse = "per_query"` and for `"cg_ilu"`, the returned function builds the preconditioner from each query's matrix inside `solve`, a per-query cost. |
| `solve(A, b, method, setup, rtol, maxiter, x0=None) -> (x (N,), iters)` | `"lu"`: `scipy.sparse.linalg.splu`, `iters = 0`. `"cg_amg"`: `cg` with an AMG preconditioner. `"cg_ilu"`: `cg` with `spilu` as preconditioner. Every CG method stops on SciPy's rule `‖b - A x‖ < rtol ‖b‖` (`atol = 0`), also from a warm start `x0`. `iters` counts the CG callback calls. Raises with the iteration count and residual when CG reaches `maxiter`, and on NaN or infinity in `x`. `x0` is the warm-start entry point. |
| `on_grid(x, grid, G) -> (M,)` | Temperature rise on G by linear interpolation from cell centres (`RegularGridInterpolator`), linear extrapolation between the outer centres and the faces, and constant along an axis with one cell. Raises for a point outside the chip. Counted in the per-query cost, because the PINN is charged for producing G too. |
| `manufactured(problem, grid, h) -> (b (N,), theta (N,))` | Verification only: exact cell powers in W and the exact rise in K at the cell centres for θ = cos(πx/Lx) cos(πy/Ly) Z(z), with Z = a_l + b_l z/Lz + sin(πz/Lz) per layer, chosen so θ and k ∂θ/∂z are continuous at every interface and both Robin conditions hold. |

Config keys: `[classical] n_cells, method, rtol, maxiter, amg_kind, amg_reuse, amg_cycle, ilu_drop_tol, ilu_fill_factor, threads`. `configs/w0-verify.toml` adds `[verify] h_w_per_m2k, n_cells_one_layer, layered_z_m, layered_k_w_per_mk, n_cells_layered, n_cells_w0, n_cells_w0_edges_inside` (a list of sequences, one per position of the heat-layer edges inside cells); the layered case borrows the W1-like fixture layers until the W1 layout is fixed (#3).

Test, `tests/test_classical.py`: observed order of at least 1.9 on three grids refined by 2 against the manufactured solution, once for one layer and once with the layer jumps and both Robin faces; the W0 grid matches `w0_exact` at second order when the heat-layer edges are faces, and keeps the total power exact when they fall inside cells; `system(parts, h)` equals a cell-by-cell assembly for five random h; the matrix is symmetric and positive definite; all methods agree within the condition number times `rtol`; CG raises at its iteration cap; the iteration count equals the callback count, and a warm start from the exact discrete solution takes 0 iterations; `on_grid` is exact for linear fields; the Robin outflow equals the source power within the solver tolerance. `tests/test_verify_classical.py` runs the script on `configs/w0-verify.toml` in a temporary root. Load the [benchmark-and-mms-planner](../.agents/skills/benchmark-and-mms-planner/SKILL.md) skill to design the manufactured solution, which must keep T and k ∂T/∂z continuous at the interface.

`test_spilu_preconditioner_is_not_symmetric` shows that with `ilu_drop_tol = 1e-4` and `ilu_fill_factor = 10` the `spilu` preconditioner on the 4 × 4 × 11 W1-like test matrix is not symmetric, so CG convergence theory does not cover `"cg_ilu"` (decision 8); its solutions still agree with `"lu"` in `test_methods_agree`. The W0 case with the heat-layer edges inside cells is gated too (decision of 2026-12-09, relayed by a project member in the PR that made this change, which refers to #21). The first design, error on G on 8, 16, 32 and 64 z cells, gave orders 2.795, 1.308 and 3.609: the edges sat at a different fraction of a cell on each grid, and the linear interpolation to G crosses the jump in the second derivative of the exact rise at a different place on each grid, so the error constant changed from grid to grid although the error fell 210 times (our reading). The case now measures the error at cell centres, where the solver's own unknowns are, on ten sequences: sequence i uses z cell counts n with n mod 11 = i, which keeps both edges (at 5n/11 and 6n/11 cells) at one fraction of a cell, from n of at least 64; exploratory solves (listed in the PR that made this change, not recorded runs) showed some fractions still before the asymptotic range on coarser starts, and orders on G that stayed scattered on every start. The edges-on-faces case still checks `on_grid` against `w0_exact` on G. Gate V uses only the recorded verification run.

### 2.3 `pinn.py` (about 260 lines; W0, W1)

Job: the parametric PINN of [model-equations.md](model-equations.md), its residuals, two-phase training with stop reasons, and batched queries. The gate labels (`passed`, `missed_target`, `missed_some_parameters`) are set later by the gate code, the only code that reads held-out references.

| Function or class | Inputs and outputs |
|---|---|
| `scaled(problem, cfg_pinn) -> dict` | The problem in network units (model-equations Sec. 3), as tensors in the config dtype and device: input bounds `(d, 2)` in mm with the p box from `problems.p_from_h` times 1000, layer heights in mm, κ per layer, the source boxes in mm and s per source. `k_ref` is `[pinn] k_ref_w_per_mk`; `dt_ref_k` comes from the problem. When every source covers the whole x-y area (W0), z is the only coordinate and `d = 3` `(z, p_top, p_bot)`; otherwise `d = 5` (W1). Raises `ValueError` for an unknown `interface` or `sides`. |
| `rise_k(theta, problem)` | Temperature rise in K, `theta * dt_ref_k`. The only conversion of θ to kelvin. |
| `class Model(torch.nn.Module)` | `Model(cfg_pinn, sp, seed)`, Glorot normal weights from a generator seeded with `seed`, zero biases. `forward(X (B, d), layer=None) -> (B, 1)` gives θ. Inputs are mapped to [-1, 1] inside, so autograd keeps the chain rule. `interface = "single"` uses one MLP; `"per_layer"` uses one MLP per layer and routes rows by z, a point exactly on an interface taking the layer above; `layer (B,)` picks the network per row instead, which the interface residual needs. With `sides = "transform"` (W1 only), x and y enter as `-cos(π t)`, so ∂θ/∂x and ∂θ/∂y are zero on the side faces. |
| `sample(sp, counts: dict, draw) -> dict` | Point sets `(n, d)` with p drawn in its box: `interior` (`counts["interior"]` per layer), `top`, `bottom`, `side_x` and `side_y` (W1 with `sides = "loss"`), `interface` (`"per_layer"` with more than one layer). `draw(n)` returns `(n, d)` in [0, 1): seeded uniform draws for Adam, a scrambled Sobol engine for the fixed L-BFGS set. |
| `residuals(u, pts, sp) -> dict` | Residuals `pde`, `top`, `bottom`, `side`, `interface` from model-equations Sec. 7, one per point set present. `u(X, layer)` is any callable, so tests can pass a manufactured function. The interface terms belong to candidate B only, as in model-equations Sec. 7. |
| `train(model, sp, cfg_train, seed, val) -> dict` | `val` holds the validation `h (n, 2)`, the reference rises `rise_k (n, M)` on G and `coords_m (M, 3)`, the points of G; there is no held-out argument. Adam with points drawn every step, then L-BFGS (strong Wolfe) on a fixed Sobol set in chunks of `val_every` iterations. Validation error is the largest `evaluate.errors` value over the rows, checked every `val_every` steps. Leaves the model at the L-BFGS state (start included) with the lowest validation error. Returns `history` (loss, largest gradient entry, validation error), `stop_reason` (`budget_done`, `lbfgs_converged`, `optimizer_stalled` or `stopped`), `phase_s` (Adam and L-BFGS times in s) and `val_error`. Raises `FloatingPointError` on a NaN or infinite loss; the script records that run as `diverged`. |
| `query_input(coords_m (M, 3), sp) -> Tensor (M, d)` | Network input in mm for any points: G for queries, or the classical cell centres for the warm start. Built once at setup; the p columns start as NaN. |
| `predict(model, Xq, p: (2,)) -> (M,)` | Fills the p columns (mm), runs under `torch.inference_mode`, and returns θ. `rise_k` converts it to K. |

Config keys: `[pinn] k_ref_w_per_mk, width, depth, activation, interface, sides, dtype, device`; `[train] adam_steps, lr, lr_decay_rate, lr_decay_steps, clip_norm, points, lbfgs_points, lbfgs_max_iter, lbfgs_max_eval, lbfgs_history, tolerance_grad, tolerance_change, weights, val_every, budget_s`. `activation` is a `torch.nn` class name such as `"Tanh"`. `points` and `lbfgs_points` give counts per point set, and `weights` one weight per residual. `lbfgs_max_eval` caps the L-BFGS function evaluations, so the iteration cap stays the only other L-BFGS budget. `budget_s` is the wall-time guard behind `stopped`.

Test, `tests/test_pinn.py` (CPU, float64, settings in `tests/fixtures/w0-pinn.toml` and `tests/fixtures/w1-like-pinn.toml`): residuals vanish for a manufactured θ, including the Robin and interface terms, for both interface candidates; autograd derivatives through the normalization match central differences; two runs with the same seed and config give the same 20-step loss history; a NaN or infinite loss raises; `per_layer` sends each row to the right network; the side transform zeroes ∂θ/∂n; `predict` builds no graph; every stop reason except `diverged` is reached; the best L-BFGS state is returned; a 100-step run lowers the loss.

### 2.4 `measure.py` (about 420 lines; all workloads)

Job: energy and time windows from the CPU and GPU counters, and the run folder, record, and ledger rows for every run. Built in [#31](https://github.com/ihmorol/pinn-energy-break-even/issues/31). It does not import NumPy, so scripts can fix thread counts first. Paths in the record are relative to the `root` argument; tests pass a temporary folder.

| Function or class | Inputs and outputs |
|---|---|
| `fix_threads(n) -> None` | Sets `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, and `MKL_NUM_THREADS`, and calls `torch.set_num_threads` if torch is already imported. Scripts call it before importing NumPy, SciPy, or torch; `start_run` writes the values to `environment.threads`. |
| `fix_device(device) -> None` | For a CPU placement, sets `CUDA_VISIBLE_DEVICES=-1` before torch is imported, so torch never starts CUDA. `torch.optim.Adam.step` checks the accelerator stream, which starts CUDA whenever a GPU is visible, even for CPU tensors; on the pilot machine that moved the idle GPU from P5 to P2 inside CPU training windows (#1). An empty value did not hide the GPU there. NVML still reads the GPU, so it stays in the boundary. `train_pinn.py`, `gate.py`, `run_trials.py` and `predict_break_even.py` call it with the `[pinn]` device |
| `counters(cfg) -> dict` | With `counter_source = "powercap"` (the default), finds each zone named in `[measure] zones` by its `name` file under `powercap_root`, reads `max_energy_range_uj`, and checks that `energy_uj` reads. With `counter_source = "windows-energy-meter"`, reads the same zone names from the Windows Energy Meter counters through PDH (`package-0` is `RAPL_Package0_PKG`; `core` is the sum of the `RAPL_Package0_Core*_CORE` instances), converting picowatt-hours to µJ; these 64-bit totals have no wrap range, so a backwards step raises. In both cases, with `gpu = true`, opens NVML once to check the energy counter and read the driver and power limit. Raises, naming the counter, if a zone is missing or found twice, a file cannot be read, or NVML is missing; it never falls back to an estimate. An empty boundary is allowed only for a run kind listed in `no_energy_claim_kinds`. |
| `class Meter(c)` | Context manager. On entry and exit it synchronizes the GPU when one is in use, then reads `time.perf_counter` and every counter. A background thread calls `read()` every `poll_s` seconds under a lock to count wraps against `max_energy_range_uj` (powercap only); an error in the thread is raised when the window closes, and the thread is joined on every exit path. It opens NVML on entry and shuts it down on exit. Exposes `elapsed_s`, `energy_j` per counter (J), `source_kind` (`counter`, or `unavailable` when there are no counters), `read()` for the energy so far, and `result()` for the record. It is a class because the thread and the readings share state. |
| `idle_power(c, seconds) -> dict` | Mean idle power per counter, W. |
| `start_run(config_path, tag, root) -> (cfg, cfg_sha256, run_dir, record)` | Parses the TOML, hashes the file bytes, makes the run ID `YYYYMMDDTHHMMSSZ-tag`, fills the record from the template with the commit, dirty-tree flag, versions, and thread values, and then creates `root/outputs/<run-id>/` with `exist_ok=False`. Sets `protocol.commit` to the last commit that changed the protocol file, so `analyze.py` only combines runs under one protocol. |
| `finish_run(record, status, root) -> None` | Checks the record keys against the template and refuses NaN or infinity, writes `root/experiments/records/<run-id>.json` (never over an existing file), and appends one ledger row per counter of `measurement.run` to `root/experiments/study-energy.csv`, or one `unavailable` row with the reason. |
| `recorded_run(config_path, tag, root)` | Context manager used by every script. Calls `start_run`, writes the counter sources to `environment.measurement_tool` (`powercap` or `windows-energy-meter`, plus `nvml`), meters the whole run into `measurement.run`, and calls `finish_run` with `completed`, `failed` (exception text in `failure_or_stop_reason`), or `stopped` (`KeyboardInterrupt`), then re-raises. Yields what `start_run` returns. |

Config keys: `[run] kind`; `[measure] counter_source` (optional), `powercap_root` (powercap only), `zones, gpu, gpu_index, poll_s, idle_s`, and `no_energy_claim_kinds` in configs with an empty boundary. `run_trials.py` (#34) adds `warmup_s, block_min_s, trials, gap_s, rise_discard_s`. Example: `configs/pilot-counters.toml`.

Test, `tests/test_measure.py`, on a fake powercap tree in a temporary folder with the GPU disabled: window energy equals the counter difference, and wraps add `(max - start) + end`; energy is never negative; a missing zone raises and names it; an unreadable counter raises and is never recorded as `counter`; an error in the polling thread is raised and the thread stops; NVML is not needed with the GPU disabled and raises when enabled but missing; `start_run` refuses an existing folder; the run ID pattern and the config hash; the record has exactly the template's keys; `finish_run` writes only under the root with unique entry IDs; `recorded_run` gives `failed` and `stopped`; `fix_threads` in a subprocess. With the PDH reads replaced by fake values: zone names map to the Energy Meter instances, window energy is the difference, a backwards step raises, an unknown zone or source raises, and the record names the tool. On Windows only: a missing instance raises, and the real package counter rises when the machine has one.

### 2.5 `evaluate.py` (about 40 lines; all workloads)

Job: the one error check both methods use.

| Function | Inputs and outputs |
|---|---|
| `rel_l2(rise (M,), ref (M,)) -> float` | Relative L2 error of the temperature rise. Raises `ValueError` on different shapes, NaN or infinity in either array, and a zero-norm reference. |
| `errors(predict, params (n, 2), refs (n, M)) -> (n,)` | `predict` maps one parameter row to the rise on G. The classical solver, the PINN, and the warm start all pass through here. Raises if `params` and `refs` differ in length. |
| `passes(errors, target, rule, quantile=None, method="linear") -> bool` | `rule` is `"worst"` (the largest error) or `"quantile"` (`numpy.quantile` with `method`, `"linear"` by default or `"lower"`). With `quantile = 0.95`, `"lower"` is the second-largest of 12 or 20 errors, so at most one may miss (#65). An error equal to the target passes. Which rule the gate uses is open decision 5. |
| `rule_label(rule, quantile=None, method="linear") -> str` | The rule as a record states it: `"worst"`, `"quantile 0.9"`, or `"quantile 0.95, lower"`. |

Config keys: `[gate] targets, rule, quantile`, and optional `quantile_method`.

Test, `tests/test_evaluate.py`: known arrays; bad input raises; two callables that return the same arrays give the same errors; worst case and quantile rules on hand-made errors, including an error equal to the target; the lower method lets exactly one set miss where the linear one fails.

### 2.6 `crossover.py` (about 130 lines; all workloads)

Job: break-even points, their intervals and outcome classes, the linear-model check, and the pilot predictor. Built in [#20](https://github.com/ihmorol/pinn-energy-break-even/issues/20). Each call works in one unit, J or s, so energy and runtime are never merged.

| Function | Inputs and outputs |
|---|---|
| `n_star(s_p, e_p, s_c, e_c) -> float or None` | [Methodology, Sec. 1](methodology.md#1-cost-model-and-break-even). None when `e_c <= e_p`; a value at or below 0 means the PINN is cheaper from the start. Used once in J and once in s. With the roles swapped it gives the reverse crossing (PINN cheaper first, classical cheaper later). |
| `expected_setup(t_tune, t_attempt, p_pass) -> float` | `S_P = T_tune + T_attempt / p`. Raises unless `0 < p_pass <= 1`. |
| `interval(samples: dict, n_resamples, confidence, seed) -> dict` | `samples` holds independent `s_p` (k,) per training attempt, `e_p` (r,) and `e_c` (r,) per query block, and `s_c` (r_c,). `scipy.stats.bootstrap` with `paired=False` and `method="percentile"`. Returns `lo`, `hi` (None where the percentile falls among resamples with no crossing) and `frac_none`, the share of resamples with no crossing. With three seeds the mean of `s_p` takes at most 10 distinct values (27 ordered resamples), so the interval is coarse. |
| `outcome(n_point, lo, hi, frac_none, n_measured_max, confidence) -> str` | One of `no_crossing`, `cheaper_from_start`, `crossing_measured`, `crossing_extrapolated`, `indistinguishable` (methodology Sec. 1). A point without a crossing is `no_crossing` only when `lo` is None too; otherwise `indistinguishable`. A point with a crossing is `indistinguishable` when `frac_none > (1 - confidence) / 2`. The other classes use `hi`: at or below 0, at or below `n_measured_max`, or above it. |
| `drift(per_query (k,), position (k,)) -> float` | Least-squares slope of per-query cost against block position over the mean cost. |
| `predict_n_star(pilot: dict, cfg) -> dict` | The C3 recipe of [methodology, Sec. 8](methodology.md#8-pilot-predictor-test-c3): fit `error = a * cost**-b + floor` to the pilot curve with `scipy.optimize.curve_fit` in log error, extrapolate the attempt cost to each target, apply `expected_setup` with the declared tuning budget and pilot pass rate, and apply `n_star`. Returns `a`, `b`, `floor` and one row per target; a target at or below the floor, or any target when `b <= 0`, is `unreachable`. No interval yet: the predictor recipe is open in [#3](https://github.com/ihmorol/pinn-energy-break-even/issues/3). A fit that does not converge is returned as `fit_failed` with its reason and no prediction, not raised. |

Config keys: `[analysis] threads, records, counters, n_resamples, confidence, seed, drift_max, predictor_model`. `predictor_model` takes only `power_law_floor` until #3 freezes the recipe. `predictor_fraction` (pilot training) and `agreement_factor` (predictor check) are read by the scripts that need them, not here. `configs/w1-analyze.toml` holds only the decided values.

Test, `tests/test_crossover.py`: `n_star` on hand-made lines; None when `e_c <= e_p`; each outcome class from synthetic samples, and the reverse crossing; `expected_setup` and its pass-rate check; `interval` repeats with a fixed seed, gives the true N* on noise-free samples, and widens with noise; `drift` flags a planted slope; the predictor recovers the parameters of a synthetic power law within 1% and flags a target below the floor.

### 2.7 Scripts and configs

Each script reads one config, calls `start_run`, writes one run folder and one record, and ends with `finish_run`. About 40 to 80 lines each, `argparse` only.

| Script | Job | Workloads |
|---|---|---|
| `scripts/check_counters.py` | Counter access, resolution, idle power, noise floor, and wrap period at idle, in one record (`configs/pilot-counters.toml`). The FP32 and FP64 step cost moved to `train_pinn.py` with `configs/w0-stepcost.toml` ([#33](https://github.com/ihmorol/pinn-energy-break-even/issues/33)) | pilot |
| `scripts/verify_classical.py` | Observed order on refined grids and the W0 exact check; writes the verification record | W0, W1 |
| `scripts/make_reference.py` | Fine-grid references on the validation and held-out sets, with a refinement check (run kind `reference`, `configs/w0-reference.toml`). `[reference] method = "refined"` solves each parameter on `n_cells`, at least three grids of one ratio, with the `[classical]` solver, and estimates the relative error of the finest rise on G from the finest three (Richardson with the GCI `safety_factor`, the observed order capped at `order_max`), plus the change on G from one finest-grid solve at `rtol / 10`. Unless that estimate is ten times below the tightest `[gate] targets`, the run fails and writes no references. `method = "exact"` takes the W0 values from `w0_exact`, with zero reference error. Writes `references.npz` (`val_h (n, 2)`, `val_rise_k (n, M)`, `heldout_h (k, 2)`, `heldout_rise_k (k, M)`, `coords_m (M, 3)`, float64, rises in K) and `refinement.json`. Validation and held-out solves are metered apart, in `phases.val_references` and `phases.heldout_references` | W0, W1 |
| `scripts/sweep_classical.py` | Error-matching sweep over grids, methods, and tolerances on the validation set (run kind `sweep`, `configs/w0-sweep.toml`). Reads only `val_h`, `val_rise_k` and `coords_m` of `[sweep] references`. Every setting of `n_cells`, `methods`, `amg_reuse` (for `cg_amg`) and `rtol` (for CG) goes into `sweep.json` with its errors, passes per target, setup cost, per-query cost, phase times and CG iterations. A setting whose CG solve reaches `maxiter` is kept with null errors, every target failed, and the error text in `failure`; any other error fails the run. Per target it picks the cheapest passing setting by energy (the one `energy_counter`, since counters are not summed) and by runtime: lowest per-query cost, then lowest setup cost, then the first in sweep order. With optional `[sweep] min_window_s`, each query window repeats whole passes over the validation set until it lasts that long, and `rounds` gives the count; the per-query cost divides the window by every query, while errors and iterations come from the first pass (#65). The gate rule follows `[gate] rule`, `quantile` and `quantile_method` | W0, W1 |
| `scripts/train_pinn.py` | One training attempt for one config and `--seed` (run kind `training` or `tuning`; `configs/w0-train.toml`, `configs/w0-stepcost.toml`). `[train] threads`, `references_path` and `target_relative_l2` sit next to the `pinn.train` keys. Reads only `val_h`, `val_rise_k` and `coords_m` of `references.npz`. Meters setup into `measurement.setup`, training into `measurement.training`, and `phases.adam`, `phases.lbfgs` and `phases.validation`; the Adam window ends at the first L-BFGS check, whose counter reading closes it. Writes `history.json` (no times or energies, so the same seed and config give the same file), `checks.json` (each validation check with `elapsed_s` and `energy_j` per counter so far, from `pinn.train`'s `on_check`) and `model.pt` (`state_dict`, loaded with `torch.load(..., weights_only=True)`), each with its SHA-256 in `raw_artifacts`. A `FloatingPointError` gives a `failed` record with stop reason `diverged`. No gate label | W0, W1 |
| `scripts/predict_break_even.py` | The frozen C3 pilot predictor (run kind `prediction`; `configs/w0-predict.toml`). Takes S_C and e_C of the candidate `sweep.json` chose per target (`by_energy` for J, `by_runtime` for s), the cost and validation error of every check in the `checks.json` of the pilot records in `[predict] pilot_records`, and e_P from a metered block of `query_count` forward passes on G of the first pilot's model. Sums only `[predict] counters`. `t_tune_j`, `t_tune_s` and `p_pass` are declared in `[predict]`, as is `predictor_model`. Writes `crossover.predict_n_star` in J and in s, with its inputs and the record's start time, to `outputs/<run-id>/prediction.json`; `interval` stays null until #3 fixes the recipe | W0, W1 |
| `scripts/gate.py` | Accuracy gate (run kind `gate`) for one method setting at one target per run, so each target gets its own run and record. `[gate] method` is `classical` (the `[classical]` table) or `pinn` (the state_dict at `[model] path`, checked against `[model] sha256`, with the `[pinn]` table it was trained with). Computes held-out errors on G through `evaluate.errors` against `references.npz` (`[gate] references`, whose `heldout_h` and `coords_m` must equal the config's), applies `evaluate.passes` with `[gate] rule`, `quantile` and optional `quantile_method`, and labels the result `passed`, `missed_some_parameters` (mean error meets the target) or `missed_target` ([training pipeline, Sec. 6](training-pipeline.md#6-run-labels-for-training-records)). Writes the setting, errors, flag and label to `outputs/<run-id>/gate.json` and the flag, rule, target and label to the record (`configs/w0-gate.toml`) | W0, W1 |
| `scripts/run_trials.py` | Metered query blocks (run kind `trial`) for `[trials] method = classical`, `pinn`, or `warm` at one target; the placement is the `[pinn]` device, and `cpu` for the classical solver. Exits before starting unless `verify_record` is a completed verification record whose `verify_cases` orders are all at least `min_order` (gate V), and `gate_record` is a completed, passing gate record at this target for the same setting, problem hashes and model (`classical` for `warm`). Reads idle power once (`[measure] idle_s`), then runs one uncounted warm-up block and `blocks` blocks of `queries_per_block` held-out queries, each block a seeded random order with a seeded random gap from `gap_s`; `rise_discard_s` of uncounted queries come before each block window. Records each block in `measurement.query_blocks` with energy per counter, their sum in `query_block`, and iteration counts; `outputs/<run-id>/trials.json` holds the orders, per-query costs, idle power and `active_counters`, so active-device and whole-boundary energy both come from the per-counter values. The warm start predicts θ at the cell centres, uses it as `x0`, and solves with the same `[classical]` setting and `rtol` (`configs/w0-trials.toml`) | W0, W1 |
| `scripts/analyze.py` | `N*` in J and in s side by side, intervals, outcome classes and drift, per target and pair of PINN and classical placements, written to `outputs/<run-id>/analysis.json` (run kind `analysis`). Reads the schema 2 records in `[analysis] records` and refuses them unless they share `parameter_set_sha256`, `output_grid_sha256`, `problem_sha256` and `protocol.commit`. Energy is the sum of `[analysis] counters` only. `tuning` and `training` records (run window) are charged to `S_P` whatever their status. The pass rate at a target is the share of its training records whose `model_sha256` has a completed `gate` record (`method` `pinn`) with `accuracy.passes` true at that target; an attempt without one, a diverged one included, counts as not passed. Gate records are not charged; completed `trial` records give `e_P`, `e_C` (query blocks) and `S_C` (setup window). Failed and stopped records are listed. A drifting trial leaves N* out. The predictor check waits for `prediction.json` from #33 and `agreement_factor` from #3 | W1 |
| `scripts/run_queue.py` | Runs the `[[step]]` tables of a queue file (`configs/queues/`) in order: each step is one script above with its config, and a seed for `train_pinn`. Skips a step that already has a completed record with the same config path, config SHA-256 and seed (and, when the step names a `since` commit, made on that commit or a later one, for a rerun after a code fix), and commits each new record and the ledger as soon as its step ends, so a stop loses no finished run and the next step starts on a clean tree. A failed or stopped step is committed too and ends the queue; the next call tries it again as a new attempt. Commits records that a stop left uncommitted, names `outputs/<run-id>/` folders that have no record, and refuses to run on `main` or with other uncommitted changes. Writes no record of its own. The records PR is squash-merged after a tag `records/pr-<number>` at its tip keeps the named commits reachable | all |

The existing workspace scripts (`check_workspace.py`, `to_markdown.py`) stay as they are. Configs are named `configs/<workload>-<purpose>.toml`, for example `configs/w1-train.toml`. The first code PR adds `pyproject.toml` with the pins in Section 3.

## 3. Evidence for each design choice

A source is used only if we checked it on 2026-12-01: a note in `references/`, or a repository or package pinned to a release or commit that we confirmed exists. "Not reused" means we read it for design only.

### 3.1 Comparison design

| Choice | Evidence |
|---|---|
| Error-matched classical baseline: the cheapest grid, method, and tolerance that passes each target | [McGreivy and Hakim 2024](../references/mcgreivy-hakim-2024-weak-baselines.md), rule 1 (Sec. 2); [Zhang et al. 2026](../references/zhang-2026-breakeven-complexity.md) (preprint), coarsening by factors of 2, Eq. 2 |
| Try both a sparse direct solve and multigrid | McGreivy and Hakim 2024, Methods 6.1.4: LU fastest for small elliptic problems, multigrid for large ones. DeepOHeat-v1 uses GMRES with AMG as its reference (Sec. VI-B2; [chip-thermal-feasibility.md](literature/chip-thermal-feasibility.md)) |
| Charge tuning and failed attempts in `S_P` | [Huang et al. 2026](../references/huang-2026-solver-review.md) (preprint), Sec. 4.5: tuning multiplies τ; Zhang et al. 2026 leave sweeps out (App. B); [Winkler and Stoll 2026](../references/winkler-stoll-2026-flow-surrogates.md), Sec. 5.4 |
| Average and worst-case `N*` | Zhang et al. 2026, Sec. 4.4 |
| Pilot predictor input: training cost scales with classical query cost | Huang et al. 2026, Eq. 2 and S10 (preprint) |
| Warm start through `x0` | [Eshaghi et al. 2026](../references/eshaghi-2026-nows-warm-start.md), runtime break-even with CG (Sec. S2.4); DeepOHeat-v1, Sec. V-C |

### 3.2 PINN

| Choice | Evidence |
|---|---|
| Adam, then L-BFGS with strong Wolfe line search | [Rathore et al. 2024](../references/rathore-2024-loss-landscape.md), Sec. 6; [Markidis 2021](../references/markidis-2021-pinn-linear-solvers.md), Sec. 2.1 |
| L-BFGS tolerances set in config above the dtype epsilon | [Xu et al. 2025](../references/xu-2025-fp64.md), Sec. 5.2. PyTorch [v2.15.0 `torch/optim/lbfgs.py`](https://github.com/pytorch/pytorch/blob/v2.15.0/torch/optim/lbfgs.py) defaults: `tolerance_grad=1e-7`, `tolerance_change=1e-9`, `history_size=100`, `line_search_fn=None` |
| float64 by default, with a measured FP32 fallback | Xu et al. 2025, Sec. 5.5; [coding rules](coding-rules.md#research-correctness) |
| Robin faces and interface as loss terms; insulated sides by loss or input transform | DeepOHeat code (read, not run) in [chip-thermal-feasibility.md](literature/chip-thermal-feasibility.md#21-deepoheat-dac-2023); [Sukumar and Srivastava 2022](../references/sukumar-2022-exact-bc.md) |
| Two interface candidates | DeepOHeat-v1 code uses one network with an averaged k on the interface plane (our reading, chip-thermal-feasibility.md Sec. 2.2) |
| Sobol set for the L-BFGS phase, resampling in the Adam phase | [Wu et al. 2023](../references/wu-2023-adaptive-sampling.md); Markidis 2021; [Grossmann et al. 2024](../references/grossmann-2024-pinn-vs-fem.md), Sec. 3.1 |
| Frozen stop rule and run labels, all attempts kept | [Chuang and Barba 2022](../references/chuang-barba-2022-pinn-pitfalls.md), Sec. 3 (stopped by judgment); [training-pipeline.md](training-pipeline.md) C15, C16 |
| At least three seeds; report failure counts, not rates | [PINNacle](../references/hao-2024-pinnacle.md), Sec. 4.1; training-pipeline.md C23 |

### 3.3 Measurement

| Choice | Evidence |
|---|---|
| CPU energy from Linux powercap files `energy_uj` and `max_energy_range_uj` | Linux [v6.18 `Documentation/power/powercap/powercap.rst`](https://github.com/torvalds/linux/blob/v6.18/Documentation/power/powercap/powercap.rst) |
| Read as root or after a permission change set at boot | Linux v6.18 [`drivers/powercap/powercap_sys.c`](https://github.com/torvalds/linux/blob/v6.18/drivers/powercap/powercap_sys.c): `energy_uj` mode is `S_IRUSR` |
| On our AMD CPU: package and core counters only, no DRAM | Linux v6.18 [`intel_rapl_common.c`](https://github.com/torvalds/linux/blob/v6.18/drivers/powercap/intel_rapl_common.c) maps AMD families 17h, 19h, and 1Ah to the AMD RAPL defaults; [`intel_rapl_msr.c`](https://github.com/torvalds/linux/blob/v6.18/drivers/powercap/intel_rapl_msr.c) defines package and core registers for AMD. That the Ryzen 7 7700 is family 19h is our reading; confirm in `/proc/cpuinfo` |
| AMD RAPL values come from a model; check against a wall meter if one is found | [Jay et al. 2023](../references/jay-2023-software-power-meters.md), Sec. II.A.3 |
| On Windows, CPU energy from the Energy Meter performance counters (`RAPL_Package0_PKG`, `RAPL_Package0_Core*_CORE`), read with PDH, no extra driver | Energy Metering Interface: energy "returned in picowatt-hours", a 64-bit total "with some arbitrary zero-point" ([`EMI_MEASUREMENT_UNIT`](https://learn.microsoft.com/en-us/windows/win32/api/emi/ne-emi-emi_measurement_unit), [`EMI_CHANNEL_MEASUREMENT_DATA`](https://learn.microsoft.com/en-us/windows/win32/api/emi/ns-emi-emi_channel_measurement_data), [Energy Meter Interface](https://learn.microsoft.com/en-us/windows-hardware/drivers/powermeter/energy-meter-interface)). These pages do not say that the Energy Meter counter set exposes EMI; that it does, in pWh, is our reading, from the instance names and from the energy agreeing with the counter set's own `Power` value. They also say nothing on wrap or reset, so the code treats a backwards step as an error |
| Two minutes of warm-up; reads can be slow because the counter accumulates; handle wrap | [Khan et al. 2018](../references/khan-2018-rapl-in-action.md), Sec. 5.3, 6.2, 6.5 (Intel measurements) |
| GPU energy from `nvmlDeviceGetTotalEnergyConsumption`: mJ since the driver was loaded, Volta or newer | `nvml.h` in [NVIDIA/go-nvml@a301c00ad8ff](https://github.com/NVIDIA/go-nvml/blob/a301c00ad8ff/gen/nvml/nvml.h). The Python names (`pynvml.nvmlInit`, `nvmlDeviceGetHandleByIndex`, `nvmlDeviceGetTotalEnergyConsumption`) are used the same way in Zeus [`zeus/device/gpu/nvidia.py` at zeus-v0.17.0](https://github.com/ml-energy/zeus/blob/zeus-v0.17.0/zeus/device/gpu/nvidia.py), which depends on `nvidia-ml-py` (13.615.71 on PyPI) |
| GPU blocks of at least 5 s, four trials with random gaps, rise time dropped | [Yang et al. 2024](../references/yang-2024-nvml-power-sensor.md), Sec. 5.1 |
| One boundary for both methods, CPU package plus GPU board | [methodology, Sec. 6](methodology.md#6-measurement-protocol); [Henderson et al. 2020](../references/henderson-2020-energy-reporting.md), Sec. 4.3.1 |

### 3.4 Libraries and repositories

| Source (checked 2026-12-01) | What we reuse | What we do not, and why |
|---|---|---|
| SciPy [v1.18.1](https://github.com/scipy/scipy/tree/v1.18.1), installed | `sparse.linalg.splu`, `spilu`, `cg(A, b, x0, *, rtol, atol, maxiter, M)`, `stats.qmc.Sobol`, `stats.bootstrap`, `optimize.curve_fit`, `interpolate.RegularGridInterpolator` | Nothing excluded. SciPy has no incomplete Cholesky, so `spilu` stands in and the swap is recorded |
| PyAMG [v5.4.1](https://github.com/pyamg/pyamg/tree/v5.4.1), MIT, new pin | `smoothed_aggregation_solver`, `ruge_stuben_solver`, `MultilevelSolver.aspreconditioner(cycle="V")` | Its own Krylov wrappers: we use SciPy `cg` so all methods share one stopping rule |
| PyTorch [v2.15.0](https://github.com/pytorch/pytorch/tree/v2.15.0), new pin (CUDA build) | `nn`, `optim.Adam`, `optim.LBFGS`, `autograd.grad`, `inference_mode`, `cuda.synchronize` | Nothing beyond these |
| `nvidia-ml-py` 13.615.71 (PyPI), new pin | `nvmlInit`, `nvmlDeviceGetHandleByIndex`, `nvmlDeviceGetTotalEnergyConsumption` | Power-sample polling: the energy counter is enough |
| Zeus [zeus-v0.17.0](https://github.com/ml-energy/zeus/tree/zeus-v0.17.0), Apache-2.0 | Design only: `ZeusMonitor.begin_window` and `end_window` with GPU sync, a RAPL wrap tracker, and the same `/sys/class/powercap/intel-rapl` path | Not a dependency. Our two counters need about 60 lines, and a separate tool makes it harder to show which readings were used. Possible cross-check later, with approval |
| ML.ENERGY benchmark [v3.0](https://github.com/ml-energy/benchmark/tree/v3.0), Apache-2.0 | The idea of dividing a steady block's energy by its query count ([Chung et al. 2025](../references/chung-2025-ml-energy-benchmark.md), Eq. 1) | Its GPU-only boundary (Chung et al. 2025, Sec. 2.1): our classical solver runs on the CPU |
| CodeCarbon [v3.3.3](https://github.com/mlco2/codecarbon/tree/v3.3.3), MIT | Nothing | Its README says it falls back to an estimate from CPU load when RAPL is not readable; Jay et al. 2023 report a TDP fallback and values almost twice those of other RAPL tools (Sec. III.A.2, V.A.3) |
| DeepXDE [v1.15.1](https://github.com/lululxvi/deepxde/tree/v1.15.1), LGPL-2.1 | Nothing | It hides the training loop, and the ledger needs each phase timed and every stop reason |
| PINNacle [i207M/PINNacle@6f8d69c9c84c](https://github.com/i207M/PINNacle/tree/6f8d69c9c84c), MIT | Protocol facts from our note only | Built on a copy of DeepXDE; its cases retrain per parameter value |
| Chuang and Barba package [barbagroup/scipy-2022-repro-pack, tag 20220530](https://github.com/barbagroup/scipy-2022-repro-pack/tree/20220530), BSD-3 | Their lessons, through our note | Code: its README says Modulus "is not an open-source software" |
| Yang et al. benchmark [JimZeyuYang/GPU_Power_Benchmark@ab12c0606775](https://github.com/JimZeyuYang/GPU_Power_Benchmark/tree/ab12c0606775) | Its findings, through our note | Running it needs conda on Linux and is third-party code; only with approval, as a pilot check of the RTX 3070 |
| DeepOHeat [Cadence-Celsius/DeepOHeat@46ccfe3fd43d](https://github.com/Cadence-Celsius/DeepOHeat/tree/46ccfe3fd43d), MIT, and [xlyu0127/DeepOHeat-v1@3ef3d9c41666](https://github.com/xlyu0127/DeepOHeat-v1/tree/3ef3d9c41666) | Equations, scalings, and settings, already in model-equations.md | Code: we use a plain parametric PINN, and DeepOHeat-v1 has no license file, so its code cannot be copied |

Candidate pins for `pyproject.toml`, checked on PyPI on 2026-12-01: `numpy==2.5.3` and `scipy==1.18.1` (installed), `pyamg==5.4.1`, `torch==2.15.0`, `nvidia-ml-py==13.615.71`. SciPy 1.18.1 needs Python 3.12 or newer, but CI runs Python 3.11 (`.github/workflows/workspace-checks.yml`), so the same PR moves CI to 3.12 or 3.13. Installing these packages needs the owner's go-ahead.

## 4. Minimal-choice table

An efficiency claim in this table is a hypothesis until the named measurement exists.

| Module | Options considered | Chosen | Reason |
|---|---|---|---|
| Config | TOML with `tomllib`; YAML; dataclasses | TOML, plain dicts | Standard library; the coding rules name TOML |
| `problems` | Separate 1D code for W0; reuse the 3D grid with one lateral cell | Reuse 3D | One code path; the W0 exact solution then tests the 3D assembly |
| `classical` grid | Vertex-centred; cell-centred | Cell-centred | Layer interfaces fall on faces and harmonic face k gives flux continuity ([model-equations.md, Sec. 9](model-equations.md#9-classical-solve)) |
| `classical` solvers | `splu`; CG with AMG per query; CG with AMG built once; CG with ILU; CHOLMOD | First four | Measured per target in the sweep: the fastest passing one is the baseline. CHOLMOD needs a new package; add it only if `splu` is the bottleneck and the owner approves |
| `classical` output on G | Solve on G; interpolate from cells | Interpolate, cost charged | Error-matched grids are coarser than G; check the interpolation order in the test |
| `pinn` framework | DeepXDE; JAX (as DeepOHeat-v1); plain PyTorch | Plain PyTorch | Every phase and stop reason visible to the ledger; the research plan names PyTorch |
| `pinn` interface | One network; one per layer | Both, as one switch | The pilot decides; both costs are charged |
| `pinn` training | Adam only; Adam then L-BFGS | Adam then L-BFGS | Section 3.2 |
| `pinn` precision | FP32; FP64 | FP64 default | Check: step time and energy in both, measured by `train_pinn.py` with `configs/w0-stepcost.toml` |
| `measure` counters | Own code; Zeus; CodeCarbon | Own code | Section 3.4. Check: compare against a wall meter if one is found |
| `measure` RAPL wrap | Read only at window ends; poll in a thread | Poll in a thread | Training windows can be longer than one wrap; the wrap period is measured by `check_counters.py` |
| `evaluate` | One function per method; one shared function taking a callable | Shared | Coding rules: one evaluation path |
| `crossover` intervals | Hand-written bootstrap; `scipy.stats.bootstrap` | SciPy | Installed and tested |
| Scripts | One CLI with subcommands; one script per job | One per job, `argparse` | Each script maps to one run kind in the record |

Not built: base classes, registries, plugin systems, subpackages, a logging framework, a config schema library, pandas tables, adaptive sampling, FiLM conditioning (only if the owner approves after a gate failure), and a GPU classical solver in Stage 1 (methodology Sec. 6 allows CPU only when no well-tuned GPU solver exists).

What to profile, with the [performance-profiling](../.agents/skills/performance-profiling/SKILL.md) skill on pilot runs only: for the classical solver, assembly, AMG or ILU setup, solve, and interpolation onto G; for the PINN, point sampling, residual and backward pass, optimizer step, and validation. Each phase gets a `perf_counter` split in the record. Profiling runs are study electricity, not `S_P` or `S_C`.

## 5. Run order and gates

Approval gate A (AGENTS.md): the owner and supervisor approve the machine, the protocol, and the compute budget before any training or energy trial. Tasks 1 to 6 build and verify code and need no such approval; installing packages for them still needs the go-ahead.

Verification gate V: the classical solver must show an observed order of at least 1.9 on every case of `configs/w0-verify.toml` (the manufactured solutions, and W0 against its exact solution with the heat-layer edges on faces and inside cells), and the references must have an estimated error at least ten times below the tightest target ([methodology, Sec. 3](methodology.md#3-accuracy-check-and-reference-solutions)), before any energy trial. The references come from the same finite-difference code on a finer grid, so a code error would be shared; the manufactured-solution and W0 checks are what guard against that. Load the [convergence-study](../.agents/skills/convergence-study/SKILL.md) skill; its `scripts/h_refinement.py` (standard library only) computes the observed order and GCI from recorded errors.

| # | Task | Depends on | Gate before it | Files | Issue |
|---|---|---|---|---|---|
| 1 | Pin dependencies, move CI to Python 3.12 or newer, install deps in CI | owner go-ahead to install | none | `pyproject.toml`, `.github/workflows/workspace-checks.yml` | [#16](https://github.com/ihmorol/pinn-energy-break-even/issues/16) |
| 2 | `problems.py`, `evaluate.py`, W0 and W1 configs | 1 | none | `src/`, `configs/`, `tests/` | [#17](https://github.com/ihmorol/pinn-energy-break-even/issues/17) |
| 3 | `classical.py` and `verify_classical.py` | 2 | none | `src/`, `scripts/`, `tests/` | [#18](https://github.com/ihmorol/pinn-energy-break-even/issues/18) |
| 4 | `pinn.py` | 2 | none | `src/`, `tests/` | [#19](https://github.com/ihmorol/pinn-energy-break-even/issues/19) |
| 5 | `crossover.py` and `analyze.py` on synthetic data | 1 | none | `src/`, `scripts/`, `tests/` | [#20](https://github.com/ihmorol/pinn-energy-break-even/issues/20) |
| 6 | `measure.py` and `check_counters.py`; counter access, boundary, idle power, wrap period, step costs | 1 | A for the measurement runs | `src/`, `scripts/`, `tests/`, `docs/research-plan.md` | [#1](https://github.com/ihmorol/pinn-energy-break-even/issues/1) |
| 7 | Verification run: observed order and W0 exact | 3 | none | `experiments/records/` | [#21](https://github.com/ihmorol/pinn-energy-break-even/issues/21) |
| 8 | W0 end-to-end pilot with both methods | 4, 6, 7 | A | `configs/`, `experiments/` | [#2](https://github.com/ihmorol/pinn-energy-break-even/issues/2) |
| 9 | Freeze the W1 protocol: layout, ΔT_ref, G, gate, stop and retry rules, budgets, interface candidate, block sizes, predictor recipe and agreement criterion | 8 | none | `docs/research-plan.md`, `docs/methodology.md` | [#3](https://github.com/ihmorol/pinn-energy-break-even/issues/3) |
| 10 | W1 references with refinement check | 3, 9 | V | `scripts/make_reference.py` | [#22](https://github.com/ihmorol/pinn-energy-break-even/issues/22) |
| 11 | W1 classical error-matching sweep | 10 | V | `scripts/sweep_classical.py` | [#23](https://github.com/ihmorol/pinn-energy-break-even/issues/23) |
| 12 | W1 PINN tuning under the declared budget | 4, 9, 10 | A | `configs/`, `experiments/` | [#24](https://github.com/ihmorol/pinn-energy-break-even/issues/24) |
| 13 | C3 pilot predictor, committed before task 14 | 5, 11, 12 | A | `scripts/predict_break_even.py` | [#25](https://github.com/ihmorol/pinn-energy-break-even/issues/25) |
| 14 | W1 full training, three or more seeds, accuracy gate | 13 | A | `scripts/train_pinn.py` | [#26](https://github.com/ihmorol/pinn-energy-break-even/issues/26) |
| 15 | W1 energy and time trials, CPU and GPU placement | 6, 11, 14 | A, V, both methods pass the target | `scripts/run_trials.py` | [#27](https://github.com/ihmorol/pinn-energy-break-even/issues/27) |
| 16 | W1 warm start | 15 | A | `scripts/run_trials.py` | [#28](https://github.com/ihmorol/pinn-energy-break-even/issues/28) |
| 17 | Analysis and course report | 15, 16 | none | `scripts/analyze.py` | [#29](https://github.com/ihmorol/pinn-energy-break-even/issues/29) |
| 18 | Stage 2 design | 17 checked | owner | this file | [#30](https://github.com/ihmorol/pinn-energy-break-even/issues/30) |

Task 13 before task 14 keeps the predictor blind (decision 3, approved for W1 on 2026-12-12). The research plan's Stage 1 table runs the predictor in week 6, after the seed-0 tuning and before full training.

## 6. Rules for contributors and agents

The rules already live in [AGENTS.md](../AGENTS.md), [CONTRIBUTING.md](../CONTRIBUTING.md), and the [coding rules](coding-rules.md). This plan adds no rules file. The PR that adds this plan adds the missing pieces where they belong:

- CONTRIBUTING.md: the steps for a code task, and a check before every commit.
- coding-rules.md: thread counts fixed and recorded; counters never replaced by estimates in code; tests that need NumPy, SciPy, or PyTorch run in CI, never skipped.

Skills to load for each task are listed in its issue. For every task: [research-coding](../.agents/skills/research-coding/SKILL.md), then [research-review](../.agents/skills/research-review/SKILL.md) before the PR, and [research-writing](../.agents/skills/research-writing/SKILL.md) for all prose.

## 7. Open decisions for the owner

1. Approve the machine (AMD Ryzen 7 7700, 8 cores and 16 threads; NVIDIA RTX 3070, 8 GB, power limit 100 W, driver 616.56; 31 GB memory; confirmed on 2026-12-01), the protocol, and the compute budget.
2. Approve installing the pinned packages and moving CI to Python 3.12 or newer.
3. Run the pilot predictor before full training (task 13 before 14) so C3 is a blind test.
4. Accept "CPU package plus GPU board" as the energy boundary, with DRAM not covered and AMD RAPL marked as model-based; run all energy trials under native Linux, since Windows has no powercap interface. Is a wall meter available?
5. Gate rule, stop rule, maximum retries, and whether validation solves count in setup cost ([training-pipeline.md, Sec. 10](training-pipeline.md#10-decisions-needed-from-the-team)).
6. Give the warm start a fixed slot in Stage 1, or keep "if time allows".
7. W1 layout, component shape (needs the DeepOHeat-v1 data files: a download that needs approval), ΔT_ref, and the output grid G.
8. Use `spilu` as the stand-in for incomplete Cholesky, or approve a package for true incomplete Cholesky.
9. Keep or drop W3, and a source for density and heat capacity before W2.

On 2026-12-12 the owner approved the W1 answers to decisions 3 to 8, with changes ([research plan, Sec. 8](research-plan.md#w1-protocol-approved-2026-12-12-3)): the predictor before full training (3); the Windows 11 pilot machine with the Windows Energy Meter and NVML instead of native Linux, and the wall meter still open (4); the worst-case gate as in W0 (not the proposed "at most one held-out set may miss"), the W0 stop and retry rules, and validation solves counted in setup cost (5); the warm start only if time allows (6); the published three layers with the #53 values (7); and `spilu` with its limit stated (8). The supervisor has not approved yet; the owner started the W1 runs before that, as an owner decision. Decision 1's W1 budget cap follows the estimate runs. Decision 9 is a Stage 2 item and stays open.
