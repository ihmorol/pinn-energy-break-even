# 47 · Gate every PINN attempt

**Phase:** 14 · Gate (flowchart page 5) · **Overview box:** box 13 · **Status:** code built and tested, not run yet

**What this is.** Every trained model is judged on the sealed pairs.

**Our job.**
- Run the gate for each model hash and target.

**What to understand.**
- Gate rule (worst or quantile) is open decision 5; configs use worst.

**What to look for.**
- Gating only the best seed.

**Done when.** One gate record per attempt and target.

**Decision after this step.** Both pass? (this target): if not, the result is recorded as "Target failed".

**Novelty.** Feeds the pass rate p, part of G2.

**Files and evidence.** [gate.py](../../scripts/gate.py)

---
← [46 Gate the classical setting](46-gate-the-classical-setting.md) · [all steps](README.md) · [48 Count the pass rate](48-count-the-pass-rate.md) →
