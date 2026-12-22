# Script: Reaching the energy and computational break-even point between PINNs, and classical solvers

Built from the draft on branch docs/revise-lncs-manuscript, 2026-12-22.

28 stations, 130 beats (one click each in the deck), about 18 min 07 s at 165 words a minute. Sources are files at commit `7e5f28c` of this repository. Lines marked `>` are highlighted.

This file is made from [content.json](content.json) by `build_script.py`. Edit the JSON, not this file.

## 01 · Start (starts 0:00)

**01.1**

- Narration: This is our Green Computing project. It asks one question. When does a trained neural network pay back the energy we spent on training it?
- Caption: When does a trained neural network pay back the energy spent on training it?
- On screen: Empty rail, then the title card pops in.
- Source: `docs/research-plan.md`

**01.2**

- Narration: The work is by Ikramul Hasan Moral, Samiur Rahman Omlan, Nahid Hassan and Md. Motaharul Islam.
- Caption: Ikramul Hasan Moral, Samiur Rahman Omlan, Nahid Hassan, Md. Motaharul Islam
- On screen: Four name chips appear.
- Source: `paper/lncs/main.tex`

**01.3**

- Narration: We have pilot results to show, and we walk through the real code. We do not have a break-even number yet, so you will not see one here.
- Caption: We have pilot results and real code. We do not have a break-even number yet.
- On screen: Tilted stamp: No break-even result yet.
- Source: `paper/lncs/sections/5-expected-results.tex`

## 02 · Why it matters (starts 0:26)

**02.1**

- Narration: A chip that runs hot gets slower and wears out sooner. In a stacked chip it is harder, because heat has to cross other layers before it can leave.
- Caption: Hot chips slow down and wear out. In a stacked chip, heat must cross other layers.
- On screen: Three layers stack up. Warm dots climb slowly to the top.
- Source: `paper/lncs/sections/1-introduction.tex`

**02.2**

- Narration: So designers simulate the temperature. Every cooling setting needs its own temperature map, and there are many settings to try.
- Caption: Every cooling setting needs its own temperature map.
- On screen: Three setting cards each give a small heat map.
- Source: `paper/lncs/sections/1-introduction.tex`

**02.3**

- Narration: Trained networks are offered as a faster way. But their speed is usually quoted after training. One published chip model took about two hours to train.
- Caption: Speed is usually quoted after training. One chip model took about 2 hours to train.
- On screen: A fast query dot, with a large faded training block behind it.
- Source: `paper/lncs/sections/1-introduction.tex`

**02.4**

- Narration: The electricity for that training, for the search before it, and for the runs that failed, is not often counted.
- Caption: Training, tuning and failed runs are not often counted.
- On screen: Three blocks land: training, tuning search, failed runs.
- Source: `paper/lncs/sections/0-abstract.tex`

**02.5**

- Narration: We collected fifty-nine papers in two searches. We found none that metered the energy of both a PINN and a classical solver.
- Caption: 59 papers in two searches. None metered energy for both methods.
- On screen: A wall of 59 small paper tiles, then an empty slot marked: both metered.
- Source: `docs/literature/gap-analysis.md`

**02.6**

- Narration: So that is our work. We measure both on one machine, at the same accuracy, with every training attempt counted.
- Caption: Our work: one machine, the same accuracy, every attempt counted
- On screen: The empty slot turns yellow with three short facts.
- Source: `docs/research-plan.md`

## 03 · The map (starts 1:18)

**03.1**

- Narration: Here is the whole study on one page. A query comes in. It is one new cooling setting for the chip.
- Caption: A query is one new cooling setting for the chip.
- On screen: All parts are faded. The query card turns solid.
- Source: `docs/methodology.md`

**03.2**

- Narration: One way to answer it is a classical solver. It works out each new case with a grid and a set of equations.
- Caption: A classical solver works out each new case.
- On screen: Classical card turns solid. A dot travels to it.
- Source: `docs/methodology.md`

**03.3**

- Narration: The other way is a neural network. We train it once, and then it answers each new case in one pass.
- Caption: A neural network is trained once. Then it answers in one pass.
- On screen: Network card turns solid. A dot travels to it.
- Source: `docs/methodology.md`

**03.4**

- Narration: Both must pass the same accuracy gate. A fast wrong answer does not count.
- Caption: Both must pass the same accuracy gate.
- On screen: Gate card turns solid. One coral dot is turned away.
- Source: `docs/methodology.md`

**03.5**

- Narration: Then we meter both methods, once in joules and once in seconds.
- Caption: Then we meter both, in joules and in seconds.
- On screen: Meter card turns solid.
- Source: `docs/methodology.md`

**03.6**

- Narration: Last, we look for the point where the two total costs meet. That point may not exist, and that would be a result too.
- Caption: Last, we look for the point where the total costs meet. It may not exist.
- On screen: Break-even card turns solid, with two small crossing lines.
- Source: `docs/research-plan.md`

## 04 · Words we use (starts 2:02)

**04.1**

- Narration: A PINN is a physics-informed neural network. It learns from the heat equation itself. It never sees a solved example in training.
- Caption: PINN: a network that learns from the heat equation, not from solved examples
- On screen: Equation chip flows into the network. Solved examples are crossed out.
- Source: `docs/model-equations.md`

**04.2**

- Narration: Setup cost is what you pay before the first answer. For the PINN, that is all of its training.
- Caption: Setup cost: what you pay before the first answer
- On screen: A tall orange block and a thin blue block grow.
- Source: `docs/methodology.md`

**04.3**

- Narration: Query cost is what you pay again for every answer.
- Caption: Query cost: what you pay again for every answer
- On screen: Equal small steps stack on both blocks.
- Source: `docs/methodology.md`

**04.4**

- Narration: The total is the setup cost, plus the number of queries times the query cost. That one line runs the whole study.
- Caption: Total = setup cost + number of queries × query cost
- On screen: The formula writes on a yellow card.
- Source: `docs/methodology.md`

## 05 · The chip (starts 2:30)

**05.1**

- Narration: Our main problem is called W1. The chip is one millimetre wide and has three layers. Ten heat sources sit in the middle one.
- Caption: W1: 1 mm wide, three layers, ten heat sources in the middle
- On screen: Three layers slide in. Ten sources pop up in the middle.
- Source: `configs/w1-problem.toml`

**05.2**

- Narration: Together the sources give thirteen milliwatts. The bottom layer moves heat twenty times more easily than the layers above.
- Caption: 13 mW in total. The bottom layer conducts 20 times better.
- On screen: Conductivity labels: 1, 1 and 20.
- Source: `paper/lncs/sections/3-methodology.tex`

**05.3**

