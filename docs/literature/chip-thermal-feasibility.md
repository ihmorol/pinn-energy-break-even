# Chip thermal use case: equations, implementation, and feasibility

**Project:** Reaching the energy and computational break-even point between PINNs, and classical solvers.

**Status (2026-12-01):** analysis for the owner, written with AI assistance (Claude Code). It follows [use-case-chip-thermal.md](use-case-chip-thermal.md) and corrects its proposed W1. Nothing in the [research plan](../research-plan.md) has changed. No solver or PINN has been run for this study. The only computation in this file is a small 1D check of the published case (Section 3.2), done to understand the problem, not as a study result.

Sources were checked on 2026-12-01: the two papers' arXiv HTML, the two public code repositories (read as text, not run), and Crossref records for the references. Where a value comes from the code rather than the paper, or from our own arithmetic, the text says so.

## 1. Short answer

- **The physics is feasible for us.** It is steady heat conduction, the same operator family as our current W1, with convection (Robin) conditions on two faces and insulated sides. Finite differences, CG with AMG and a PyTorch PINN all apply.
- **The published two-parameter case is really a 1D problem.** In the DAC 2023 cooling case the heat layer covers the whole chip area and the sides are insulated, so the temperature depends only on height. It has an exact solution. That makes it a good **pilot (W0)** but a weak main workload, because the classical "solver" is a closed-form formula.
- **The main workloads should use the three-layer chip of DeepOHeat-v1,** which is truly 3D: W1 with the two cooling coefficients as parameters (2 inputs, a fixed layout), and W1b with component placement as parameters, which is the published floorplan use case.
- **The accuracy measure must be on the temperature rise,** not on temperature in kelvin. In the cooling case the whole rise is only about 1.1 to 1.8 K (Section 3.2).
- **The hardest parts for the PINN** are the conductivity jump between layers (1 to 20 W/(m K)) and the sharp edges of the heat sources. Both are known features of the published setup, not things we add.

## 2. How they implemented the physics-trained model

### 2.1 DeepOHeat (DAC 2023)

