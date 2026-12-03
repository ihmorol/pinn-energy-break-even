# 20 · Verify the solver

**Phase:** 6 · Verify (flowchart page 2) · **Overview box:** box 5 · **Status:** code built and tested, not run yet

**What this is.** Show the finite-difference code converges at second order on answers we know exactly, including the layer jump.

**Our job.**
- Run `scripts/verify_classical.py` with `configs/w0-verify.toml`.

**What to understand.**
- Error should fall about 4 times when cells halve.
- The references later come from this same code, so this check guards against a shared bug.

**What to look for.**
- An order well below 2 near the layer joint.

**Done when.** Verification record with every case's order ≥ 1.9.

**Novelty.** Not novel; required so the strong baseline is also correct.

**Files and evidence.** [verify_classical.py](../../scripts/verify_classical.py) · [classical.py](../../src/pinn_energy_break_even/classical.py)

---
← [19 Step cost](19-measure-step-cost.md) · [all steps](README.md) · [21 Check W0 exactly](21-check-w0-exactly.md) →
