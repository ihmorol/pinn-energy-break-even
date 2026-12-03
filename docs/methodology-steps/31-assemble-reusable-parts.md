# 31 · Assemble reusable parts

**Phase:** 10 · Baseline (flowchart page 3) · **Overview box:** box 7 · **Status:** code built and tested, not run yet

**What this is.** The parts of the linear system that do not change with the cooling pair.

**Our job.**
- Count their cost in S_C, not per query.

**What to understand.**
- In W1 a new pair changes the face rows, so the full matrix changes; only the parts are reused.
- In W1b only the source changes, so a factorization could be reused.

**What to look for.**
- Reusing something that is not valid for a new pair.

**Done when.** Setup window in the trial record.

**Novelty.** Not novel; valid reuse keeps the baseline strong.

**Files and evidence.** [classical.assemble_parts](../../src/pinn_energy_break_even/classical.py)

---
← [30 Save the references](30-save-the-references.md) · [all steps](README.md) · [32 Sweep the settings](32-sweep-the-settings.md) →
