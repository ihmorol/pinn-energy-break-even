# 6 · Write the equations

**Phase:** 2 · Problem and plan (flowchart page 1) · **Overview box:** box 1 · **Status:** done

**What this is.** The exact problems both methods solve: ∇·(k∇T) + q_V = 0 with cooled top and bottom and insulated sides.

**Our job.**
- Learn the scaled form: θ = (T − T_amb)/ΔT_ref, p = k/h per cooled face.
- Know W0 (1D, exact answer) and W1 (3 layers, k = 20, 1, 1, 10 sources).

**What to understand.**
- The rise is only 0.3 to 1.8 K in W0, so errors are measured on the rise, not on T in kelvin.
- At z = 0.10 mm, k jumps 20 times: θ has a kink there.

**What to look for.**
- Unit slips: lengths in mm in the PINN, in m in the solver.

**Done when.** Equations, inputs, loss and checks written in model-equations.md.

**Novelty.** Not novel; a fixed, published problem keeps the comparison honest.

**Files and evidence.** [Model equations](../model-equations.md) · [Equation guide](../equation-guide.md)

---
← [5 Choose the use case](05-choose-the-use-case.md) · [all steps](README.md) · [7 Plan the code](07-plan-the-code.md) →