- Narration: With middle cooling on both faces, the hottest point is about twelve kelvin above the room.
- Caption: With middle cooling, the hottest point is about 12 K above the room.
- On screen: Hot spot marked on the map: 12.1 K.
- Source: `paper/lncs/sections/3-methodology.tex`

**05.4**

- Narration: Cooling changes a lot. Weak cooling on both faces gives almost twenty-two kelvin. Strong cooling on both gives less than nine.
- Caption: Weak cooling on both faces: 21.9 K. Strong cooling on both: 8.8 K.
- On screen: Two bars grow to 21.9 K and 8.8 K.
- Source: `paper/lncs/sections/3-methodology.tex`

**05.5**

- Narration: So a query has two inputs, the cooling at the top and at the bottom. The answer is the temperature at more than half a million points.
- Caption: In: top and bottom cooling. Out: the temperature at 571,256 points.
- On screen: Two input chips, one output chip.
- Source: `paper/lncs/tables/config.tex`

**05.6**

- Narration: We also have a smaller pilot problem, W0. There the heat changes only with height, so we know the exact answer. We use it to test our tools.
- Caption: W0 is the pilot. Its exact answer is known, so we use it to test our tools.
- On screen: A small one-layer chip with a smooth curve. Stamp: Pilot.
- Source: `docs/model-equations.md`

## 06 · The equation (starts 3:22)

**06.1**

- Narration: The physics fits on one card. In any small piece of the chip, the heat made inside must flow out through its sides.
- Caption: In any small piece, the heat made inside must flow out.
- On screen: A cell with a heat dot inside and arrows leaving. The heat equation writes above.
- Source: `docs/model-equations.md`

**06.2**

- Narration: At the top and the bottom, cooling takes the heat away. A hotter face loses more, and h says how strong the cooling is.
- Caption: At a cooled face, a hotter surface loses more heat. h sets the strength.
- On screen: Cooling rule card appears by the top and bottom faces.
- Source: `docs/model-equations.md`

**06.3**

- Narration: Where two layers meet, the temperature stays joined, but its slope can change suddenly. Remember that bend. It causes trouble later.
- Caption: Where layers meet, the temperature is joined but its slope can bend suddenly.
- On screen: A curve with a sharp bend at the joint.
- Source: `docs/model-equations.md`

**06.4**

- Narration: We always work with the rise above the room, not the full temperature. A small error on top of two hundred and ninety-eight kelvin would look like nothing.
- Caption: We measure the rise above the room, so small errors cannot hide.
- On screen: A tall bar of 298 K beside a small rise of 12 K, which is enlarged.
- Source: `docs/model-equations.md`

## 07 · The method (starts 3:58)

**07.1**

- Narration: The steps always run in this order. First we fix the problem, and we split the cooling settings into groups with different jobs.
- Caption: Step 1: fix the problem and split the cooling settings.
- On screen: Six faded steps. Step 1 lights up.
- Source: `paper/lncs/sections/3-methodology.tex`

**07.2**

- Narration: Second, we test the classical solver against known answers. When the cells get half as big, the error must fall almost four times.
- Caption: Step 2: test the solver. Half the cell size, almost a quarter of the error.
- On screen: Step 2 lights up. Error bars shrink.
- Source: `paper/lncs/sections/3-methodology.tex`

**07.3**

- Narration: Third, we try many classical settings, and pick the cheapest one that is accurate enough. A slow classical solver would make the PINN look too good.
- Caption: Step 3: pick the cheapest classical setting that is accurate enough.
- On screen: Step 3 lights up.
- Source: `paper/lncs/sections/3-methodology.tex`

**07.4**

- Narration: Fourth, we tune and train the PINN, and we log every attempt, also the failed ones.
- Caption: Step 4: tune and train the PINN. Log every attempt.
- On screen: Step 4 lights up.
- Source: `paper/lncs/sections/3-methodology.tex`

**07.5**

- Narration: Fifth comes the gate. Both methods answer twenty settings that nobody used before.
- Caption: Step 5: the gate. Both answer 20 settings that were never used before.
- On screen: Step 5 lights up.
- Source: `paper/lncs/sections/3-methodology.tex`

**07.6**

- Narration: Sixth, and only if both pass, we meter them and compute the break-even point. If one fails, that failure and its cost are the result.
- Caption: Step 6: only if both pass, meter them and compute break-even.
- On screen: Step 6 lights up, with a coral side exit: a failure is a result.
- Source: `paper/lncs/sections/3-methodology.tex`

## 08 · The code (starts 4:47)

**08.1**

- Narration: Now the code. It is a small Python package with six modules, and each one has a single job.
- Caption: A small Python package: six modules, one job each
- On screen: Six file cards pop in, one by one.
- Source: `paper/lncs/sections/4-implementation.tex`

**08.2**

- Narration: A run starts from one settings file. One script reads it and does the work, with the energy meter running around it.
- Caption: One settings file, one script, one metered run
- On screen: Settings card, then script card. A dot travels between them.
- Source: `paper/lncs/sections/4-implementation.tex`

**08.3**

- Narration: Every run writes a record and adds its energy to a ledger. That happens if the run works, and also if it fails.
- Caption: Every run writes a record and a ledger row, also when it fails.
- On screen: Record and ledger cards appear. Dots travel to both.
- Source: `src/pinn_energy_break_even/measure.py`

**08.4**

- Narration: The scripts also guard the order. A trial will not start unless the solver check and the accuracy gate have both passed.
- Caption: A trial will not start until the solver check and the gate have passed.
- On screen: Two keys, solver check and gate, open the trial card.
- Source: `scripts/run_trials.py`

## 09 · problems.py (starts 5:19)

**09.1**

- Narration: The first file defines the chip and the cooling settings. This line takes the four corners of the range, weak or strong cooling on each face.
- Caption: Line 100: the four corners of the cooling range
- On screen: Four corner dots pop in on the square.
- Source: `src/pinn_energy_break_even/problems.py`

```text
> 100      corners = np.array(list(itertools.product(*h_box)))
  101      val = qmc.scale(qmc.Sobol(2, rng=par["seed_val"]).random(par["n_val"]), *h_box.T)
```

**09.2**

- Narration: Next come eight settings for validation. They come from a Sobol sequence, which spreads points evenly over the square. We use them to choose settings.
- Caption: Line 101: eight spread-out settings for validation
- On screen: Eight blue dots appear.
- Source: `src/pinn_energy_break_even/problems.py`

```text
  100      corners = np.array(list(itertools.product(*h_box)))
> 101      val = qmc.scale(qmc.Sobol(2, rng=par["seed_val"]).random(par["n_val"]), *h_box.T)
```

**09.3**

- Narration: For W1 we add four more, just inside the corners. In the pilot, the worst errors were at corners that validation never saw.
- Caption: Lines 108 to 110: W1 adds four settings just inside the corners.
- On screen: Four yellow dots appear near the corners.
- Source: `src/pinn_energy_break_even/problems.py`

