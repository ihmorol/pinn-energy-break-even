# Figures and captions

make_figures.py writes this page. Table numbers point to `../tables/`.

## 01. Overview of the study

![Overview of the study](01-research-overview.png)

**The entire research on one page.** One question, two test problems and two full measurement runs. The lower part is the answer: break-even queries in energy (CPU and GPU) against five solver steps, from the weakest to the strongest. The PINN networks stay the same and only the solver changes. Source: tables 01, 05, 10, 14, 17, 18

## 02. Break-even number of queries

![Break-even number of queries](02-break-even-answer.png)

**Break-even exists only against the weaker solvers.** Number of queries after which the PINN has covered its training. Read each row from the weakest solver to the strongest. Dark green: inside the measured number of queries. Light green: calculated beyond it. ?: the two query costs are too close to call. Source: table 01. Counted costs: training attempts and validation references. "both devices" also counts the idle GPU for the solver.

## 03. Timeline of the runs

![Timeline of the runs](03-timeline-of-runs.png)

**What ran, and when.** One bar per run. PINN training takes most of the time of the first run, and query trials most of the rerun. Source: table 17. Gaps are waiting time and steps of a few seconds.

## 04. Energy of the study

![Energy of the study](04-study-energy.png)

**PINN training used most of the electricity of the study.** Energy of all runs by activity, CPU package and GPU board. This is the cost of the research, not the cost of using a method. All runs together used 1.68 MJ, or 0.47 kWh. Source: table 18. The W0 reference, sweep and gates, and the W1 estimate reference, sweep and gates, have no GPU reading, so only their CPU energy is in the bar.

## 05. Test chip W1

![Test chip W1](05-chip-layout.png)

**The test chip W1: three layers and ten heat sources.** All heat is made in a layer that is only 0.05 mm thick. The two cooling values h_top and h_bottom are the only inputs that change, from 333 to 1000 W/(m² K). Layers from the bottom: 0.10 mm with k = 20 W/(m K), 0.05 mm with k = 1, 0.40 mm with k = 1. The four sides are insulated. Source: configs/w1-problem.toml (layout of DeepOHeat-v1, test power map 27). Overlapping sources add.

## 06. Temperature in the heat layer

![Temperature in the heat layer](06-chip-temperature-maps.png)

**Cooling changes how hot the chip gets, but hardly changes the pattern.** Solver answer in the heat layer (z = 0.14 mm) at the four corners of the cooling range (h_top / h_bottom in W/(m² K)). The hottest points are 21.9, 11.3, 13.6, 8.8 K. Upper row: temperature above ambient. Lower row: the same maps minus their own mean. They look almost the same, so a stored solution is already a very good start for the solver. Source: data/fields.npz, direct solver on 100 x 100 x 88 cells, drawn after the study.

## 07. Hottest point

![Hottest point](07-hottest-point-vs-cooling.png)

**Stronger cooling brings the hottest point from 21.9 K down to 8.8 K.** Hottest point of the chip above ambient for every pair of cooling values. One query is one point of this map. Source: data/cooling_maps.npz, direct solver on 100 x 100 x 88 cells, 11 x 11 pairs, drawn after the study.

## 08. Cooling pairs

![Cooling pairs](08-training-validation-test-data.png)

**Training, validation and test data are kept apart.** Each dot is one pair of cooling values. The network never sees a solved example: it is trained from the heat equation on random points and random cooling pairs from the entire square. The validation pairs choose the recipe, stop the training and select the best network. The test pairs are used only at the accuracy gate, and the worst pair decides. The error is the relative L2 error of the temperature rise on 571,256 points. Source: table 11 (test pairs), configs/w1-problem.toml and problems.parameter_sets (validation pairs).

## 10. Training loss

![Training loss](10-training-loss.png)

