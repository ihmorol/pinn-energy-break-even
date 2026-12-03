# 29 · Estimate reference error

**Phase:** 9 · References (flowchart page 3) · **Overview box:** box 6 · **Status:** code built and tested, not run yet

**What this is.** An estimate of how wrong the finest reference is, from the three grids.

**Our job.**
- Check the estimate is at least 10 times below the tightest target (≤ 10⁻⁴ for 10⁻³).

**What to understand.**
- W0 check: estimate 2.8 × 10⁻⁵ against a true 1.9 × 10⁻⁵, so it errs on the safe side.

**What to look for.**
- A close comparison decided by reference error.

**Done when.** refinement.json shows the margin.

**Decision after this step.** Fine enough? (10 × below target): if not, back to step 28.

**Novelty.** Not novel; standard (Richardson, GCI).

**Files and evidence.** [make_reference.py](../../scripts/make_reference.py)

---
← [28 Solve on finer grids](28-solve-on-finer-grids.md) · [all steps](README.md) · [30 Save the references](30-save-the-references.md) →
