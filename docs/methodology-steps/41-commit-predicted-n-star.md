# 41 · ★ Commit the predicted N\*

**Phase:** 12 · Tune, predict (flowchart page 4) · **Overview box:** box 10 · **Status:** planned

**What this is.** The predicted break-even per target, in joules and seconds, written down first.

**Our job.**
- Run `scripts/predict_break_even.py`; commit prediction.json with its time.

**What to understand.**
- A target below the fitted floor is "unreachable"; a failed fit is a recorded result.

**What to look for.**
- Running the predictor after training (order still to be confirmed, decision 3).

**Done when.** prediction.json committed before step 42.

**Novelty.** **★ G4: a predictor made blind, then checked.**

**Files and evidence.** [predict_break_even.py](../../scripts/predict_break_even.py) · [crossover.predict_n_star](../../src/pinn_energy_break_even/crossover.py)

---
← [40 Run short pilots](40-run-short-pilots.md) · [all steps](README.md) · [42 Adam phase](42-adam-phase.md) →