**The training loss fell fast and then stayed flat.** Energy loss at every step of recipe "small" (three seeds, first run). Thin: the value of each step. Thick: running mean over 200 steps. The loss is the energy of the temperature field, so it is negative at its minimum. It is noisy because every step draws new random points. Source: experiments/w1-run/*/history.json

## 11. Parts of the training loss

![Parts of the training loss](11-training-loss-parts.png)

**The three parts of the loss reach a balance and stay there.** Recipe "small", seed 0, first run, running mean over 100 steps. The parts come from the physics, so they need no weights. The cooling part is close to zero because a formula already gives the mean temperature, and the network learns only the rest. Source: experiments/w1-run/20261223T182611Z-train-pinn-seed-0/history.json

## 12. Validation error, first run

![Validation error, first run](12-validation-first-run.png)

**Four of the five recipes reached about 0.1% error, the usual loss did not.** Worst error of the 12 validation pairs during training, first run, seed 0. Four recipes use the energy loss. "residual" is the usual PINN loss with weighted equation residuals. Source: table 06

## 13. Usual PINN loss

![Usual PINN loss](13-usual-loss-failed.png)

**With the usual PINN loss, the loss fell a lot but the answer stayed wrong.** Recipe "residual" at its validation checks. A low loss is not proof of a correct answer: the heat source jumps at 40 edges, and a smooth network cannot follow such a jump. The plan expected this, so the main recipes use the energy loss, which needs only first derivatives. Source: table 06. Adam for 10,000 steps, then L-BFGS for 10,000 iterations.

## 14. Validation error, 0.1% target

![Validation error, 0.1% target](14-validation-rerun-0.1pct.png)

**0.1% target: the error falls fast, then moves up and down near the target.** Worst validation error of the three rerun trainings (recipe "long", 30,000 steps). The dot is the best check (0.075%, 0.068% and 0.069%), and that network was kept. No seed met the stop rule (two checks in a row at or below 0.07%), so all three used every step. Source: table 06

## 15. Validation error, 1% target

![Validation error, 1% target](15-validation-rerun-1pct.png)

**1% target: training stops after 400 to 500 steps, in about 15 seconds.** Worst validation error of the three rerun trainings (recipe "small"). Training stops when two checks in a row are at or below 0.7%. The three runs used 1.73, 1.45 and 1.77 kJ. Source: tables 05 and 06. Time and energy are for the entire metered run.

## 16. Convergence

![Convergence](16-convergence.png)

**Did the training converge? Seven of eleven long trainings had levelled off.** Change of the worst validation error from the third to the last quarter of the steps (medians). Rule of this figure: at most 15% change is levelled off. The recipe "large" and one seed of "long" were still getting slowly better. Source: table 22. Not shown: "residual" (39% error, never usable) and the three 1% rerun trainings, which stopped early on purpose.

## 17. Error and training energy

![Error and training energy](17-error-vs-energy.png)

**Most of the training energy buys very little extra accuracy.** Best validation error so far against the energy used so far, all W1 trainings with the energy loss. The first 1 to 3 kJ bring the error below 1%. Going from 0.2% to 0.1% takes more than ten times the energy of going from 1% to 0.2%. Source: tables 06 and 07. Rerun trainings are drawn darker.

## 18. Energy (kJ) to reach an error level

![Energy (kJ) to reach an error level](18-energy-to-reach-error.png)

**Energy needed to reach each error level.** kJ used when the worst validation error was first at or below the level. A dash means the training never got there or had stopped before. Source: table 07. The first run checked every 500 steps, the rerun every 100 or 250, so the first run cannot show an early hit.

## 19. Training energy

![Training energy](19-training-energy.png)

**The GPU takes about three quarters of the training energy.** Energy of every W1 training, split into CPU package and GPU board. Times and best errors are in table 05. Source: table 05

## 20. Power during training

![Power during training](20-training-power.png)

**Power is steady in the long training: about 95 W on the GPU and 32 W on the CPU.** Power from the energy counters, running mean over 5 seconds. Left: the 1% training (seed 0). Right: the 0.1% training (seed 0). Source: experiments/w1-rerun/*/power.csv. The GPU power limit was set to 100 W.

## 21. Error of each validation pair

![Error of each validation pair](21-error-per-validation-pair.png)

**All 12 cooling pairs improve together, and strong cooling is the hardest.** Error of each validation pair during one 0.1% training (rerun, seed 1). Rows go from weak cooling (top) to strong cooling (bottom). With strong cooling the temperature rise is small, so the same absolute error is a larger relative error. Source: table 08

## 22. Last and best network

![Last and best network](22-best-vs-last-network.png)

**Keeping the best network matters, because the last one is often worse.** Validation error of the last network (light) and of the best check (dark). The first run kept the last network. The rerun keeps the best one, and all three of its seeds passed the 0.1% gate. Source: tables 05 and 06

## 23. Repeatability

![Repeatability](23-repeatability.png)

**The same recipe and seed gave the same training on two different days.** Recipe "long", seed 0, trained in the first run (23 December) and again in the rerun (24 December). At the 61 steps that both checked, the two errors are identical in all recorded digits. Source: table 06. The rerun checked every 250 steps, the first run every 500.

## 24. PINN setup cost

![PINN setup cost](24-training-cost-breakdown.png)

