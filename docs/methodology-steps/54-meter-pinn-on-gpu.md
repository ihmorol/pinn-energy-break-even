# 54 · ★ PINN on GPU

**Phase:** 16 · Metered (flowchart page 5) · **Overview box:** box 14 · **Status:** code built and tested, not run yet

**What this is.** The same queries with the PINN on the GPU.

**Our job.**
- Run trials with device = cuda; set rise_discard_s from the pilot.

**What to understand.**
- NVML samples only part of the time; long blocks and random gaps reduce the error (Yang et al. 2024).

**What to look for.**
- GPU-only boundary: report whole-boundary energy too.

**Done when.** Completed trial record.

**Novelty.** **★ G1: device placement measured in energy.**

**Files and evidence.** [Yang et al. 2024 note](../../references/yang-2024-nvml-power-sensor.md)

---
← [53 PINN on CPU](53-meter-pinn-on-cpu.md) · [all steps](README.md) · [55 Warm start](55-meter-the-warm-start.md) →
