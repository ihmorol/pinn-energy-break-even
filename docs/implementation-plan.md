# Implementation plan

**Status (2026-12-01):** Proposal for the team and the owner. The workloads changed to the chip thermal use case on 2026-12-01 ([model-equations.md](model-equations.md)); rows below that name the chip are updated, and the flowchart figures still show the old 2D W1 wording. No code, training, or energy run exists yet. Nothing here is a measured result. Time and energy figures below are estimates or literature values and are labeled as such. Where this file differs from the [research plan](research-plan.md), the research plan wins until the owner approves the change.

**Figure:** [methodology-flowchart-v3.pdf](figures/methodology-flowchart-v3.pdf) shows every step of the widened design on two pages (26 numbered steps, 5 decisions). Part 1 covers the pilot on W0, the frozen protocol, and building the classical baseline and the PINN. Part 2 covers the accuracy gate, the metered trials and warm start, and the analysis and report. Each part also has its own `.pdf`, `.svg`, `.html`, preview `.png`, and the `.json` spec that builds it (`figures/methodology-flowchart-v3-part1.*`, `-part2.*`).

## 1. The widened goal in one paragraph

The old plan measured one break-even count for one 2D diffusion family. The new plan (owner, 2026-11-30) measures when a physics-trained model pays back its full training cost against a strong classical solver, in energy and in runtime, across W0 to W3, and adds two tests: a cheap pilot that predicts N\* (C3) and a PINN warm start for the classical solver (C4). Stage 1 is W1 only, on one machine, in 12 weeks. Stage 2 adds W1b, W2, W3, and the full warm-start study. The [novelty review](reviews/2026-11-30-novelty-review/results.md) is clear that the formula and the decision rule are not new. The contribution is the measurement.

## 2. Pros and cons

### Strengths

| Point | Why it matters |
|---|---|
| The gap is real and narrow | No study found meters energy for both methods at matched accuracy with tuning and failures charged (G1, G2). The claim is small enough to defend. |
| A negative result still counts | "No break-even in a useful range" answers Q1. The study cannot fail by getting the "wrong" answer. |
| Stage 1 stands alone | W1 alone gives C1, a first C3 check, and maybe C4. The course report does not depend on Stage 2. |
| The protocol is already written | Methodology, training pipeline, run template, and ledger exist. Code can follow the documents instead of inventing rules. |
| Small compute | W1 needs a small network and small grids. One desktop is enough (Section 5). |

### Weaknesses and risks

