# 55 · ★ Warm start

**Phase:** 16 · Metered (flowchart page 5) · **Overview box:** box 14 · **Status:** code built and tested, not run yet

**What this is.** Queries where the PINN predicts θ at the cell centres and CG starts from it.

**Our job.**
- Run trials with method = warm; record iterations per query.

**What to understand.**
- Accuracy comes from the solver, so the PINN need not pass the gate itself.
- e_W = forward pass + warm-started solve.

**What to look for.**
- Comparing against an unpreconditioned solver (what DeepOHeat-v1 did).

**Done when.** Completed warm-start trial record.

**Novelty.** **★ G5: physics-only warm start, in energy, against an AMG-level solver.**

**Files and evidence.** [Methodology, Sec. 9](../methodology.md)

---
← [54 PINN on GPU](54-meter-pinn-on-gpu.md) · [all steps](README.md) · [56 Records, ledger](56-write-records-and-ledger.md) →
