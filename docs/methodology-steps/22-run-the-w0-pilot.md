# 22 · Run the W0 pilot

**Phase:** 6 · Verify (flowchart page 2) · **Overview box:** box 4 · **Status:** planned

**What this is.** The whole chain (references to analysis) once on W0, to test plumbing, counters and budgets on real hardware.

**Our job.**
- Run each script with its `configs/w0-*.toml`.
- Fill the placeholder paths, block sizes and budgets from the real numbers.

**What to understand.**
- W0 is not a break-even result: its classical answer is a formula.

**What to look for.**
- Settings tuned on W0 that then favour one method on W1.

**Done when.** Pilot records for every run kind (issue #2).

**Novelty.** Not novel; it makes the W1 measurement possible.

**Files and evidence.** [Implementation plan, task 8](../implementation-plan.md)

---
← [21 Check W0 exactly](21-check-w0-exactly.md) · [all steps](README.md) · [23 Freeze the W1 protocol](23-freeze-the-w1-protocol.md) →
