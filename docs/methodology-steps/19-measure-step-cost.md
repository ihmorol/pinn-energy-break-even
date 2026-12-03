# 19 · Step cost

**Phase:** 5 · Energy counters (flowchart page 2) · **Overview box:** box 4 · **Status:** code built and tested, not run yet

**What this is.** Time and joules per training step in float64 and float32 on this machine.

**Our job.**
- Run `train_pinn.py` with `configs/w0-stepcost.toml`, then the same with float32.

**What to understand.**
- FP32 can make L-BFGS stop on rounding noise; FP64 can be much slower on a consumer GPU.

**What to look for.**
- Choosing FP32 without checking it still passes the targets.

**Done when.** Precision chosen with both numbers recorded.

**Novelty.** Not novel; it fixes a setting that changes S_P.

**Files and evidence.** [w0-stepcost.toml](../../configs/w0-stepcost.toml) · [Training pipeline, C2, C3](../training-pipeline.md)

---
← [18 Boundary](18-declare-the-boundary.md) · [all steps](README.md) · [20 Verify the solver](20-verify-the-solver.md) →
