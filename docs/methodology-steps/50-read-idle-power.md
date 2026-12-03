# 50 · Read idle power

**Phase:** 15 · Session (flowchart page 5) · **Overview box:** box 14 · **Status:** code built and tested, not run yet

**What this is.** Idle draw at the start of each trial run.

**Our job.**
- Keep it in trials.json; use it only for the whole-boundary value.

**What to understand.**
- Silently subtracting idle would change the boundary.

**What to look for.**
- Idle power that differs a lot between sessions.

**Done when.** idle_power_w in trials.json.

**Novelty.** Supports G1.

**Files and evidence.** [run_trials.py](../../scripts/run_trials.py)

---
← [49 Clean the machine](49-clean-the-machine.md) · [all steps](README.md) · [51 Warm-up block](51-warm-up-block.md) →
