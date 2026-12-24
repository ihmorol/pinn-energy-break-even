# Experiment records

There are no break-even results yet. The records so far are the classical verification runs, the pilot machine's counter check, the W0 references and the W0 step-cost runs (#1), and the W0 pilot (#2: sweep, trainings, gates and classical query blocks; summary in research plan Sec. 8). The files here define how to record them. The [research plan](../docs/research-plan.md) holds the scope and the protocol decisions still to freeze.

## Before a run

Use the [experiment-run skill](../.agents/skills/experiment-run/SKILL.md). Confirm that the requested work has an approved machine, purpose, protocol, and compute budget. Do not start training or energy trials just because a run template exists. Full energy trials require usable measurements and both methods passing the accuracy target being tested.

Use a unique run ID in the form `YYYYMMDDTHHMMSSZ-short-task-tag`, based on the actual UTC start time and a short task label. Every script runs inside `measure.recorded_run(config, tag, root)` from `src/pinn_energy_break_even/measure.py`. It makes the run ID, creates `outputs/<run-id>/` and stops if that folder exists, and always writes `experiments/records/<run-id>.json` from [run-template.json](run-template.json) with `is_template` false and status `completed`, `failed`, or `stopped` (interrupted). A failed or stopped record keeps the error text in `failure_or_stop_reason`. A record prepared by hand starts as a copy of the template with status `planned`.

To run several steps, list them in a queue file under `configs/queues/` and call `python scripts/run_queue.py --queue <file> --root .` on a records branch. It commits each record as soon as its step ends and skips the steps that already have a completed record, so after a stop the same command carries on from the first step not done. A code change alone does not rerun a step; to rerun one after a fix, give the step `since = "<commit of the fix>"`, and only records made on that commit or a later one count. A failed or stopped attempt stays in the records and the ledger. A step killed without a record, for example by a power cut, gets a `stopped` record at the next start, with its energy and time up to the last row of its `power.csv`; the PR says what happened. A folder from before this rule has no `started.json`, so the queue only names it. Main keeps a linear history, so a records PR is squash-merged and the branch commits that records name are not in main. Before the merge, push a tag `records/pr-<number>` at the branch tip, so every commit a record names stays reachable (`git merge-base --is-ancestor <commit> records/pr-<number>`).

The W1 query rerun has its own [instructions](w1-queries-handoff.md) and works in the same way. The W1 main run has its own [instructions](w1-run-handoff.md) and its own command, `python scripts/run_w1.py --config configs/w1-run.toml --root .`, which writes the configs, runs the steps through the queue and carries on after a stop in the same way. After each step it copies the run's files up to 5 MB to `experiments/w1-run/<run-id>/`, writes one row per run to `experiments/w1-run/runs.csv`, and pushes the branch. Git stores the text copies with LF line endings, so the SHA-256 in a record matches the file under `outputs/`, not always the copy.

The blank values are unknown, not zero. Keep a missing reading as `null` with a reason. Do not run with unresolved settings that affect fairness or safety. Set the Git commit and record any uncommitted changes; a commit hash alone cannot reproduce a dirty tree.

## What a record needs

