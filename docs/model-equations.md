# Model equations, inputs, outputs, and loss

**Project:** Reaching the energy and computational break-even point between PINNs, and classical solvers.

This document gives the mathematical design of the PINN and the classical solve for the chip thermal workloads W0, W1, and W1b, approved by the owner on 2026-12-01. It replaces the earlier W1 (2D diffusion with `k = 1 + μ₁x + μ₂y`), which was our own example and not a published problem. It uses plain Unicode equations so the notation stays readable without a math renderer. It is a technical explanation, not a frozen experiment protocol. No solver run or measured result is reported here.

The [research plan](research-plan.md) holds the scope and the [methodology](methodology.md) holds the protocol. The evidence behind each equation, with paper sections and code locations, is in [chip-thermal-feasibility.md](literature/chip-thermal-feasibility.md). Steps that are our choices, not the papers', are marked "(ours)".

## 1. The use case

Stacked 3D chips need a temperature field for every layout a designer considers. DeepOHeat (Liu et al., DAC 2023) and DeepOHeat-v1 (Yu et al., 2025 preprint) train physics-only neural models to replace those solves. Our workloads take their chip, boundary conditions, and parameter ranges, so the break-even we measure applies to that use.

## 2. Governing equation (published)

DeepOHeat-v1 Eq. (2), steady state with conductivity that changes by layer:

```text
∇ · (k(z)∇T) + q_V(x, y, z) = 0          inside the chip
```

Boundary conditions, DeepOHeat Eqs. (4) and (5):

```text
Convection (top, bottom):   −k ∂T/∂n = h (T − T_amb)
Adiabatic (four sides):     ∂T/∂n = 0
```

n is the outward normal, h the heat transfer coefficient (HTC), and T_amb = 298.15 K.

Because the equation is in divergence form with k piecewise constant in z, it implies two conditions at each layer interface: T is continuous, and the normal heat flux k ∂T/∂z is continuous. These follow from the equation; the papers do not write them as separate lines.

## 3. Scaling (ours)

The network learns the temperature rise, not the temperature, with lengths in millimetres:

```text
θ = (T − T_amb) / ΔT_ref
```

Dividing the published equation by k_ref · ΔT_ref gives an equivalent problem:

```text
∇ · (κ(z)∇θ) + s(x, y, z) = 0
κ = k / k_ref
s = q_V · 10⁻⁶ / (k_ref · ΔT_ref)          q_V in W/m³, lengths in mm

Cooled face:     θ + p ∂θ/∂n = 0,   p = k_face / h  in mm  (k in W/(m K), h in W/(m² K), times 1000)
Insulated face:  ∂θ/∂n = 0
```

ΔT_ref and k_ref are fixed constants chosen in the pilot, not model inputs. Reasons for this choice:

