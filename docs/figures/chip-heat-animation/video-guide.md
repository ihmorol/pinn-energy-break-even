# The chip heat video: a full guide to every scene

This guide explains the video [chip-heat.mp4](chip-heat.mp4) from start to end. It is written for someone who has not seen the project before. Read it once from the top, then use the chapter tables while you watch. Each "Be ready to explain" box lists what a supervisor or reviewer may ask about, and the answer.

The video is 134 s long, 1920 × 1080, 30 frames per second. The copy in this folder is compressed to 22 MB. The first render (77 MB) stays in `outputs/chip-heat-animation/` on the machine that made it.

## 1. The video in one paragraph

A small stacked chip (1 mm × 1 mm × 0.55 mm) has ten heat sources inside it. The video turns the heat on, cuts the chip open to show where it is hottest, changes how strongly the top and bottom faces are cooled, compares the chip with the simpler 1D pilot chip, moves the heat sources to a new layout, and ends by showing what a physics-informed neural network (PINN) must learn. Every temperature in chapters 1 to 6 comes from the project's own finite-difference solver. Chapter 7 shows a short demo training run on a laptop. It is not a study result.

## 2. Why this video exists

The study asks one question: **after how many solves does a PINN's full training cost become worth it against a strong classical solver, in energy and in runtime?** The test problems are steady heat flow in stacked 3D chips, taken from the DeepOHeat papers. The video shows those test problems in a way a person can see. It does not show any energy or runtime result. Use it to explain *what* is being solved, not *who wins*.

The video covers two workloads from the [research plan](../../research-plan.md):

| Name | What it is | Parameters | Role in the study |
|---|---|---|---|
| **W0** | DeepOHeat (DAC 2023) chip: one uniform heat sheet at z = 0.25 to 0.30 mm, k = 0.1 W/(m·K), 0.625 mW in total. The temperature changes only with height, so it has an exact 1D answer. | h_top, h_bot | Pilot. Checks the solvers, timing and energy counters. Not a break-even result. |
| **W1** | DeepOHeat-v1 three-layer chip with ten heat sources (test map 27), 13 mW in total. A true 3D problem. | h_top, h_bot | The main Stage 1 problem. |

## 3. Background you need first

Read these once. Every chapter uses them.

**Temperature rise, ΔT (kelvin, K).** The video shows how much hotter each point is than the air around the chip: ΔT = T − T_ambient. The study measures error on ΔT, not on T, because ΔT is small next to the air temperature. A 1 K rise is the same as a 1 °C rise.

**Conductivity, k, in W/(m·K).** How easily heat moves through a material. The W1 bottom layer has k = 20, so heat moves through it 20 times more easily than through the other two layers (k = 1).

**Heat flux, q = −k∇T.** The flow of heat. It points from hot to cold, straight down the temperature slope. The moving streaks in the video follow q.

**Heat transfer coefficient, h, in W/(m²·K).** How strongly a face is cooled. A bigger h means a better cooler. Each face loses heat at the rate h × ΔT_face per square metre. This is the "Robin" boundary condition. The study lets h_top and h_bot each take any value from 333 to 1000 W/(m²·K). That range comes from DeepOHeat (DAC 2023). The four sides of the chip are insulated: no heat leaves through them.

**Steady state.** The temperature after it stops changing. The study solves only the steady problem. Chapter 2 shows the heat-on process to help the eye, but that time scale is not part of the study (see Section 6).

**Power.** The ten W1 sources give 0.5, 1 or 2 mW each, 13 mW in total. In steady state, exactly 13 mW must leave through the top and bottom faces. The video checks this.

**The classical solver.** The project code (`src/pinn_energy_break_even/classical.py`) splits the W1 chip into 100 × 100 × 55 small cells, each 0.01 mm wide. It writes one heat-balance equation per cell (second-order finite differences, a seven-point stencil) and solves them all with conjugate gradient (CG) and algebraic multigrid (AMG), to a relative tolerance of 1e-10.

