# 48 · ★ Count the pass rate

**Phase:** 14 · Gate (flowchart page 5) · **Overview box:** box 15 · **Status:** code built and tested, not run yet

**What this is.** The share of attempts that pass, which sets the expected training cost.

**Our job.**
- Let `analyze.py` count it from training and gate records.

**What to understand.**
- With p = 0.5 a user needs 2 attempts on average: T_attempt / p.

**What to look for.**
- Failure rates from 3 seeds are weak; report counts.

**Done when.** p per target in analysis.json.

**Novelty.** **★ G2: the retry cost is measured, not assumed.**

**Files and evidence.** [scripts/analyze.py](../../scripts/analyze.py)

---
← [47 Gate every PINN attempt](47-gate-every-pinn-attempt.md) · [all steps](README.md) · [49 Clean the machine](49-clean-the-machine.md) →
