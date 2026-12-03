# Detailed methodology, start to publish

The whole study as 83 single steps and 8 decisions, from fixing the question to submitting the paper. Each step has a short note: what it is, our job, what to understand, what to look for, when it is done, and how it relates to the novelty.

- **Flowchart:** [methodology-detailed.pdf](flowchart/methodology-detailed.pdf) (7 pages, one phase group per band). The one-page summary is in [../methodology-sheets/](../methodology-sheets/README.md); its box numbers are given in each note as "Overview box".
- **Status words:** *done*; *code built and tested, not run yet*; *planned*; *open decision*. As of 2026-12-03 no W0 or W1 run, training or energy trial exists. Nothing here is a measured result.
- Written with AI assistance (Claude Code) from the plan, methodology, implementation plan, configs and code. A member still needs to check it.

## Where the novelty is

The break-even formula, decision rules, parametric physics-only PINNs and neural warm starts all exist already ([gap analysis](../literature/gap-analysis.md)). **Our novelty is the measurement:** those ideas tested in metered energy, for physics-trained models, under a full cost ledger. Steps marked ★ are where that happens.

| Gap | What we add | Steps |
|---|---|---|
| G1 | Energy metered for both methods over one boundary, at matched accuracy | [15](15-check-counter-access.md), [16](16-measure-idle-and-noise.md), [18](18-declare-the-boundary.md), [52](52-meter-classical-on-cpu.md), [53](53-meter-pinn-on-cpu.md), [54](54-meter-pinn-on-gpu.md), [60](60-compute-n-star-joules.md), [66](66-compare-energy-and-runtime.md) |
| G2 | Break-even for a physics-trained model under a full cost ledger | [8](08-plan-the-records.md), [39](39-run-the-tuning-search.md), [44](44-log-the-attempt.md), [48](48-count-the-pass-rate.md), [58](58-compute-setup-costs.md), [60](60-compute-n-star-joules.md) |
| G3 | A break-even map across PDE type, target, parameter count and device | [54](54-meter-pinn-on-gpu.md), [72](72-run-w1b-positions.md), [76](76-draw-the-break-even-map.md) |
| G4 | A pilot predictor written down first, then checked against measurement | [24](24-fix-the-predictor-rule.md), [41](41-commit-predicted-n-star.md), [65](65-check-the-predictor.md) |
| G5 | A physics-only warm start, charged in energy, against an AMG-level solver | [55](55-meter-the-warm-start.md), [64](64-warm-start-n-star.md), [77](77-full-warm-start-study.md) |

Steps without ★ are not new, but the novelty depends on them: a weak baseline, an unchecked reference or a hidden failed run would make the measured break-even wrong.

## All steps