**Stopping at the target cut the PINN setup cost at 1% from 408 kJ to 1.9 kJ.** What the setup cost of the PINN is made of (CPU and GPU). At 0.1% it fell from 592 kJ to 107 kJ, because no seed failed and no other recipe was tried. The recipe list of the rerun was written after the first run was known. Source: table 09. If the search of the first run is also counted, the rerun setup costs are 631 kJ (1%) and 735 kJ (0.1%), see table 02.

## 25. W0 pilot recipes

![W0 pilot recipes](25-w0-pilot-recipes.png)

**W0 pilot: splitting the network at the heat layer solved the accuracy problem.** Validation error of the pilot recipes on the simple chip W0. The two darker dots use one network on each side of the heat layer faces. More steps did not help. A larger weight on the cooled faces helped, and the split helped most. Source: table 05. The errors are rounded values from the research plan. 5 of the 17 trainings have no written validation error and are not shown.

## 30. Accuracy gates, rerun

![Accuracy gates, rerun](30-accuracy-gates-rerun.png)

**Every PINN seed and every solver step passed the accuracy gate in the rerun.** Error on the 20 held-out cooling pairs. Large dot: the worst pair, which decides. Small dot: the mean. Left of the dashed line is a pass. The number is the worst pair. Source: table 10. The fine grid solver is much more accurate than asked, and this makes it a weak baseline.

## 31. Accuracy gates, first run

![Accuracy gates, first run](31-accuracy-gates-first-run.png)

**In the first run two of three PINN seeds missed the 0.1% gate.** Worst error on the 20 held-out pairs divided by the target. Above 1 is a miss. At 1% the networks were seven to eight times better than asked, so they were trained too long for that target. The rerun fixed both points. Source: table 10

## 32. Test error of each pair

![Test error of each pair](32-test-error-per-pair.png)

**On the test pairs the PINN is about as accurate as the direct solver.** Error on each of the 20 held-out pairs, from weak cooling (left) to strong cooling (right). PINN: three seeds. Solver: the direct solver, step 5. Source: table 11. Errors grow to the right because the temperature rise gets smaller there.

## 33. Error over the cooling range

![Error over the cooling range](33-error-over-cooling-range.png)

**The error is below the target everywhere in the cooling range.** Error for 11 x 11 cooling pairs, seed 0. Each row has its own colour scale, and the scale ends at the target. Both methods are weakest at strong cooling (upper right corner of each map). Source: data/cooling_maps.npz, against the direct solver on 100 x 100 x 88 cells, drawn after the study.

## 34. Temperature field, 1% target

![Temperature field, 1% target](34-field-pinn-1pct.png)

**1% target: the level is right, but the hot spots are blurred.** Heat layer at the hardest test pair (h_top 1000, h_bottom 1000). The two left maps share one scale. The right map shows where the PINN is too hot (red) or too cold (blue). Source: data/fields.npz, direct solver on 100 x 100 x 88 cells, seed 0, drawn after the study.

## 35. Temperature field, 0.1% target

![Temperature field, 0.1% target](35-field-pinn-0.1pct.png)

**0.1% target: every hot spot is right, and the difference stays below 0.1 K.** Heat layer at the hardest test pair (h_top 1000, h_bottom 1000). The two left maps share one scale. What is left sits near the edges of the heat sources, where the source jumps. Source: data/fields.npz, direct solver on 100 x 100 x 88 cells, seed 0, drawn after the study.

## 36. Temperature field, usual PINN loss

![Temperature field, usual PINN loss](36-field-usual-loss.png)

**The usual PINN loss got the level wrong and blurred the hot spots.** Heat layer at the hardest test pair (h_top 1000, h_bottom 1000). Recipe "residual" of the first run. The two left maps share one scale. Its worst validation error was 37.5%. Source: data/fields.npz, direct solver on 100 x 100 x 88 cells, seed 0, drawn after the study.

## 37. Vertical temperature profile

![Vertical temperature profile](37-vertical-profile.png)

**From bottom to top through the hottest point, the PINN follows the solver.** Temperature along a vertical line through the hottest point, for four pairs h_top / h_bottom. Line: solver on a fine grid. Dots: PINN of the 0.1% target, seed 0. The dashed curves are the usual PINN loss, which has the wrong level. Source: data/fields.npz, drawn after the study.

## 38. Error of the hottest point

![Error of the hottest point](38-hottest-point-error.png)

**The hottest point is right to 0.04 K at the 0.1% target.** Error of the hottest temperature, PINN minus solver, at the four corners of the cooling range (seed 0). This is not the error of the gate. It is an extra check, because the hottest point is what a chip designer asks for. Source: data/fields.npz, drawn after the study.