| Risk | Effect | What to do |
|---|---|---|
| **The pilot predictor is not blind in the current timeline.** The plan trains the full PINN in weeks 3 to 5 and runs the predictor in week 7. By then the team already knows S_P. | C3 loses its value: a prediction made after seeing the answer is not a test. | Run the predictor right after the pilot tuning and before the full seeded runs (Section 4, week 5). Commit its output to the repo with a timestamp before any full run. Needs owner approval since it changes the week order. |
| **The plan names Intel RAPL for CPU and DRAM. The candidate machine has an AMD Ryzen 7 7700.** AMD exposes package and core energy through the same RAPL interface on Linux, but no DRAM domain. | The boundary in Methodology Section 6 cannot include DRAM by counter. | State the boundary as "CPU package + GPU board". Label DRAM as not covered. Check package totals against a wall meter if one is found. AMD counter accuracy needs a source check before we rely on it. |
| **Windows has no RAPL interface.** `/sys/class/powercap` exists only on Linux, and WSL2 cannot read it. CodeCarbon on this setup falls back to a TDP-based estimate, which is exactly what the gap analysis faults in Jediný 2025. | CPU energy would be "modeled", which breaks G1. | Run all energy trials under native Linux (dual boot or a USB install). Windows is fine for writing code and unit tests. |
| **Consumer GPU and FP64.** The RTX 3070 runs FP64 far slower than FP32 (GA104 has a small FP64 rate). The training plan prefers FP64 (catch C2, C3). | FP64 training on this GPU may cost more than on CPU. S_P depends on this choice. | Pilot measures time and energy per step for FP32 and FP64 on CPU and GPU before freezing (already C3 in the training plan). Record dtype per run. |
| **The GPU has a 100 W power limit set** (`nvidia-smi`, 2026-12-01). | GPU results depend on this cap. | Record the limit in every run record and keep it fixed. Ask who set it before changing it. |
| **W1 may be easy for the classical solver.** A 3D chip grid of about 571,000 unknowns with CG and AMG may take about a second per solve (estimate), and W0 is a 1D formula. | N\* may be very large or absent on W1. That is a valid result but may make Stage 1 read as "classical wins". | Keep it (it is the honest hard test). Give the warm start (C4) a fixed slot instead of "if time allows", since it is the most likely place for a PINN payback on W1. |
| **Short queries are hard to meter.** Millisecond solves sit near counter resolution and Python overhead. | Noisy e_C and e_P. | Block protocol from Methodology Section 6: blocks of K queries lasting several seconds, R repeats, warm-up not counted. Size K on the pilot. |
| **No incomplete Cholesky in SciPy.** The methodology lists CG with incomplete Cholesky. | A missing baseline candidate. | Use ILU (`scipy.sparse.linalg.spilu`) as the stand-in and record the swap, or add the `ilupp` package if the owner wants true incomplete Cholesky. |
| **No well-tuned GPU classical solver.** | A weak GPU baseline would fake a break-even. | Classical on CPU only in Stage 1, as the methodology already allows. |
| **The field moves fast.** Four of the deciding studies are preprints from October and November 2026. | Someone may publish the measurement first. | Finish Stage 1 on W1 before widening anything. Recheck the preprints before submission. |
| **Scope is wide for the team size.** 5 workloads x 3 targets x 2 placements x 3+ seeds x warm start. | Stage 2 can slip. | Treat W3 (Burgers) as optional in Stage 2. W1b and W2 reuse most W1 code; W3 needs time as an input and Newton steps. |
| **One machine, approval pending.** The supervisor has not approved the machine, protocol, or budget. | No training or energy trial may start. | Get approval in week 1 with the facts in Section 5. |

### Verdict

The widened idea is worth doing in its staged form. The two changes that matter most before any code: make the predictor blind (run it before the full training), and fix the energy boundary for the AMD machine under Linux. Everything else in the plan can be built as written.

## 3. Tech stack

One Python package, flat modules, versions pinned in `pyproject.toml` with the first code PR ([coding rules](coding-rules.md)). The list is the smallest set that covers the plan.

| Need | Library | Notes |
|---|---|---|
| Language | Python 3.12 or 3.13 | 3.13.7 is installed. Use 3.12 in a venv only if a wheel below is missing for 3.13. |
| Arrays | NumPy | Installed (2.5.3). |
| Sparse matrices, direct solve, CG, ILU | SciPy (`scipy.sparse`, `splu`, `cg`, `spilu`) | Installed (1.18.1). `splu` gives the direct LU baseline. |
| Algebraic multigrid | PyAMG (`smoothed_aggregation_solver`, `.aspreconditioner()`) | Not installed. CG with AMG and the warm start (pass `x0`). |
| Sobol points, bootstrap, curve fit | SciPy (`stats.qmc.Sobol`, `stats.bootstrap`, `optimize.curve_fit`) | Same install. Curve fit drives the pilot predictor. |
| PINN | PyTorch (`torch.optim.Adam`, `torch.optim.LBFGS` with `line_search_fn="strong_wolfe"`, `torch.autograd.grad`, `torch.inference_mode`) | Not installed. Use the CUDA build for the RTX 3070. |
| GPU energy | `nvidia-ml-py` (imports as `pynvml`), `nvmlDeviceGetTotalEnergyConsumption` | Not installed. Counter in millijoules, read before and after a block. |
| CPU energy | Linux powercap files, `/sys/class/powercap/intel-rapl:0/energy_uj` and `max_energy_range_uj` | No package. About 20 lines in `measure.py`, with wraparound handled. Needs root or a read permission set at boot. |
| Settings | `tomllib` (standard library) | One TOML file per run setting in `configs/`. |
| Records | `json`, `hashlib`, `csv` (standard library) | Run records follow `experiments/run-template.json`. |
| Plots | Matplotlib | Installed (3.11.2). Project skills `matplotlib` and `scientific-visualization` set the style. |
| Tests | `unittest` (standard library) | Matches the existing checks. |