**PINN and parametric PINN.** A PINN is a neural network trained from the equation alone, with no solved temperatures as training data. A *parametric* PINN also takes the parameters (here h_top and h_bot) as inputs. It is trained once, then answers any h pair in one fast pass. That one training cost is what the study wants to compare against many classical solves.

**Collocation points.** Random points inside the chip and on its faces where the network's answer is checked against the equation during training.

**Residual, r.** How badly the network breaks the equation at a point. Zero means the equation holds there. Training makes the residuals small.

**Colour map.** All heat colours use the "inferno" map: black and purple for small ΔT, then red and orange, then pale yellow for the largest ΔT. The colour bar is at the lower left.

## 4. Chapter by chapter

Times are in seconds from the start. "Real" means computed by the project solver or the exact W0 formula. "Illustrative" means made for the eye only.

### Chapter 1 · The chip (0 to 18 s)

| Time | What you see | What it means |
|---|---|---|
| 0 to 2 | A dark wireframe box fades in. The tag "1 · The chip" is at the top left. | The W1 chip, 1 mm × 1 mm × 0.55 mm. |
| 2 to 6 | Scale bars: "1 mm" along one edge, "0.55 mm" up the side. | Real sizes from DeepOHeat-v1. |
| 6 to 9 | The chip pulls apart into its layers. Small orange boxes appear between them. | An "exploded view" so you can see inside. |
| 9 to 14 | Labels: **top layer** k = 1 W/(m·K), **power layer** k = 1, **bottom layer** k = 20. **heat sources**, 13 mW in total, with tags 0.5 mW, 1 mW and 2 mW on three of them. | The layers from the bottom: 0 to 0.10 mm (k = 20), 0.10 to 0.15 mm (the power layer, where the sources sit), 0.15 to 0.55 mm (k = 1). The ten sources are flat boxes inside the power layer. |
| 11 to 15 | Two blue plates: **top cooling** h_top 333 to 1000 W/(m²·K), **bottom cooling** h_bot 333 to 1000 W/(m²·K). | The two cooled faces and the h range. The plates are drawn apart from the chip only for clarity. |
| 15 to 18 | The layers close back into one chip. | Ready for heat. |

> **Be ready to explain**
> - *Why are the sources drawn above the power layer slab in the exploded view?* They are lifted so you can see them. In the real chip they sit inside the 0.10 to 0.15 mm power layer.
> - *Why is the bottom layer k = 20?* It is the published DeepOHeat-v1 value. It acts like a good heat spreader. This one fact explains most of chapter 4.
> - *Where do the source boxes come from?* Test map 27 of the DeepOHeat-v1 data. The [W1 protocol proposal](../../w1-protocol-proposal.md) shows how the boxes rebuild that map.

### Chapter 2 · Heat turns on (18 to 34 s)

| Time | What you see | What it means |
|---|---|---|
| 18 to 20 | The sources glow. A colour bar appears at the lower left, ΔT from 0 to about 13.5 K. | Power is switched on. |
| 19 to 31 | Colour spreads out from the sources into the whole chip. White streaks appear and flow toward the plates. | Heat spreads and starts to leave through the faces. |
| 25 to 30 | Label: **heat flow**, "streaks follow q = −k∇T". | The streaks are real flux paths from the solver. |
| Top right | Chart **hottest ΔT**, marked "illustrative time". The curve climbs on a log time axis (1 ms to 10 s) and flattens at the dashed line "steady 12.1 K". | The peak rise grows to its steady value, 12.1 K, at the middle cooling h = 666.7 W/(m²·K) on both faces. |
| Top left | Chart **heat leaving the faces** (mW). Lines for top, bottom, and their sum (dashed). The sum climbs to the dashed "input 13 mW" line and the label reads "13.0 mW out". | Energy balance. In steady state, heat out equals heat in. The bottom line ends higher (7.2 mW) than the top (5.8 mW). |

