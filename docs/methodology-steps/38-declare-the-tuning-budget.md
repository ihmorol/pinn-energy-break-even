# 38 · Declare the tuning budget

**Phase:** 12 · Tune, predict (flowchart page 4) · **Overview box:** box 9 · **Status:** open decision

**What this is.** What will be tuned (width, steps, points, weights) and how many trials, fixed in advance.

**Our job.**
- Write the search space and trial count in the protocol.

**What to understand.**
- An open-ended search hides cost and favours the PINN.

**What to look for.**
- Extra trials added after a bad result without a recorded reason.

**Done when.** Tuning budget in the frozen protocol.

**Novelty.** Supports G2: a declared budget makes T_tune honest.

**Files and evidence.** [Training pipeline, C17](../training-pipeline.md)

---
← [37 Write the loss](37-write-the-loss.md) · [all steps](README.md) · [39 Run the tuning search](39-run-the-tuning-search.md) →
