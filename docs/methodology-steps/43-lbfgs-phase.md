# 43 · L-BFGS phase

**Phase:** 13 · Seeds (flowchart page 4) · **Overview box:** box 11 · **Status:** code built and tested, not run yet

**What this is.** The second phase, which does most of the accuracy work.

**Our job.**
- Check every 100 iterations on the 8 validation pairs; keep the best state.

**What to understand.**
- Tolerances sit above the float64 limit so it does not stop on rounding noise.

**What to look for.**
- "Converged" with a large gradient: that is optimizer_stalled.

**Done when.** model.pt and history saved.

**Novelty.** Not novel.

**Files and evidence.** [Training pipeline, Sec. 3](../training-pipeline.md)

---
← [42 Adam phase](42-adam-phase.md) · [all steps](README.md) · [44 Log the attempt](44-log-the-attempt.md) →
