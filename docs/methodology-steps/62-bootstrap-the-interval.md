# 62 · Interval

**Phase:** 18 · Break-even (flowchart page 6) · **Overview box:** box 16 · **Status:** code built and tested, not run yet

**What this is.** How much N\* moves when seeds and blocks are resampled.

**Our job.**
- Report lo, hi and the share of resamples with no crossing.

**What to understand.**
- With 3 seeds the interval is coarse (at most 10 distinct means).

**What to look for.**
- A narrow interval read as certain when few seeds exist.

**Done when.** Interval per N\*.

**Novelty.** Supports G2 (seed spread is part of the ledger).

**Files and evidence.** [crossover.interval](../../src/pinn_energy_break_even/crossover.py)

---
← [61 N\* in seconds](61-compute-n-star-seconds.md) · [all steps](README.md) · [63 Outcome class](63-assign-the-outcome.md) →
