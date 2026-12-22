# Visual guide

Ten diagrams that explain the study and the states of PINN training. Open [index.html](index.html) in a browser. The page needs no internet connection.

| Figure | Shows | Data |
|---|---|---|
| 1. Break-even bench (moving) | Setup cost, cost per query and where the two totals meet | Invented numbers |
| 2. [Six outcomes](charts/outcomes.svg) | Every way the comparison can end | Invented numbers |
| 3. [Training states](charts/training-states.svg) | How an attempt runs, ends and is judged | Labels in the code, stop reasons in the records |
| 4. [Error against energy](charts/recipe-path.svg) | What lowered the W0 validation error | Run records and research plan Sec. 8 |
| 5. [Training energy](charts/training-energy.svg) | Adam and L-BFGS energy of 17 attempts | Run records |
| 6. Accuracy gate (moving) | Why the worst pair decides | W0 gate records |
| 7. [Gate errors](charts/gate-errors.svg) | Mean and worst error against both targets | W0 gate records |
| 8. [Early W1 signal](charts/query-signal.svg) | Estimated energy per W1 query, not a result | Research plan Sec. 8 |
| 9. [Study energy](charts/study-energy.svg) | What the research runs have used | `experiments/study-energy.csv` |
| 10. [Progress](charts/progress.svg) | What is done, provisional and not run | Records and research plan, 22 December 2026 |

The still pictures of the two machines are [bench.png](charts/bench.png) and [gate.png](charts/gate.png).

## Rebuild

`data.mjs` reads the run records. It also holds the values that are only written in the research plan, and the invented cases of Figures 1 and 2. The progress steps in `charts.mjs` are typed by hand, so update them when a step finishes.

The build needs Node and the [anatomy skill](https://github.com/wheresryan22/anatomy) installed for Claude Code. If it is somewhere else, put its folder in the `ANATOMY` variable.

```
node docs/figures/visual-guide/build.mjs
```
