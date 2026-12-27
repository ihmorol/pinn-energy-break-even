# Second pre-submission review, 2026-12-25

Review of the draft on `docs/clarify-paper-story` and of the script of the explainer video, with AI assistance (Claude Code). It checks the draft against every earlier comment, and it asks if the later rewrites (24 and 25 December) brought an old problem back. The first review is [pre-submission-review.md](pre-submission-review.md).

## Comments of the supervisor

| Comment | Date | State now |
|---|---|---|
| No "Dr." in the author line | 22 Dec | Done |
| No codes such as G1 or C1 | 22 Dec | Done |
| No run-in headings in Related Work | 22 Dec | Done |
| No "Section" column in the gap table | 22 Dec | Done |
| "Methodology", and no "Overview" heading | 22 Dec | Done |
| Marks beside Implementation and Results | 22 Dec | Done, both sections are full |
| "Novel Work" on the last page | 22 Dec | The owner explained it on 25 December: the supervisor asks for novel work and sees this as ours. The introduction says which two contributions are new, and the conclusion says it once more. See [title-and-novelty.md](title-and-novelty.md) |
| Gaps as one simple paragraph without bullets | 23 Dec | Done. The paragraph now names the same four gaps as Table 2, in the same order. Before, it said "one question" and then listed five things |
| A reader cannot follow the paper from start to end | 23 Dec | Better. Two sections had almost the same title ("When Does a PINN Cover Its Cost?" and "When Can a PINN Cover Its Cost?"), and the difference between the two W1 runs was not explained. Both are fixed. A person outside the team should still read it once |
| Explain hard words for a new reader | 23 Dec | CG, LU, Adam, L-BFGS, warm start, "own devices" and the network sizes in Fig. 6 were used without an explanation. All are explained now |

## Requests from the other sessions of 22 to 24 December

These are the owner's own words to other agents (Claude Code and Codex). Issue #79 does not have them.

| Request | Date | State now |
|---|---|---|
| The methodology follows the figure "in a straight flow from start to end" | 22 Dec | **Was broken.** The text said that it follows Fig. 2, but the short check is box 3 and came last. The parts are now in the order of the boxes, and each one names its box. Only the cost model comes earlier, and the text says why |
| One or two algorithms in the methodology | 22 Dec | **Was lost** in the rewrite of 24 December. Two short ones in plain words are back: the short check, and the way from two methods to one break-even point. Both were compared with the code |
| The introduction holds all points of the class notes, in about 1,000 words | 22 Dec | **One point was missing:** one chip needs many cooling settings, and this is the case that we study. The paper only spoke about new layouts. Added, with "one solution can be fast and cheap" |
| Say where the loss weights come from | 23 Dec | Section 3.5: the energy form has no terms that need weights |
| Say which problems suit a PINN and which do not | 24 Dec | Section 6.2, two groups by solver time |
| Keep the old methodology diagram | 22 Dec | Replaced on 25 December. The old one shows RAPL, 8 validation pairs and the warm start, which are not true for W1 any more. The new one has the same style and 11 boxes in five parts, and the text follows them. It is made with the methodology-flowchart skill (`figures/src/method-flow.json`, `make_method_flow.py`) |

## Old problems that a later rewrite brought back

| Problem, first flagged on 22 December | Where it came back | Now |
|---|---|---|
| Table titles with more than one sentence | Tables 4, 7 and 9 (rewrite of 24 December) | One line each. The rest is a note under the table |
| Question hooks | "How far away was the PINN?" (24 December), "Can a faster network change this?" (25 December), and four headings | Statements. Rule 7 in `easy-reading-rules.md` had asked for them and is changed |
| Runs of very short sentences | Seven places | Two places |
| Long list items | Rule 3 (five sentences) and part 2 of the short check (five sentences) | Two sentences each |
| Project status in the paper | Dates of the runs | Removed |

## Claims that were too strong

| Before | Problem | Now |
|---|---|---|
| "we count every training attempt" (abstract, introduction, Tables 2 and 3, Fig. 2) | The setup cost has the mean of the three seeds and not all three. The plan fixed this, because a user needs one network | Says what is counted. Section 5.3 also gives the number with all three seeds: 49 and not 18 at the 1% target |
| "the fastest solver we know" | Section 6.4 names a method that could be faster | "the fastest that we tested" |
| "about how many queries are needed" (contribution 2) and an abstract with only "all 16 cases" | The number was up to 34 times too high at 1% | "a rough estimate", and the abstract gives both halves |
| "In general, a slower solver gives an earlier break-even point" | Table 9 has no such order. Our step 1 (3.3 s) needs 6 queries, and a 137 s solver needs 3,068 | Two groups: 3 s or more, and 0.04 s or less |
| "a faster network alone is not enough" | It is enough for a designer who needs more maps than the bound | Says for whom it helps |
| "This part of the check is safe" | 16 cases from one chip are not independent | Says so |
| "The equation only, no solved maps" (Fig. 2) | Solved maps choose the recipe and stop the training | Fig. 2 and Section 3.4 say it |
| "this third choice is the best one" | The work of people is not counted | "used the least energy and time", and Section 6.4 names the work |
| "the PINN has a real chance" (twice) | Not tested | "may cover its cost, but we did not test such a problem" |
| About 18 queries as the example under Eq. 4 | The plan does not allow a step 1 number without step 5 beside it | Step 5 is beside it |

## Results that were missing

1. **The search for the cheapest query settings.** Table 3 said that it is given apart, but the paper did not give it. The plan asks for both numbers, and `analysis.json` has them (`with_sweeps`). At the 1% target, with the search counted for both methods, the PINN is cheaper than step 2 from the first query, not after 52,000. Against step 5 it is still "never". Section 5.3, Table 7, Table 10 and the video say it now. `make_w1.py` writes the values.
2. **The PINN side also moves the answer.** At step 3 and 0.1% the first run had no break-even point in time, and the second run has one. Section 5.3 explains why.
3. The team looked at held-out errors while it planned the second run (research plan, "Limits to state"). Section 6.4 says it now.

## Checks

- All 23 cited references: 19 match Crossref in title, year, volume, pages and number of authors. Henderson et al., Krishnapriyan et al., Zhang et al. and Li et al. have no Crossref record and were not checked this way.
- Two new preprints from December 2026 report break-even points for physics-informed networks. Neither trains from physics alone, measures energy, or keeps one network while the solver gets stronger. They are in [uncited-preprints.md](../uncited-preprints.md).
- No em dash and no word from the banned list. The abstract has 249 words (limit 250).

## Open, for the authors

1. Disclosure of Interests is still empty. The authors will fill it in later.
2. The title says "Five Solvers", and the text says one solver in five ways. The supervisor will be asked with the list in [title-and-novelty.md](title-and-novelty.md). No "case study" (owner, 25 December).
3. The place to submit. There is no page limit to follow (owner, 25 December), so nothing was cut. The draft has 25 pages.
4. No software is cited (SciPy, PyAMG, PyTorch). The owner decided on 25 December to leave it so.
5. The repository is public but has no license. Without one, others may read the code but not reuse it. Contribution 4 needs one.
6. PR 84 and PR 85 have to be merged before the link in Section 4.1 shows the second run.
7. A member has to read Li et al. and check the outcomes in Table 8.

## Score

8 of 10 as a course paper. As a journal paper, 6 to 7: one chip and one PC is the comment to expect first.