```text
> 108          lo, hi = h_box[:, 0], h_box[:, 1]
> 109          inner = np.stack([lo + frac * (hi - lo), hi - frac * (hi - lo)], axis=1)
> 110          val = np.vstack([val, np.array(list(itertools.product(*inner)))])
  111      sobol = qmc.Sobol(2, rng=par["seed_heldout"]).random(par["n_heldout"] - len(corners))
  112      heldout = np.vstack([corners, qmc.scale(sobol, *h_box.T)])
  113      if np.any(np.all(val[:, None, :] == heldout[None, :, :], axis=2)):
  114          raise ValueError(f"problem {cfg['problem']['workload']}: a row appears in both val and heldout")
```

**09.4**

- Narration: The final test uses twenty other settings, the four exact corners and sixteen new points. We keep them away from every choice we make.
- Caption: Lines 111 and 112: 20 held-out settings for the final test
- On screen: Sixteen orange dots join the corners.
- Source: `src/pinn_energy_break_even/problems.py`

```text
  108          lo, hi = h_box[:, 0], h_box[:, 1]
  109          inner = np.stack([lo + frac * (hi - lo), hi - frac * (hi - lo)], axis=1)
  110          val = np.vstack([val, np.array(list(itertools.product(*inner)))])
> 111      sobol = qmc.Sobol(2, rng=par["seed_heldout"]).random(par["n_heldout"] - len(corners))
> 112      heldout = np.vstack([corners, qmc.scale(sobol, *h_box.T)])
  113      if np.any(np.all(val[:, None, :] == heldout[None, :, :], axis=2)):
  114          raise ValueError(f"problem {cfg['problem']['workload']}: a row appears in both val and heldout")
```

**09.5**

- Narration: And here is a safety check. If one setting appears in both groups, the program stops.
- Caption: Lines 113 and 114: a setting in both groups stops the program.
- On screen: Chip: No overlap allowed.
- Source: `src/pinn_energy_break_even/problems.py`

```text
  108          lo, hi = h_box[:, 0], h_box[:, 1]
  109          inner = np.stack([lo + frac * (hi - lo), hi - frac * (hi - lo)], axis=1)
  110          val = np.vstack([val, np.array(list(itertools.product(*inner)))])
  111      sobol = qmc.Sobol(2, rng=par["seed_heldout"]).random(par["n_heldout"] - len(corners))
  112      heldout = np.vstack([corners, qmc.scale(sobol, *h_box.T)])
> 113      if np.any(np.all(val[:, None, :] == heldout[None, :, :], axis=2)):
> 114          raise ValueError(f"problem {cfg['problem']['workload']}: a row appears in both val and heldout")
```

## 10 · classical.py: build (starts 6:03)

**10.1**

- Narration: The classical solver cuts the chip into small cells. This loop goes over the three directions and connects each cell to its neighbours.
- Caption: Line 42: go over three directions and connect neighbouring cells.
- On screen: Two neighbouring cells appear with a link.
- Source: `src/pinn_energy_break_even/classical.py`

```text
>  42      for axis in range(3):
   43          r_half, area = widths[axis] / (2 * k), volume / widths[axis]
   44          lo, hi = (slice(None),) * axis + (slice(None, -1),), (slice(None),) * axis + (slice(1, None),)
   45          # Series resistance of the two half cells: the harmonic face conductivity across a layer interface.
   46          g = (area[lo] / (r_half[lo] + r_half[hi])).ravel()
   47          i, j = index[lo].ravel(), index[hi].ravel()
   48          rows += [i, j, i, j]
   49          cols += [j, i, i, j]
   50          vals += [-g, -g, g, g]
```

**10.2**

- Narration: Heat has to cross half of one cell and half of the next. Each half resists the flow, and this line computes that resistance.
- Caption: Line 43: how much each half cell resists the heat
- On screen: The two inner halves are shaded.
- Source: `src/pinn_energy_break_even/classical.py`

```text
   42      for axis in range(3):
>  43          r_half, area = widths[axis] / (2 * k), volume / widths[axis]
   44          lo, hi = (slice(None),) * axis + (slice(None, -1),), (slice(None),) * axis + (slice(1, None),)
   45          # Series resistance of the two half cells: the harmonic face conductivity across a layer interface.
   46          g = (area[lo] / (r_half[lo] + r_half[hi])).ravel()
   47          i, j = index[lo].ravel(), index[hi].ravel()
   48          rows += [i, j, i, j]
   49          cols += [j, i, i, j]
   50          vals += [-g, -g, g, g]
```

**10.3**

- Narration: Then the two resistances are added, like two pipes in a row. This handles the jump between layers without any special case.
- Caption: Line 46: add the two resistances, like two pipes in a row.
- On screen: A dot crosses from one cell to the next.
- Source: `src/pinn_energy_break_even/classical.py`

```text
   42      for axis in range(3):
   43          r_half, area = widths[axis] / (2 * k), volume / widths[axis]
   44          lo, hi = (slice(None),) * axis + (slice(None, -1),), (slice(None),) * axis + (slice(1, None),)
   45          # Series resistance of the two half cells: the harmonic face conductivity across a layer interface.
>  46          g = (area[lo] / (r_half[lo] + r_half[hi])).ravel()
   47          i, j = index[lo].ravel(), index[hi].ravel()
   48          rows += [i, j, i, j]
   49          cols += [j, i, i, j]
   50          vals += [-g, -g, g, g]
```

**10.4**

- Narration: The links go into a big table of numbers, a matrix. It has one row per cell, and most of it is empty.
- Caption: Lines 48 to 50: the links fill a matrix with one row per cell.
- On screen: A small matrix fills along its diagonals.
- Source: `src/pinn_energy_break_even/classical.py`

```text
   42      for axis in range(3):
   43          r_half, area = widths[axis] / (2 * k), volume / widths[axis]
   44          lo, hi = (slice(None),) * axis + (slice(None, -1),), (slice(None),) * axis + (slice(1, None),)
   45          # Series resistance of the two half cells: the harmonic face conductivity across a layer interface.
   46          g = (area[lo] / (r_half[lo] + r_half[hi])).ravel()
   47          i, j = index[lo].ravel(), index[hi].ravel()
>  48          rows += [i, j, i, j]
>  49          cols += [j, i, i, j]
>  50          vals += [-g, -g, g, g]
```

**10.5**

- Narration: The cooling changes only the top and bottom cells. So for a new query we keep the rest and add only this part.
- Caption: Lines 66 and 67: a new query changes only the cooled cells.
- On screen: Only the first and last matrix cells turn yellow.
- Source: `src/pinn_energy_break_even/classical.py`

