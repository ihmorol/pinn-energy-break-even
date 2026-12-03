# 9 · Write the code

**Phase:** 3 · Build (flowchart page 1) · **Overview box:** before box 1 · **Status:** done

**What this is.** The study code in `src/` and the ten scripts in `scripts/`.

**Our job.**
- Know which module does what: problems (chip, sets, grid), classical (FD solve), pinn (model, training), measure (counters, records), evaluate (error), crossover (N\*, intervals, predictor).

**What to understand.**
- The scripts are the run steps: check_counters, verify_classical, make_reference, sweep_classical, train_pinn, predict_break_even, gate, run_trials, analyze.

**What to look for.**
- A script that reads held-out answers where it should not (only gate and trials may).

**Done when.** Merged in PRs #37 to #46.

**Novelty.** Not novel; the harness becomes the open release (C5).

**Files and evidence.** [Source](../../src/pinn_energy_break_even/__init__.py) · [Scripts](../../scripts/analyze.py)

---
← [8 Plan the records](08-plan-the-records.md) · [all steps](README.md) · [10 Test the code](10-test-the-code.md) →
