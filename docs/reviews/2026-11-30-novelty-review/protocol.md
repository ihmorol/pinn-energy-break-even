# Novelty review protocol: the reshaped research goal

**Version:** 1.0, 2026-11-30. Written and run by Claude Code (AI agent) at a team member's request. Not yet checked by a team member.
**Builds on:** the scoping review in [2026-11-23-scoping-review/](../2026-11-23-scoping-review/README.md) (search run 2026-11-23, verdicts updated 2026-11-26). That review tested gap claims GC1 to GC5. This one tests the new claims that the reshaped goal adds, and re-checks GC1 to GC5 for work that appeared after 2026-11-23.

## 1. Why this review

The team proposed a wider goal: a measured break-even for physics-informed neural networks (PINNs) against classical solvers, plus a method that lets practitioners decide which to use for their own equation. Before the plan changes, we need to know whether each part of that goal is new, partly done, or already done.

## 2. Claims under test

A claim is **falsified** if at least one study meets every condition listed. It is **partly met** if a study meets all but one condition; the missing condition then becomes the narrowed claim. Otherwise the claim **holds within this search**, which is not proof that no such study exists.

| ID | Claim | Conditions a study must meet to falsify it |
|---|---|---|
| NC1 | No study combines the full fair-comparison protocol for a PINN-type model against a classical solver | physics-informed model; classical solver; accuracy matched (equal accuracy or error-matched baseline); energy measured by counter or meter for both; training plus tuning or failed runs charged; seed variability reported; a break-even or cumulative-cost comparison |
| NC2 | No break-even map for physics-informed models across problems and accuracy targets | physics-informed model; classical solver; training-inclusive cost or break-even; two or more PDE problems; two or more accuracy targets |
| NC2b | No evidence on how parameter-space dimension moves the break-even of a physics-informed model | physics-informed model; classical solver; training-inclusive cost or break-even; two or more parameter dimensions |
| NC3 | No validated predictor of the neural-versus-classical break-even | any neural PDE solver; classical solver; a procedure that estimates break-even or the better method from cheap or a priori quantities; the estimate compared with a measured break-even |
| NC4 | No decision procedure for choosing a physics-informed model or a classical solver that includes energy | decision rule or framework for method choice; physics-informed models covered; classical solver covered; energy (not only runtime or FLOPs) as a decision quantity |
| NC5 | No break-even for a physics-informed warm start or preconditioner that charges its training | physics-informed or neural model used as initial guess, preconditioner or inside a hybrid iterative solver; classical iterative solver; training cost charged in a break-even or end-to-end cost against the plain solver |

A tool or open dataset (contribution C4) is not a novelty claim and is not tested.

## 3. Sources

| Source | Use |
|---|---|
| Semantic Scholar bulk search | Main index for the new query families |
| arXiv API | Preprints, including those after 2026-11-23 |
| OpenAlex | Forward citations of the closest prior studies (filter requests only, to stay within the free budget) |
| Previous review records | The 109 Zone 3 decisions and the 55-study shortlist from 2026-11-23, reused for GC1 to GC5 and NC1 |
| Scopus, Web of Science, Google Scholar, DBLP | Not searched (no login, no scriptable access, or a bot check). Same limit as the previous review. |

Dates: published 2017-01-01 to 2026-11-30.

## 4. Search

Server queries are in [search/queries.py](search/queries.py). Each query family targets one claim:

- **Q-DEC** (NC4): neural or physics-informed PDE solver plus decision, selection, guidance or cost-benefit terms.
- **Q-PRED** (NC3): neural PDE solver plus a priori, cost-model, performance-prediction or scaling-law terms, plus a classical comparator.
- **Q-WARM** (NC5): neural or physics-informed model plus warm start, initial guess, preconditioner or hybrid terms, plus an iterative solver.
- **Q-BENCH** (NC2, NC2b, NC1): physics-informed model plus benchmark or comparison terms, plus a classical solver and a cost term.
- **Q-NEW** (GC1 to GC5 update): the earlier energy and break-even queries on arXiv for 2026-11-23 to 2026-11-30.
- **Chasing**: forward citations of Huang et al. 2026, Zhang et al. 2026, Li et al. 2026, Winkler and Stoll 2026 (both versions), Sun et al. 2026, McGreivy and Hakim 2024 and Grossmann et al. 2024.

A local filter ([search/screen.py](search/screen.py)) applies one fixed set of regular expressions per claim to every title and abstract, from every source. A record is kept if it meets the route of any claim.

## 5. Selection

1. **Scripted ranking.** Every kept record gets a score per claim from fixed terms. The top records per claim, plus every record with a strong claim signal, go to title screening.
2. **Titles, then abstracts.** One AI reader (Claude) applies the conditions in Section 2. Exclusion reasons: not a PDE solver; no classical comparator where one is needed; cost against another neural model only; no cost, decision or hybrid element; energy as a physical quantity of the modelled system.
3. **Full text.** Studies that could falsify or partly meet a claim are read in full where an open copy is reachable, and the passage is recorded with its page or section.

## 6. Limits

- One AI reader, no second reviewer. A team member should check every deciding study and a sample of exclusions.
- Title and abstract search only. A decision rule or predictor mentioned only in a full text can be missed. Citation chasing of the closest priors reduces this.
- No Scopus or Web of Science search.
- "Holds within this search" means not found, not proven absent.
