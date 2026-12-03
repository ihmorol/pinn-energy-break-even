# Equation guide

**Project:** Reaching the energy and computational break-even point between PINNs, and classical solvers.

A plain-language guide to the two equations in this project. Written 2026-12-02 with AI assistance (Claude Code), from `docs/research-plan.md`, `docs/methodology.md`, `docs/model-equations.md`, and `docs/literature/` on `origin/main`. A team member still needs to check it. Nothing here is a measured result. Numbers in square brackets, like [1], point to the reference list at the end.

## 1. The big picture

- A modern chip is a stack of thin layers. Small parts inside it (the "components") make heat.
- Before building a chip, designers try many layouts and check how hot each one gets. One search can try 1,000 layouts [2].
- Each check means solving a heat equation. There are two ways to do it:
  - **Classical solver:** a standard number-crunching method. No training, but it must work hard for every layout.
  - **PINN (physics-informed neural network)** [3]: a neural network that learns the heat equation itself, with no example answers. Training is costly, but after that it answers almost instantly.
- **Our question:** after how many layouts does the PINN's training cost pay for itself? We count cost in electricity (joules) and in time (seconds), separately.

## 2. The chip, in words

Picture a tiny box, 1 mm × 1 mm wide and 0.55 mm tall, made of three slabs stacked on top of each other [2]:

| Slab | Height (mm) | How well it carries heat (k) |
|---|---|---|
| Top | 0.15 to 0.55 | 1 |
| Middle (heaters sit here) | 0.10 to 0.15 | 1 |
| Bottom | 0 to 0.10 | 20 (carries heat 20 times better) |

- Ten small heaters (components) sit in the middle slab. They make 0.5, 1, or 2 milliwatts each.
- Air or a heat sink cools the **top and bottom** faces.
- The **four side** faces are insulated: no heat gets out there.

We want the temperature at every point inside this box.

## 3. The words and symbols

### Things in the physics

| Symbol | Name | What it means in plain words |
|---|---|---|
| x, y, z | Position | Where you are in the chip. x and y go across, z goes up. In mm. |
| T | Temperature | How hot one point is, in kelvin (K). Room temperature is about 298 K. |
| T_amb | Ambient temperature | The air temperature around the chip: 298.15 K. |
| k | Thermal conductivity | How easily heat moves through a material. Like the width of a pipe: a wide pipe lets more water through. Unit W/(m·K). |
| q_V | Heat source | How much heat is made per unit of volume. Non-zero only inside the components. Unit W/m³. |
| h | Heat transfer coefficient | How strongly the air cools a face. A strong fan gives a large h. Range used: 333 to 1000 W/(m²·K). |
| n | Outward direction | The direction pointing straight out of a face. |

### Math words

| Symbol | Name | What it means in plain words |
|---|---|---|
| ∇T | Gradient | An arrow at each point that points "uphill" toward hotter places. Its length shows how steep the temperature change is. |
| −k ∇T | Heat flow (flux) | Heat flows downhill, from hot to cold (that is why there is a minus sign). It flows faster when the slope is steep or k is large. This is Fourier's law. |
| ∇ · ( ) | Divergence | Draw a tiny cube around a point and count the heat crossing its six faces. Divergence = heat going out minus heat coming in. Positive means something inside the cube is making heat. |
| ∂T/∂n | Normal derivative | How fast the temperature changes as you step straight out through a face. Zero means flat, so no heat crosses. |
| = 0 | Steady state | Things have settled. Temperatures no longer change with time. |

### Our rescaled symbols (to make numbers easier for the network)

| Symbol | Name | What it means in plain words |
|---|---|---|
| θ (theta) | Temperature rise | How much hotter a point is than the air, divided by a fixed number ΔT_ref so values sit near 1. θ = (T − T_amb) / ΔT_ref. |
| ΔT_ref | Reference rise | A fixed scale we pick in the pilot. Not an input. |
| κ (kappa) | Scaled conductivity | k divided by a fixed number k_ref. Same meaning as k. |
| s | Scaled source | q_V rescaled to match θ and mm. Same meaning as q_V. |
| p | Cooling length | p = k / h. A face's cooling written as a length in mm. Small p: strong cooling. Large p: weak cooling, nearly insulated. |

