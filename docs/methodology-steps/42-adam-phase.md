# 42 · Adam phase

**Phase:** 13 · Seeds (flowchart page 4) · **Overview box:** box 11 · **Status:** code built and tested, not run yet

**What this is.** The first training phase: it copes with a rough random start.

**Our job.**
- Use the frozen step count and point counts (W0 pilot: 2 000 inside, 200 per face).

**What to understand.**
- Adam alone tends to stall near 10⁻² (Markidis 2021).

**What to look for.**
- NaN loss: the run is labelled diverged and kept.

**Done when.** Adam window metered in the record.

**Novelty.** Not novel; Adam then L-BFGS is standard.

**Files and evidence.** [pinn.train](../../src/pinn_energy_break_even/pinn.py) · [w0-train.toml](../../configs/w0-train.toml)

---
← [41 Commit the predicted N\*](41-commit-predicted-n-star.md) · [all steps](README.md) · [43 L-BFGS phase](43-lbfgs-phase.md) →
