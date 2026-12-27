# Title and novelty, for the supervisor

Written on 2026-12-25 with AI assistance (Claude Code). The numbers are from Section 5.3 of the draft and count the energy of the devices that each method uses.

## How the research changed

| When | Question | What happened |
|---|---|---|
| Proposal, November | After how many queries does a PINN use less energy than a classical solver? | The proposal says that "no crossover" is also a result |
| 30 November and 1 December | The same question, on a real 3D chip | The search for earlier work showed that the break-even formula already exists. What was missing was a measurement in energy |
| 23 and 24 December, first run | Where is the break-even point of the chip? | There was none in time. The solver was already well tuned |
| 24 and 25 December, second run | **What decides where the break-even point is?** | We kept the trained networks and made the solver stronger in five steps |

So the goal did not change. We still look for the break-even point, and we reached it: after 18 queries at the 1% target and 1,000 at the 0.1% target, against the simplest solver. The new part is what we found when we went on. With a stronger solver the point moves away, and against the fastest one that we tested there is none.

The second run was planned after we had seen the first result. The paper says so. If the supervisor asks, say it first.

## What is new

> We keep the same trained networks and make only the classical solver stronger, in five steps. Then we measure in energy how far the break-even point moves. In the studies that we found, nobody has done this.

Second new part: a short check before the training that says if a PINN query can be cheaper at all, tested against the measurement.

Not new, and the paper says so: the break-even formula, and the advice to compare with a strong solver.

## Titles to choose from

The draft has the submitted title again (number 5, owner, 2026-12-25), so that the teacher is not confused. The new title is proposed in the next class. Suggested now: **How the Classical Solver Moves the Energy Break-Even Point of PINNs in 3D Chip Thermal Simulation** (number 2). Also possible: One Solver, Five Ways: When a PINN Covers the Energy of Its Training.

1. **Reaching the Energy Break-Even Point Between PINNs and Classical Solvers: How the Solver Moves It.** Suggested. It keeps the submitted title and adds the new finding.
2. How the Classical Solver Moves the Energy Break-Even Point of PINNs in 3D Chip Thermal Simulation. The most exact one.
3. When Does a PINN Cover the Energy of Its Training? The Role of the Classical Solver. The closest to the title in the draft.
4. Same Networks, Stronger Solver: Measuring the Energy Break-Even Point of PINNs.
5. Reaching the Energy and Computational Break-Even Point Between PINNs and Classical Solvers. The submitted title. It is safe, but it does not show what is new.

The title must not be a question (owner, 2026-12-25), so number 3 is out as it stands. Words to leave out of any title: "first", "optimal", "always", "never" and "five solvers". It is one solver, run in five ways.