## 39. Validation and test error

![Validation and test error](39-validation-vs-test.png)

**The test errors are a little larger than the validation errors, and still pass.** Worst validation error of the kept network against the worst error on the 20 test pairs. On the grey line both errors are the same. The test set also has the four corners of the cooling range, which are harder, and the query computes a small grid and fills the rest. Both make the test error a little larger. Source: tables 05 and 10

## 40. Formula alone and PINN

![Formula alone and PINN](40-formula-alone-vs-pinn.png)

**A formula for the mean temperature already gives 1% to 3% error.** The PINN adds a network to an exact formula for the temperature averaged over x and y. Grey: the formula alone. Blue: with the network, seed 0. So at the 1% target the network has only a small job, and this helps the PINN. This limit must be said when the 1% result is shown. Source: data/fields.npz (formula alone, drawn after the study) and table 11.

## 50. Solver verification

![Solver verification](50-solver-verification.png)

**The solver converges as it should: halving the cell size cuts the error by four.** Error against problems with a known exact answer (two made-up 3D answers and the simple chip W0). The last measured orders are 2.00, 2.01 and 2.00. The grey line is the expected second order. Source: table 19

## 51. Solver settings

![Solver settings](51-solver-settings-tried.png)

**The solver settings were searched, not guessed.** Every solver setting that was timed in the rerun (181 settings). Each dot is one grid, method and tolerance. A ring marks a chosen setting: the cheapest one that meets the target on all validation pairs. Step 1 has one fixed setting. Stronger steps are lower. Source: table 12. Quick timings of the search, not the final trials.

## 52. Cost per query

![Cost per query](52-cost-per-query-ladder.png)

**Each solver step gets cheaper, and the direct solver costs less per query than the PINN.** Cost of one query, measured in the rerun. The blue line is the PINN. A dot below the line means the PINN query costs more, so the PINN can never win back its training against that step. Source: table 03. Log scale: each grid line is ten times the one below. The numbers are under the names.

## 53. Time parts of a solver query

![Time parts of a solver query](53-solver-time-parts.png)

**For the direct solver, filling the output grid costs more than solving.** Where the time of one solver query goes, for the chosen settings of the rerun. The output has 571,256 points at every step, so the last part cannot be avoided. The PINN has to do it too. Source: phases_s in experiments/w1-rerun/*-sweep-classical/sweep.json, scaled to the time of one query. Step 1 is not shown: 3.3 s, nearly all of it is solving.

## 54. PINN query settings

![PINN query settings](54-pinn-query-settings-tried.png)

**The PINN query was tuned too: compute few points, then fill the rest.** Every PINN query setting that was timed. The network is evaluated on a small grid, and a smooth fill gives the other points. A ring marks the setting that was used. At 1% the CPU is the best device, at 0.1% the GPU is. Source: table 13. Quick timings of the search, not the final trials.

## 55. Stability of the measurements

![Stability of the measurements](55-measurement-stability.png)

**The measurements are steady: most blocks are within 5% of the mean.** Energy per query in every block, divided by the mean of that method. Each method was measured twice, and the second round ran in reverse order. Each dot is one block of about 10 seconds, the longest solver steps take more. Source: table 15, rerun. The first round of a method is drawn left of its second round.

## 56. Time of single queries

![Time of single queries](56-single-query-time.png)

**Time of single queries: the PINN is fast at 0.1%, but the direct solver is faster.** Spread of the time of single queries over all trials. Box: the middle half. Line in the box: median. Whiskers: 1% to 99% of the queries. Source: query_s in experiments/w1-rerun/*/trials.json. Step 1 is not shown, it takes about 3,300 ms.

## 57. Power during queries

![Power during queries](57-power-during-queries.png)

**Most of the power during queries is there even when the computer is idle.** Mean power during the query trials. The black mark is the idle power, measured just before each trial. So the energy of a query mostly follows its time. Only the PINN at 0.1% works on the GPU: its power is more than two times higher, and the GPU also idles higher. Source: table 15 (blocks) and idle_power_w in trials.json, rerun

## 58. Total energy and break-even

![Total energy and break-even](58-break-even-lines.png)

**The break-even picture: the PINN line crosses the solver line, or it never does.** Total energy against the number of queries (setup plus queries). Blue: PINN, starts high because of the training. Orange: solver, starts near zero. Solid: inside the measured number of queries. Dashed: calculated further with the same cost per query. Source: table 01, energy of both devices

