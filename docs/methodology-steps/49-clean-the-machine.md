# 49 · Clean the machine

**Phase:** 15 · Session (flowchart page 5) · **Overview box:** box 14 · **Status:** planned

**What this is.** Session control before any metered block.

**Our job.**
- Stop other jobs; set thread counts before importing NumPy or torch.

**What to understand.**
- RAPL counts every job on the machine (Henderson et al. 2020).

**What to look for.**
- A browser or update running during a trial.

**Done when.** Threads and settings in the record.

**Novelty.** Supports G1.

**Files and evidence.** [measure.fix_threads](../../src/pinn_energy_break_even/measure.py)

---
← [48 Count the pass rate](48-count-the-pass-rate.md) · [all steps](README.md) · [50 Read idle power](50-read-idle-power.md) →
