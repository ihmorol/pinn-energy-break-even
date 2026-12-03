# 12 · Confirm the machine

**Phase:** 4 · Machine (flowchart page 2) · **Overview box:** box 3 · **Status:** machine confirmed 2026-12-01; approval pending

**What this is.** The one controlled machine for every measured run.

**Our job.**
- Record CPU, GPU, driver, power limit (100 W), memory, OS.
- Run energy trials under native Linux (Windows has no powercap interface).

**What to understand.**
- Results hold for this machine only; a second machine is a Stage 2 option.

**What to look for.**
- Other jobs on the machine during trials; they enter RAPL readings.

**Done when.** Machine details in every run record.

**Novelty.** Same machine for both methods is one condition earlier PINN break-evens missed (G2).

**Files and evidence.** [Implementation plan, Sec. 7](../implementation-plan.md)

---
← [11 Review each change](11-review-each-change.md) · [all steps](README.md) · [13 Ask for approval](13-ask-for-approval.md) →