## 4. The heat equation

```text
∇ · (k ∇T) + q_V = 0
```

Source: [2], Eq. (2); the same idea with one material in [1], Eq. (2).

**Read it like this:** pick any tiny cube in the chip. The heat flowing out of it equals the heat made inside it. Nothing piles up.

How the pieces fit:
1. `k ∇T` says how heat moves between neighbouring points.
2. `∇ · (k ∇T)` counts net heat arriving at the cube (heat flows downhill, so this is "in minus out").
3. Adding `q_V` (heat made inside) must give zero: what arrives plus what is made = what leaves.

### Rules at the faces (boundary conditions) [1, Eqs. (4) and (5)]

```text
Top and bottom:  −k ∂T/∂n = h (T − T_amb)      heat leaving = cooling strength × (face temp − air temp)
Four sides:       ∂T/∂n = 0                     no heat crosses
```

Like a hot cup of tea in a breeze: the hotter the cup and the stronger the breeze, the faster it cools.

### Rules where two slabs meet (z = 0.10 mm)

- The temperature does not jump. Both sides of the line have the same temperature.
- The heat leaving the bottom slab equals the heat entering the slab above.

Because the bottom slab conducts 20 times better, the temperature slope must change suddenly at this line. We call this a **kink**.

### The same equation after rescaling (what the network learns)

```text
∇ · (κ ∇θ) + s = 0
Top and bottom:  θ ± p ∂θ/∂z = 0
Sides:           ∂θ/∂n = 0
```

The meaning is the same. Only the units change, so that:
- The real rise is only about 1 to 2 K above 298 K. If the network learned T directly, the 298 would hide its mistakes.
- The face rule becomes simple, with one number p per face.

## 5. The problems we solve

