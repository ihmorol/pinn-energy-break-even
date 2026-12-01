# Use case: steady thermal simulation of 3D chips

**Project:** Reaching the energy and computational break-even point between PINNs, and classical solvers.

**Status (2026-12-01):** proposal for the owner. It is not approved and nothing in the [research plan](../research-plan.md) has changed. It replaces the general thermal-block suggestion in [benchmark-equations.md](benchmark-equations.md) with one real use case, as the owner asked on 2026-12-01: keep the goal, the methodology and the cost ledger, and change only the mathematical model to a problem from a current technology.

The equations and numbers below were checked by an AI agent (Claude Code) on 2026-12-01 against the arXiv HTML text of each paper. No team member has checked them yet. Our own arithmetic is marked as ours.

## 1. The use case in one paragraph

Chips are now stacked in layers (3D-ICs and chiplets). Designers have to check the temperature of every layout they consider, and a layout search can ask for a thousand or more thermal solves. Two papers from UC Santa Barbara, Cadence and Intel train a physics-only neural model (DeepOHeat) to replace those solves. Both report large speedups, but neither counts the training cost in the speedup, and neither measures energy. Our study asks the question those designers need answered: after how many layouts does the trained model pay back its training energy and time, against a strong classical solver, at the same accuracy?

This is close to how [Winkler and Stoll](../../references/winkler-stoll-2026-flow-surrogates.md) framed their work around two industrial flows. The difference is that DeepOHeat is trained from the PDE alone, which is exactly the kind of model our plan studies.

## 2. Why this use case fits the course and the study

| Point | Evidence |
|---|---|
| Real, current technology | DeepOHeat-v1, Section I: 3D-ICs are "a promising solution to address the scaling challenges of semiconductor chips" and stacking "introduces critical thermal management challenges". Authors from Cadence and Intel. |
| Many queries per job, so break-even matters | DeepOHeat (DAC 2023), Abstract: "Thermal optimization of 3D IC often requires massive expensive PDE simulations." DeepOHeat-v1, Section VI-C2: the floorplan search runs 1,000 simulated-annealing steps, each needing a thermal evaluation. |
| Physics-only training, no solver data | DeepOHeat, Section IV ("self-supervised"); DeepOHeat-v1, Section I: "eliminating the need for expensive simulation data". |
| Training cost left out of the reported speedup | DeepOHeat, Section V-A7: speedup uses "post-training prediction time"; training took 10 hours (Section V-A4). DeepOHeat-v1, Table III: "Opt. Time" of 0.07 h for the hybrid solver, while training took 0.52 h (Table II). |
| No energy measured | Neither paper reports energy. |
| A warm start already exists in this field | DeepOHeat-v1, Section V-C: "we refine the solution using GMRES with T₀ as an initial guess". This is our contribution C4, so we would be testing their workflow under a full cost ledger, not proposing a new one. |
| Green computing link | The study measures the electricity used by the design-tool computation itself, which runs many times per chip design. Any claim that cooler layouts save energy in the finished chip needs its own source; we have not checked one yet. |

Our arithmetic from printed values (different hardware on each side, so only a rough guide): in DeepOHeat Section V-A, 10 h of training equals about 120 Celsius 3D runs at about 5 min each. In DeepOHeat-v1 Table III, adding the 0.52 h training to the 0.07 h hybrid optimization time changes the speedup from about 70× (4.94 / 0.07) to about 8.4× (4.94 / 0.59). Neither paper reports these two figures.

## 3. The mathematical model

### 3.1 Governing equation

DeepOHeat (DAC 2023), Section II, Eq. (1), full form:

```text
∂/∂y₁ (k ∂T/∂y₁) + ∂/∂y₂ (k ∂T/∂y₂) + ∂/∂y₃ (k ∂T/∂y₃) + q_V = ρ c_p ∂T/∂t
```

"T and q_V represent the temperature and the rate of internally generated energy per unit volume"; k, ρ and c_p are conductivity, mass density and heat capacity.

Steady state with one conductivity, DeepOHeat Eq. (2):

```text
k · ∇²T + q_V = 0
```

Steady state with layered conductivity, DeepOHeat-v1 Section II-A, Eq. (2):

```text
∇ · (k(y₃)∇T) + q_V(y) = 0
```

