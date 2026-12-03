# 21 · Check W0 exactly

**Phase:** 6 · Verify (flowchart page 2) · **Overview box:** box 5 · **Status:** code built and tested, not run yet

**What this is.** Compare the solver on W0 with its exact piecewise-quadratic answer.

**Our job.**
- Check second order when the heat-layer edges are cell faces.
- Check total power stays exact when edges fall inside cells.

**What to understand.**
- Quick check (one pair): 11, 22, 44, 88 cells give errors 5.0, 1.2, 0.31, 0.077 × 10⁻³.

**What to look for.**
- Power lost at a source edge.

**Done when.** W0 cases in the verification record pass.

**Decision after this step.** Gate V passed? (order and W0): if not, back to step 20.

**Novelty.** Not novel; a code check.

**Files and evidence.** [problems.w0_exact](../../src/pinn_energy_break_even/problems.py)

---
← [20 Verify the solver](20-verify-the-solver.md) · [all steps](README.md) · [22 Run the W0 pilot](22-run-the-w0-pilot.md) →
