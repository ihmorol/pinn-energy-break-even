# 39 · ★ Run the tuning search

**Phase:** 12 · Tune, predict (flowchart page 4) · **Overview box:** box 9 · **Status:** planned

**What this is.** The declared search, each trial a `tuning` run with its own record.

**Our job.**
- Run `train_pinn.py` per trial with run kind tuning.

**What to understand.**
- Analysis charges every tuning record to S_P, whatever its status.

**What to look for.**
- Trials run outside the harness, so their joules are lost.

**Done when.** All tuning records written.

**Novelty.** **★ G2: earlier work disclosed tuning but did not charge it.**

**Files and evidence.** [train_pinn.py](../../scripts/train_pinn.py)

---
← [38 Declare the tuning budget](38-declare-the-tuning-budget.md) · [all steps](README.md) · [40 Run short pilots](40-run-short-pilots.md) →