> **Be ready to explain**
> - *Is the time axis real?* No. The project has no heat capacity, because the study is steady. To make this chapter, the agent used an assumed silicon-like value, 1.6 × 10⁶ J/(m³·K), and stepped the solver matrix in time (backward Euler). Only the end point, the steady field, is a study quantity. Say "illustrative time" every time.
> - *Why does more heat leave through the bottom when both faces have the same h?* The path down is short and easy: 0.10 mm of k = 20 material. The path up crosses 0.40 mm of k = 1 material, which resists heat 80 times more than the bottom layer does. So the bottom is the easier way out. See Section 5.
> - *What does "13.0 mW out" prove?* The solver keeps energy. Over all 72 W1 fields used in the video, heat out matched 13 mW to a relative error of 6.8 × 10⁻¹².

### Chapter 3 · Inside (34 to 47 s)

| Time | What you see | What it means |
|---|---|---|
| 35 to 40 | A cut plane sweeps across the chip. A label reads "section x = … mm". The cut face shows colour and thin contour lines. | A slice through the 3D field. The thin lines are isotherms (equal ΔT), drawn every 0.5 K. |
| 40 to 45 | The cut stops at x = 0.74 mm. A white ring marks **12.1 K, hottest point**. Two dashed vertical lines: **hot spot** and **cool spot**. | The hottest cell is at x = 0.745, y = 0.775, z = 0.135 mm. That is inside the power layer, where two sources (C5 and C9) overlap. |
| Top right | Chart **ΔT along z** at the centre h. Orange: the hot-spot column. Blue: the cool-spot column. Bands mark the power layer and the k = 20 layer. | How ΔT changes with height in two columns. |

Read the chart from bottom to top:

- **Bottom layer (z 0 to 0.10 mm):** both lines are almost vertical. ΔT hardly changes, because k = 20 makes heat move easily.
- **Power layer (0.10 to 0.15 mm):** the orange line jumps to its peak, about 12.1 K. This is where heat is made.
- **Top layer (0.15 to 0.55 mm):** both lines slope down steadily. Heat must push through 0.4 mm of k = 1 material, so ΔT drops by about 3 K on the way to the top face.

The **cool spot** is the column whose hottest cell is the coolest in the chip. It is at the chip corner (x = 0.995, y = 0.005 mm), far from the sources. Even there ΔT is over 8 K, because heat spreads sideways through the bottom layer.

> **Be ready to explain**
> - *Why is the bottom face warmer than the top face in the hot column?* The bottom layer is thin and highly conductive, so the bottom face stays close to the power-layer temperature. The thick top layer has a large temperature drop across it.
> - *Why the sharp kink at z = 0.10 mm?* k jumps from 20 to 1 there. The heat flux must stay the same across the interface, so the slope of ΔT must jump by 20 times. A smooth neural network finds such kinks hard. This is one reason W1 is a hard test for a PINN.
> - *Is the hottest point always in the same place?* Yes. For the four h corners and the centre, the hottest cell is at the same place. A second peak, at the C1, C4 and C7 overlap, reaches 11.84 K at the centre h.

### Chapter 4 · Cooling (47 to 78 s)

This is the longest chapter. It shows what the two parameters do.

