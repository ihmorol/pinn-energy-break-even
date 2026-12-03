# 46 · Gate the classical setting

**Phase:** 14 · Gate (flowchart page 5) · **Overview box:** box 13 · **Status:** code built and tested, not run yet

**What this is.** The chosen classical setting must pass on the sealed pairs.

**Our job.**
- Run `scripts/gate.py` with method = classical, one target per run.

**What to understand.**
- Same rule, same grid, same pairs as the PINN.

**What to look for.**
- A setting that passed validation but fails held-out.

**Done when.** Passing gate record per target.

**Novelty.** Not novel; a fairness condition.

**Files and evidence.** [gate.py](../../scripts/gate.py) · [evaluate.py](../../src/pinn_energy_break_even/evaluate.py)

---
← [45 Close the ledger](45-close-the-ledger.md) · [all steps](README.md) · [47 Gate every PINN attempt](47-gate-every-pinn-attempt.md) →
