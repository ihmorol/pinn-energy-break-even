# 37 · Write the loss

**Phase:** 11 · Model (flowchart page 4) · **Overview box:** box 8 · **Status:** code built and tested, not run yet

**What this is.** L = Σ w_k mean(r_k²): what is left when the network goes into each equation.

**Our job.**
- Fix the weights in the protocol (W0: 1 for pde, top, bottom).

**What to understand.**
- Physics-only: no reference answer enters the loss. References only judge.

**What to look for.**
- A low loss read as "accurate"; only the gate decides that.

**Done when.** Residuals tested on manufactured answers.

**Novelty.** Not novel; physics-only training is what makes the PINN side "physics-trained" (G2, G5).

**Files and evidence.** [pinn.residuals](../../src/pinn_energy_break_even/pinn.py)

---
← [36 Pick the interface](36-pick-the-interface.md) · [all steps](README.md) · [38 Declare the tuning budget](38-declare-the-tuning-budget.md) →
