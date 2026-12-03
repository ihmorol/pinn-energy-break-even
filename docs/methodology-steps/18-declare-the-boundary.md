# 18 · ★ Boundary

**Phase:** 5 · Energy counters (flowchart page 2) · **Overview box:** box 3 · **Status:** open decision

**What this is.** Which devices every energy number covers, the same for both methods.

**Our job.**
- Propose: CPU package plus GPU board, DRAM not covered (decision 4).
- Report two values: active devices only, and the whole boundary with idle draw.

**What to understand.**
- The classical solver runs on the CPU, the PINN on CPU or GPU, so a GPU-only boundary would be unfair.

**What to look for.**
- One device's reading presented as whole-machine electricity.

**Done when.** Boundary written in the frozen protocol.

**Novelty.** **★ G1: both methods metered over one declared boundary.**

**Files and evidence.** [Methodology, Sec. 6](../methodology.md) · [Implementation plan, decision 4](../implementation-plan.md)

---
← [17 Wrap period](17-find-the-wrap-period.md) · [all steps](README.md) · [19 Step cost](19-measure-step-cost.md) →
