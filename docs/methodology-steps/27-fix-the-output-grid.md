# 27 · Fix the output grid G

**Phase:** 8 · Sets and grid (flowchart page 3) · **Overview box:** box 2 · **Status:** open decision

**What this is.** The points where every answer is compared; one query returns the rise on all of G.

**Our job.**
- Choose G for W1 in the protocol; hash it.

**What to understand.**
- The classical solver interpolates to G and is charged for it; the PINN evaluates on G and is charged for it.

**What to look for.**
- Crediting the PINN for points it does not produce.

**Done when.** output_grid_sha256 identical across records.

**Novelty.** Not novel; a fairness rule.

**Files and evidence.** [Methodology, Sec. 7](../methodology.md)

---
← [26 Draw held-out pairs](26-draw-held-out-pairs.md) · [all steps](README.md) · [28 Solve on finer grids](28-solve-on-finer-grids.md) →