## 59. Break-even points

![Break-even points](59-break-even-points.png)

**The stronger the solver, the later the break-even point, until there is none.** Break-even number of queries N*. The thin mark through each dot is the 95% interval of the measurement, and it is small. Filled dot: inside the measured number of queries. Open dot: calculated beyond it. Source: table 01. The intervals hold for this chip, this computer and these trained networks only.

## 60. Break-even under other cost readings

![Break-even under other cost readings](60-break-even-other-cost-readings.png)

**The answer depends on which training costs are counted.** Break-even queries (energy, both devices) when more of the work is charged to the PINN. The headline counts the training attempts and the validation references. If the search of the first run is counted, the break-even point moves far to the right. Against steps 4 and 5 there is no break-even point under any reading. Source: table 02. With the solver search counted at 1%, step 2 has no point to show: its search cost more than the PINN setup, so the PINN is cheaper from the start. Step 3 at 1%: cannot tell.

## 61. Quick check and measurement

![Quick check and measurement](61-quick-check-vs-measurement.png)

**The quick check predicts the query costs well, but not the training cost at 1%.** Prediction of the quick check divided by the full measurement, for the rerun. 1 is a perfect prediction, and the green band is within a factor of two. At 1% the check took the full training length of the recipe, and the real training stopped after 400 to 500 steps, so the setup cost was predicted about 30 times too high. Source: table 16. The yes or no answer was right in every case where the check gave one and the measurement could decide.

## 62. Energy ratio of the two methods

![Energy ratio of the two methods](62-who-is-cheaper.png)

**Which method uses less energy for a given number of queries?.** The colour shows the cheaper method, and the number says how many times cheaper it is (total energy, setup plus queries). Against the direct solver in the right columns, the solver stays cheaper for every number of queries. Source: table 04, energy of both devices. Numbers beyond the measured queries are calculated with the same cost per query.

## 63. Time per query, first run and rerun

![Time per query, first run and rerun](63-first-run-vs-rerun-query.png)

**Both methods got much cheaper from the first run to the rerun.** Time of one query. Rerun solver: the direct solver, step 5. In the first run a PINN query took 2.2 to 3.8 times as long as a solver query, in the rerun about 1.3 times. Source: table 02. Time is shown because the energy of the first run drifted more than the limit allows, so it is not quoted.

## 64. PINN and direct solver

![PINN and direct solver](64-pinn-vs-best-solver.png)

**PINN against the best solver, on one page.** The strongest solver is the direct solver, step 5. Every cost and error is measured in the rerun. Green marks the better value of each pair. There is no break-even point in energy or in time. Source: tables 01, 03 and 10. PINN errors are for the worst of three seeds. Setup of the PINN: mean training attempt plus validation references.

## 70. Test chip, cut open

![Test chip, cut open](70-chip-cut-open.png)

**The heat sources make hot blocks in the thin heat layer.** The test chip at weak cooling (h_top and h_bottom 333 W/(m² K)), cut through its hottest point and opened at the heat layer. Colours are the solver temperature above ambient. The lines are the ten heat sources. The shape is at true scale. The moving version is [machines/index.html](../machines/index.html).

## 71. Accuracy gate

![Accuracy gate](71-accuracy-gate-machine.png)

**The worst test error decides who passes the gate.** The mast is as tall as the worst error of 20 test pairs, on a log scale, and the ring is the mean error. The bars hang at 1% and 0.1%. The rerun networks pass (worst seeds: 0.675% and 0.0877%). In the first run the worst seed had 0.136% and stops at the 0.1% bar. The moving version is [machines/index.html](../machines/index.html).

## 72. Energy of one query

![Energy of one query](72-energy-of-one-query-machine.png)

**A stronger solver needs less energy per query than the PINN.** Energy of one query on a log scale that starts at 0.01 J, and each groove is ten times more. Orange: solver. Blue: PINN (0.0389 J at 1% and 0.140 J at 0.1%). The moving version is [machines/index.html](../machines/index.html).

## 73. Break-even, 0.1% target

![Break-even, 0.1% target](73-break-even-bench.png)

**The two arms cross only against the weaker solvers.** Total energy at the 0.1% target with the measured costs. Each arm starts at the setup cost and rises with the cost per query. Blue: PINN. Orange: solver. The carriage stands at the break-even point: 754, 73,400 and 818,000 queries. Against steps 4 and 5 the arms never cross. Each case has its own scale, and the numbers are calculated beyond the measured queries. The moving version is [machines/index.html](../machines/index.html).