Left out on purpose: CodeCarbon (TDP fallback on this machine, see Section 2), Zeus (adds a dependency for 40 lines we can write and test; useful later as a cross-check), DeepXDE and similar PINN libraries (hide training details the ledger must record), CuPy (no GPU classical baseline in Stage 1), pandas (CSV plus NumPy is enough).

## 4. Code plan

Layout from the [coding rules](coding-rules.md). Line counts are rough targets, not limits.

| Module | What it holds | Key functions | Size |
|---|---|---|---|
| `problems.py` | W0 and W1 chip definitions (layers, κ(z), source layout, Robin coefficients), parameter sets, exact W0 solution and manufactured solutions | `chip_layers(cfg)`, `source(x, y, z, layout)`, `w0_exact(z, p_top, p_bot)`, `parameter_sets(cfg, seed)` (train, validation, sealed held-out with box corners, hashes) | ~100 |
| `classical.py` | 3D seven-point stencil with harmonic face-averaged κ, Robin rows on the cooled faces (matrix = fixed part + p-dependent boundary parts), 1D solver for W0, direct LU, CG with AMG, CG with ILU | `assemble_parts(grid)`, `matrix(parts, p_top, p_bot)`, `solve(A, b, method, tol, x0=None)` | ~140 |
| `pinn.py` | MLP with tanh and Glorot init, input normalization, one network or one per layer, PDE, Robin, side, and interface residuals, Adam then L-BFGS, stop rule, run label | `Model`, `residuals(model, pts)`, `train(cfg, seed, ledger)` | ~170 |
| `measure.py` | One context manager that reads RAPL and NVML counters and `perf_counter`, synchronizes the GPU, and returns joules and seconds per block | `meter(devices)`, `idle_power(seconds)` | ~80 |
| `evaluate.py` | The one shared error check: relative L2 of the temperature rise on the fixed output grid, gate rule | `rel_l2(u, u_ref)`, `gate(errors, target, rule)` | ~40 |
| `crossover.py` | Cost lines, N\*, outcome class, bootstrap interval, linear-model check, pilot predictor fit | `break_even(S_p, e_p, S_c, e_c)`, `outcome_class(...)`, `predict_n_star(pilot_log, cfg)` | ~120 |

Thin scripts in `scripts/`: `check_counters.py`, `verify_solvers.py`, `sweep_classical.py`, `train_pinn.py`, `predict.py`, `run_trials.py`, `analyze.py`. Each reads one config, writes one new `outputs/<run-id>/` folder, and writes a run record.

Tests in `tests/`, CPU only, seconds each:

- `test_classical.py`: second-order convergence on a manufactured solution, including the layer interface and Robin faces; the 3D solver on a source that fills the whole area matches the exact W0 solution; the split matrix equals direct assembly for random p; all solvers agree.
- `test_pinn.py`: residual, Robin, and interface terms vanish on a manufactured θ; derivatives pass through the input normalization; NaN stops the run with label `diverged`.
- `test_measure.py`: RAPL wraparound arithmetic on fake readings; meter returns non-negative energy.
- `test_crossover.py`: N\* on hand-made lines; each of the five outcome classes; no N\* when e_C ≤ e_P.
- `test_evaluate.py`: rel L2 on known arrays; gate rule on worst case and on a quantile.

## 5. Workspace resources and what is realistic

### What exists

| Resource | State |
|---|---|
| Plan, methodology, training pipeline, model equations | Written, consistent with the widened goal |
| Literature | 59-paper evidence table, gap analysis, novelty review, 56 PDFs under `downloads/` |
| Run record template and study electricity ledger | Ready (`experiments/`), empty |
| Code | None yet. No `src/`, `configs/`, or `pyproject.toml` |
| Project skills | `research-coding`, `experiment-run`, `convergence-study`, `benchmark-and-mms-planner`, `linear-solvers`, `performance-profiling`, `statistical-analysis`, `matplotlib` cover each module above |
| Paper drafts | Old IEEE drafts removed in the restructure; templates and `build_paper.py` remain in `writings/` |

### Candidate machine (checked 2026-12-01)