- The task, operator, start/end time, code commit, configuration path and hash, software versions, hardware, seeds, and device/thread settings.
- The workload ID (W0 to W3, see the [methodology](../docs/methodology.md#2-workloads)), the run kind (tuning, training, gate, trial, pilot predictor, warm start, counter check, verification, or analysis; `[run] kind` in the config), and the device placement.
- The protocol version, parameter sets, output grid, accuracy target, reference method, and error result. Use the same held-out workload for both methods.
- The allowed classical reuse, PINN model/checkpoint, query count, batch size, warm-up, repetition, and GPU synchronization policy.
- The common measurement boundary, counter coverage, idle/background policy, and sampling interval. Mark values as `counter`, `integrated_power`, `modeled`, or `unavailable` as appropriate.
- Setup and training totals, plus query-block energy and elapsed time. Derive per-query costs from the block totals and the number of queries. Keep units explicit: joules and seconds.
- Raw output locations and hashes, failures, warnings, retries, and the costs included in the deployment estimate. Never keep only the best seed.

Use the same meaning for a field across both methods. If a phase does not apply, record that reason; do not silently mix "not applicable" with a missing measurement. Note whether phases overlap so they are not summed twice. Record raw data before computing a crossover.

Write large generated files under `outputs/<run-id>/`. They are ignored by Git. Keep small metadata and evidence tables in tracked records or later report files. Before removing local outputs, copy them to approved shared storage and record a location and SHA-256 hash. Ignoring a file does not preserve it for another member.

## Record schema version 2

Version 2 keeps every version 1 key and adds the fields below. `finish_run` refuses a record whose keys differ from the template, and a NaN or infinite value. An empty object or list in the template is filled by the script with its own names or entries.

| Field | Meaning |
|---|---|
| `problem_sha256`, `output_grid_sha256` | SHA-256 of the problem definition and of the output grid G, beside `parameter_set_sha256`. Records compared with each other must have the same values |
| `environment.numpy`, `environment.pyamg`, `environment.nvidia_ml_py` | Installed versions, read when the run starts |
| `environment.gpu_driver`, `environment.gpu_power_limit_w` | NVML driver version and power limit in W, when the GPU is in the boundary; `environment.gpu` then holds the GPU name |
| `environment.cpu`, `environment.memory`, `environment.power_plan` | CPU name, installed memory, and the active Windows power plan (null on other systems), read when the run starts |
| `measurement.power_trace_path`, `measurement.power_trace_sha256` | The run's `power.csv`: `elapsed_s`, the energy in J per counter since the run started (one row per `poll_s`), and `event`. A row with an event has no energy; it marks the start or end of a named window, such as `training start` or `block 3 end`, on the same clock. Power is the difference of two energy rows over their time |
| `environment.threads` | `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS` and `torch` (from `torch.get_num_threads()`) when the run starts; null when a variable is unset or torch is not loaded. Scripts call `measure.fix_threads` before they import NumPy, SciPy or torch |
| `measurement.boundary` | Names of the counters in the boundary, from `[measure]` in the config: powercap zone names such as `package-0` and `core` (the same names when `counter_source = "windows-energy-meter"` reads them from the Windows Energy Meter counters), and `gpu-<index>` for NVML. `environment.measurement_tool` names the sources used, for example `windows-energy-meter, nvml`. It may be empty only for a run kind that the config lists in `no_energy_claim_kinds` (for example `verification`, `analysis`) |
| `measurement.counters` | Written by `scripts/check_counters.py`: per counter `name`, `source_kind`, `resolution_j` (smallest step seen), `update_interval_s`, `idle_power_w`, `noise_floor_w` (standard deviation of power over the idle windows), `range_j`, and `wrap_period_at_idle_s`. Other runs leave it empty |
| `measurement.run` | The whole run as one window, metered by `recorded_run`: `energy_j`, `elapsed_s`, `source_kind`, `notes`. The ledger rows come from it |
| `measurement.query_blocks` | One entry per metered query block: `index`, `query_count`, `energy_j`, `elapsed_s`, `source_kind`. `query_block` stays as their summary |
| `phases` | Phase name to seconds, from `time.perf_counter` splits (profiling, [implementation plan, Sec. 4](../docs/implementation-plan.md#4-minimal-choice-table)) |
| `training` | `stop_reason`, `phase_times_s` (phase name to seconds), and `history_path` |
| `solver` | `method`, `rtol`, and `iteration_counts` (one per query; for a trial, one per held-out row of its first block, and `trials.json` has every query) |

In every window (`setup`, `training`, `query_block`, each of `query_blocks`, and `run`), `energy_j` maps each counter name to joules. It is null when nothing was read. `source_kind` is `counter` only when every value in the window was read from a counter; otherwise it is `unavailable` and `notes` gives the reason. No code path makes an estimate. Zones can nest (a `core` zone is a subzone of its `package` zone), so check the boundary before adding counters.

After a run, keep raw readings and failures unchanged. Correct metadata through a recorded change that explains the correction. Do not reuse a run ID for another attempt. A stopped or failed run still consumed electricity and belongs in the study log.

## Study electricity ledger

[study-energy.csv](study-energy.csv) contains only a header until real work is measured. Add one row for each non-overlapping measured or estimated activity window, including pilots, validation, tuning, failures, and repeated trials. Each row links back to the run record.

`finish_run` adds the rows for each run from `measurement.run`: one row per counter, with the counter name in `measurement_boundary` and the run ID in `overlap_group`, because the rows of one run share one window. A run with no counter reading (it failed before the meter started, or its kind makes no energy claim) gets one row with a blank `energy_j`, `source_kind` `unavailable`, and the reason in `notes`. Entry IDs are `<run-id>-<n>`; a repeated ID or a changed header stops the write. To total one counter over the study, add its rows across runs.

| Column | Meaning |
|---|---|
| `entry_id`, `run_id` | Unique ledger entry and related run |
| `started_at_utc`, `ended_at_utc` | Actual UTC times for the accounted interval |
| `activity` | Work included in the interval |
| `energy_j` | Electricity in joules; blank if unavailable, never a made-up zero |
| `source_kind` | Counter, integrated power, modeled estimate, or unavailable |
| `measurement_boundary` | Components covered by the value |
| `overlap_group` | Shared identifier when intervals or devices overlap; explain how double counting is avoided |
| `record_path` | Repository-relative run record path |
| `notes` | Limits, missing readings, or the reason for an estimate |

Do not sum a whole-run total and its component phases. Do not double count overlapping CPU/GPU windows or overlapping telemetry sources. Mark and explain overlaps before computing the study total. Do not pool values with different coverage as if they measured the same system; report separate subtotals when a common total cannot be justified.

The deployment estimate answers the cost of using a solver/model under a stated retry policy. The study ledger reports electricity spent doing the research. Keep those accounts separate and state any unmeasured work.
