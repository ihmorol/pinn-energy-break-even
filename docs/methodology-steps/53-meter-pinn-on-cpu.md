# 53 · ★ PINN on CPU

**Phase:** 16 · Metered (flowchart page 5) · **Overview box:** box 14 · **Status:** code built and tested, not run yet

**What this is.** Joules and seconds per query for the trained PINN on the CPU.

**Our job.**
- Run trials with method = pinn, device = cpu.

**What to understand.**
- Load once (setup); each query fills the pair and runs one pass on G.

**What to look for.**
- A model hash that does not match the gate record (the script stops).

**Done when.** Completed trial record.

**Novelty.** **★ G1.**

**Files and evidence.** [run_trials.py](../../scripts/run_trials.py)

---
← [52 Classical on CPU](52-meter-classical-on-cpu.md) · [all steps](README.md) · [54 PINN on GPU](54-meter-pinn-on-gpu.md) →
