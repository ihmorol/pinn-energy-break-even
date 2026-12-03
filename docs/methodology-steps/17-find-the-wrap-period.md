# 17 · Wrap period

**Phase:** 5 · Energy counters (flowchart page 2) · **Overview box:** box 3 · **Status:** code built and tested, not run yet

**What this is.** RAPL counters wrap after a fixed energy; long training windows can pass a wrap.

**Our job.**
- Read max_energy_range_uj and the wrap period at idle.
- Keep poll_s far shorter than the wrap period.

**What to understand.**
- A thread polls the counter and adds (max − start) + end on each wrap.

**What to look for.**
- Negative energy in a window means a missed wrap.

**Done when.** wrap_period_at_idle_s in the record.

**Novelty.** Supports G1: long training windows are measured correctly.

**Files and evidence.** [measure.py](../../src/pinn_energy_break_even/measure.py) · [Khan et al. 2018 note](../../references/khan-2018-rapl-in-action.md)

---
← [16 Idle and noise](16-measure-idle-and-noise.md) · [all steps](README.md) · [18 Boundary](18-declare-the-boundary.md) →
