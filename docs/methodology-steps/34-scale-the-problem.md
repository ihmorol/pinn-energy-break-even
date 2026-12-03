# 34 · Scale the problem

**Phase:** 11 · Model (flowchart page 4) · **Overview box:** box 8 · **Status:** code built and tested, not run yet

**What this is.** The heat problem rewritten so the network's numbers sit near 1.

**Our job.**
- Fix ΔT_ref and k_ref in the protocol (W0: 1 K, 0.1 W/(m K)).

**What to understand.**
- W0 becomes θ″ + 125 χ(z) = 0 with θ ± p θ′ = 0 on the faces, p in [0.1, 0.3] mm.

**What to look for.**
- Converting θ to kelvin anywhere but `pinn.rise_k`.

**Done when.** pinn.scaled used by every script.

**Novelty.** Not novel.

**Files and evidence.** [Model equations, Sec. 3](../model-equations.md) · [pinn.py](../../src/pinn_energy_break_even/pinn.py)

---
← [33 Pick the cheapest pass](33-pick-the-cheapest-pass.md) · [all steps](README.md) · [35 Build the network](35-build-the-network.md) →