- In W0 the whole rise is about 1.1 to 1.8 K above 298.15 K (our 1D check, [chip-thermal-feasibility.md](literature/chip-thermal-feasibility.md#32-the-dac-2023-cooling-case-proposed-w0)). An output in kelvin would be dominated by the ambient value.
- The convection condition becomes homogeneous, θ + p ∂θ/∂n = 0, with one parameter p per face.
- The accuracy check uses the same quantity (Section 8).

DeepOHeat's own code uses a different scaling, T = 293.15 + 25u, with ambient at u = 0.2. The two are equivalent; ours removes the offset.

## 4. The three problems

### 4.1 W0, pilot: DeepOHeat cooling case

Published setting (DeepOHeat Sec. V-B, values filled from the released code): chip 1 mm × 1 mm × 0.55 mm, k = 0.1 W/(m K), a heat layer at 0.25 ≤ z ≤ 0.30 mm over the whole area with total power 0.000625 W (so q_V = 1.25 × 10⁷ W/m³), convection on top and bottom, insulated sides.

The source covers the whole area and the sides are insulated, so nothing changes in x or y. The problem is 1D in z:

```text
Input:    (z, p_top, p_bot)
Output:   θ̂(z; p_top, p_bot)

θ'' + s χ(z) = 0,    χ = 1 for 0.25 ≤ z ≤ 0.30, else 0
s = 1.25 × 10⁷ · 10⁻⁶ / (0.1 · ΔT_ref) = 125 / ΔT_ref        (k_ref = 0.1 W/(m K))

z = 0:     θ − p_bot θ' = 0
z = 0.55:  θ + p_top θ' = 0

p = 100 / h  (mm),   h_top, h_bot ∈ [333.33, 1000] W/(m² K)  →  p ∈ [0.1, 0.3]
```

The exact solution is piecewise quadratic, so the reference error is zero up to rounding. W0 checks the code, the timing, and the energy counters on the published case. It is not a break-even result, because the classical answer is a formula.

### 4.2 W1, main Stage 1 problem: three-layer chip, cooling coefficients as parameters

Published chip (DeepOHeat-v1 Sec. VI-B1; layer position of the heat layer from the released code):

| Layer | z range (mm) | k (W/(m K)) |
|---|---|---|
| Bottom | 0 to 0.10 | 20 |
| Middle (heat sources) | 0.10 to 0.15 | 1 |
| Top | 0.15 to 0.55 | 1 |

Ten components C0 to C9 sit in the middle layer, each "400 tiles on a 100 × 100 grid", at 0.5 mW (C0, C1), 1.0 mW (C2 to C5), and 2.0 mW (C6 to C9).

W1 fixes one layout of the ten components and uses the two HTCs as parameters, with the DAC 2023 range. Combining the DeepOHeat-v1 chip with the DAC HTC range is our choice.

```text
Domain:   [0, 1] × [0, 1] × [0, 0.55] mm
Input:    (x, y, z, p_top, p_bot)
Output:   θ̂(x, y, z; p_top, p_bot)

∇ · (κ(z)∇θ) + s(x, y, z) = 0
κ = 20 for 0 ≤ z < 0.10,   κ = 1 for 0.10 < z ≤ 0.55          (k_ref = 1 W/(m K))
s(x, y, z) = Σᵢ sᵢ · 1[(x, y) ∈ Rᵢ] · 1[0.10 ≤ z ≤ 0.15],    sᵢ = q_V,ᵢ · 10⁻⁶ / ΔT_ref

Interface z = 0.10:   θ continuous,   20 ∂θ/∂z (below) = ∂θ/∂z (above)
Top z = 0.55:         θ + p_top ∂θ/∂z = 0,   p_top = 1000 / h_top ∈ [1, 3] mm
Bottom z = 0:         θ − p_bot ∂θ/∂z = 0,   p_bot = 20000 / h_bot ∈ [20, 60] mm
Sides:                ∂θ/∂n = 0
```

If each component covers 0.04 mm² (400 tiles of 0.01 mm × 0.01 mm), a 2 mW component gives q_V = 1 × 10⁹ W/m³, a 1 mW component 5 × 10⁸ W/m³, and a 0.5 mW component 2.5 × 10⁸ W/m³ (our arithmetic). The tile size and component shape must be checked against the DeepOHeat-v1 data files before the protocol is frozen. Rᵢ is the footprint of component i in the fixed layout.

### 4.3 W1b, Stage 2: component positions as parameters

The published floorplan use case (DeepOHeat-v1 Sec. VI-B and VI-C):

```text
Input:    (x, y, z, c₁, …, c_m),   cᵢ = (xᵢ, yᵢ) the centre of component i
Output:   θ̂(x, y, z; c)
Fixed:    h_top = h_bot = 500 W/(m² K)  →  p_top = 2 mm, p_bot = 40 mm

∇ · (κ(z)∇θ) + s(x, y, z; c) = 0
s(x, y, z; c) = Σᵢ sᵢ · 1[(x, y) ∈ Rᵢ(cᵢ)] · 1[0.10 ≤ z ≤ 0.15]
Same interface, face, and side conditions as W1
```

With m = 10 this is the published case (20 parameters). Running m = 2 and m = 5 gives the parameter-dimension sweep for Q6; which components form each subset is ours to choose and record. The query budget that matters to users is the paper's 1,000 simulated-annealing steps per layout search.

DeepOHeat-v1 gives the network the whole power map instead of the centres. Centres suit a parametric PINN; the map suits a physics-informed DeepONet. The research plan allows either.

## 5. Model input and output

Example for W1. One input row:

```text
[x, y, z, p_top, p_bot]
```

For B points:

```text
Input shape:   B × 5      (W0: B × 3;  W1b: B × (3 + 2m))
Output shape:  B × 1
```

A full deployment query supplies one new parameter vector and evaluates the model at all M points of the shared output grid. That whole field is one query, not M queries.

Inputs are mapped to [−1, 1] inside the model (ours). PDE derivatives are still taken with respect to the physical coordinates in mm, so automatic differentiation must pass through the normalization.

Energy, runtime, and the break-even count are not network outputs. They are measured outside the model.

## 6. Boundary and interface handling

- **Cooled faces:** the Robin condition θ ± p ∂θ/∂z = 0 depends on a parameter. It is enforced through loss terms (soft), as DeepOHeat does. An exact form through an output transform is also possible ([Sukumar and Srivastava 2022](../references/sukumar-2022-exact-bc.md)); it is the first W1 fallback ([research plan, Sec. 8](research-plan.md#w1-protocol-approved-2026-12-12-3)).
- **Insulated sides:** loss terms on ∂θ/∂x and ∂θ/∂y, or an input transform that makes the network even about each side. The choice is frozen in the pilot.
- **Layer interface at z = 0.10:** two candidates, both tried in the pilot and both charged:
  - **A. One network across all layers.** Simple. A smooth network cannot form the kink in θ at the interface, so the error may stop improving.
  - **B. One network per layer,** joined by loss terms for continuity of θ and of κ ∂θ/∂z. More parameters, but the kink is allowed.

  For W1 (approved 2026-12-12), B is the start and A is tried once on seed 0. With the published three layers, B also splits at z = 0.15 mm, the top face of the heat sources, where k does not change. The W0 pilot shows why that helps: one network across a source face leaves a large residual where θ'' jumps. `[pinn] split_z_m` adds such splits where k is the same on both sides; the W0 recipe check uses it at z = 0.25 and 0.30 mm.

DeepOHeat-v1's released code uses a single network with a harmonic-average conductivity on the interface grid plane and no separate flux term (our reading of `heat_volumetric.py`).

## 7. Residuals and loss

```text
r      = ∇ · (κ ∇θ̂) + s                  interior points, inside each layer
r_int  = θ̂(below) − θ̂(above)   and   20 ∂θ̂/∂z(below) − ∂θ̂/∂z(above)      at z = 0.10 (candidate B)
r_top  = θ̂ + p_top ∂θ̂/∂z                  at z = 0.55
r_bot  = θ̂ − p_bot ∂θ̂/∂z                  at z = 0
r_side = ∂θ̂/∂n                            on the four sides

L = λ_r · mean(r²) + λ_int · mean(r_int²) + λ_top · mean(r_top²) + λ_bot · mean(r_bot²) + λ_side · mean(r_side²)
```

Inside one layer κ is constant, so r = κ Δθ̂ + s. Points are sampled from the joint space of coordinates and parameters. The λ values are training settings, not query inputs, and their tuning is charged to S_P.

The source s has sharp edges at component borders. The residual is evaluated pointwise, so points near an edge see a jump in s. Whether to smooth the edges is a modeling change and would have to be recorded and applied to both methods.

**Source evidence:** Grossmann et al., Section 2.2 (preprint PDF page 6), give a training loss of mean squared PDE, boundary, and initial residuals. DeepOHeat uses the same structure with plain norms and weights of 1 (released code `loss_fun_deeponet.py`). Mean squares, the interface terms, and the weights are our adaptation.

No solution data is used in training. Reference solutions are used only for validation and the accuracy gate.

## 8. Accuracy evaluation

On the shared output grid, for one held-out parameter:

```text
ε_rel = ‖θ̂ − θ_ref‖₂ / ‖θ_ref‖₂
```

θ is the temperature rise, so the ambient temperature does not inflate the norm. Targets are 1e-2 and 1e-3, with 1e-4 as a stretch target. A low residual loss does not by itself show that the solution meets a target.

References: the exact 1D solution for W0; a fine-grid finite-difference solution with a grid-refinement check for W1 and W1b, with reference error at least ten times below the tightest target.

## 9. Classical solve

Second-order finite differences on a 3D grid:

- Seven-point stencil with harmonic face-averaged κ, so the flux condition at the layer interface is built in.
- Grid lines on z = 0.10 and z = 0.15. A z spacing of 0.01 mm puts five cells across the heat layer; DeepOHeat-v1's reference grid is 101 × 101 × 56.
- Robin rows on the cooled faces. The matrix stays symmetric positive definite, so CG applies.
- Solvers: sparse direct, CG with AMG, CG with incomplete factorization. The cheapest one that meets each target, at the cheapest grid and tolerance, is the error-matched baseline ([methodology](methodology.md#4-classical-baseline)).
- W1: a new HTC pair changes only the boundary rows, but that still changes the matrix. W1b: only the source vector changes, so a factorization or AMG hierarchy is valid reuse and counts as setup.

## 10. What stays fixed and what varies

| Category | Fixed after protocol approval | Varies |
|---|---|---|
| Physical problem | Chip geometry, layers, k values, component powers and shapes, W1 layout, T_amb, ΔT_ref | HTC pair (W0, W1) or component positions (W1b); spatial location |
| Network design | Input normalization, architecture, activation, interface candidate, boundary handling | Weights during training |
| Training protocol | Budget, sampling rules, optimizer recipe, stopping rules, seed policy | Collocation samples by the fixed rule; training seeds |
| Accuracy evaluation | Output grid, reference procedure, error on θ, held-out set | Predictions from each method |
| Deployment | Trained weights and reusable inference setup | New parameter vectors |
| Cost comparison | Machine, measurement boundary, query protocol, reuse policy | Measured energy and runtime |

Use at least three training seeds. Architecture, sample counts, loss weights, stopping rules, and budget remain pilot decisions until approved.

## 11. Energy measurement and break-even

The cost model, the break-even formula, how failures and tuning are charged, and the measurement protocol are in the [methodology](methodology.md), Sections 1 and 6, so the two files cannot disagree.

## 12. Sources and access limits

Checked on 2026-12-01 with AI assistance (Claude Code). This file needs team review before use in a submission.

### Source 1: DeepOHeat

Ziyue Liu, Yixing Li, Jing Hu, Xinling Yu, Shinyu Shiau, Xin Ai, Zhiyu Zeng, Zheng Zhang. *DeepOHeat: Operator Learning-based Ultra-fast Thermal Simulation in 3D-IC Design*. 2023 60th ACM/IEEE Design Automation Conference (DAC). [doi:10.1109/DAC56929.2023.10247998](https://doi.org/10.1109/DAC56929.2023.10247998). Read: [arXiv:2302.12949v1](https://arxiv.org/abs/2302.12949) HTML, not the proceedings version. Code: [Cadence-Celsius/DeepOHeat](https://github.com/Cadence-Celsius/DeepOHeat), read as text, not run.

- Section II, Eqs. (1) and (2): heat equation. Section III, Eqs. (3) to (5): boundary conditions.
- Section V-B: the HTC case (geometry, HTC range, power, training about 2 h, Celsius 3D about 2 min per run).
- Code `DeepOHeat/multi_htc_bc/train.py` and `eval.py`, `src/loss_fun_deeponet.py`, `src/dataio_utils.py`: heat layer at z from 0.25 to 0.30 mm, scaling T = 293.15 + 25u, Robin coefficient range [0.1, 0.3] mm.

### Source 2: DeepOHeat-v1

Xinling Yu, Ziyue Liu, Hai Li, Yixing Li, Xin Ai, Zhiyu Zeng, Ian Young, Zheng Zhang. *DeepOHeat-v1: Efficient Operator Learning for Fast and Trustworthy Thermal Simulation and Optimization in 3D-IC Design*. [arXiv:2504.03955v2](https://arxiv.org/abs/2504.03955), 10 October 2025. **Preprint; no journal record found.** Code: [xlyu0127/DeepOHeat-v1](https://github.com/xlyu0127/DeepOHeat-v1), read as text, not run.

- Section II-A, Eqs. (1) to (5): layered heat equation and boundary conditions.
- Section VI-B1: three-layer chip, layer k values, HTC 500 W/(m² K), components C0 to C9.
- Sections V-C and VI-C: GMRES warm start and the 1,000-step floorplan search.
- Code `heat_volumetric.py`: heat layer at z from 0.10 to 0.15 mm, Robin coefficients 2 mm (top) and 40 mm (bottom).

### Source 3: PINN loss and accuracy

Tamara G. Grossmann, Urszula Julia Komorowska, Jonas Latz, Carola-Bibiane Schönlieb. *Can physics-informed neural networks beat the finite element method?* IMA Journal of Applied Mathematics 89(1), 143-174, 2024. [doi:10.1093/imamat/hxae011](https://doi.org/10.1093/imamat/hxae011). [Workspace note](../references/grossmann-2024-pinn-vs-fem.md). Section 2.2 (loss) and Section 3.1 (relative ℓ₂ error on a common mesh), preprint page numbers.

### Source 4: energy accounting

Peter Henderson et al. *Towards the Systematic Reporting of the Energy and Carbon Footprints of Machine Learning*. JMLR 21(248), 2020. [Workspace note](../references/henderson-2020-energy-reporting.md). Supports measurement coverage and accounting, not a PINN result.

Paper notes for Sources 1 and 2 still have to be written in `references/`, with evidence-table rows.
