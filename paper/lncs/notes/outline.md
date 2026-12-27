# Paper outline

Written 2026-12-24 with AI assistance (Claude Code). It replaces the planning outline of 2026-12-03 (`git show c1ee213:paper/lncs/notes/outline.md`). The draft in `sections/` follows it.

"Rerun" means the part needed the W1 rerun of PR 82. It ran on 2026-12-25 (records: PR 84), and its results are now in the draft. Sec. 4 says how they got there and what came out. Everything rests on saved records.

## 1. The paper in one minute

**Title:** Reaching the Energy and Computational Break-Even Point Between PINNs and Classical Solvers

**Message.** Whether a PINN covers its training energy depends on the solver that it is compared with, and a short check before training can tell which case you are in.

**Story.** A designer needs many temperature maps of one chip. A classical solver pays a little for each map. A PINN pays a lot once, for the training, and then answers. We train one set of networks and compare it with five ways to run the same solver, from a careless one to the fastest one that we tested. All of them are accurate enough. The network stays the same, so only the solver can move the break-even point. We measure this in energy, on one PC, with every training attempt counted.

**What is new, as far as our search goes:**

| Earlier work | What it shows | What it does not show |
|---|---|---|
| McGreivy and Hakim 2024 | 79% of the reviewed articles had a weak baseline. They redid ten studies with stronger solvers | Speed only. No break-even point per solver, no energy |
| Zhang et al. 2026 (NeurIPS) | Break-even counts at matched error for many models | Models trained on solver data, time only, one baseline per error level |
| Winkler and Stoll 2027 | Break-even counts of about 70 and 646 | Trained on solver data, accuracy not matched, time only |
| This paper | How far the break-even point of one physics-trained network moves when only the solver changes, in measured energy, and whether a check before training sees it | One chip, one PC |

Two searches on 2026-12-24 and the 59 papers in our evidence table did not show a study that does this. We did not search Scopus or Web of Science, and the paper says so.

**What we may not say:** that PINNs never cover their cost; that nobody has a break-even point for a PINN (Li et al. 2026 give one, in time, without matched accuracy); that the formula or the advice to use a strong baseline is new; that steps 1 and 2 of the ladder are our baseline; that step 5 is the fastest solver there is (a reduced model could be faster); that the short check predicts the number of queries well; the energy result of the first run without its condition.

## 2. The flow

The flow comes from the two explainer videos, because people could follow those. Each part answers the question that the part before it leaves open.

| Question of the reader | Where |
|---|---|
| Why does anyone need so many temperature maps? | 1, first paragraphs |
| How can the total cost of two methods be compared? | 1, Fig. 1 |
| So why is the answer not known already? | 1, then 2 |
| What exactly do you compare, and is it fair? | 3 and 4 |
| Does your method work at all? | 5.1, W0 |
| Was the PINN good enough on a real chip, and did it cover its cost? | 5.2, first run |
| Is that because of the PINN or because of your solver? | 5.3, the ladder |
| Could you have known this before training? | 5.4, the quick check |
| What should I do with my own problem? | 6 |

## 3. Section by section

Restructured on 2026-12-25 after the owner's reading. The shares are words of prose without tables and algorithms. In the published papers that we cite, the method takes 19 to 31% and the results 33 to 56% (Sun 2020, Eshaghi 2026, Winkler and Stoll 2027, Jay 2023).

| Section | Share | What it holds |
|---|---:|---|
| Abstract | 249 words | Problem, question, what we did, what we found, what to do with it |
| 1 Introduction | 15% | One paragraph each: motivation, two methods, problem, challenges, gaps, how we solve it, plan. Then contributions and outline |
| 2 Related Work | 11% | Unchanged, but the gap paragraph has five points and Table 2 goes: past work, why it matters, gap, what we do |
| 3 Methodology | 19% | 3.1 problem and cost model. 3.2 solver, short check and training (Algorithm 1). 3.3 accuracy check and break-even point (Algorithm 2). Same order as Fig. 2 |
| 4 Implementation | 18% | 4.1 computer and energy. 4.2 solver (Algorithm 3). 4.3 PINN for W0 and W1 (Algorithm 4). 4.4 settings and runs |
| 5 Results | 18%, five tables and three figures | 5.1 accuracy of W0 and W1. 5.2 break-even point. 5.3 effect of the counted costs. 5.4 short check and hypotheses |
| 6 Discussion | 11% | 6.1 what moves the point, with published studies. 6.2 four rules. 6.3 limits |
| 7 Conclusion | 4% | Answer, advice, next steps |