```text
   64      for (cells, area, r_half), h_face in zip(parts["robin"], h, strict=True):
   65          # The half cell and 1/h in series keep the matrix symmetric positive definite.
>  66          d[cells] += area / (r_half + 1 / h_face)
>  67      return (parts["A0"] + sparse.diags_array(d)).tocsr()
```

## 11 · classical.py: solve (starts 6:47)

**11.1**

- Narration: Now we solve all the equations together. The first way is called LU. It solves them directly in one go, which is very good for small problems.
- Caption: Line 100: LU solves everything directly. Good for small problems.
- On screen: Card: LU, direct.
- Source: `src/pinn_energy_break_even/classical.py`

```text
   99      if method == "lu":
> 100          x, iters = splu(A.tocsc()).solve(b), 0
  101      elif method in ("cg_amg", "cg_ilu"):
```

**11.2**

- Narration: The second way is conjugate gradients. It starts from a guess and improves it step by step, until what is left over is small enough.
- Caption: Line 109: CG starts from a guess and improves it step by step.
- On screen: Card: CG. Bars get shorter with every step.
- Source: `src/pinn_energy_break_even/classical.py`

```text
> 109          x, info = cg(A, b, x0, rtol=rtol, maxiter=maxiter, M=setup(A), callback=count)
  110          if info:
  111              raise RuntimeError(
```

**11.3**

- Narration: Multigrid helps it get there in fewer steps. It uses rougher copies of the grid. We can build this helper once, and reuse it for every query.
- Caption: Lines 92 and 93: a multigrid helper, built once and reused
- On screen: Three grids, fine to rough.
- Source: `src/pinn_energy_break_even/classical.py`

```text
   90      if method == "cg_amg" and cfg["amg_reuse"] == "fixed":
   91          # Valid reuse: CG still solves each query's own matrix to rtol; only the iteration count can change.
>  92          m = _amg(system(parts, parts["h_box"].mean(axis=1)), cfg)
>  93          return lambda A: m
```

**11.4**

- Narration: If the solver runs out of steps, the code raises an error. That setting then counts as failed, and nobody can miss it.
- Caption: Lines 110 and 111: out of steps means an error, not a silent bad answer.
- On screen: Coral chip: Failed setting, kept in the record.
- Source: `src/pinn_energy_break_even/classical.py`

```text
  109          x, info = cg(A, b, x0, rtol=rtol, maxiter=maxiter, M=setup(A), callback=count)
> 110          if info:
> 111              raise RuntimeError(
```

## 12 · pinn.py: the network (starts 7:25)

**12.1**

- Narration: Here is the network. This line sets its size. For W1 it takes five numbers in, has three hidden layers of sixty-four, and gives one number out.
- Caption: Line 68: five inputs, three hidden layers of 64, one output
- On screen: A small network draws: inputs, hidden layers, output.
- Source: `src/pinn_energy_break_even/pinn.py`

```text
>  68          sizes = [len(bounds)] + [cfg_pinn["width"]] * cfg_pinn["depth"] + [1]
   69          self.nets = torch.nn.ModuleList()
   70          for _ in range(len(sp["kappa"]) if sp["interface"] == "per_layer" else 1):
   71              layers = []
   72              for n_in, n_out in zip(sizes[:-1], sizes[1:]):
   73                  linear = torch.nn.Linear(n_in, n_out, dtype=bounds.dtype, device=bounds.device)
   74                  torch.nn.init.xavier_normal_(linear.weight, generator=gen)
   75                  torch.nn.init.zeros_(linear.bias)
   76                  layers += [linear, getattr(torch.nn, cfg_pinn["activation"])()]
   77              self.nets.append(torch.nn.Sequential(*layers[:-1]))
```

**12.2**

- Narration: These lines build each layer and give it a random but repeatable start. The curve between layers is a smooth one, because training needs its slopes.
- Caption: Lines 73 to 76: build each layer, with a repeatable random start.
- On screen: A smooth S-curve appears. Chip: Same seed, same start.
- Source: `src/pinn_energy_break_even/pinn.py`

```text
   68          sizes = [len(bounds)] + [cfg_pinn["width"]] * cfg_pinn["depth"] + [1]
   69          self.nets = torch.nn.ModuleList()
   70          for _ in range(len(sp["kappa"]) if sp["interface"] == "per_layer" else 1):
   71              layers = []
   72              for n_in, n_out in zip(sizes[:-1], sizes[1:]):
>  73                  linear = torch.nn.Linear(n_in, n_out, dtype=bounds.dtype, device=bounds.device)
>  74                  torch.nn.init.xavier_normal_(linear.weight, generator=gen)
>  75                  torch.nn.init.zeros_(linear.bias)
>  76                  layers += [linear, getattr(torch.nn, cfg_pinn["activation"])()]
   77              self.nets.append(torch.nn.Sequential(*layers[:-1]))
```

**12.3**

- Narration: The inputs have different sizes and units. So they are first mapped to the range from minus one to one, which makes training easier.
- Caption: Lines 86 and 87: map every input to the range from −1 to 1.
- On screen: Two uneven bars become equal.
- Source: `src/pinn_energy_break_even/pinn.py`

```text
>  86          unit = (X - self.lo) / (self.hi - self.lo)
>  87          Xn = 2 * unit - 1
```

**12.4**

- Narration: The model can also hold one small network for each layer of the chip. This loop sends each point to the network of its own layer.
- Caption: Lines 96 to 98: each point goes to the network of its own layer.
- On screen: Three small network cards, one per chip layer.
- Source: `src/pinn_energy_break_even/pinn.py`

```text
>  96          for index, net in enumerate(self.nets):
>  97              rows = layer == index
>  98              theta[rows] = net(Xn[rows])
```

## 13 · pinn.py: the physics (starts 8:04)

**13.1**

- Narration: This is the heart of a PINN. We take the network's answer and compute how it bends in space. The library finds these slopes exactly, by automatic differentiation.
- Caption: Lines 142 and 143: compute how the network's answer bends in space.
- On screen: A curve with its slope and bend marked.
- Source: `src/pinn_energy_break_even/pinn.py`

```text
> 142      X, _, g = grad(pts["interior"])
> 143      lap = sum(torch.autograd.grad(g[:, c].sum(), X, create_graph=True)[0][:, c] for c in range(zc + 1))
```

**13.2**

- Narration: Then we put that into the heat equation. The bend and the heat source should cancel out. What is left over is the error.
- Caption: Line 146: bend plus source should be zero. The rest is the error.
- On screen: Two bars should cancel. A coral leftover remains.
- Source: `src/pinn_energy_break_even/pinn.py`

```text
> 146      r = {"pde": kappa[_layer(X[:, zc], sp["layer_z_mm"])] * lap + source}
  147      _, theta, g = grad(pts["top"])
  148      r["top"] = theta + pts["top"][:, -2] * g[:, zc]
  149      _, theta, g = grad(pts["bottom"])
  150      r["bottom"] = theta - pts["bottom"][:, -1] * g[:, zc]
```

