# 8 · ★ Plan the records

**Phase:** 2 · Problem and plan (flowchart page 1) · **Overview box:** box 12 · **Status:** done

**What this is.** Every run writes one JSON record and rows in the study electricity ledger, whatever its outcome.

**Our job.**
- Learn the record fields: hashes, environment, measurement windows, training stop reason.
- Never edit a raw reading; correct metadata with a recorded reason.

**What to understand.**
- Two ledgers: the deployment cost (S_P under the retry policy) and the study's total electricity.
- A missing reading is null with a reason, never a made-up zero.

**What to look for.**
- Records kept only for the best seed.

**Done when.** Template and ledger header in `experiments/`.

**Novelty.** **★ G2: the full ledger is what earlier PINN break-evens lacked.**

**Files and evidence.** [Experiment records](../../experiments/README.md) · [Run template](../../experiments/run-template.json)

---
← [7 Plan the code](07-plan-the-code.md) · [all steps](README.md) · [9 Write the code](09-write-the-code.md) →
