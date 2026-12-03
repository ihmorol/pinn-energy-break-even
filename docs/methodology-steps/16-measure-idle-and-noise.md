# 16 · ★ Idle and noise

**Phase:** 5 · Energy counters (flowchart page 2) · **Overview box:** box 3 · **Status:** code built and tested, not run yet

**What this is.** How much the machine draws at rest, how much readings jitter, and the smallest counter step.

**Our job.**
- Record idle power and its spread per counter.
- Use the noise floor to size query blocks later.

**What to understand.**
- A block must use far more energy than the noise, or its per-query cost is meaningless.

**What to look for.**
- Background services raising idle power.

**Done when.** idle_power_w, noise_floor_w and resolution_j in the record.

**Novelty.** **★ G1: makes the metered values defensible.**

**Files and evidence.** [pilot-counters.toml](../../configs/pilot-counters.toml)

---
← [15 Check counter access](15-check-counter-access.md) · [all steps](README.md) · [17 Wrap period](17-find-the-wrap-period.md) →