**13.3**

- Narration: These two lines check the cooling rules, one for the top face and one for the bottom.
- Caption: Lines 148 and 150: the cooling rules at the top and the bottom
- On screen: Top and bottom faces light up.
- Source: `src/pinn_energy_break_even/pinn.py`

```text
  146      r = {"pde": kappa[_layer(X[:, zc], sp["layer_z_mm"])] * lap + source}
  147      _, theta, g = grad(pts["top"])
> 148      r["top"] = theta + pts["top"][:, -2] * g[:, zc]
  149      _, theta, g = grad(pts["bottom"])
> 150      r["bottom"] = theta - pts["bottom"][:, -1] * g[:, zc]
```

**13.4**

- Narration: Where two layers meet, both networks must give the same temperature and the same heat flow. This line checks both.
- Caption: Line 157: at a joint, temperature and heat flow must agree.
- On screen: The joint between the layers lights up.
- Source: `src/pinn_energy_break_even/pinn.py`

```text
  155          _, theta_b, g_b = grad(pts["interface"], below)
  156          _, theta_a, g_a = grad(pts["interface"], below + 1)
> 157          r["interface"] = torch.cat([theta_b - theta_a, kappa[below] * g_b[:, zc] - kappa[below + 1] * g_a[:, zc]])
```

**13.5**

- Narration: All these errors are squared, weighted, and added into one number, the loss. Training makes that number smaller.
- Caption: Line 193: all errors add up to one number, the loss.
- On screen: Small bars add up to one loss bar.
- Source: `src/pinn_energy_break_even/pinn.py`

```text
> 193          loss = sum(cfg["weights"][key] * torch.mean(r**2) for key, r in residuals(model, pts, sp).items())
```

## 14 · pinn.py: training (starts 8:45)

**14.1**

- Narration: Training has two phases. The first one is called Adam. In every step it draws new random points and computes the loss there.
- Caption: Lines 207 to 212: every Adam step draws new random points.
- On screen: Random dots scatter on the chip.
- Source: `src/pinn_energy_break_even/pinn.py`

```text
> 207      for step in range(cfg["adam_steps"]):
…
  211          adam.zero_grad()
> 212          loss = loss_of(sample(sp, cfg["points"], uniform))
  213          loss.backward()
  214          entry = {"phase": "adam", "step": step, "loss": loss.item(), "grad_max": _grad_max(model)}
  215          if step % cfg["val_every"] == 0:
  216              entry["val_error"] = val_error()
```

**14.2**

- Narration: Going backward through the network shows how each weight changes the loss. Then every weight moves a little in the better direction.
- Caption: Lines 213 and 219: find the better direction, then take a small step.
- On screen: A dot rolls down a curve.
- Source: `src/pinn_energy_break_even/pinn.py`

```text
  211          adam.zero_grad()
  212          loss = loss_of(sample(sp, cfg["points"], uniform))
> 213          loss.backward()
  214          entry = {"phase": "adam", "step": step, "loss": loss.item(), "grad_max": _grad_max(model)}
  215          if step % cfg["val_every"] == 0:
  216              entry["val_error"] = val_error()
…
> 219          adam.step()
```

**14.3**

- Narration: From time to time, we check the real error on the validation settings. A small loss alone does not prove a good answer.
- Caption: Lines 215 and 216: check the real error from time to time.
- On screen: Chip: Loss is not the same as error.
- Source: `src/pinn_energy_break_even/pinn.py`

```text
  211          adam.zero_grad()
  212          loss = loss_of(sample(sp, cfg["points"], uniform))
  213          loss.backward()
  214          entry = {"phase": "adam", "step": step, "loss": loss.item(), "grad_max": _grad_max(model)}
> 215          if step % cfg["val_every"] == 0:
> 216              entry["val_error"] = val_error()
```

**14.4**

- Narration: The second phase is called L-BFGS. It works on one fixed set of points, and uses its earlier steps to plan better ones.
- Caption: Line 227: L-BFGS works on one fixed set of points.
- On screen: Two phase cards: Adam, then L-BFGS.
- Source: `src/pinn_energy_break_even/pinn.py`

```text
> 227      fixed = sample(sp, cfg["lbfgs_points"], lambda n: sobol.draw(n, dtype=bounds.dtype).to(bounds.device))
```

**14.5**

- Narration: In this phase we keep the version with the lowest validation error, not the one with the lowest loss.
- Caption: Lines 242 and 243: keep the version with the lowest validation error.
- On screen: Yellow chip: Best version kept.
- Source: `src/pinn_energy_break_even/pinn.py`

```text
> 242          if entry["val_error"] < best_error:
> 243              best_error, best_state = entry["val_error"], copy.deepcopy(model.state_dict())
```

## 15 · evaluate.py (starts 9:27)

**15.1**

- Narration: This short file is the judge, and both methods use the same one. It takes the distance from the reference, as a fraction of the reference.
- Caption: Line 16: the distance from the reference, as a fraction of it
- On screen: Two curves with the gap between them shaded.
- Source: `src/pinn_energy_break_even/evaluate.py`

```text
   13      norm = np.linalg.norm(ref)
   14      if norm == 0:
   15          raise ValueError("reference has zero norm")
>  16      return float(np.linalg.norm(rise - ref) / norm)
```

**15.2**

- Narration: It does this for every cooling setting in the group, one by one.
- Caption: Line 21: one error for every cooling setting
- On screen: Twenty dots line up.
- Source: `src/pinn_energy_break_even/evaluate.py`

```text
   19  def errors(predict, params, refs):
   20      """Relative L2 error per parameter row, shape (n,); predict maps one row of params (n, 2) to the rise on G (M,)."""
>  21      return np.array([rel_l2(predict(p), ref) for p, ref in zip(params, refs, strict=True)])
```

**15.3**

- Narration: Then it takes the worst error, not the average. One bad setting out of twenty, and the method fails.
- Caption: Line 35: take the worst error, not the average.
- On screen: One dot turns coral above the line.
- Source: `src/pinn_energy_break_even/evaluate.py`

```text
   34      if rule == "worst":
>  35          summary = np.max(errors)
```

**15.4**

- Narration: That worst error must be at or below the target. We have two targets, one percent and a tenth of a percent.
- Caption: Line 42: compare with the target, 1% or 0.1%
- On screen: Two target chips: 1% and 0.1%.
- Source: `src/pinn_energy_break_even/evaluate.py`

```text
>  42      return bool(summary <= target)
```

## 16 · measure.py (starts 9:58)

**16.1**