"k as a piecewise function of the vertical coordinate: k = k(y₃)", isotropic within each layer.

### 3.2 Boundary conditions (DeepOHeat Section III, Eqs. (3) to (5))

```text
Dirichlet:      T = q_d                              (3)
Neumann:        −k ∂T/∂yᵢ = q_n                      (4)
Adiabatic:      Neumann with q_n = 0 everywhere
Convection:     −k · ∂T/∂yᵢ = h (T − T_amb)          (5)
```

"h and T_amb stand for the heat transfer coefficient at the surface and the ambient temperature." A surface power map is a Neumann condition with q_n positive somewhere; a volumetric power map is q_V positive somewhere (Section III).

**Correction (2026-12-01):** the released code shows that the cooling case below has its heat layer across the whole chip area, so its temperature depends only on height. It is a 1D problem with an exact solution and fits the pilot W0, not W1. The revised workloads (W0 cooling case, W1 and W1b on the three-layer chip) and the exact equations are in [chip-thermal-feasibility.md](chip-thermal-feasibility.md).

### 3.3 The two-parameter cooling case (DeepOHeat Section V-B)

This case already has exactly two scalar parameters, like our current W1.

- Domain: cuboid 1 mm × 1 mm × 0.55 mm.
- Equation: `k · ∇²T + q_V = 0`, with k = 0.1 W/(m K) ("the same as before", referring to Section V-A1).
- Heat source: "a single-layer uniform volumetric power with a thickness of 0.05mm and the value of 0.000625(W)".
- Top and bottom faces: convection, Eq. (5), with constant HTCs h_top and h_bottom.
- Side faces: adiabatic ("the same as before").
- Parameters: `(h_top, h_bottom) ∈ [333.33, 1000] × [333.33, 1000] W/(m² K)`, sampled uniformly in training.
- Test values in the paper: (1000, 333.33) and (500, 500).
- Reported: Celsius 3D takes "around 2min" per run on an Intel Xeon Gold 6148 CPU; training took about 2 hours (5,000 iterations).

Not stated in Section V-B, so we must choose and record: where the 0.05 mm power layer sits, T_amb (Section V-A1 uses 298.15 K), and the output grid. The paper also says the two HTCs "make only slight differences" to the result, so this family may be easy for the network. That is worth knowing before we treat it as the main test.

### 3.4 Proposed W1b: the floorplan case (DeepOHeat-v1 Section VI-B)

This is the many-query use case itself.

- Domain: three-layer cuboid 1 mm × 1 mm × 0.55 mm, reference mesh 101 × 101 × 56.
- Conductivity: 1 W/(m K) top layer (0.4 mm), 1 W/(m K) middle layer (0.05 mm), 20 W/(m K) bottom layer (0.1 mm).
- Boundaries: adiabatic sides; convection on top and bottom with HTC = 500 W/(m² K) and T_amb = 298.15 K.
- Heat source: ten rectangular components C0 to C9 in the middle layer, each 400 tiles of a 100 × 100 grid, at 0.5 mW (C0, C1), 1.0 mW (C2 to C5) and 2.0 mW (C6 to C9).
- Parameters: the placement of the ten components (random in training, overlap allowed).
- Reference solver in the paper: GMRES with algebraic multigrid preconditioning.
- Query budget in the paper: 1,000 simulated-annealing steps per optimization run (Section VI-C2).

The paper feeds the whole 101 × 101 power map to the network (input size 10,201), so this case needs a physics-informed operator (DeepONet type), not a plain parametric PINN. The research plan already allows a physics-informed operator. The paper does not reconcile its 100 × 100 tile grid with the 101 × 101 input; we would need to fix that ourselves.

### 3.5 The warm start (DeepOHeat-v1 Section V-C, Eqs. (24) to (26))

```text
A T = b                                   (24)
r = ‖A T₀ − b‖ / ‖b‖                      (25)
T₀ = G_θ(u)                               (26)
```

If r is above a threshold α, GMRES is run from T₀. The paper uses CuPy GMRES with restart 200, at most 20,000 iterations and tolerance 0.05, and α = 9 (Sections VI-C1 and VI-C2). Refinement ran in 299 of 1,000 steps. Their 0.55 s versus 27.54 s comparison is against a random start that did not converge (Fig. 11), and the refinement uses GMRES without a preconditioner. Our C4 should compare against a strong solver started from zero, as the methodology already says.