| Time | What you see | What it means |
|---|---|---|
| 46 to 48 | The colour bar stretches from 0 to about 13.5 K to 0 to 21.9 K. A note reads "colour scale widened". | From here on every W1 frame uses one fixed scale, so colours can be compared across all h values. A colour before 46 s and the same colour after 48 s mean different ΔT. |
| 49 to 54 | Label **hot zone**, "shell at ΔT = 10.6 K". A glowing surface wraps the region hotter than 10.6 K. | A fixed level so you can watch the hot region grow and shrink. |
| 49 to 76 | The cooling changes. The plates glow and ripple more or less. The streaks shift between up and down. | h_top and h_bot follow a path around the h square. |
| Bottom right | The **h box**: h_top across, h_bot up. Four coloured corners with their peak ΔT: 21.9 K, 13.6 K, 11.3 K, 8.8 K. A white dot moves along the path, with live readouts h_top, h_bot and ΔT max. | The whole parameter space of W1. Each point in the square is one problem the PINN must answer. |
| Top right | **hottest ΔT along the h path**. Coloured dots under the axis mark the corners. A dashed line marks the 10.6 K hot zone. | Peak ΔT for all 53 solved states on the path. |
| Top left | **heat out of each face** (mW), top and bottom, with a "half" line at 6.5 mW. | How the 13 mW split changes. |
| At the plates | "top cooling 47% · 6.1 mW" and "bottom cooling 53% · 6.9 mW" (values change). | The live split. |

The path, and what you should see at each stop:

| Stop | h_top, h_bot (W/(m²·K)) | Peak ΔT | Top / bottom heat | What happens |
|---|---|---|---|---|
| Start | 667, 667 | 12.1 K | 5.8 / 7.2 mW (44% / 56%) | The middle case from chapters 2 and 3. |
| Corner 1 | 333, 333 | **21.9 K** (hottest) | 6.1 / 6.9 mW (47% / 53%) | Both faces weakly cooled. The whole chip is hotter than 10.6 K (the coolest cell is 18.1 K), so the hot-zone shell wraps everything. |
| Corner 2 | 1000, 333 | 13.6 K | 8.8 / 4.2 mW (68% / 32%) | Strong top cooling pulls most heat upward. |
| Corner 3 | 1000, 1000 | **8.8 K** (coolest) | 5.5 / 7.5 mW (42% / 58%) | Both faces strongly cooled. |
| Corner 4 | 333, 1000 | 11.3 K | 3.0 / 10.0 mW (23% / 77%) | Strong bottom cooling: three quarters of the heat goes down. |
| End | 667, 667 | 12.1 K | back to the start | |

> **Be ready to explain**
> - *Why is strong bottom cooling (11.3 K) better than strong top cooling (13.6 K)?* Better top cooling cannot remove the 0.4 mm of k = 1 material above the sources. That layer adds a fixed resistance on the top path. The bottom path has almost no such resistance, so a better bottom cooler helps more. Section 5 shows the arithmetic.
> - *Why does the peak change from 8.8 K to 21.9 K, about 2.5 times?* Cooling strength in the box changes by 3 times on each face. The peak follows the total resistance to the air, which is mostly the 1/h part.
> - *Why does this matter for the study?* A layout search or design study needs many such solves, one per h pair. A classical solver pays for every solve. A parametric PINN pays once for training, then answers each h pair fast. The break-even question is how many solves it takes before the PINN's one training cost is covered by its cheaper answers.
> - *Are the in-between frames solved?* The 53 states on the path are each a full steady solve. Between two solved states the video blends them linearly.

### Chapter 5 · W0 vs W1 (78 to 90 s)

| Time | What you see | What it means |
|---|---|---|
| 78 to 80 | A second chip slides in on the left. Labels: **W0**, "one heat sheet · k = 0.1", and **W1**, "three layers · ten sources". The colour bar is hidden. | The pilot chip next to the main chip. |
| 80 to 88 | W0 shows flat horizontal colour bands and a flat hot slab. W1 shows separate hot spots. | W0 heat depends only on height. W1 heat changes in all three directions. |
| Bottom | Two charts, each "own scale". **W0 · ΔT along z**: a tent shape with its peak in the heat sheet (0.25 to 0.30 mm), peak about 1.29 K. **W1 · ΔT along z at hot spot**: the same curve as in chapter 3. | The 1D and 3D shapes side by side. |