| ID | What changes per question | Why it is here | Stage |
|---|---|---|---|
| W0 | Top and bottom cooling (h_top, h_bot) on a simpler one-slab chip [1] | Test run. Temperature changes only with height, so an exact formula exists. Checks our code and energy meters. | 1 |
| W1 | Top and bottom cooling on the three-slab chip, heaters fixed [2] | **Main problem** | 1 |
| W1b | Positions of 2, 5, or 10 heaters | The real layout search [2] | 2 |
| W2 | Same as W1 but changing over time | Each classical answer costs more | 2 |
| W3 | A different equation (Burgers' equation) [3] | Optional contrast case | 2 |

## 6. What goes in and what comes out (W1)

| | PINN | Classical solver |
|---|---|---|
| Input | One point (x, y, z) and the two cooling values (p_top, p_bot) | The two cooling values |
| Output | θ at that point | θ at every point of a grid |
| One "query" | A new cooling pair, then θ on the whole output grid | Same |

Energy, time, and N* are not outputs of either solver. We measure them from outside.

## 7. How the answer behaves

- **Hot spots at the heaters.** The 2 mW heaters are the hottest points.
- **Twice the power, twice the rise.** Effects of separate heaters simply add.
- **More cooling, cooler everywhere.** Raising h lowers the temperature at every point.
- **A kink at z = 0.10 mm.** Easy for a grid method, hard for a smooth network.
- **Small rise.** About 1.1 to 1.8 K in W0 (team's own 1D check).
- **Changes slowly with cooling.** [1] says the two h values make "only slight differences". So W1 may be easy for the PINN, which is why W1b exists.

## 8. How each method solves it

### PINN

The network guesses θ. We check how badly the guess breaks each rule at many random points:

| Term | Name | Plain meaning |
|---|---|---|
| r | Residual | How much the guess breaks the heat equation at a point. Zero means the rule holds. |
| r_int, r_top, r_bot, r_side | Rule residuals | The same, for the slab-meeting line, top, bottom, and sides. |
| λ (lambda) | Weight | How much each rule counts in the total score. Tuned by us; the tuning cost is charged. |
| L | Loss | Total score: λ × (average of each residual squared), added up. Training lowers it. |

No example answers are used. Slopes like ∂θ/∂z come from automatic differentiation (the network computes its own slopes exactly). This loss follows [3] and [1]; weights and slab rules are our choices.

### Classical solver

- Cover the chip with a 3D grid of points.
- Replace each slope with "difference between neighbouring points ÷ distance" (**finite differences**).
- This gives one simple equation per grid point, all together written as `A θ = b`. A is a large table of numbers, mostly zeros (**sparse**).
- Where two slabs meet, k is averaged in the way two resistors in series combine (**harmonic average**).
- Solve it with the fastest of: a **direct solver** (exact elimination), or **CG with AMG** (improves a guess step by step; AMG speeds this up by also working on coarser grids). [2] uses a similar AMG-based reference.

### Accuracy check (both methods)

```text
error = size of (θ − θ_reference) / size of θ_reference
```

The overall percentage difference across the grid. Targets: 1e-2 (1%) and 1e-3 (0.1%), and 1e-4 if possible. Both must pass before any energy test. The reference is the exact formula (W0) or a much finer grid (W1).

## 9. The break-even equation

```text
E_P(N) = S_P + N · e_P        total cost of the PINN after N queries
E_C(N) = S_C + N · e_C        total cost of the classical solver after N queries

N* = (S_P − S_C) / (e_C − e_P)   the query count where both totals are equal
```

| Symbol | Plain meaning |
|---|---|
| N | How many layouts (queries) have been answered |
| S_P | PINN start-up cost: all training, tuning, and failed runs |
| S_C | Classical start-up cost (small; things it builds once and reuses) |
| e_P, e_C | Cost of answering one query |
| E(N) | Total cost so far |
| N* | The break-even point |

We run it twice: once with energy in joules, once with time in seconds.

**Picture:** two straight lines on a graph. The PINN line starts high (training) and climbs slowly. The classical line starts low and climbs fast. N* is where they cross.

**Counting failures:**

```text
S_P = T_tune + T_attempt / p_pass
```

T_tune is the cost of trying settings; T_attempt is one training run; p_pass is the share of runs that pass the accuracy check. If half fail, you pay for two runs on average. (p_pass is not the cooling length p.)

**Example with made-up numbers:** training 500 kJ; one PINN answer 0.01 kJ; one classical answer 0.5 kJ. N* = 500 / 0.49 ≈ 1,020 layouts, just more than one 1,000-step search.

**How it behaves:**
- If a PINN answer is not cheaper than a classical one, the lines never cross.
- Double the training cost, and N* doubles.
- If the two per-answer costs are close, N* becomes huge and very uncertain.
- Tighter accuracy usually pushes N* further out [4, 5].

**Five possible results:** no crossing; one method cheaper from the start; a crossing we measured; a crossing only by guessing far past our data; a crossing too uncertain to tell. Every one is a valid finding.

**Two extra tests using the same equation:**
- **Warm start:** the classical solver starts from the PINN's answer instead of from zero. Does that pay back sooner? [2] already does this.
- **Pilot predictor:** guess N* from a short, cheap test run, then compare the guess with the real measurement.

## 10. The inputs: what they mean and why we use them

| Problem | Network input | What each input is |
|---|---|---|
| W0 | (z, p_top, p_bot) | height in the chip; cooling length of the top and bottom face |
| W1 | (x, y, z, p_top, p_bot) | position in the chip; the same two cooling lengths |
| W1b | (x, y, z, c₁ … c_m) | position; the centre (x, y) of each moving part |

- **Why position is an input:** the network is a formula for temperature at any point. We can ask it at any (x, y, z), not only on a grid.
- **Why the cooling values are inputs:** this makes it **one** network for the whole family of chips (a "parametric" PINN). Without them we would retrain for every new cooling pair, and training could never pay back.
- **Why p and not h:** p = k/h is a length in mm, the same unit as the position. It appears directly in the face rule θ + p ∂θ/∂n = 0. Ranges: W0 p ∈ [0.1, 0.3] mm; W1 p_top ∈ [1, 3] mm, p_bot ∈ [20, 60] mm.
- **Scaling:** inside the model every input is mapped to [−1, 1], because networks train best on numbers of size about 1 [17]. Slopes are still taken in mm, so the physics does not change.
- **Not inputs:** the material values (k), the part powers and the chip size are fixed. Loss weights and training settings are fixed too.

## 11. The output

- One number per point: θ̂, the predicted temperature rise. In the W0 settings ΔT_ref = 1 K, so θ̂ is simply the rise in kelvin.
- **One query** = put a new cooling pair into a ready-made table of grid points, run one forward pass, and get θ̂ at all grid points (56 heights for W0). No slopes, no training.
- Energy, time and N* are never network outputs. We measure them from outside.

The network itself (W0 candidate settings, `configs/w0-train.toml`): 3 hidden layers of 32 units, tanh activation, float64 numbers. tanh is smooth, so second slopes like θ'' exist. With ReLU they would be zero almost everywhere and the heat equation could not be checked.

## 12. How the loss is calculated

Each training step:

1. **Pick points.** Random points in (position, cooling) space: for W0, 2,000 inside the chip, 200 on the top face and 200 on the bottom face. Each point has its own random p_top and p_bot. Adam takes fresh points every step; L-BFGS uses one fixed set (4,000 / 400 / 400).
2. **Ask the network** for θ̂ at every point.
3. **Get the slopes** θ̂′ and θ̂″ by automatic differentiation (exact slopes of the network, no grid).
4. **Compute each residual** (how much each rule is broken at that point):

| Residual | Rule it checks | Where | Formula |
|---|---|---|---|
| r | heat equation | inside | κ θ̂″ + s |
| r_top | top cooling | z = top | θ̂ + p_top ∂θ̂/∂z |
| r_bot | bottom cooling | z = 0 | θ̂ − p_bot ∂θ̂/∂z |
| r_side | insulated sides (W1) | four sides | ∂θ̂/∂n |
| r_int | slabs joined (W1, one network per slab) | z = 0.10 mm | jump in θ̂, and jump in κ ∂θ̂/∂z |

5. **Square, average, weight, add:**

```text
L = λ_r·mean(r²) + λ_top·mean(r_top²) + λ_bot·mean(r_bot²) [+ λ_side·mean(r_side²) + λ_int·mean(r_int²) for W1]
```

6. **Change the weights** of the network a little to make L smaller, and repeat.

Squaring stops positive and negative errors cancelling. Taking the mean makes the term independent of how many points we pick.

### The loss weights λ

- **Current values:** all λ = 1 (candidate settings in `configs/w0-train.toml`; DeepOHeat's own code also uses 1 [1]).
- **Why they matter:** the terms can be very different in size. If one term is much bigger, training mostly fixes that term and neglects the others [18].
- **How they will be set:** fixed values chosen in the pilot. Automatic weights based on gradient size [18] are a backup only. Every tuning run is charged to S_P.
- **What our demo shows (video 3):** with all λ = 1, the equation term stayed between about 10 and 150 while the face terms were about 0.03. The best validation error was 12.9%, so this run fails the 1% target. This is a teaching run, not a study result, but it says the pilot must look at the weights and at the sharp source edges.

## 13. Why exactly these residuals

- Each residual is one physics rule moved to one side, so it equals **zero when the rule holds**.
- **Together they pin down one answer.** The heat equation alone allows many curves (in W0 you can add any straight line a + b·z and it still holds). The two face rules remove that freedom. Remove one rule and the network can "pass" with a wrong answer.
- **Nothing extra:** each residual matches a rule in the published problem [1, 2] or a rule that follows from it (the slab-joining rules). No answer data is used.
- **Where it is hard:** the source s jumps from 0 to its full value at the heat-layer edges, so θ″ must jump there. A smooth network cannot jump, so r stays largest at those edges (visible in video 3).

## 14. Boundary conditions: how they enter

**In the PINN:**
- The cooling values enter **twice**: as network inputs p_top and p_bot, and inside the face residual of the same point. As p changes, the rule the network is checked against changes. That is how it learns how the answer depends on cooling.
- Face rules are **soft**: added to the loss, not built into the network, because they depend on p.
- Insulated sides (W1) may be **hard** instead: a fixed input transform makes the side slope zero automatically, so no side loss is needed [19]. The pilot chooses.

**In the classical solver:**
- A face cell loses heat to the air through two resistances in series: half a cell of chip, then the air film 1/h. This adds a positive number to that cell's row of A, so a new h changes A.
- Insulated sides need no work: a cell at a side simply has no neighbour there, so no heat crosses.

| Rule | Meaning in words | PINN | Classical |
|---|---|---|---|
| Cooled face | heat out = h × (face temp − air temp) | soft loss term with input p | extra term in that cell's row |
| Insulated side | no heat crosses | loss term or input transform | no neighbour, nothing to add |
| Slab joint | same temperature, same heat flow | loss terms (one network per slab) | harmonic average of k between cells |

## 15. The classical solvers: how and why

**How (the code in `src/pinn_energy_break_even/classical.py`):**

1. Cut the chip into small boxes (cells); W1 uses z cells of 0.01 mm, so five cells across the heat layer.
2. For each cell write one balance: heat from its 6 neighbours + heat made in the cell = 0. Heat between two cells = G × (temperature difference), with G from the two half-cells in series (the harmonic average).
3. All balances together: A θ = b. A has one row per cell and is mostly zeros. It is symmetric and positive definite, so CG works.
4. Solve with one of:

| Solver | How it works | Strength | Weakness |
|---|---|---|---|
| Direct (LU) | exact elimination, like solving equations by hand | exact, no tuning | memory grows fast in 3D |
| CG | improves a guess step by step; each step is one multiplication by A | little memory | plain CG needs many steps |
| CG + AMG | CG helped by coarse copies of the grid, so heat information crosses the chip fast | few steps | setup cost |
| CG + incomplete Cholesky | CG helped by a cheap rough factorization | middle ground | setup cost, tuning |

In video 2 (W1-style chip, 137,500 cells, h = 500) plain CG needed 1,656 steps and CG + AMG needed 16. Both stop at the same rule: residual below 1e-8 of b.

**Why:** a weak baseline makes the PINN look good for the wrong reason [7]. So we try all candidates and keep the cheapest grid, tolerance, and solver that just meet each accuracy target (error matching) [10].

**Reuse rules:** in W1 a new h changes the face rows of A, so a factorization must be redone (or an AMG set built once may be reused only as a helper, while CG still solves the new A exactly). In W1b only b changes, so the factorization or AMG setup is built once and counted in S_C.

## 16. What the model learns from its inputs

- **From z (and x, y):** the shape. Highest in the heat layer, falling towards the cooled faces, flat across the sides.
- **From p_top and p_bot:** the level and the tilt. Weaker cooling lifts the curve; uneven cooling moves the peak towards the weaker face, because more heat leaves through the stronger one.
- **From the rules, not from answers:** the network never sees a solution. It only learns which outputs break the rules less.
- **The whole family at once:** after training it holds the answer for every cooling pair in the box. The classical solver learns nothing: it solves one case at a time and starts again for the next.
- **Sizes to keep in mind:** in W0 the rise is only about 1.1 to 1.8 K. In our W1-style example the hottest point is about 8 K above the air with strong cooling and about 22 K with weak cooling, while the hot spots stand only about 2 K above the rest of the chip. Most of the temperature drop happens in the air film, because p is much larger than the chip height.

## 17. The videos

Each video is built from real computations with the project's own code: the exact W0 formula, our finite-volume solver, and our PINN. Script: `writings/scripts/make_guide_animations.py`. The W1-style chip uses the published layers and powers [2] with an example layout of the ten parts, not the frozen W1 layout. These are teaching demos, not study runs, and no energy was measured.

### Video 1: what the heat equation says (W0)

![Video 1](figures/equation-guide/1-heat-equation-w0.gif)

[MP4 version](figures/equation-guide/1-heat-equation-w0.mp4). Watch for:
- **Left:** the chip coloured by temperature rise; red arrows show how much heat leaves each face.
- **Middle:** the rise θ against height. The dashed lines continue the slope out of the chip and reach air temperature exactly p beyond the face: that is the face rule.
- **Right:** heat flow. It is flat wherever no heat is made (divergence = 0) and changes only inside the heat layer. That one picture is the heat equation.
- As cooling weakens, the whole curve rises; with uneven cooling, more heat leaves through the stronger face.

### Video 2: how the classical solver works (W1-style chip)

![Video 2](figures/equation-guide/2-classical-solver-w1.gif)

[MP4 version](figures/equation-guide/2-classical-solver-w1.mp4). Watch for:
- **Step 1:** the grid of cells and one cell with its neighbours; A is mostly zeros.
- **Steps 2 and 3:** plain CG slowly improves the guess; CG + AMG reaches the same answer in a few steps.
- **Step 4:** the answer, with hot spots on the 2 mW parts and the kink where the k = 20 slab meets the heat layer.
- **Step 5:** every new cooling pair needs a new solve. That repeated cost is e_C.

### Video 3: how the PINN learns (W0)

![Video 3](figures/equation-guide/3-pinn-training-w0.gif)

[MP4 version](figures/equation-guide/3-pinn-training-w0.mp4). Watch for:
- **Left:** the network's guesses (solid) against the exact answer (dashed) for three cooling pairs.
- **Middle:** where the heat equation is still broken; largest at the heat-layer edges.
- **Right:** each loss term and the validation error against the 1% and 0.1% targets.
- **End:** queries are one forward pass each. This run misses the 1% target, so under our rules it is a failed run whose cost still counts in S_P.

### Video 4: the supervisor overview, in 3D

[MP4 video](figures/equation-guide/4-supervisor-overview-3d.mp4) (65 s). It can also be played as a web page: open `figures/equation-guide/supervisor/index.html` in a browser.

A separate, dark-themed motion-graphics piece for presenting the problem. Built with Motion (animation timeline) and KaTeX (equations); the 3D surfaces are real CG + AMG solves; recorded with `writings/scripts/record_supervisor.mjs`. Its motion follows the LottieFiles motion-design skill: one calm "premium" style, eased entrances and exits, short staggers, and three layers of motion. Scenes:

1. The stacked chip, opening into its three slabs.
2. The heat equation, and the heat layer's temperature as a 3D surface.
3. The cooling changes; every new pair is a new solve.
4. Parts move as in a layout search; the same equation is solved again and again.
5. The two cost lines and the break-even point (illustrative shapes, not measured).
6. What the study will measure.

## 18. Likely supervisor questions

**Why this equation?** It comes from a real, current problem (3D chip design) with published equations and values [1, 2]. Our earlier 2D problem was our own invention.

**Why chips?** A layout search needs about 1,000 solves [2]. Papers [1] and [2] report big speedups but leave training out of them and measure no energy. A related chip-cooling PINN [6] reports break-even after about 108 designs, but by time only and without matched accuracy.

**Why steady state first?** It is the published case. The time-changing version needs material values the papers do not give.

**Why cooling (h) as the changing value in W1?** It is published with a range [1], and it keeps W1 small. W1b uses heater positions.

**Isn't W1 too easy for the PINN?** Maybe. Also, a new h changes the classical table A, so the solver cannot reuse its earlier work. In W1b only b changes, so reuse is allowed. We report both.

**Why θ instead of T?** The rise is only 1 to 2 K on top of 298 K. Errors on T would look tiny even for a wrong answer.

**How do you handle the kink?** We try one network for the whole chip, and one network per slab joined by extra rules. Both are tried in the pilot and both are charged.

**How do you know the reference is right?** W0 has an exact formula. For W1 we make the grid finer until the reference error is at least 10 times below the target.

**Why finite differences, not finite elements?** The chip is a box with flat slabs, so a regular grid fits exactly. [2] also uses a grid reference.

**Is the classical baseline strong enough?** It must be: one study found 60 of 76 papers claiming a neural win used a weak baseline [7]. We test several solvers and pick the cheapest one that just meets each target.

**Why a PINN, not a network trained on solver answers?** That kind of network needs classical solves to make its training data, which mixes the two costs. Physics-only training is what [1] and [2] use, and it is the open gap.

**Is the break-even formula ours?** No. It appears in [8], [7], [9], [10], and [11]. Our contribution is the measurement.

**Why measure energy and not just time?** A faster method can use more electricity. Runtime is not a reliable stand-in for energy [12].

**Why meters, not chip power ratings?** Estimates can be far off. One published carbon estimate was 88 times too high [13]. We use built-in counters (Intel RAPL for the CPU, NVIDIA NVML for the GPU) over one declared set of parts [14].

**Why count failed runs and tuning?** A real user pays for them too. PINN training often fails or varies [15].

**Why matched accuracy?** A fast wrong answer is not the same product as a slow right one. The winner can change with the target [4, 5, 16].

**Why straight lines?** Each query does the same kind of work. We check this. If cost per query drifts, we do not quote N*.

**What if the PINN never reaches 0.1%, or there is no break-even?** Both are results. They tell chip designers not to train for this case, and they test earlier speedup claims.

**Does it apply everywhere?** No. Only to our problems, value ranges, accuracy targets, machine, and software.

**Real-world value?** Chip-design tools run these solves many times per chip. We give tool makers a measured answer on whether a neural thermal model saves energy and time. We do not claim cooler layouts save energy in the finished chip.

## References

1. Z. Liu et al., "DeepOHeat: Operator Learning-based Ultra-fast Thermal Simulation in 3D-IC Design," DAC 2023. [arXiv:2302.12949](https://arxiv.org/abs/2302.12949)
2. X. Yu et al., "DeepOHeat-v1: Efficient Operator Learning for Fast and Trustworthy Thermal Simulation and Optimization in 3D-IC Design," 2025 preprint. [arXiv:2504.03955](https://arxiv.org/abs/2504.03955)
3. M. Raissi, P. Perdikaris, G. E. Karniadakis, "Physics-informed neural networks: A deep learning framework for solving forward and inverse problems involving nonlinear partial differential equations," Journal of Computational Physics, 2019.
4. Huang and Stuart, "Cost-Accuracy Trade-offs: Neural Operator vs Classical Numerical Solver," 2026 preprint, arXiv:2609.24021.
5. de Hoop, Huang, Qian, Stuart, "The Cost-Accuracy Trade-Off In Operator Learning With Neural Networks," 2022.
6. Li et al., "Parameterized Physics-Informed Neural Networks for Efficient Simulation of Embedded Microfluidic Chip Cooling," 2026 preprint, arXiv:2611.10666.
7. N. McGreivy, A. Hakim, "Weak baselines and reporting biases lead to overoptimism in machine learning for fluid-related partial differential equations," Nature Machine Intelligence, 2024.
8. Huang et al., "Classical, Machine Learning, and Hybrid Solvers for Partial Differential Equations: An Evidence-Weighted Review and Decision Framework," 2026 preprint, arXiv:2610.32911.
9. Winkler and Stoll, "No Free Lunch in Flow Surrogates under Time-Varying Boundary Conditions: A Two-Regime Study," 2026, arXiv:2607.23667.
10. Zhang et al., "Breakeven complexity: A new perspective on neural partial differential equation solvers," 2026, arXiv:2605.15399.
11. Shapovalov, "Selecting PINNs and neural operators for repeated engineering analysis," 2026 engrXiv preprint, DOI 10.31224/8628.
12. Wilson et al., "Performance-Carbon Trade-Offs across Architectural Biases in Shear Flow Forecasting," preprint, arXiv:2509.24517.
13. Patterson et al., "The Carbon Footprint of Machine Learning Training Will Plateau, Then Shrink," 2022.
14. Henderson et al., "Towards the Systematic Reporting of the Energy and Carbon Footprints of Machine Learning," JMLR, 2020.
15. Wang, Yu, Perdikaris, "When and why PINNs fail to train: A neural tangent kernel perspective," 2022.
16. Grossmann et al., "Can Physics-Informed Neural Networks beat the Finite Element Method?," IMA Journal of Applied Mathematics, 2024.
17. Wang et al., "An Expert's Guide to Training Physics-informed Neural Networks," 2023 preprint (see `references/wang-2023-expert-guide.md`).
18. S. Wang, Y. Teng, P. Perdikaris, "Understanding and mitigating gradient pathologies in physics-informed neural networks," SIAM Journal on Scientific Computing, 2021.
19. N. Sukumar, A. Srivastava, "Exact imposition of boundary conditions with distance functions in physics-informed deep neural networks," Computer Methods in Applied Mechanics and Engineering, 2022.

Several sources (2, 4, 6, 8, 10, 11, 12) are preprints, not peer-reviewed. Full notes with page locations are in `references/` and `docs/literature/` on `origin/main`.