| # | ★ | Step | Phase | Status |
|---|---|---|---|---|
| 1 |  | [Fix the question](01-fix-the-question.md) | 1 · Question | done |
| 2 |  | [Search the literature](02-search-the-literature.md) | 1 · Question | done |
| 3 | ★ | [Find the five gaps](03-find-the-gaps.md) | 1 · Question | done |
| 4 | ★ | [Claim only what's new](04-claim-only-what-is-new.md) | 1 · Question | done |
| 5 |  | [Choose the use case](05-choose-the-use-case.md) | 2 · Problem and plan | done |
| 6 |  | [Write the equations](06-write-the-equations.md) | 2 · Problem and plan | done |
| 7 |  | [Plan the code](07-plan-the-code.md) | 2 · Problem and plan | done |
| 8 | ★ | [Plan the records](08-plan-the-records.md) | 2 · Problem and plan | done |
| 9 |  | [Write the code](09-write-the-code.md) | 3 · Build | done |
| 10 |  | [Test the code](10-test-the-code.md) | 3 · Build | done |
| 11 |  | [Review each change](11-review-each-change.md) | 3 · Build | done |
| 12 |  | [Confirm the machine](12-confirm-the-machine.md) | 4 · Machine | machine confirmed 2026-12-01; approval pending |
| 13 |  | [Ask for approval](13-ask-for-approval.md) | 4 · Machine | open decision |
| 14 |  | [Pin the software](14-pin-the-software.md) | 4 · Machine | done |
| 15 | ★ | [Check counter access](15-check-counter-access.md) | 5 · Energy counters | code built and tested, not run yet |
| 16 | ★ | [Idle and noise](16-measure-idle-and-noise.md) | 5 · Energy counters | code built and tested, not run yet |
| 17 |  | [Wrap period](17-find-the-wrap-period.md) | 5 · Energy counters | code built and tested, not run yet |
| 18 | ★ | [Boundary](18-declare-the-boundary.md) | 5 · Energy counters | open decision |
| 19 |  | [Step cost](19-measure-step-cost.md) | 5 · Energy counters | code built and tested, not run yet |
| 20 |  | [Verify the solver](20-verify-the-solver.md) | 6 · Verify | code built and tested, not run yet |
| 21 |  | [Check W0 exactly](21-check-w0-exactly.md) | 6 · Verify | code built and tested, not run yet |
| 22 |  | [Run the W0 pilot](22-run-the-w0-pilot.md) | 6 · Verify | planned |
| 23 |  | [Freeze the W1 protocol](23-freeze-the-w1-protocol.md) | 7 · Freeze | open decision |
| 24 | ★ | [Fix the predictor rule](24-fix-the-predictor-rule.md) | 7 · Freeze | open decision |
| 25 |  | [Draw validation pairs](25-draw-validation-pairs.md) | 8 · Sets and grid | code built and tested, not run yet |
| 26 |  | [Draw held-out pairs](26-draw-held-out-pairs.md) | 8 · Sets and grid | code built and tested, not run yet |
| 27 |  | [Fix the output grid G](27-fix-the-output-grid.md) | 8 · Sets and grid | open decision |
| 28 |  | [Solve on finer grids](28-solve-on-finer-grids.md) | 9 · References | code built and tested, not run yet |
| 29 |  | [Estimate reference error](29-estimate-reference-error.md) | 9 · References | code built and tested, not run yet |
| 30 |  | [Save the references](30-save-the-references.md) | 9 · References | code built and tested, not run yet |
| 31 |  | [Assemble reusable parts](31-assemble-reusable-parts.md) | 10 · Baseline | code built and tested, not run yet |
| 32 |  | [Sweep the settings](32-sweep-the-settings.md) | 10 · Baseline | code built and tested, not run yet |
| 33 |  | [Pick the cheapest pass](33-pick-the-cheapest-pass.md) | 10 · Baseline | code built and tested, not run yet |
| 34 |  | [Scale the problem](34-scale-the-problem.md) | 11 · Model | code built and tested, not run yet |
| 35 |  | [Build the network](35-build-the-network.md) | 11 · Model | code built and tested, not run yet |
| 36 |  | [Pick the interface](36-pick-the-interface.md) | 11 · Model | open decision |
| 37 |  | [Write the loss](37-write-the-loss.md) | 11 · Model | code built and tested, not run yet |
| 38 |  | [Declare the tuning budget](38-declare-the-tuning-budget.md) | 12 · Tune, predict | open decision |
| 39 | ★ | [Run the tuning search](39-run-the-tuning-search.md) | 12 · Tune, predict | planned |
| 40 |  | [Run short pilots](40-run-short-pilots.md) | 12 · Tune, predict | planned |
| 41 | ★ | [Commit the predicted N\*](41-commit-predicted-n-star.md) | 12 · Tune, predict | planned |
| 42 |  | [Adam phase](42-adam-phase.md) | 13 · Seeds | code built and tested, not run yet |
| 43 |  | [L-BFGS phase](43-lbfgs-phase.md) | 13 · Seeds | code built and tested, not run yet |
| 44 | ★ | [Log the attempt](44-log-the-attempt.md) | 13 · Seeds | code built and tested, not run yet |
| 45 |  | [Close the ledger](45-close-the-ledger.md) | 13 · Seeds | planned |
| 46 |  | [Gate the classical setting](46-gate-the-classical-setting.md) | 14 · Gate | code built and tested, not run yet |
| 47 |  | [Gate every PINN attempt](47-gate-every-pinn-attempt.md) | 14 · Gate | code built and tested, not run yet |
| 48 | ★ | [Count the pass rate](48-count-the-pass-rate.md) | 14 · Gate | code built and tested, not run yet |
| 49 |  | [Clean the machine](49-clean-the-machine.md) | 15 · Session | planned |
| 50 |  | [Read idle power](50-read-idle-power.md) | 15 · Session | code built and tested, not run yet |
| 51 |  | [Warm-up block](51-warm-up-block.md) | 15 · Session | code built and tested, not run yet |
| 52 | ★ | [Classical on CPU](52-meter-classical-on-cpu.md) | 16 · Metered | code built and tested, not run yet |
| 53 | ★ | [PINN on CPU](53-meter-pinn-on-cpu.md) | 16 · Metered | code built and tested, not run yet |
| 54 | ★ | [PINN on GPU](54-meter-pinn-on-gpu.md) | 16 · Metered | code built and tested, not run yet |
| 55 | ★ | [Warm start](55-meter-the-warm-start.md) | 16 · Metered | code built and tested, not run yet |
| 56 |  | [Records, ledger](56-write-records-and-ledger.md) | 16 · Metered | code built and tested, not run yet |
| 57 |  | [Combine the records](57-combine-the-records.md) | 17 · Costs | code built and tested, not run yet |
| 58 | ★ | [Setup costs](58-compute-setup-costs.md) | 17 · Costs | code built and tested, not run yet |
| 59 |  | [Per-query costs](59-compute-per-query-costs.md) | 17 · Costs | code built and tested, not run yet |
| 60 | ★ | [N\* in joules](60-compute-n-star-joules.md) | 18 · Break-even | code built and tested, not run yet |
| 61 |  | [N\* in seconds](61-compute-n-star-seconds.md) | 18 · Break-even | code built and tested, not run yet |
| 62 |  | [Interval](62-bootstrap-the-interval.md) | 18 · Break-even | code built and tested, not run yet |
| 63 |  | [Outcome class](63-assign-the-outcome.md) | 18 · Break-even | code built and tested, not run yet |
| 64 | ★ | [Warm-start N\*](64-warm-start-n-star.md) | 18 · Break-even | planned |
| 65 | ★ | [Check the predictor](65-check-the-predictor.md) | 19 · Checks | planned |
| 66 | ★ | [Energy vs runtime](66-compare-energy-and-runtime.md) | 19 · Checks | planned |
| 67 |  | [Keep two ledgers](67-keep-two-ledgers.md) | 19 · Checks | code built and tested, not run yet |
| 68 |  | [Make the Stage 1 table](68-make-the-stage-1-table.md) | 19 · Checks | planned |
| 69 |  | [Write the course report](69-write-the-course-report.md) | 20 · Report | planned |
| 70 |  | [Check Stage 1](70-check-stage-1.md) | 20 · Report | planned |
| 71 |  | [Design Stage 2](71-design-stage-2.md) | 20 · Report | planned |
| 72 | ★ | [Run W1b positions](72-run-w1b-positions.md) | 21 · Stage 2 | planned |
| 73 |  | [Run W2 transient](73-run-w2-transient.md) | 21 · Stage 2 | planned |
| 74 |  | [Run W3 Burgers](74-run-w3-burgers.md) | 21 · Stage 2 | open decision |
| 75 |  | [Second machine](75-second-machine.md) | 21 · Stage 2 | open decision |
| 76 | ★ | [Draw the break-even map](76-draw-the-break-even-map.md) | 22 · Results | planned |
| 77 | ★ | [Full warm-start study](77-full-warm-start-study.md) | 22 · Results | planned |
| 78 |  | [Draft the paper](78-draft-the-paper.md) | 23 · Write | planned |
| 79 | ★ | [Frame the novelty](79-frame-the-novelty.md) | 23 · Write | planned |
| 80 |  | [Recheck preprints](80-recheck-preprints.md) | 23 · Write | planned |
| 81 |  | [Disclose and check](81-disclose-and-check.md) | 24 · Release | planned |
| 82 |  | [Open release](82-open-release.md) | 24 · Release | planned |
| 83 |  | [Submit](83-submit.md) | 24 · Release | planned |

## Rebuild the flowchart

Each page has a JSON spec in `flowchart/`. Build a page with the `methodology-flowchart` skill:

```bash
uv run --no-project --with fonttools --with pymupdf python <methodology-flowchart>/scripts/build_diagram.py flowchart/page-1.json --out flowchart
```
