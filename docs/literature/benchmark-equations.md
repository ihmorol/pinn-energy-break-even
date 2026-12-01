# Benchmark equations from the literature

**Project:** Reaching the energy and computational break-even point between PINNs, and classical solvers.

**Update (2026-12-01):** the owner asked for one real use case instead of a general benchmark. That proposal is in [use-case-chip-thermal.md](use-case-chip-thermal.md). This file stays as the record of the general benchmarks that were checked.

**Status (2026-12-01):** proposal for the owner. Nothing here changes the [research plan](../research-plan.md) yet. The plan still lists the old W1 (`k = 1 + μ₁x + μ₂y`), which [model-equations.md](../model-equations.md) itself calls "proposed implementation choices", not equations from a paper. This file collects published benchmark problems, with their equations copied from the source, so the team does not have to look them up again. A change to the workloads needs the owner's approval recorded in the research plan.

Every equation below was checked against the source page on 2026-12-01 by an AI agent (Claude Code). The pages are given for each one. No team member has checked them yet. Symbols are written in plain Unicode in the style of [model-equations.md](../model-equations.md); the notation follows the source.

## 1. What the main equation has to do

These needs come from the research plan and the methodology. An equation is useful to us only if it meets most of them.

| Need | Why |
|---|---|
| A published, named benchmark | Others can compare with our numbers, and we do not make up the problem |
| A parameter family, with a few scalar parameters | The break-even counts queries over new parameter values; a parametric PINN takes the parameters as inputs |
| A strong classical solver exists | A weak baseline makes a false break-even ([McGreivy and Hakim 2024](../../references/mcgreivy-hakim-2024-weak-baselines.md)) |
| Each new parameter needs a real new solve | If one solve can be rescaled to answer every query, the classical cost per query is near zero and the comparison means little |
| Unit square, Dirichlet or Neumann edges, fits finite differences | Keeps the rest of the plan (solvers, grid, PINN design) unchanged |
| Can grow in parameter count | Needed for W1b and research question Q6 |
| A known reason it is hard or easy for PINNs | So the result says something beyond "this one case" |

## 2. Recommended for W1 and W1b: the thermal block (steady)

### Source

