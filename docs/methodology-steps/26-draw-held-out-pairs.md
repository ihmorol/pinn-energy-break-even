# 26 · Draw held-out pairs

**Phase:** 8 · Sets and grid (flowchart page 3) · **Overview box:** box 2 · **Status:** code built and tested, not run yet

**What this is.** The sealed test set both methods are judged and metered on.

**Our job.**
- Keep it sealed: only `gate.py` and `run_trials.py` read it.

**What to understand.**
- Corners are in because errors are usually worst at the edge of the parameter box.

**What to look for.**
- Any tuning decision made after seeing held-out errors.

**Done when.** heldout hash in every record.

**Novelty.** Not novel; same held-out set for both is a fairness rule.

**Files and evidence.** [problems.py](../../src/pinn_energy_break_even/problems.py)

---
← [25 Draw validation pairs](25-draw-validation-pairs.md) · [all steps](README.md) · [27 Fix the output grid G](27-fix-the-output-grid.md) →