## 4. What changes in our plan, and what stays

**Stays:** the goal, the cost ledger (setup, training, tuning, failed runs, queries), energy from RAPL and NVML over one boundary, error-matched classical baseline, three or more seeds, the pilot predictor (C3), the warm start (C4) and the accuracy gate.

**Changes, each needing the owner's approval in the research plan:**

| Item | Now | Proposed |
|---|---|---|
| W0 | 1D heat pilot | No change |
| W1 | 2D unit square, `k = 1 + μ₁x + μ₂y` (our own) | DeepOHeat Section V-B: 3D chip cuboid, two HTC parameters |
| W1b | More conductivity shapes | DeepOHeat-v1 Section VI-B: floorplan of ten components, physics-informed operator |
| W2 | 2D transient heat | Transient form of Eq. (1). DeepOHeat-v1 lists transient analysis as future work, so values for ρ and c_p need another source. |
| W3 | Burgers | Does not fit the chip story. Keep as a contrast case or drop: owner's call. |
| Out of scope list | "3D problems" | Must be edited, since the chip is a 3D cuboid |
| Baseline | 2D five-point finite differences | 3D seven-point finite differences with face-averaged k, solved by CG with AMG or a direct solver. The system stays symmetric positive definite with convection faces, so CG applies. |
| Error measure | Relative L2 of u | Relative L2 of the temperature rise T − T_amb, not of T. With T near 298 K, a relative error on T in kelvin would hide almost any mistake. DeepOHeat-v1 itself notes its "test cases demonstrate modest temperature gradients" (Section VII). |

## 5. Risks to say up front

- The grids are small (21 × 21 × 11 in DeepOHeat Section V-A), so a classical solve may take milliseconds on our machine, not minutes as with Celsius 3D. Their Celsius times include a commercial tool's overhead. A break-even far out of reach is a valid result under our plan.
- The two-HTC family may be very smooth (Section V-B wording). If so, W1 tests the cheapest case for the PINN, and W1b carries the harder test.
- DeepOHeat-v1 is an arXiv preprint (v2, 10 October 2025). We found no journal record. DeepOHeat is a DAC 2023 camera-ready per its arXiv comment; we read arXiv v1, not the proceedings version.

## 6. Runner-up use case, not checked in detail

Lithium-ion battery models for electric vehicles: Hassanaly et al. (NREL) build PINN surrogates of the single-particle model so that Bayesian calibration of battery parameters becomes affordable ([arXiv:2312.17329](https://arxiv.org/abs/2312.17329), Part II [arXiv:2312.17336](https://arxiv.org/abs/2312.17336)). We saw only search-result summaries, so no equation from it is given here. It would be the next one to check if the chip case is rejected.

## 7. Sources

| Source | Version read | How it was read |
|---|---|---|
| Z. Liu, Y. Li, J. Hu, X. Yu, S. Shiau, X. Ai, Z. Zeng, Z. Zhang, "DeepOHeat: Operator Learning-based Ultra-fast Thermal Simulation in 3D-IC Design", DAC 2023 (camera-ready per arXiv comment). [arXiv:2302.12949](https://arxiv.org/abs/2302.12949) | arXiv v1, 25 Feb 2023, HTML | Full text; Eqs. (1) to (5) and Sections V-A and V-B checked line by line |
| X. Yu, Z. Liu, H. Li, Y. Li, X. Ai, Z. Zeng, I. Young, Z. Zhang, "DeepOHeat-v1: Efficient Operator Learning for Fast and Trustworthy Thermal Simulation and Optimization in 3D-IC Design". [arXiv:2504.03955](https://arxiv.org/abs/2504.03955). Code: [github.com/xlyu0127/DeepOHeat-v1](https://github.com/xlyu0127/DeepOHeat-v1) | arXiv v2, 10 Oct 2025, HTML | Full text; Section II-A, Sections V-C, VI-B, VI-C, Tables II and III, Section VII checked |

Both need paper notes in `references/` and rows in the [evidence table](evidence-table.csv) if the owner approves. The HTML copies were saved in the session scratch folder, not in `downloads/`.
