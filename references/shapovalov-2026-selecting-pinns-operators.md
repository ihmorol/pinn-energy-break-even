# Shapovalov (2026): selecting PINNs and neural operators for repeated engineering analysis

## Source

- Title: Selecting PINNs and neural operators for repeated engineering analysis
- Authors: Vladimir Shapovalov (The Polytechnic University of Turin, as printed)
- Year and publication or preprint version: 2026 preprint on engrXiv. Crossref on 2026-11-30 lists it as posted content, DOI 10.31224/8628, dated 2026-10-26. We found no journal version. The PDF shows no version number.
- DOI or source URL: https://doi.org/10.31224/8628 ; PDF https://engrxiv.org/preprint/download/8628/14007/12209
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full text (all 10 sections and the reference list). No team member has read it yet.
- Access: full text
- Local file: `downloads/shapovalov-2026-selecting-pinns-operators/shapovalov-2026-selecting-pinns-operators.pdf`, SHA-256 99bc92f76b7f1629248187a20ce07370a540d8c7b1444ddc68be648b26cff46c

## Question and setting

A short review with worked examples on paper. It compares PINNs trained for one case, PINNs that take the parameters as input, neural operators, and neural operators refined with physics, for engineering analysis that is repeated many times (abstract; Sec. 2 table). It gives a bound based on how much information the input carries (Sec. 3), a break-even condition on cost (Sec. 5), a bound on design error under strong convexity (Sec. 6) and a suggested comparison protocol (Sec. 8). There are no experiments, no hardware and no measured costs. The PDF has no printed page numbers, so locations are section numbers.

## Claims we may use

- Cost model: the solver costs C_solver(N) = N C_s, and the learned workflow costs C_learned(N) = C_0 + N(C_q + C_a), where C_q is the prediction cost and C_a is the cost of adapting the model to each case. Break-even is at N > C_0/(C_s - C_q - C_a) if C_s > C_q + C_a. Otherwise there is no crossover (Sec. 5).
- The setup cost C_0 "includes data generation, preprocessing, architecture searches, unsuccessful runs, and final training" (Sec. 5). A classical setup cost that can be reused goes on the other side (Sec. 5).
- Hardware, parallelism, batch sizes and output quantities must be comparable (Sec. 5).
- Made-up example, labelled "hypothetical arithmetic": C_0 = 600 compute-hours, C_s = 2 h per case and C_q = 0.02 h give a crossover at 304 cases. Adding C_a = 0.5 h moves it to 406. With C_a = 2 h there is no crossover (Sec. 5). We checked the arithmetic: 600/1.98 = 303.03 and 600/1.48 = 405.4.
- The denominator should include the chance of a case outside the model's range, which needs a fallback classical solve, plus the costs of upkeep, retraining and checking. A surrogate that misses the tolerance "should not receive credit merely because its raw query is cheap" (Sec. 5).
- Protocol: fix the physical family, the tolerances and the expected number of cases before choosing models. Use a converged classical reference. Give each model family a stated tuning budget. Keep failed starting runs. Report the total cost (Sec. 8).
- Decision rule: "The preferred model is the least costly complete workflow that meets the declared accuracy and feasibility requirements over the intended workload, with failures and maintenance included" (Sec. 8).
- A PINN that takes the parameters as input can be reused across a family, so the difference between PINNs and operators lies in the input family and how it is represented, not only in retraining (Sec. 1).

## Relevance to this project

- GC4 (tuning and failures charged): the paper recommends that architecture searches, failed runs and fallback solves belong in the break-even. It measures none of them.
- NC4 (decision procedure with energy): it gives a decision rule that covers PINNs that take the parameters as input, but its cost unit is compute-hours, not energy.
- GC1, GC2, GC5, NC1, NC2, NC3 and NC5: the paper has no measured results, so it neither supports nor weakens these.
- Our reading: its cost model is our E(N) = S + N e with S_C = 0 and an extra adaptation cost per case. The adaptation term matters for a warm start, but the paper gives no warm-start measurement.

## Check status and gaps

- New note. All claims come from the full text.
- We did not check the author's affiliation or the engrXiv version history beyond the PDF and Crossref. The PDF does not name a version.
- This is a preprint without peer review or data. Cite it only for the cost model and the wording of the protocol.