The paper reports the final solution. The first W1 run is called "the earlier run". Four facts about it have to stay, because the result cannot be read correctly without them: its cost (18 becomes 6,000), the same held-out pairs, one of three seeds at 0.1%, and that the final run was planned after it and that it had no break-even point in time.

## 4. How the rerun gets into the paper

1. `w1-values.tex` holds the W1 numbers of the tables and every number of the rerun. Until the run is done, its keys are missing, the PDF shows an orange [rerun], and the LaTeX log names each missing key.
2. `python paper/lncs/figures/src/make_w1.py` reads the records and writes that file, the ladder table and the ladder figure. Nobody types a number by hand.
3. Sentences whose meaning depends on the rerun are inside `\pending{...}` and are orange in the PDF. They are written for the result that the plan expects. The other possible endings are in a comment directly under each one. After the run, choose the right sentence and remove `\pending`.
4. When no orange is left, set `\reruntrue` in `main.tex`. The build then stops with an error if a value is still missing.

What the plan expects (research plan Sec. 8, estimates and not results): against step 1 a break-even point after some tens to about 2,000 queries, against step 5 none at 1e-3 and none or a near tie at 1e-2.

**What came out (2026-12-25).** Mostly the first row of the table below. Against step 1 the PINN breaks even at both targets, and against step 5 at neither. Three things differ from the endings that were prepared: at 1e-2 the measurement cannot separate step 3 from a tie, at 1e-3 step 4 has a break-even point in time but none in energy, and the quick check was right with "yes" or "no" but far too high in its number at 1e-2.

| If the rerun shows | Change |
|---|---|
| What we expect | Only remove `\pending` |
| A break-even point against all five steps | Title and message stay. Abstract, 5.3, 6.1 and 7 say how far the point moves instead of where it disappears |
| No break-even point even at step 1 | The message becomes "not even against a careless solver". 6.1 explains why |
| The PINN misses the target | 5.3 reports the miss and its cost at that target, and the ladder is given for the other one |
| No rerun before the deadline | Take out 5.3 and the rows marked rerun, and use the first run alone. Change the title, one sentence of the abstract and the first contribution too, because they are about the five solvers. The quick check and the guide still stand |

## 5. Figures and tables

| Item | Source |
|---|---|
| Fig. 1, the idea of a break-even point (a drawing, no data) | `figures/idea.tex` |
| Fig. 3 and 4, the W1 chip and four cooling cases | `figures/src/make_chip.py` |
| Fig. 2, the entire method in five parts | `figures/src/method-flow.json` with `make_method_flow.py`. It replaced `figures/overview.tex` on 2026-12-25 |
| Fig. 5, W0 errors | `figures/src/make_results.py` |
| Fig. 6, W1 error during training | `figures/src/make_w1.py`, first run |
| Fig. 7, break-even point at each step (rerun) | `figures/src/make_w1.py` |
| Tables: literature, gaps, symbols, five steps, counted costs, settings, W0, W1 first run, ladder (rerun), hypotheses, other studies, limits | `tables/` |

Left out and still in Git: the 16-box protocol figure, `chip-heat`, `w0-pilot-recipes`, `w0-pilot-heldout`, `w0-setup-bound`, `attempt-states`, `study-energy`, `w1-query`, and the two long algorithms of 22 December (two short ones are back in Sec. 3).

## 6. Where the numbers come from

| Numbers | Source |
|---|---|
| W1 first run | `experiments/w1-run/20261223T201100Z-analyze/analysis.json` (1e-2) and `20261223T201109Z-analyze/analysis.json` (1e-3), through `make_w1.py` |
| Classical query, own devices only | `make_w1.py`, from the CPU package values of the four classical trials. Calculated after the result was known |
| Time and energy of the check, the trainings and the references | Sums over the 31 records of 23 and 24 December, through `make_w1.py` |
| W0 | `make_results.py` and the W0 records |
| Published costs | Notes in `references/`. For the two DeepOHeat papers, `traceability.md`. They were read by an AI agent, so a member must check the pages |

## 7. For the owner to decide

1. **Title.** The new one is a suggestion. Since 2026-12-25 the text says "one solver, run in five ways" everywhere, so "Five Solvers" in the title does not match it any more.
2. **Li et al. 2026.** It is a preprint, so the rule of 2026-12-03 keeps it out. It is the closest PINN result. **Decided on 2026-12-25: it is cited as `li2026` and named as a preprint.** A member still has to read it.
3. **Jediný 2025** (bachelor's thesis, energy from chip power ratings). Issue #79 asks for it after a member has read the pages. The sentence is ready as a comment in `2-related-work.tex`.
4. **Disclosure of Interests.** Only the authors can fill it in.