Paper: Z. Liu et al., DAC 2023, [doi:10.1109/DAC56929.2023.10247998](https://doi.org/10.1109/DAC56929.2023.10247998), arXiv v1 read. Code: [Cadence-Celsius/DeepOHeat](https://github.com/Cadence-Celsius/DeepOHeat) (MIT license), PyTorch.

| Item | What they did | Where |
|---|---|---|
| Model | Multi-input DeepONet (MIONet): one branch net per design input, one trunk net for coordinates, outputs combined by element-wise product and summed | Paper Sec. IV-A; code `modules.MIONet` |
| Trunk | First layer is a Fourier-feature mapping [Tancik et al. 2020]; Swish (SiLU) activation | Paper Sec. IV-A, V-A3; code `nonlinearity="silu"`, `freq=torch.pi` |
| Cooling case sizes | Two branch nets of width 20 (one HTC each), trunk width 128, output width 50. The paper says 5 branch layers and 6 trunk layers; the released script sets `num_hidden_layers=3`. We did not check how the code maps that to layers | Paper Sec. V-B; code `multi_htc_bc/train.py` |
| Training data | None. Loss is PDE residual plus boundary residuals, Eqs. (8) to (11) | Paper Sec. IV-B |
| Loss form | Each term is the plain vector norm (`loss_fun_type="norm"`), all weights 1 | Code `loss_fun_deeponet.py` |
| Sampling | Latin hypercube: 4,000 interior points, 500 per face; 20 HTC pairs per iteration | Code `dataio_utils.py`, `train.py`; paper Sec. V-B |
| Optimizer | Learning rate 1e-3, decayed every 500 epochs; 5,000 epochs, "about 2 hours" | Code; paper Sec. V-B |
| Reference | Cadence Celsius 3D (finite elements), "around 2min" per run on a Xeon Gold 6148 | Paper Sec. V-B |

### 2.2 DeepOHeat-v1 (arXiv 2025)

Paper: X. Yu et al., arXiv:2504.03955v2 (preprint, no journal record found). Code: [xlyu0127/DeepOHeat-v1](https://github.com/xlyu0127/DeepOHeat-v1), JAX with Equinox and Optax.

| Item | What they did | Where |
|---|---|---|
| Model | DeepONet with a KAN trunk (Chebyshev basis) and separable training: the trunk is split along x, y and z, and derivatives use forward-mode AD | Paper Sec. III, IV; code `models.py`, `hvp.py` |
| Collocation | The whole 101 × 101 × 56 grid every step (separable training makes this affordable) | Code `heat_volumetric.py` |
| Optimizer | Adam, 1e-3, decay 0.9 every 1,000 steps, 100,000 steps, 50 floorplans per step | Paper Sec. VI-B2; code |
| Training time | 0.52 h on an RTX 3090 (Table II). The code starts its timer after the first step, so JIT compile time is outside the reported time | Code `train.py` (our reading) |
| Layer interfaces | The residual uses `k × Laplacian(u)` per layer and a harmonic-average k on the grid plane at the layer interface. Flux continuity across the interface is not a separate loss term | Code `heat_volumetric.py` (our reading) |
| Warm start | Network output T₀ is the initial guess for GMRES when the residual check fails | Paper Sec. V-C, Eqs. (24) to (26) |
| Reference | GMRES with algebraic multigrid on a finite-difference grid | Paper Sec. VI-B2 |

The DeepOHeat-v1 authors report that training on the full 101 × 101 × 56 mesh "was computationally infeasible with the original DeepOHeat due to memory limitations", and that only the separable-training models could be trained on an RTX 3090 (Sec. VI-B2). Their fix is separable training. For us this means the full-grid 3D training of DeepOHeat-v1 is not something a plain PyTorch PINN reproduces cheaply; we would sample random collocation batches instead and charge whatever that costs.

## 3. The published equations, and the scaled form in their code

### 3.1 Physical form (both papers)

DeepOHeat-v1 Eq. (2) and DeepOHeat Eqs. (3) to (5):

```text
∇ · (k(y₃)∇T) + q_V(y) = 0                     in the chip
−k ∂T/∂yᵢ = h (T − T_amb)                      on convective faces
∂T/∂yᵢ = 0                                     on adiabatic faces
```

Because the equation is written in divergence form with k(y₃) piecewise constant, it implies the usual conditions at a layer interface: T is continuous and the normal heat flux k ∂T/∂y₃ is continuous. This follows from the equation; neither paper writes it as a separate line.

### 3.2 The DAC 2023 cooling case (proposed W0)

Paper, Sec. V-B: cuboid 1 mm × 1 mm × 0.55 mm, convection on top and bottom with `(h_top, h_bottom) ∈ [333.33, 1000]² W/(m² K)`, adiabatic sides, k = 0.1 W/(m K), "a single-layer uniform volumetric power with a thickness of 0.05mm and the value of 0.000625(W)".

The code (`multi_htc_bc/train.py`, `loss_fun_deeponet.py`, `eval.py`) fills in what the paper leaves out:

- Lengths are in millimetres: x, y ∈ [0, 1], z ∈ [0, 0.55].
- The power layer is grid cells 5 to 6 in z on 11 intervals of 0.05 mm, so **0.25 ≤ z ≤ 0.30 mm**, across the **whole x-y area**.
- Temperature is scaled as **T = 293.15 + 25 u**, so the ambient value u = 0.2 is 298.15 K.
- The scaled residuals the network is trained on are:

```text
0.2 Δu + 1 = 0          in the power layer
0.2 Δu = 0              elsewhere
u − 0.2 + p_top ∂u/∂z = 0      at z = 0.55 (top)
u − 0.2 − p_bot ∂u/∂z = 0      at z = 0      (bottom)
∂u/∂x = 0, ∂u/∂y = 0           on the sides
p_top, p_bot ∈ [0.1, 0.3]
```

Our check that this matches the paper: dividing the convection condition by h gives `u − 0.2 = −(k/h) ∂u/∂n`, and k/h in mm is 0.1/h × 1000 = 100/h, so h from 333.33 to 1000 gives p from 0.3 to 0.1, as in the code. The coefficient 0.2 and the source 1 imply q_V = 1.25 × 10⁷ W/m³, and 1.25 × 10⁷ W/m³ × (1 mm × 1 mm × 0.05 mm) = 0.000625 W, the power stated in the paper. This is our arithmetic.

**Why it is really 1D.** The source fills the whole x-y area, the sides are insulated and each face has one uniform h. Nothing then varies in x or y, so T = T(z). We solved this 1D problem with finite differences (a small check script in the session scratch folder, not study code). Results in kelvin:

| h_top | h_bot | Max rise above 298.15 K | Spread top to bottom |
|---|---|---|---|
| 1000 | 333.33 | 1.38 K | 1.00 K |
| 500 | 500 | 1.45 K | 0.82 K |
| 1000 | 1000 | 1.14 K | 0.82 K |
| 333.33 | 333.33 | 1.76 K | 0.82 K |

The heat leaving both faces in the check is 0.000626 W, which matches the 0.000625 W input. Two consequences:

1. The paper's statement that the HTCs "make only slight differences" is explained: the rise changes by well under 1 K across the whole parameter box.
2. The paper reports a MAPE of 0.032% and max/min differences "within 0.1(K)". As a percentage of a temperature near 299 K, 0.032% is about 0.1 K. Against a rise of about 1.4 K, that is several percent of the quantity that matters. This is our rough arithmetic from printed numbers, not a value the paper gives. It is the reason our error must be measured on T − T_amb.

So this case suits **W0**: it is the published use case, it has an exact 1D reference, and it lets us test the code, timing and energy counters before the real runs. It replaces the generic 1D heat pilot. It is not a fair break-even workload, because the classical answer is a formula.

### 3.3 The DeepOHeat-v1 three-layer chip (basis for W1 and W1b)

Paper, Sec. VI-B1:

- Cuboid 1 mm × 1 mm × 0.55 mm, reference mesh 101 × 101 × 56.
- Layers from the top: 0.4 mm with k = 1 W/(m K); 0.05 mm with k = 1 W/(m K); 0.1 mm with k = 20 W/(m K) at the bottom. The code places the power layer at 0.10 ≤ z ≤ 0.15 mm, directly above the bottom layer.
- Adiabatic sides; convection top and bottom, HTC = 500 W/(m² K), T_amb = 298.15 K.
- Ten components C0 to C9 in the middle layer, each "400 tiles on a 100 × 100 grid", at 0.5 mW (C0, C1), 1.0 mW (C2 to C5) and 2.0 mW (C6 to C9).

The code's scaled boundary terms are `u − 0.2 + 2 ∂u/∂z` (top) and `u − 0.2 − 40 ∂u/∂z` (bottom). These match k/h in mm: 1/500 m = 2 mm and 20/500 m = 40 mm (our check).

Not stated in the paper: the shape of each component (400 tiles could be a 20 × 20 square, 0.2 mm × 0.2 mm, but that is our guess until the data files are checked), and the layout used for any single test.

## 4. The exact problems our model would learn

These are proposals. Each step that is ours, not the papers', is marked.

### 4.1 Scaling we would use (ours)

Learn the temperature rise directly, `θ = (T − T_amb)/ΔT_ref`, with lengths in mm. Dividing the published equation by k_ref ΔT_ref gives, with no change to the physics:

```text
∇ · (κ(z)∇θ) + s(x, y, z) = 0
κ = k / k_ref,      s = q_V × 10⁻⁶ / (k_ref ΔT_ref)      (q_V in W/m³, lengths in mm)
Convective face:  θ + (k/h) ∂θ/∂n = 0                    (k/h in mm, n the outward normal)
Adiabatic face:   ∂θ/∂n = 0
```

The output is then of order one, and the ambient offset that dominates T in kelvin is gone. ΔT_ref is a fixed number we choose during the pilot (about 1 K for W0, about 10 K for W1 and W1b, from the rises above). It is not a model input.

### 4.2 W0, pilot: DAC cooling case

```text
Input:   (z, p_top, p_bot)        p = 100/h  in mm,  p ∈ [0.1, 0.3]
Output:  θ̂(z; p_top, p_bot)
PDE:     θ'' + s χ(z) = 0,    χ = 1 for 0.25 ≤ z ≤ 0.30, else 0
         s = 1.25 × 10⁷ × 10⁻⁶ / (0.1 × ΔT_ref) = 125 / ΔT_ref
z = 0:     θ − p_bot θ' = 0
z = 0.55:  θ + p_top θ' = 0
Reference: exact piecewise-quadratic solution, or a fine 1D grid
```

The 3D version gives the same answer, so solving it in 3D would only add cost. We would state this in the paper.

### 4.3 W1: three-layer chip, cooling coefficients as parameters

This combines the DeepOHeat-v1 geometry with the DAC HTC range. The combination is ours.

```text
Domain:  [0, 1] × [0, 1] × [0, 0.55] mm
Input:   (x, y, z, p_top, p_bot)   p = k_face/h in mm, h ∈ [333.33, 1000] W/(m² K)
         p_top = 1000/h_top ∈ [1, 3]  (top layer k = 1)
         p_bot = 20000/h_bot ∈ [20, 60]  (bottom layer k = 20)
Output:  θ̂(x, y, z; p)
PDE:     ∇ · (κ(z)∇θ) + s(x, y, z) = 0
         κ = 20 for 0 ≤ z < 0.10;  κ = 1 for 0.10 < z ≤ 0.55   (k_ref = 1 W/(m K))
         s = Σᵢ sᵢ · 1[(x, y) ∈ Rᵢ] · 1[0.10 ≤ z ≤ 0.15]  for one fixed layout of C0 to C9
Interface z = 0.10:  θ continuous,  20 ∂θ/∂z (below) = 1 ∂θ/∂z (above)
z = 0.55:  θ + p_top ∂θ/∂z = 0
z = 0:     θ − p_bot ∂θ/∂z = 0
Sides:     ∂θ/∂n = 0
```

The source strength per component follows from the paper's numbers if the component area is 0.04 mm² (400 tiles of 0.01 mm × 0.01 mm) and the layer is 0.05 mm thick: a 2 mW component gives q_V = 2 × 10⁻³ W / 2 × 10⁻¹² m³ = 1 × 10⁹ W/m³. This is our arithmetic and depends on the tile size assumption.

The fixed layout must be chosen and recorded. Two parameters keep the same input count as our current W1. The parameter dependence is smooth, so this is a fair first test for the PINN.

### 4.4 W1b: the published floorplan use case

```text
Input:   (x, y, z, c₁, …, c_m)    cᵢ = centre (xᵢ, yᵢ) of component i;  2m parameters
Fixed:   h_top = h_bot = 500 W/(m² K), the layer data of Section 3.3
Source:  s(x, y, z; c) = Σᵢ sᵢ · 1[(x, y) ∈ Rᵢ(cᵢ)] · 1[0.10 ≤ z ≤ 0.15]
Same PDE, interface and boundary conditions as W1
```

With all ten components this is the DeepOHeat-v1 case, 20 parameters. Running it with fewer components (for example 2, 5 and 10) gives the parameter-dimension sweep the plan needs for Q6. The choice of subsets is ours. The query budget that matters to users is the paper's 1,000 simulated-annealing steps per optimization run.

DeepOHeat-v1 feeds the whole power map to a branch net instead of the centres. Either encoding is allowed by our plan; centres suit a plain parametric PINN, the map suits a physics-informed DeepONet. Comparing both would be a new method choice and needs approval.

### 4.5 Loss for W1 and W1b (ours, following the published structure)

```text
L = λ_r · mean(r²) + λ_int · mean(r_int²) + λ_top · mean(r_top²) + λ_bot · mean(r_bot²) + λ_side · mean(r_side²)
r      = ∇ · (κ∇θ̂) + s          at interior points, each layer separately
r_int  = [θ̂]  and  [κ ∂θ̂/∂z]     jump across z = 0.10
r_top  = θ̂ + p_top ∂θ̂/∂z
r_bot  = θ̂ − p_bot ∂θ̂/∂z
r_side = ∂θ̂/∂n
```

Mean squared terms follow Grossmann et al. and our [model-equations.md](../model-equations.md); DeepOHeat used plain norms with weight 1. Two options for the layer jump: one network across all layers (simple, but a smooth network cannot form the kink in θ, so the error may stall), or one network per layer joined by the interface terms (more parameters, but the kink is allowed). The pilot should try both and charge both.

### 4.6 Classical baseline

A seven-point finite-difference scheme with face-averaged (harmonic) conductivity, as in our current methodology but in 3D. Convective faces become Robin rows, which keep the matrix symmetric positive definite, so CG with AMG applies. Multigrid methods for full-chip thermal simulation are established in this field: Li, Pileggi, Asheghi and Chandra 2006, [doi:10.1109/TCAD.2005.858276](https://doi.org/10.1109/TCAD.2005.858276), cited by DeepOHeat (we have not read it). DeepOHeat-v1 itself uses GMRES with AMG. A grid spacing of 0.01 mm in z puts five cells across the 0.05 mm power layer and aligns the layer interfaces with cell faces.

## 5. Feasibility in numbers

These are estimates to judge size, not measurements.

| Item | W0 | W1 | W1b |
|---|---|---|---|
| Unknowns at the paper's grid | about 50 to 5,000 (1D) | 101 × 101 × 56 = 571,256 | same |
| Matrix | tridiagonal | 7-point, about 4 million nonzeros | same, new source per query |
| Classical cost per query | microseconds to milliseconds | likely about a second with CG and AMG on a CPU (to be measured) | same |
| PINN inputs | 3 | 5 | 3 + 2m, up to 23 |
| Published training cost | about 2 h for the 3D version | none published for this exact case | 0.52 h with separable training on an RTX 3090 (Table II), tuning not reported |
| Main PINN risk | none serious | layer jump, sharp source edges | as W1, plus 20 inputs and moving discontinuities |

How the break-even could come out, with **assumed** numbers only to show the scale: if a classical solve takes 2 s, a PINN query 0.01 s, and the full PINN setup (all tuning trials and seeds charged) takes 10 h, the runtime break-even is 36,000 s / 1.99 s ≈ 18,000 queries, about 18 optimization runs of 1,000 steps. With 1 h of setup it would be about 1,800 queries, under two runs. Energy changes the numbers through the device power on each side. This is the question the study would answer by measurement.

## 6. What to write in the paper

A draft the owner can adapt. Citations marked † were read by us; the others are cited by the DeepOHeat papers and confirmed to exist on Crossref, but we have not read them, so they should be cited only for the general point they are given here, or read first.

> Stacked 3D integrated circuits raise power density, and heat from one layer must cross other layers before it reaches the heat sink [Tavakkoli et al. 2016; Yu et al. 2025†]. Thermal-aware floorplanning therefore needs a temperature field for each candidate layout [Liu et al. 2023†; Cao et al. 2019], and finite-element and finite-difference simulators are used for this task [Sultan et al. 2019; Sridhar et al. 2010; Li et al. 2006]. Physics-informed operator models have been proposed to replace these simulators without solver data, with reported speedups of 1000× and more at inference [Liu et al. 2023†], and with a hybrid scheme that refines network predictions by GMRES inside a floorplan search of 1,000 steps [Yu et al. 2025†]. These speedups do not include training, and neither study reports energy. We measure, on one machine and at matched accuracy, how many thermal queries such a model must answer before its full training energy and time are paid back against a multigrid-preconditioned classical solver.

| Reference | DOI or link | Read by us |
|---|---|---|
| Liu et al. 2023, DeepOHeat, DAC | [10.1109/DAC56929.2023.10247998](https://doi.org/10.1109/DAC56929.2023.10247998) | Yes (arXiv v1 and code) |
| Yu et al. 2025, DeepOHeat-v1, preprint | [arXiv:2504.03955](https://arxiv.org/abs/2504.03955) | Yes (arXiv v2 and code) |
| Tavakkoli et al. 2016, Int. J. Heat Mass Transfer 97 | [10.1016/j.ijheatmasstransfer.2016.02.010](https://doi.org/10.1016/j.ijheatmasstransfer.2016.02.010) | No |
| Sultan, Chauhan, Sarangi 2019, ACM Computing Surveys 52(2) | [10.1145/3309544](https://doi.org/10.1145/3309544) | No |
| Cao et al. 2019, J. Systems Architecture 97 | [10.1016/j.sysarc.2019.01.003](https://doi.org/10.1016/j.sysarc.2019.01.003) | No |
| Li, Pileggi, Asheghi, Chandra 2006, IEEE TCAD 25(9) | [10.1109/TCAD.2005.858276](https://doi.org/10.1109/TCAD.2005.858276) | No |
| Sridhar et al. 2010, 3D-ICE, ICCAD | [10.1109/ICCAD.2010.5653749](https://doi.org/10.1109/ICCAD.2010.5653749) | No |
| Lu et al. 2024, multi-branch physics-informed DeepONet for thermal simulation, Physics of Fluids | [10.1063/5.0194245](https://doi.org/10.1063/5.0194245) | No |
| Wang, Wang, Perdikaris 2021, physics-informed DeepONets, Science Advances | [our note](../../references/wang-wang-perdikaris-2021-pi-deeponet.md) | Yes (earlier review) |

The green-computing sentence should stay with what we measure: the electricity of the design-loop computation. The DeepOHeat paper says excess heat "can affect the normal performance, reliability, and lifespan of semiconductor chips" (Sec. I). A claim that better floorplans save energy in use would need a source we have not yet checked.

## 7. Open items before the owner decides

- Download the DeepOHeat-v1 data files to confirm component shape and the test layouts (Google Drive link in the repository README). This is a download and needs approval.
- Pick the fixed layout for W1 and the component subsets for W1b.
- Decide single network or one network per layer, or test both in the pilot.
- Update the research plan: workloads, the "3D problems" out-of-scope line, and the error measure on T − T_amb.
- Write paper notes for both DeepOHeat papers in `references/` and add evidence-table rows.