- Narration: Now the energy. The machine has counters that add up joules, like the meter in a house. We note the time and the readings before the work starts.
- Caption: Lines 216 to 220: note the time and the counters before the work.
- On screen: Two counters appear: processor and graphics card.
- Source: `src/pinn_energy_break_even/measure.py`

```text
  215              _sync_gpu()
> 216              self._start_s = time.perf_counter()
> 217              self._last_uj = {name: _read_uj(name, zone) for name, zone in self.c["zones"].items()}
…
> 220                  self._start_mj = self._nvml.nvmlDeviceGetTotalEnergyConsumption(self._handle)
```

**16.2**

- Narration: At the end we first wait for the graphics card to finish. Only then do we read the clock and the counters again.
- Caption: Lines 232 to 234: wait for the graphics card, then read again.
- On screen: A work bar fills between a start and an end mark.
- Source: `src/pinn_energy_break_even/measure.py`

```text
> 232              _sync_gpu()
> 233              end_s = time.perf_counter()
> 234              energy_j = self.read()
```

**16.3**

- Narration: The energy is the difference between the two readings. If a counter runs backwards, the run stops with an error.
- Caption: Lines 252 to 254: energy is the difference. A backward step is an error.
- On screen: End reading minus start reading equals joules.
- Source: `src/pinn_energy_break_even/measure.py`

```text
  250                  value = _read_uj(name, zone)
  251                  last = self._last_uj[name]
> 252                  if value < last and zone["range_uj"] is None:
> 253                      raise ValueError(f"counter {name} went back by {last - value} uJ")
> 254                  self._total_uj[name] += value - last if value >= last else zone["range_uj"] - last + value
```

## 17 · run_trials.py (starts 10:25)

**17.1**

- Narration: One query is too short to measure. So a trial runs many of them in one block, with the meter around the whole block.
- Caption: Lines 133 and 134: meter a whole block of queries.
- On screen: Tiny queries fill one long block.
- Source: `scripts/run_trials.py`

```text
  130              lead_end = time.perf_counter() + t["rise_discard_s"]
  131              while time.perf_counter() < lead_end:
  132                  query(heldout[order[0]])
> 133              with measure.Meter(counters) as meter:
> 134                  iterations = [query(heldout[i]) for i in order]
  135              return {"order": order.tolist(), "gap_s": gap_s, "iterations": iterations, **meter.result()}
```

**17.2**

- Narration: The first block is only a warm-up, and we do not count it. Then we divide the energy of each block by its number of queries.
- Caption: Lines 145 to 147: skip the warm-up, then divide by the number of queries.
- On screen: The first block fades. The others turn blue.
- Source: `scripts/run_trials.py`

```text
> 145          warmup, *blocks = [block(*plan) for plan in plans]
  146          for b in blocks:
> 147              b["per_query"] = {"energy_j": {n: e / k for n, e in b["energy_j"].items()}, "elapsed_s": b["elapsed_s"] / k}
```

**17.3**

- Narration: Both methods get the same boundary, the processor plus the graphics card, even when one of them is idle.
- Caption: The same boundary for both: processor plus graphics card
- On screen: A dashed boundary draws around both parts.
- Source: `paper/lncs/sections/3-methodology.tex`

**17.4**

- Narration: There are limits. Memory is not covered, the reading on our AMD processor comes from a model, and we have no wall meter yet to check it.
- Caption: Limits: no memory counter, a modeled CPU reading, no wall meter yet
- On screen: Three coral chips for the three limits.
- Source: `paper/lncs/sections/6-conclusion.tex`

## 18 · Break-even (starts 11:02)

**18.1**

- Narration: Now the main idea, with a small example. These numbers are made up.
- Caption: A small example. These numbers are made up.
- On screen: Empty axes. Stamp: Made-up numbers.
- Source: made-up example

**18.2**

- Narration: Say the classical solver has no setup cost, and each query takes five joules. Its line starts at zero and climbs.
- Caption: Classical solver: no setup, 5 joules per query
- On screen: The blue line draws.
- Source: made-up example

**18.3**

- Narration: Say the PINN takes twelve hundred joules to train, and then three joules per query. Its line starts high, but climbs more slowly.
- Caption: PINN: 1,200 joules to train, 3 joules per query
- On screen: The orange line draws.
- Source: made-up example

**18.4**

- Narration: Each query saves two joules. Twelve hundred divided by two is six hundred. So the lines meet at six hundred queries. That is the break-even point.
- Caption: 1,200 ÷ 2 = 600. The lines meet at 600 queries.
- On screen: A yellow dot marks 600.
- Source: made-up example

**18.5**

- Narration: But if the PINN costs more per query, the lines never meet. Then no number of queries can pay back the training.
- Caption: If the PINN costs more per query, the lines never meet.
- On screen: A dashed coral line moves away from the blue one.
- Source: made-up example

**18.6**

- Narration: This formula is not ours. Earlier papers already use it. Our part is to measure it in energy, with all the training counted.
- Caption: The formula is not new. Our part is to measure it in energy.
- On screen: Two chips: earlier work, our part.
- Source: `docs/literature/gap-analysis.md`

## 19 · crossover.py (starts 11:51)

**19.1**

- Narration: This is the same step in code. The extra setup cost is divided by the saving per query.
- Caption: Lines 19 and 20: extra setup cost ÷ saving per query
- On screen: Formula card: 1,200 ÷ 2 = 600.
- Source: `src/pinn_energy_break_even/crossover.py`

```text
>  19      gap = np.asarray(e_c - e_p, dtype=float)
>  20      return np.divide(s_p - s_c, gap, out=np.full(gap.shape, np.inf), where=gap > 0)
```

**19.2**

- Narration: When there is no saving, the function returns None. So the code never makes up a crossing.
- Caption: Line 27: no saving means no crossing, so the answer is None.
- On screen: Coral chip: None.
- Source: `src/pinn_energy_break_even/crossover.py`

```text
>  27      return None if np.isinf(n) else float(n)
```

**19.3**

- Narration: Setup includes failure. It is the tuning cost, plus the cost of one attempt, divided by the fraction of attempts that pass. If half of them pass, each success costs two attempts.
- Caption: Line 35: tuning + one attempt ÷ the fraction that passes
- On screen: A tray with tuning, a failed attempt and a passing one.
- Source: `src/pinn_energy_break_even/crossover.py`

```text
>  35      return t_tune + t_attempt / p_pass
```

**19.4**

- Narration: Measurements vary, so one number is not enough. The code redraws the data almost ten thousand times, and reports a range that holds ninety-five percent of the answers.
- Caption: Lines 48 to 53: redraw the data 9,999 times and report a range.
- On screen: A row of dots with a bracket: 95%.
- Source: `src/pinn_energy_break_even/crossover.py`