> **Be ready to explain**
> - *Why is the W0 curve a tent?* W0 has one conductivity everywhere and a heat sheet near the middle. With no source, steady 1D heat flow gives a straight line. Inside the sheet the curve bends. At equal h the tent is symmetric and half of the 0.625 mW leaves each face.
> - *Can I compare W0 and W1 colours?* No. Each chip uses its own colour scale. W0's peak (1.29 K) is drawn in the same colour as W1's centre peak (12.1 K). The charts say "own scale" for this reason.
> - *Why have W0 at all?* W0 has an exact answer, so it checks that the solver and the PINN code are right before the costly W1 runs. The classical solver matched the exact W0 answer to 1.38 × 10⁻³ on 55 cells and 1.38 × 10⁻⁵ on 550 cells. Ten times more cells gave 100 times less error, which is what a second-order method should give.

### Chapter 6 · New layout (90 to 102 s)

| Time | What you see | What it means |
|---|---|---|
| 90 to 95 | The camera looks from above. The ten sources slide apart into a spread-out grid. | A made-up new floorplan. |
| 95 to 98 | The spread layout holds. | |
| 98 to 101 | The sources slide back to the published layout. | |
| Top right | **hottest ΔT during the slide**, marked "illustrative layout". From "published" to "spread", the peak falls from 12.11 K to 11.69 K. | Spreading the sources apart lowers the peak by about 0.4 K. |

> **Be ready to explain**
> - *Is the new layout from a paper?* No. The positions are the agent's own choice. Each source keeps its published size and power. Each of the 13 states is a real steady solve, but the layouts are made up.
> - *Why show it?* It previews W1b (Stage 2), where the source positions are the parameters. A layout search needs about 1,000 solves, which is the many-query case where a trained model could cover its training cost.
> - *Why only 0.4 K less?* Most of the rise comes from the total 13 mW passing through the layers and the cooling faces. Moving the sources only changes how the heat crowds together.

### Chapter 7 · What the PINN learns (102 to 126 s)

| Time | What you see | What it means |
|---|---|---|
| 102 to 104 | W1 fades out. W0 returns, with an orange heat sheet. | The PINN part uses W0, because it has an exact answer to compare with. |
| 104 to 106 | White dots fill the chip. Label **collocation points**, "where the network is checked". | Where the equation is tested during training. |
| 104 to 110 | Panel **parametric PINN**: inputs z, h_top, h_bot; three hidden layers of 64 tanh units; one output θ. Notes: "h enters as p = k / h", "W1 adds x, y", "θ = ΔT (K)". | The network shape from the study recipe. For W1 the inputs also include x and y. |
| 106 to 108 | Three labels on the chip: **PDE r = κ θ″ + s** ("s: heat sheet source"), **top cooling r_top = θ + p_top θ′**, **bottom cooling r_bot = θ − p_bot θ′**. | The three residuals. κ is the scaled conductivity, s the scaled heat source, θ′ and θ″ the first and second derivatives in z, and p = k/h. |
| 109 onward | Bottom left: **loss = 1 · mean r² + 1000 · mean r_top² + 1000 · mean r_bot²**. | Training lowers this number. The face terms get a weight of 1000 so the network obeys the cooling conditions. |
| 110 to 122 | Four charts play a training run. A tag reads "demo run · this laptop · not a study result". A readout counts "Adam step …", then "L-BFGS step …". | A short run, replayed in about 12 s. |

The four training charts:

1. **θ(z) · exact vs network** (W0, h = 333, 667 and 1000 on both faces). Solid lines are exact. Dashed lines are the network. Yellow is h = 333 (hottest), orange 667, purple 1000. The dashed lines move onto the solid ones but never fully match.
2. **loss pieces · mean r²** (log axis). The PDE piece (orange) drops fast, then stays flat near 1e2 during Adam. It falls again after the switch to L-BFGS at step 800. The top and bottom pieces (blue) stay near 1e-3.
3. **validation error** (relative L2, worst of 8 test rows, log axis). It falls from about 1 toward the green dashed target line, 1e-2, but does not reach it. The best value is 0.025. The run ends at 0.054. It jumps around during L-BFGS.
4. **PDE residual |r| along z** (h 333 / 333). Two tall spikes at z = 0.25 and 0.30 mm, labelled "heat-sheet faces": about 68 and 61 K/mm², against about 1 K/mm² elsewhere.

