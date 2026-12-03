# 10 · Test the code

**Phase:** 3 · Build (flowchart page 1) · **Overview box:** before box 1 · **Status:** done

**What this is.** Unit tests for every module and an end-to-end test that runs all scripts in order on a tiny W0 case with fake counters.

**Our job.**
- Run `python -B -X utf8 -m unittest discover -s tests -v` and `scripts/check_workspace.py` before every PR.

**What to understand.**
- Tests check the plumbing and the maths, not solver accuracy on W1 or real energy.

**What to look for.**
- A skipped test; tests that need NumPy, SciPy or PyTorch must run in CI.

**Done when.** 214 tests pass (checked 2026-12-03).

**Decision after this step.** Tests pass? (all 214): if not, back to step 9.

**Novelty.** Not novel; it makes the measurement trustworthy.

**Files and evidence.** [End-to-end test](../../tests/test_end_to_end.py)

---
← [9 Write the code](09-write-the-code.md) · [all steps](README.md) · [11 Review each change](11-review-each-change.md) →