Bernard Haasdonk, *Reduced Basis Methods: A Tutorial Introduction for Stationary Coercive Parametrized PDEs*, RB Summer School slides, TU München, 16 to 19 September 2013, slides 15, 16 and 18. [PDF](https://igdk1754.ma.tum.de/downloads/SummerSchool2013Data/haasdonk-slides.pdf). The slide says the problem is a "Slight modification of [PR06]", which is A.T. Patera and G. Rozza, *Reduced Basis Approximation and A Posteriori Error Estimation for Parametrized Partial Differential Equations*, MIT, 2006. The full written tutorial is B. Haasdonk, "Reduced basis methods for parametrized PDEs: a tutorial introduction for stationary and instationary problems", in P. Benner, A. Cohen, M. Ohlberger, K. Willcox (eds.), *Model Reduction and Approximation: Theory and Algorithms*, SIAM, 2017, pp. 65-136. We read the slides only, not the SIAM chapter or the MIT book.

Rave and Saak (Section 1, p. 2, see Section 3 below) call the thermal block "a standard test case in the reduced basis community for many years", citing Rozza, Huynh and Patera (2008).

### Equations (slide 15, checked on the rendered slide)

Domain and blocks:

```text
Ω = (0, 1)²
Partition in B₁ horizontal, B₂ vertical subblocks:
Ω = ⋃ᵢ₌₁ᵖ Ωᵢ          p := B₁ · B₂
```

Parameters, the heat conductivity of each block:

```text
μ = (μᵢ)ᵢ₌₁ᵖ ∈ [μ_min, μ_max]ᵖ,      μ_min = 1/μ_max ∈ (0, 1)
```

Governing PDE:

```text
−∇ · k(μ)∇u = 0            in Ω
            u = 0            on Γ_D
  k(μ)∇u · n = i            on Γ_Nᵢ,   i = 0, 1

k(x; μ) = Σᵢ μᵢ χ_Ωᵢ(x)
```

`χ_Ωᵢ` is the indicator function of block `Ωᵢ`. The slide figure (drawn for B₁ = B₂ = 2) places the boundaries as follows: Γ_D is the top edge, Γ_N1 is the bottom edge with arrows showing heat flowing in, and Γ_N0 is the left and right edges (hatched, insulated). Blocks Ω₁ and Ω₂ are the bottom row and Ω₃ and Ω₄ the top row. So the bottom edge has unit inflow flux, the sides are insulated, and the top is held at zero.

Weak form (slide 16):

```text
X = H¹_Γ_D(Ω) := { v ∈ H¹(Ω) | v|_Γ_D = 0 }

find u(μ) ∈ X such that
∫_Ω k(μ)∇u(μ) · ∇v = ∫_Γ_N1 v,      v ∈ X
```

Output of interest (slide 16):

```text
s(μ) := ∫_Γ_N,1 u(x; μ) dx
```

Slide 18 adds a property we need to know: the solution set is unchanged when the whole parameter vector is scaled. For `μ' := cμ ∈ P`, `c > 0`, the slide gives `u(μ') = (1/c) u(μ)`. So a family with p blocks has p − 1 directions that change the shape of the solution. The slide also states that when B₁ = 1, or when all μᵢ in each row are equal, the solution is piecewise linear and symmetric, and that for B₁ > 1 the solution is in general nonsymmetric, with complexity growing with B₁ and B₂ (slides 17 and 18).

The tutorial exercises use (B₁, B₂) = (2, 2), (3, 3) and (4, 4) (slide 113). The slides do not give numbers for μ_min and μ_max. These have to be chosen and recorded; the SIAM chapter should be checked for the values it uses before we pick our own.

### Why it fits

- **Same operator as the current W1.** It is still `−∇·(k∇u) = f` on the unit square. Only k changes (piecewise constant instead of linear) and the boundary is mixed (Dirichlet top, flux bottom, insulated sides). The PINN input layout, the loss structure, and the five-point finite-difference stencil with face-averaged conductivity in the [methodology](../methodology.md#4-classical-baseline) all carry over.
- **Block edges fall on grid lines.** With B₁ = B₂ = 2 the jumps in k are at x = 1/2 and y = 1/2, so a uniform grid with an even number of cells puts every interface on cell faces.
- **Parameter count grows on a fixed rule.** 2 × 2 gives p = 4 and 3 × 3 gives p = 9, both from the tutorial's own exercise list. That gives W1 and W1b from one source, instead of a W1b shape set `φᵢ` we would have to invent.
- **Every new μ needs a new solve,** apart from the scaling above. The classical solver cannot answer a new query by rescaling one stored answer.
- **A real physical reading.** The source describes it as heat conduction in a solid block made of parts with different conductivity.
- **It is the standard test of the "solve offline, query cheaply" idea in the reduced-basis field.** That is the same trade our break-even measures. It also leaves room for a later study against a reduced-basis model. That would be a new method and is not in the current plan.
- **A fair test of the PINN.** Because k jumps across block edges while the heat flux stays continuous, the gradient of u jumps there too. A smooth network has to approximate those kinks. This is a property of the equation, not a measured result; whether the PINN reaches 1e-2 or 1e-3 here is exactly what the accuracy gate will show.

### What we would still have to decide

- μ_min and μ_max. A wide range (for example several orders of magnitude) makes the problem harder for both methods.
- How to treat the scaling property in sampling and in the parameter-dimension study (for example, report p − 1 as the effective dimension, or fix μ₁ = 1 as the slides do in their one-parameter example on slide 93, which uses B₁ = 2, B₂ = 1 and μ₂ as the only parameter).
- Hard or soft boundary handling for the mixed edges. The Candidate A multiplier in [model-equations.md](../model-equations.md#5-boundary-conditions-and-enforcement) is for zero values on all four edges, so it does not apply as written. A factor that is zero only on the top edge would handle Γ_D; the flux edges would need loss terms or another method from [Sukumar and Srivastava 2022](../../references/sukumar-2022-exact-bc.md).
- The reference solution: a fine-grid solve with the grid-refinement check already in the methodology. There is no closed-form solution for B₁ > 1.

## 3. Candidate for W2: the non-stationary thermal block of Rave and Saak

### Source

Stephan Rave and Jens Saak, "A Non-stationary Thermal-Block Benchmark Model for Parametric Model Order Reduction", arXiv:2003.00846v2, 16 April 2020. [arXiv](https://arxiv.org/abs/2003.00846). A search result lists a Springer chapter with DOI 10.1007/978-3-030-72983-7_16; we did not open the published version. The model is on MORwiki ([Thermal Block](https://modelreduction.org/morwiki/Thermal_Block)), and the code and matrices are at [doi:10.5281/zenodo.3691894](https://doi.org/10.5281/zenodo.3691894) (Section 2, p. 4).

### Equations (Section 2, pp. 2-3)

Domain and subdomains, four discs of radius 0.1:

```text
Ω := (0, 1)²
Ω₁ := {ξ ∈ Ω | |ξ − (0.3, 0.3)| < 0.1},    Ω₂ := {ξ ∈ Ω | |ξ − (0.7, 0.3)| < 0.1},
Ω₃ := {ξ ∈ Ω | |ξ − (0.7, 0.7)| < 0.1},    Ω₄ := {ξ ∈ Ω | |ξ − (0.3, 0.7)| < 0.1},
Ω₀ := Ω \ (Ω₁ ∪ Ω₂ ∪ Ω₃ ∪ Ω₄)
```

Boundary parts:

```text
Γ_in := {0} × (0, 1),    Γ_D := {1} × (0, 1),    Γ_N := (0, 1) × {0, 1}
```

Conductivity, Eq. (1), for a parameter μ ∈ ℝ⁴ with μᵢ ≥ 0:

```text
σ(ξ; μ) := 1       if ξ ∈ Ω₀
           μᵢ      if ξ ∈ Ωᵢ, 1 ≤ i ≤ 4
```

Temperature θ(t, ξ; μ) on [0, T] for thermal input u(t) at Γ_in:

```text
∂ₜθ(t, ξ; μ) + ∇ · (−σ(ξ; μ)∇θ(t, ξ; μ)) = 0      t ∈ (0, T), ξ ∈ Ω
       σ(ξ; μ)∇θ(t, ξ; μ) · n(ξ) = u(t)           t ∈ (0, T), ξ ∈ Γ_in
       σ(ξ; μ)∇θ(t, ξ; μ) · n(ξ) = 0              t ∈ (0, T), ξ ∈ Γ_N
                      θ(t, ξ; μ) = 0              t ∈ (0, T), ξ ∈ Γ_D
                      θ(0, ξ; μ) = 0              ξ ∈ Ω
```

Outputs, Eq. (4), the average temperature in each disc:

```text
yᵢ(t; μ) := (1/|Ωᵢ|) ∫_Ωᵢ θ(t, ξ; μ) dξ,      1 ≤ i ≤ 4
```

Parameter variants (Section 3, pp. 5-6):

- Four parameters: `μᵢ ∈ [10⁻⁶, 10²]`, i = 1, ..., 4. The lower bound is there because the model is singular when any μᵢ is zero.
- One parameter: `μ = μ̃ · [0.2, 0.4, 0.6, 0.8]ᵀ` with `μ̃ ∈ [10⁻⁶, 10²]`.
- No parameter: `μ̃ = √10 ≈ 3.1623`. The authors note that variation is strongest for μ in `[10⁻⁵, 10⁻¹]`, and that values between 1.25 and 5.0 make it almost a plain heat equation with near-uniform conductivity.

The paper does not fix T or the input u(t); its Figure 2 uses t = 1 after 100 implicit Euler steps. The authors discretize with linear finite elements on a gmsh mesh and assemble with FEniCS.

### Fit and caveats

It matches W2's description (2D transient heat on the unit square with parameterized conductivity) and comes with public reference matrices. Two points need care. The disc edges do not lie on a square grid, so a finite-difference solver would staircase them; the error-matching sweep would show the cost of that, or we would switch W2 to finite elements, which is a change to the baseline. And the full range `[10⁻⁶, 10²]` spans eight orders of magnitude, which is likely too wide for a parametric PINN; any narrower range is our choice and must be recorded as a change from the published benchmark.

A simpler W2 would be the same thermal block as W1 with a time derivative added. Haasdonk's SIAM chapter covers instationary problems, but we have not read it, so we do not give that form here.

## 4. Checked and not recommended as the main problem

### FNO Darcy flow (Li et al.)

Zongyi Li, Nikola Kovachki, Kamyar Azizzadenesheli, Burigede Liu, Kaushik Bhattacharya, Andrew Stuart, Anima Anandkumar, "Fourier Neural Operator for Parametric Partial Differential Equations", ICLR 2021 (the PDF header says "Published as a conference paper at ICLR 2021"). [arXiv:2010.08895](https://arxiv.org/abs/2010.08895). Section 5.2, Eq. (7), p. 7; Appendix A.3.2, p. 14:

```text
−∇ · (a(x)∇u(x)) = f(x)      x ∈ (0, 1)²
             u(x) = 0          x ∈ ∂(0, 1)²
```

"The coefficients a(x) are generated according to a ∼ μ where μ = ψ#N(0, (−Δ + 9I)⁻²) with zero Neumann boundary conditions on the Laplacian." ψ is 12 on the positive reals and 3 on the negative reals, and `f(x) = 1`. Reference solutions come from "a second-order finite difference scheme on a 421 × 421 grid" (A.3.2).

This is the most widely used test in neural-operator papers. It does not suit a parametric PINN, because each query is a whole random field a(x), not a few numbers. Using it would mean switching to a physics-informed operator, which the plan allows in principle but which is a different and larger method.

### PDEBench 2D Darcy flow (Takamoto et al.)

Makoto Takamoto, Timothy Praditia, Raphael Leiteritz, Dan MacKinlay, Francesco Alesiani, Dirk Pflüger, Mathias Niepert, "PDEBench: An Extensive Benchmark for Scientific Machine Learning", NeurIPS 2022 Datasets and Benchmarks. [arXiv:2210.07182](https://arxiv.org/abs/2210.07182). Appendix D.4, Eqs. (13) and (14), p. 20:

```text
−∇(a(x)∇u(x)) = f(x),      x ∈ (0, 1)²
          u(x) = 0,          x ∈ ∂(0, 1)²
```

The force term is a constant β with β ∈ {0.01, 0.1, 1.0, 10.0, 100.0} (Table 8), "changing the scale of the solution u(x)". Two reasons rule it out. PDEBench left out the PINN score for this task and says the setup "cannot be treated by PINNs", because it maps a coefficient field to a solution (footnote 6, p. 8). And with a(x) fixed, u is linear in β, so one classical solve answers every β query by rescaling. That would make the classical per-query cost almost zero, which fails the "real new solve" need in Section 1.

### PINNacle cases (Hao et al.)

[Our note on PINNacle](../../references/hao-2024-pinnacle.md) already records that its "parametric" sets are separate solves, not a parametric model. The steady variable-coefficient cases use coefficients we cannot reduce to a few parameters: Poisson2d-MS stores a piecewise-linear a(x) "in a file" on [−10, 10]² (App. B, Eqs. (45)-(46)), and Heat2d-VC chooses a(x) "similarly to Darcy flow but with an exponential GRF" (App. B, Eq. (47)). Its parametric Poisson2d-C varies only the domain scale L, and the paper says the true solution for each L is a linear rescaling of one solve (App. B.2). PINNacle stays useful as a source of PINN error levels and training settings, not as our main problem.

## 5. W3 is already from the literature

The current W3 (viscous Burgers' equation on (−1, 1) with `u(x, 0) = −sin(πx)` and zero boundary values) uses the setup of the Raissi et al. 2019 test case ([note](../../references/raissi-2019-pinn.md)). Raissi fixes the viscosity at 0.01/π; the viscosity range in our W3 is our own addition. It can stay. If a published viscosity set is wanted, PDEBench Table 7 uses `∂ₜu + ∂ₓ(u²/2) = ν/π ∂ₓₓu` on x ∈ (0, 1), t ∈ (0, 2], periodic boundaries and random initial states, with ν ∈ {0.001, 0.01, 0.1, 1.0} (App. D.3, Eqs. (11)-(12)). Its initial states differ from Raissi's, so the two cannot be mixed without saying so. This was read from the arXiv HTML text by a fetch agent and has not been checked on the PDF page.

## 6. Suggested change, if approved

| ID | Now | Proposed |
|---|---|---|
| W1 | `k = 1 + μ₁x + μ₂y`, Dirichlet on all edges, f = 1 (our own choice) | Thermal block, B₁ = B₂ = 2, p = 4, from Haasdonk slides 15-16 |
| W1b | `k = 1 + Σᵢ μᵢ φᵢ` with shapes still to choose | Thermal block, B₁ = B₂ = 3, p = 9 (tutorial exercise list) |
| W2 | Transient diffusion with parameterized k | Rave and Saak thermal block, one- or four-parameter variant, range to be fixed; or W1 with a time term if the SIAM chapter supports it |
| W3 | Raissi Burgers | No change |

If the owner approves, the research plan (Section 5 table and Section 8 checklist), the methodology workload table, and [model-equations.md](../model-equations.md) (Sections 2, 3, 5 and 6) need updating, and the two sources need paper notes in `references/` with evidence-table rows.

## 7. How the sources were read

| Source | What was read | Check |
|---|---|---|
| Haasdonk 2013 slides | Full PDF, text extracted; slides 15 and 16 also checked as images because the Greek letters were lost in extraction | Equations above match the rendered slides |
| Rave and Saak, arXiv v2 | Full PDF text | Sections 2 and 3 checked line by line |
| Li et al. 2021 (FNO) | Full PDF text | Section 5.2 and App. A.3.2 checked |
| Takamoto et al. (PDEBench) | Full PDF text for App. D.4 and footnote 6; HTML v7 for App. D.3 and Table 7 | Darcy checked on the PDF; Burgers from HTML only |
| Hao et al. 2024 (PINNacle) | Cached full text in `outputs/markdown-cache/` | Appendix B cases checked |
| Haasdonk 2017 SIAM chapter, Patera and Rozza 2006, Rozza, Huynh and Patera 2008 | Not read | Cited only as the sources the slides and Rave and Saak name |

The fetched PDFs were kept in the session scratch folder, not in `downloads/`. Adding them to `downloads/` with hashes is part of writing the paper notes.