| Part | Found | Fit for the plan |
|---|---|---|
| CPU | AMD Ryzen 7 7700, 8 cores, 16 threads | Enough for all classical solves. Package energy readable under Linux only, no DRAM counter. |
| GPU | NVIDIA RTX 3070, 8 GB, power limit 100 W | Enough for W1 to W3 PINNs. NVML energy counter available. Slow FP64. |
| Memory | 31 GB | Enough for fine-grid 3D references with CG and AMG (the 101 x 101 x 56 grid is about 571,000 unknowns; a direct 3D factorization needs a memory check). |
| OS | Windows 11 | Code and tests yes; metered CPU energy no. Linux needed for trials. |
| Disk | G: 121 GB free, D: 546 GB free, C: 26 GB free | Keep `outputs/` off C:. |
| Wall meter | Unknown | Ask the team. A plug meter with logging would check the counters. |
| Python | 3.13.7 with NumPy, SciPy, Matplotlib | PyTorch, PyAMG, `nvidia-ml-py` still to install (needs the go-ahead). |

### Realistic scope

| Item | Realistic on this machine? | Note |
|---|---|---|
| W0 pilot and solver checks | Yes | Days, not weeks. |
| W1 classical baseline, error-matched, 1e-2 and 1e-3 | Yes | 3D grids up to about 571,000 unknowns; the sweep takes minutes, not hours (estimate). |
| W1 PINN at 1e-2 | Uncertain | Smooth in the two parameters, but a conductivity jump (1 to 20) and sharp source edges in space. The interface candidates decide this. |
| W1 PINN at 1e-3 | Uncertain | DeepOHeat reports small errors in kelvin, but measured on the rise they are several percent in the cooling case (our arithmetic). Held-out error on the rise is the real test. |
| W1 at 1e-4 | Uncertain | Stretch target, as the plan says. |
| Energy trials, CPU and GPU | Yes, under Linux | Blocked on Windows. |
| Pilot predictor (C3) | Yes, if run blind | See the reorder below. |
| Warm start on W1 (C4) | Yes | Same CG with AMG code, `x0` from the PINN. Cheap to add. |
| W1b, W2 (Stage 2) | Yes, later | Reuse W1 code; W1b adds moving sources and up to 20 inputs; W2 adds time stepping and needs material data. |
| W3 Burgers (Stage 2, optional) | Risky | Outside the chip use case. Known PINN failure on steep fronts; Newton solver work. |
| Second machine | No | Not available; needs approval anyway. |

Training budget, as a literature anchor only: physics-only parametric training in Wang, Wang, Perdikaris 2021 took 0.03 to 9.25 GPU-hours across their problems. W1 with two parameters and a small network should sit near the low end. This is an expectation to check in the pilot, not a number to plan around.

### Proposed Stage 1 schedule (changes in bold)

| Week | Work | Done when |
|---|---|---|
| 1 | Approval request. Linux on the desktop. `measure.py` with tests. Idle power and counter noise. FP32 and FP64 step cost. | Counter readings in a pilot record |
| 2 | W0 solver and order check. Small W0 PINN run through the full pipeline. **Owner freezes the W1 protocol and the AMD boundary.** | Checks pass, protocol committed |
| 3 | W1 classical: 3-part assembly, LU, CG with AMG, CG with ILU, reference, error-matching sweep | `test_classical.py` passes; S_C and e_C candidates |
| 4 | W1 PINN code and declared tuning budget; tuning runs logged | `test_pinn.py` passes; tuning ledger |
| **5** | **Pilot predictor run and committed before full training** | Predicted N\* with interval in the repo |
| 6 to 7 | Full training, 3 or more seeds, failures kept; accuracy gate | Gate results, training ledger |
| 8 to 9 | Energy and time trials, CPU and GPU placement | Trial records, block data |
| **10** | **Warm start on W1 (fixed slot)** | Warm-start records |
| 11 to 12 | N\*, intervals, outcome classes, predictor check, report | Course report |

## 6. Decisions needed from the owner

1. Move the pilot predictor before full training (week 5) so C3 is a blind test.
2. Accept "CPU package + GPU board" as the energy boundary on the AMD machine, with DRAM declared not covered.
3. Run all energy trials under native Linux on the desktop.
4. Use ILU as the stand-in for incomplete Cholesky, or approve `ilupp`.
5. Give the warm start a fixed week in Stage 1.
6. Approve installing PyTorch (CUDA build), PyAMG, and `nvidia-ml-py` and starting the first code PR.
