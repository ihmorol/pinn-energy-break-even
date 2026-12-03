# 35 · Build the network

**Phase:** 11 · Model (flowchart page 4) · **Overview box:** box 8 · **Status:** code built and tested, not run yet

**What this is.** One parametric network for all cooling pairs: inputs are the point and the pair.

**Our job.**
- Keep it plain (no FiLM) unless the gate fails and the owner agrees.

**What to understand.**
- W0: 3 inputs, 2 273 weights; W1 single network: 5 inputs, 2 337 weights.

**What to look for.**
- A larger network than needed: it raises the cost per query.

**Done when.** Architecture frozen in the protocol.

**Novelty.** Not novel; parametric physics-only PINNs exist (Sun 2020).

**Files and evidence.** [pinn.Model](../../src/pinn_energy_break_even/pinn.py)

---
← [34 Scale the problem](34-scale-the-problem.md) · [all steps](README.md) · [36 Pick the interface](36-pick-the-interface.md) →