> **Be ready to explain** (this chapter gets the most questions)
> - *Is this a study result?* No. It is a 177 s run on the laptop (800 Adam steps and 400 L-BFGS iterations, not the recipe's 2000 + 2000), seed 0, made only for the film. It is not in `experiments/`. Say this first.
> - *Why the spikes at the sheet faces?* Inside the heat sheet the source makes θ″ jump to a fixed negative value. Outside it θ″ is zero. A single smooth tanh network cannot make its second derivative jump, so it fails right at the two faces. That is the residual spike, and it keeps the PDE loss flat during Adam.
> - *What does the study do about it?* [PR #68](https://github.com/ihmorol/pinn-energy-break-even/pull/68) added `split_z_m`: one network for each part between set heights, split at the sheet faces. The W0 recipe check with the split runs on the pilot machine with records, as the [research plan](../../research-plan.md) says. The demo used one network on purpose.
> - *Does this mean PINNs fail?* No claim either way. In the recorded W0 pilot (2026-12-09), the classical solver met both accuracy targets and the PINN missed both. The split fix is being tested. The study allows any outcome, including "no break-even point".
> - *Why weight the face terms by 1000?* Without a big weight the network can satisfy the PDE inside and ignore the cooling at the faces, which gives a wrong temperature level. The weight comes from the config `w0-train-bc1000-points4000-width64.toml`.
> - *Why does validation error jump around in L-BFGS?* L-BFGS takes large steps on a fixed point set. The error can rise for a while before it falls. This is one reason the study keeps the best checkpoint by validation error.

### End (126 to 134 s)

The W1 chip returns with its heat field. The camera turns slowly, and the picture fades to black. No new information.

## 5. A hand check you can do on paper

This is our arithmetic, not a recorded run. It shows that the chapter 4 numbers make sense.

Treat the chip as two heat paths in parallel from the power layer to the air. Each path has a layer resistance (thickness ÷ k) and a face resistance (1 ÷ h), per square metre:

- Top path: R_top = 0.40 mm ÷ 1 + 1/h_top = 4 × 10⁻⁴ + 1/h_top (m²·K/W)
- Bottom path: R_bot = 0.10 mm ÷ 20 + 1/h_bot = 5 × 10⁻⁶ + 1/h_bot

The share of heat going up is R_bot ÷ (R_top + R_bot). The average rise of the power layer is the heat flux (13 mW over 1 mm², or 13,000 W/m²) times the two resistances in parallel.

| h_top, h_bot | Top share, hand check | Top share, solver | Average rise, hand check | Peak rise, solver |
|---|---|---|---|---|
| 333, 333 | 47% | 47% | 20.7 K | 21.9 K |
| 1000, 333 | 68% | 68% | 12.4 K | 13.6 K |
| 333, 1000 | 23% | 23% | 10.1 K | 11.3 K |
| 1000, 1000 | 42% | 42% | 7.6 K | 8.8 K |
| 667, 667 | 44% | 44% | 10.9 K | 12.1 K |

The shares match the solver to the percent. The peak is about 1.2 K above the average because heat crowds above the sources. If someone doubts the video, this table is a quick answer.

## 6. What is real and what is only for the eye

**Real (project solver or exact formula):**

- Every steady W1 field: the four h corners, the centre, the 53 states of the cooling path and the 13 states of the layout slide.
- The heat flux and the 600 flux paths per state. Each path starts inside a source and ends at the top or bottom face. No path is lost.
- Heat out of each face, the ΔT(z) columns, the hottest point, and every number in the chapter 2 to 6 charts.
- The W0 profile, from the exact formula `w0_exact`.

**Illustrative only (not study results):**

- **The heat-on time scale** in chapter 2 (assumed heat capacity).
- **The demo PINN run** in chapter 7 (short budget, one network, laptop).
- **The spread layout** in chapter 6 (positions chosen by the agent).
- **Streak speed.** The paths are real, but how fast the dots move is a display choice.
- **Plate glow.** The heat through a face changes by only a few percent across it, so the pattern on the plates is stretched 6 times to be visible. Ripples and drifting dots are decoration.
- **The colour scale change** at 46 to 48 s, and W0's own scale in chapter 5.
- Glass, metal look, glow, floor and the network drawing.

**Not shown at all:** energy, runtime, or any break-even result. None exist yet for W1.

## 7. Checks behind the video

From [checks.json](checks.json):

| Check | Result |
|---|---|
| W0 solver against the exact answer | Largest relative gap 1.38 × 10⁻³ on 55 z cells, 1.38 × 10⁻⁵ on 550 z cells |
| W1 energy balance, heat out against 13 mW in | Worst relative error 6.8 × 10⁻¹² over 72 fields |
| Hottest rise at the h corners | 21.93 K (333, 333), 13.60 K (1000, 333), 11.35 K (333, 1000), 8.80 K (1000, 1000) |
| Chart data | Each hot-spot column peak equals that state's hottest rise. At the end of chapter 2, heat out is 13.000 mW. |
| Demo PINN run | Best validation error 0.025, final 0.054, target 0.01, 177 s |

## 8. Things to watch out for when you present

1. **Say "illustrative" for chapters 2 (time axis), 6 (layout) and 7 (training run).** These are the three places a careful reviewer will push.
2. **Do not compare colours across the 46 to 48 s scale change, or between W0 and W1.** Read the numbers instead.
3. **The flux paths share is not the heat share.** The number of streaks going up versus down follows the heat split only roughly, because each path does not carry the same heat. Use the mW numbers.
4. **The "cool spot" is still hot** (over 8 K at the centre h). It is only the coolest column, not a cold one.
5. **At 125 to 126.6 s** the tag "7 · What the PINN learns" stays on screen for about a second while the W1 chip returns. This is only a timing detail of the fade.
6. **The repository copy is compressed** (H.264, CRF 27, 22 MB). Fine text in the charts is a little softer than in the 77 MB first render. Use the first render for a big screen if you have it.
7. **No one has reviewed the film at full speed for smoothness.** The checks used single frames and contact sheets. Watch it once before you present.
8. **The W1 protocol is approved by the owner with changes, but not yet by the supervisor** (research plan, 2026-12-12). The video shows the W1 setup as planned, not as final.

## 9. Words and symbols

| Say | Symbol | Meaning |
|---|---|---|
| delta T | ΔT | Temperature rise above the air, in K |
| theta | θ | The network output; for W0 it equals ΔT in K |
| theta prime, theta double prime | θ′, θ″ | First and second derivative of θ in height z |
| kappa | κ | Scaled conductivity in the network's equation |
| k | k | Conductivity, W/(m·K) |
| h top, h bottom | h_top, h_bot | Cooling strength of each face, W/(m²·K) |
| p | p = k/h | How h enters the network; a length in mm |
| q | q = −k∇T | Heat flux, W/m² |
| r | r, r_top, r_bot | Residuals: how badly the network breaks each equation |
| relative L2 error | | Size of the error divided by the size of the answer, over the test grid |
| Adam, L-BFGS | | Two training methods: Adam takes many small steps, L-BFGS fewer, smarter steps |
| CG with AMG | | Conjugate gradient with algebraic multigrid: a fast way to solve the solver's equations |

## 10. Files

- [chip-heat.mp4](chip-heat.mp4): the video.
- [narration-script.md](narration-script.md): a voice-over script timed to the chapters.
- [README.md](README.md): how the film and the live page were built, the data sources of each chart, and how to rebuild.
- [stills/](stills/): four frames from the film.