```text
   47      with np.errstate(invalid="ignore"):
>  48          res = stats.bootstrap(
   49              data,
   50              lambda *x, axis: _crossing(*(a.mean(axis) for a in x)),
>  51              n_resamples=n_resamples,
>  52              confidence_level=confidence,
>  53              method="percentile",
```

**19.5**

- Narration: Last, it gives the result a plain label, such as no crossing, a crossing we measured, or one that is too uncertain to call.
- Caption: Lines 64 to 71: give the result a plain label.
- On screen: Three label chips.
- Source: `src/pinn_energy_break_even/crossover.py`

```text
   64      if n_point is None:
   65          # A finite lower end means more than a tail of resamples cross, so a crossing is not ruled out.
>  66          return "no_crossing" if lo is None else "indistinguishable"
   67      if frac_none > (1 - confidence) / 2 or hi is None:
>  68          return "indistinguishable"
   69      if hi <= 0:
>  70          return "cheaper_from_start"
>  71      return "crossing_measured" if hi <= n_measured_max else "crossing_extrapolated"
```

## 20 · Pilot: classical (starts 12:36)

**20.1**

- Narration: Now the pilot, W0. These numbers are measured. The classical solver passed both targets.
- Caption: W0 pilot, measured: the classical solver passed both targets.
- On screen: Stamp: Measured. Two blue checks.
- Source: `paper/lncs/tables/w0-pilot.tex`

**20.2**

- Narration: Its worst errors were zero point one six percent and zero point zero four percent. Both are far below the targets.
- Caption: Worst errors: 0.16% for the 1% target, 0.04% for the 0.1% target
- On screen: Two short bars below their target lines.
- Source: `paper/lncs/tables/w0-pilot.tex`

**20.3**

- Narration: One query took about zero point four milliseconds and seventeen millijoules, for the processor and the graphics card together.
- Caption: One query: about 0.4 ms and 17 mJ
- On screen: Two number cards.
- Source: `paper/lncs/tables/w0-pilot.tex`

**20.4**

- Narration: Most of that is power the machine draws anyway when it is idle. On such a small problem, the solver hardly adds any.
- Caption: Most of that is idle power. The solver hardly adds any.
- On screen: A bar: large idle part, thin extra part.
- Source: `paper/lncs/sections/5-expected-results.tex`

## 21 · Pilot: PINN (starts 13:05)

**21.1**

- Narration: The PINN missed both targets. We tried thirteen recipes, then two more seeds of the best one.
- Caption: The PINN missed both targets, after 15 training runs.
- On screen: Fifteen blocks light up. Two coral crosses.
- Source: `paper/lncs/sections/5-expected-results.tex`

**21.2**

- Narration: On twelve of the twenty test settings, it met the one percent target. But its worst error was four point eight percent.
- Caption: 12 of 20 settings met the 1% target. The worst error was 4.8%.
- On screen: Twelve blue dots, eight coral dots.
- Source: `paper/lncs/sections/5-expected-results.tex`

**21.3**

- Narration: The fifteen runs used almost eighty-five kilojoules. We keep that cost, although the PINN failed.
- Caption: 15 runs used 84.8 kJ. We keep that cost.
- On screen: Number card: 84.8 kJ.
- Source: `paper/lncs/tables/w0-pilot.tex`

**21.4**

- Narration: Why did it miss? The heat layer starts and stops suddenly. At those two edges, the bend of the temperature curve jumps.
- Caption: The heat layer starts and stops suddenly, so the bend of the curve jumps.
- On screen: A step shape with two marked edges.
- Source: `paper/lncs/sections/5-expected-results.tex`

**21.5**

- Narration: One smooth network cannot jump. It leaves a large error at the edges, and that error drowns out the cooling rules.
- Caption: One smooth network cannot jump. Its edge error drowns out the cooling rules.
- On screen: A smooth orange line misses both steps.
- Source: `paper/lncs/sections/5-expected-results.tex`

**21.6**

- Narration: Longer training did not help. The loss went down, but the real error went up.
- Caption: Longer training lowered the loss, but the real error went up.
- On screen: Two arrows: loss down, error up.
- Source: `paper/lncs/sections/5-expected-results.tex`

## 22 · The fix (starts 13:49)

**22.1**

- Narration: So we tried a simple idea. Cut the network at the two edges, and use one small network for each part.
- Caption: The idea: cut the network at the two edges.
- On screen: One network card splits into three.
- Source: `paper/lncs/sections/5-expected-results.tex`

**22.2**

- Narration: Rules at each cut keep the temperature and the heat flow joined. Now the bend is free to jump.
- Caption: Rules at each cut join the temperature and the heat flow.
- On screen: Join chips land on both cuts.
- Source: `docs/model-equations.md`

**22.3**

- Narration: It helped a lot. With the same settings and seed, the validation error fell from one point three five percent to zero point one three.
- Caption: Same settings and seed: validation error fell from 1.35% to 0.13%.
- On screen: Two bars: 1.35% and 0.13%.
- Source: `paper/lncs/sections/5-expected-results.tex`

**22.4**

- Narration: On the test settings, the worst error was zero point three six percent. That passes one percent, but still misses a tenth of a percent.
- Caption: Worst test error 0.36%: passes 1%, misses 0.1%
- On screen: A blue check and a coral cross.
- Source: `paper/lncs/sections/5-expected-results.tex`

**22.5**

- Narration: This is a later check with one seed. The official pilot result stays a miss, because we fixed the rules before we ran it.
- Caption: A later check, one seed. The official pilot result stays a miss.
- On screen: Stamp: Later check.
- Source: `paper/lncs/sections/5-expected-results.tex`

## 23 · What it tells us (starts 14:32)

**23.1**

- Narration: The pilot has no break-even point, because the PINN failed the gate. But the records can still answer a simpler question.
- Caption: No break-even here, but the records answer a simpler question.
- On screen: Question card.
- Source: `paper/lncs/sections/5-expected-results.tex`

**23.2**

- Narration: Imagine that a PINN with this training cost had passed, and that its queries were free. How many queries would repay the training?
- Caption: Imagine it had passed and its queries were free. When is training repaid?
- On screen: Two cards: training 84.8 kJ, classical query 16.6 mJ.
- Source: `paper/lncs/sections/5-expected-results.tex`

**23.3**

- Narration: Divide the training energy by the cost of one classical query. The answer is about five point one million queries.
- Caption: 84.8 kJ ÷ 16.6 mJ ≈ 5.1 million queries
- On screen: Large number: 5.1 million.
- Source: `paper/lncs/sections/5-expected-results.tex`

**23.4**

- Narration: If we counted only the run we sent to the gate, we would get zero point three three million. Leaving out the search makes the answer fifteen times too small.
- Caption: Count only the run sent to the gate: 0.33 million. That is 15 times too small.
- On screen: Two bars: 5.1 and 0.33 million.
- Source: `paper/lncs/sections/5-expected-results.tex`

