# 56 · Records, ledger

**Phase:** 16 · Metered (flowchart page 5) · **Overview box:** box 14 · **Status:** code built and tested, not run yet

**What this is.** Every trial's record and study-electricity rows, including failed and stopped runs.

**Our job.**
- Check source_kind = counter in every window.

**What to understand.**
- Rows of one run share one window (overlap_group), so they are not summed twice.

**What to look for.**
- A blank energy value without a reason.

**Done when.** Records under experiments/records/.

**Novelty.** Supports G1 and G2.

**Files and evidence.** [Experiment records](../../experiments/README.md)

---
← [55 Warm start](55-meter-the-warm-start.md) · [all steps](README.md) · [57 Combine the records](57-combine-the-records.md) →
