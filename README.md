# Reaching the energy and computational break-even point between PINNs, and classical solvers.

[![Heat flow inside the W1 chip: a 15 s preview of the 134 s video. Click to open the full video.](docs/figures/chip-heat-animation/chip-heat-preview.gif)](docs/figures/chip-heat-animation/chip-heat.mp4)

**Video: [heat inside the study's chip](docs/figures/chip-heat-animation/chip-heat.mp4)** (134 s). It shows the W1 chip heating up, a cut through its hottest point, the full range of top and bottom cooling, the W0 pilot chip next to W1, and what the PINN is trained on. Every temperature comes from the project's finite-difference solver. The PINN chapter is a short demo run, not a study result. The [video guide](docs/figures/chip-heat-animation/video-guide.md) explains every scene. The interactive 3D view is at **[ihmorol.me/chip](https://ihmorol.me/chip)**: a play bar, chapter markers, and drag to turn the chip.

Green Computing research project, aimed at a journal paper. The goal was widened on 2026-11-30. State on 2026-12-25: the pilot W0 and two runs of the chip W1 are finished, and their records are in [experiments/](experiments/README.md). The paper draft is in [paper/lncs/](paper/lncs/main.pdf). The workloads W1b, W2 and W3 and the warm start have not been run.

We will measure when a physics-trained neural PDE solver (a PINN trained from the PDE alone) pays back its full training cost against a strong classical solver, in energy and in runtime. "Full training cost" includes tuning and failed runs. The problems come from one real use case, steady thermal simulation of stacked 3D chips, where layout searches need many temperature solves and physics-only models (DeepOHeat) have been proposed to replace them. We will do this across several workloads, accuracy targets, and parameter counts, and test whether a short pilot can predict the break-even point. We also test the PINN as a warm start for the classical solver. A break-even point may not exist, or may be too far away to be useful. Either is a valid result.

The break-even formula and decision rules for choosing a solver already exist in earlier work. What is missing is a measurement of them in energy, for physics-trained models, under a full cost ledger. The [gap analysis](docs/literature/gap-analysis.md) gives the evidence.

**Results in short:** the [slides](docs/results-deck/results-deck.pdf) show the question, the method and all results in 17 slides and 2 backup slides. The [PowerPoint file](docs/results-deck/results-deck.pptx) has the same slides with animations and speaker notes.

## Start here

1. [Research plan](docs/research-plan.md): goal, contributions, questions, scope, stages, and open decisions.
2. [Methodology](docs/methodology.md): cost model, workloads, accuracy check, baseline, measurement, predictor test, warm start, analysis.
3. [Literature](docs/literature/README.md): literature review, evidence table, gap analysis, and gap evidence.
4. [AGENTS.md](AGENTS.md) and the [writing guide](docs/writing-style.md): rules for members and AI agents.

## Workspace

| Location | What to use it for |
|---|---|
| [docs/research-plan.md](docs/research-plan.md) | Goal, scope, stages, approvals, open decisions |
| [docs/methodology.md](docs/methodology.md) | The detailed protocol |
| [docs/figures/chip-heat-animation/](docs/figures/chip-heat-animation/README.md) | The chip heat video, its scene-by-scene guide, a voice-over script, and the interactive 3D page |
| [docs/figures/visual-guide/](docs/figures/visual-guide/README.md) | Ten diagrams of the study: the break-even idea, the training states, the accuracy gate and the current results |
| [docs/methodology-sheets/](docs/methodology-sheets/README.md) | One-page methodology overview and printable sheets on the equations, symbols, and common questions |
| [docs/methodology-steps/](docs/methodology-steps/README.md) | Detailed start-to-publish flowchart (83 steps) with a short note per step; ★ marks where the novelty is made |
| [docs/model-equations.md](docs/model-equations.md) | Equations, inputs, and loss for the chip workloads W0, W1, and W1b |
| [docs/training-pipeline.md](docs/training-pipeline.md) | How the PINN is trained, checked, and costed |
| [docs/literature/](docs/literature/README.md) | Literature review, evidence table, gap analysis, gap evidence |
| [docs/reviews/](docs/reviews/README.md) | Records of the two documented literature searches |
| [docs/proposal/](docs/proposal/manifest.json) | The original submitted proposal, kept unchanged as a record |
| [docs/submitted-paper/](docs/submitted-paper/README.md) | The final submitted LNCS paper source (zip and unpacked), kept for analysis |
| [docs/writing-style.md](docs/writing-style.md), [docs/coding-rules.md](docs/coding-rules.md) | Writing and coding rules |
| [references/](references/README.md) | One note per paper, with what was read and where |
| [experiments/](experiments/README.md) | Run records and the study electricity ledger |
| [writings/](writings/README.md) | Paper templates and bibliography; drafts are written from the current plan |
| [.agents/skills/](.agents/skills/README.md) | Shared instructions for writing, literature, runs, and review |
| [GitHub Issues](https://github.com/ihmorol/pinn-energy-break-even/issues) | Tasks, ownership, and progress |

The submitted proposal keeps its original heading, *The energy crossover*, and its original bytes. It describes the earlier single-problem plan. The [proposal manifest](docs/proposal/manifest.json) records both file hashes.

## Check the checkout

Use Python 3.11 or newer. From the repository root, run:

```bash
python -B -X utf8 -m unittest discover -s tests -v
```

```bash
python -B -X utf8 scripts/check_workspace.py
```

These checks use the standard library. They check the workspace, not solver accuracy or measured results. GitHub Actions runs them on Windows and Linux.

Use `main` as the shared branch and a named work branch for each change. See [CONTRIBUTING.md](CONTRIBUTING.md). The first work is to confirm energy counters on the chosen machine, validate the 1D chip pilot (W0), and freeze the W1 protocol.
