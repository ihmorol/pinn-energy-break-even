# 15 · ★ Check counter access

**Phase:** 5 · Energy counters (flowchart page 2) · **Overview box:** box 3 · **Status:** code built and tested, not run yet

**What this is.** Confirm the CPU energy counters (Linux powercap) and the GPU energy counter (NVML) can be read.

**Our job.**
- Run `scripts/check_counters.py` with `configs/pilot-counters.toml`.
- Fix read access (energy_uj is root-only by default).

**What to understand.**
- The code never falls back to an estimate: a missing counter raises.
- On this AMD CPU, RAPL has package and core counters, no DRAM.

**What to look for.**
- CodeCarbon-style fallbacks: Jay et al. 2023 report one tool giving about twice the CPU energy of others.

**Done when.** Counter check record with source_kind = counter for every zone.

**Novelty.** **★ G1: counter-metered energy, where earlier work used chip power ratings.**

**Files and evidence.** [check_counters.py](../../scripts/check_counters.py) · [measure.py](../../src/pinn_energy_break_even/measure.py)

---
← [14 Pin the software](14-pin-the-software.md) · [all steps](README.md) · [16 Idle and noise](16-measure-idle-and-noise.md) →
