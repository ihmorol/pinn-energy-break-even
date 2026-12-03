# 52 · ★ Classical on CPU

**Phase:** 16 · Metered (flowchart page 5) · **Overview box:** box 14 · **Status:** code built and tested, not run yet

**What this is.** Joules and seconds per query for the error-matched solver.

**Our job.**
- Run `run_trials.py` with method = classical; it stops unless gate V and the gate passed.

**What to understand.**
- Per-query cost = block joules ÷ queries; also gives S_C from the setup window.

**What to look for.**
- Blocks too short for the counter noise.

**Done when.** Completed trial record per target.

**Novelty.** **★ G1: classical energy metered, which earlier PINN studies never did.**

**Files and evidence.** [run_trials.py](../../scripts/run_trials.py) · [w0-trials.toml](../../configs/w0-trials.toml)

---
← [51 Warm-up block](51-warm-up-block.md) · [all steps](README.md) · [53 PINN on CPU](53-meter-pinn-on-cpu.md) →
