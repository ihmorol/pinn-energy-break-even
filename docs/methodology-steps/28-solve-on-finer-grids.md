# 28 · Solve on finer grids

**Phase:** 9 · References (flowchart page 3) · **Overview box:** box 6 · **Status:** code built and tested, not run yet

**What this is.** Reference answers for every validation and held-out pair on three grids, each twice as fine.

**Our job.**
- Run `scripts/make_reference.py`; validation and held-out solves are metered apart.

**What to understand.**
- The setting under test is never its own reference.

**What to look for.**
- A grid sequence that does not converge (the run fails).

**Done when.** Solves done on all three grids.

**Novelty.** Not novel.

**Files and evidence.** [make_reference.py](../../scripts/make_reference.py) · [w0-reference.toml](../../configs/w0-reference.toml)

---
← [27 Fix the output grid G](27-fix-the-output-grid.md) · [all steps](README.md) · [29 Estimate reference error](29-estimate-reference-error.md) →