**23.5**

- Narration: This is a lower limit, not a break-even point. And W0 is a very cheap problem. On W1, one classical query costs far more.
- Caption: This is a lower limit for a very cheap problem, not a break-even point.
- On screen: Stamp: Lower limit only.
- Source: `paper/lncs/sections/5-expected-results.tex`

## 24 · First W1 checks (starts 15:16)

**24.1**

- Narration: For W1 we have only made preparation runs. They tell us what the real runs may cost.
- Caption: W1 has only preparation runs so far.
- On screen: Stamp: Estimates, not results.
- Source: `paper/lncs/sections/5-expected-results.tex`

**24.2**

- Narration: The first sweep tried forty classical settings. The cheapest one for the stricter target took about seventy-nine milliseconds per query.
- Caption: 40 classical settings tried. The cheapest for 0.1% took about 79 ms.
- On screen: Forty tiles, one turns yellow.
- Source: `paper/lncs/sections/5-expected-results.tex`

**24.3**

- Narration: But about seventy of those milliseconds were not solving. The code worked out the same output weights again in every query.
- Caption: About 70 of the 79 ms was repeated work, not solving.
- On screen: A bar splits into 69.7 ms and the rest.
- Source: `paper/lncs/sections/5-expected-results.tex`

**24.4**

- Narration: If we build those weights once, a query would take about twelve milliseconds. We must fix this first, or the comparison helps the PINN unfairly.
- Caption: Fixed, a query would take about 12 ms. We must fix this first.
- On screen: A short blue bar: about 12 ms, estimate.
- Source: `paper/lncs/sections/5-expected-results.tex`

**24.5**

- Narration: On the other side, the quickest PINN setup answered in thirty-four milliseconds. That is less than half the time of the classical query, before the fix.
- Caption: Quickest PINN setup: 34 ms, less than half of 79 ms
- On screen: Time bars: 79 and 34 ms.
- Source: `paper/lncs/sections/5-expected-results.tex`

**24.6**

- Narration: But it used about the same energy, because the graphics card draws more power. So faster does not always mean cheaper.
- Caption: But it used about the same energy. Faster is not always cheaper.
- On screen: Energy bars: 6.3 and 5.8 J.
- Source: `paper/lncs/sections/5-expected-results.tex`

## 25 · Open problems (starts 16:05)

**25.1**

- Narration: We do not assume the PINN will win. If these early readings hold, W1 may have no crossing at all. That is likely, but it is not a result.
- Caption: W1 may have no crossing at all. Likely, but not a result yet.
- On screen: Two lines move apart with a question mark.
- Source: `paper/lncs/sections/5-expected-results.tex`

**25.2**

- Narration: We also found something strange. For similar training work, the processor drew about thirty-six to thirty-nine watts on one day, and eighty-eight watts three days later.
- Caption: Similar work, different power: 36 to 39 W on 9 Dec, 88 W on 12 Dec
- On screen: Two bars: 39 W and 88 W.
- Source: `paper/lncs/sections/5-expected-results.tex`

**25.3**

- Narration: We have not found the cause yet. So in the trials, both methods must be measured while the machine is in the same state.
- Caption: The cause is not found yet. Both methods need the same machine state.
- On screen: Yellow chip: Same power state for both.
- Source: `paper/lncs/sections/5-expected-results.tex`

**25.4**

- Narration: The study itself uses energy too. So far it is about two hundred and seventy-four kilojoules, or less than a tenth of a kilowatt hour.
- Caption: The study itself has used 273.5 kJ so far, about 0.08 kWh.
- On screen: Ledger card: 273.5 kJ.
- Source: `paper/lncs/sections/5-expected-results.tex`

## 26 · Where we are (starts 16:45)

**26.1**

- Narration: Here is where we stand. The code is written, the energy counters work, and the W0 pilot is done.
- Caption: Done: the code, the energy counters and the W0 pilot
- On screen: Three blue checks.
- Source: `paper/lncs/tables/experiment-matrix.tex`

**26.2**

- Narration: For W1, the reference answers and the first cost checks are done as well.
- Caption: Done for W1: reference answers and first cost checks
- On screen: Two more blue checks.
- Source: `paper/lncs/tables/experiment-matrix.tex`

**26.3**

- Narration: Next we fix the repeated work, run the sweep again, and look for the cause of the power change.
- Caption: Next: fix the repeated work, sweep again, explain the power change
- On screen: Three yellow items.
- Source: `paper/lncs/sections/6-conclusion.tex`

**26.4**

- Narration: Two approvals are still open, the faculty approval of the W1 plan, and the energy budget.
- Caption: Still open: faculty approval of the W1 plan, and the energy budget
- On screen: Two coral items.
- Source: `paper/lncs/sections/6-conclusion.tex`

**26.5**

- Narration: Then come the main runs. We tune the PINN, predict the break-even point from short runs, train in full, pass the gate, and meter both methods.
- Caption: Planned: tune, predict, train, gate, then meter both methods
- On screen: Five faded steps on a line. Label: Planned.
- Source: `paper/lncs/tables/experiment-matrix.tex`

## 27 · Questions (starts 17:21)

**27.1**

- Narration: Why not just compare speed? Because speed is usually quoted after training, and that leaves out the largest cost.
- Caption: Why not just compare speed? It leaves the training out.
- On screen: Question 1 with its answer.
- Source: `paper/lncs/sections/1-introduction.tex`

**27.2**

- Narration: Why energy and time apart? Because a faster method can draw more power. We already saw a hint of that in W1.
- Caption: Why energy and time apart? A faster method can draw more power.
- On screen: Question 2 with its answer.
- Source: `paper/lncs/sections/1-introduction.tex`

**27.3**

- Narration: Is the PINN treated fairly? It gets a tuning search, a declared budget and three seeds. And we change the rules for both methods, or for none.
- Caption: Is it fair to the PINN? It gets a search, a budget and three seeds.
- On screen: Question 3 with its answer.
- Source: `docs/research-plan.md`

**27.4**

- Narration: Will the answer hold everywhere? No. It holds for this chip, these targets and this machine. Others can put their own costs into the same formula.
- Caption: Will it hold everywhere? No. Only this chip, these targets, this machine.
- On screen: Question 4 with its answer.
- Source: `docs/research-plan.md`

**27.5**

- Narration: And if there is no break-even point? Then we report that, with the energy it cost us to find out.
- Caption: And if there is no break-even point? Then we report that.
- On screen: Question 5 with its answer.
- Source: `docs/research-plan.md`

## 28 · Thanks (starts 18:05)

**28.1**

- Narration: Thank you for watching. Questions are welcome.
- Caption: Thank you. Questions are welcome.
- On screen: Thanks card with the names.
- Source: `paper/lncs/main.tex`
