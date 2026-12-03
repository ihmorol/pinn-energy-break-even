# 32 · Sweep the settings

**Phase:** 10 · Baseline (flowchart page 3) · **Overview box:** box 7 · **Status:** code built and tested, not run yet

**What this is.** Every classical setting tried on the validation pairs, with errors and costs.

**Our job.**
- Run `scripts/sweep_classical.py`; a capped CG solve is kept as a failed setting.

**What to understand.**
- W0 sweep: 3 grids × 7 settings = 21 settings.

**What to look for.**
- A sweep that skips the coarse grids.

**Done when.** sweep.json with every setting.

**Novelty.** Not novel; error matching follows McGreivy and Hakim 2024 and Zhang et al. 2026.

**Files and evidence.** [sweep_classical.py](../../scripts/sweep_classical.py) · [w0-sweep.toml](../../configs/w0-sweep.toml)

---
← [31 Assemble reusable parts](31-assemble-reusable-parts.md) · [all steps](README.md) · [33 Pick the cheapest pass](33-pick-the-cheapest-pass.md) →
