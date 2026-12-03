# 25 · Draw validation pairs

**Phase:** 8 · Sets and grid (flowchart page 3) · **Overview box:** box 2 · **Status:** code built and tested, not run yet

**What this is.** A small set of cooling pairs used to tune the classical sweep and to pick the best PINN state.

**Our job.**
- Generate with `problems.parameter_sets`; store the SHA-256.

**What to understand.**
- Validation answers may reach training; held-out answers never do.

**What to look for.**
- Overlap with the held-out set (the code raises).

**Done when.** val hash in every record.

**Novelty.** Not novel; a standard split.

**Files and evidence.** [problems.py](../../src/pinn_energy_break_even/problems.py)

---
← [24 Fix the predictor rule](24-fix-the-predictor-rule.md) · [all steps](README.md) · [26 Draw held-out pairs](26-draw-held-out-pairs.md) →
