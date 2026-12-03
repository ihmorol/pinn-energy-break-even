# 59 · Per-query costs

**Phase:** 17 · Costs (flowchart page 6) · **Overview box:** box 15 · **Status:** code built and tested, not run yet

**What this is.** e_P, e_C and e_W from the counted blocks.

**Our job.**
- Sum only the boundary counters; never add J and s.

**What to understand.**
- package-0 already contains core, so they are not added.

**What to look for.**
- Summing nested counters twice.

**Done when.** e values per block in analysis.json.

**Decision after this step.** Steady cost? (no drift in blocks): if not, the result is recorded as "No single N*".

**Novelty.** Supports G1.

**Files and evidence.** [analyze.py](../../scripts/analyze.py)

---
← [58 Setup costs](58-compute-setup-costs.md) · [all steps](README.md) · [60 N\* in joules](60-compute-n-star-joules.md) →
