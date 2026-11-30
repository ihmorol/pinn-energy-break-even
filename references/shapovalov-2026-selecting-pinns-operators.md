# Shapovalov (2026): selecting PINNs and neural operators for repeated engineering analysis

## Source

- Title: Selecting PINNs and neural operators for repeated engineering analysis
- Authors: Vladimir Shapovalov (The Polytechnic University of Turin, as printed)
- Year and publication or preprint version: 2026 preprint on engrXiv. Crossref on 2026-11-30 lists it as posted content, DOI 10.31224/8628, dated 2026-10-26. No journal version found. The PDF shows no version number.
- DOI or source URL: https://doi.org/10.31224/8628 ; PDF https://engrxiv.org/preprint/download/8628/14007/12209
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read (all 10 sections and the reference list). Not yet read by a human member.
- Access: full text
- Local file: `downloads/shapovalov-2026-selecting-pinns-operators/shapovalov-2026-selecting-pinns-operators.pdf`, SHA-256 99bc92f76b7f1629248187a20ce07370a540d8c7b1444ddc68be648b26cff46c

## Question and setting

A short review with analytical examples. It compares one-case PINNs, parameter-conditioned PINNs, neural operators and physics-refined operators for repeated engineering analysis (abstract; Sec. 2 table). It gives an input-information bound (Sec. 3), a cost break-even condition (Sec. 5), a design-error bound under strong convexity (Sec. 6), and a proposed comparison protocol (Sec. 8). There are no experiments, no hardware and no measured costs. The PDF has no printed page numbers, so locators are section numbers.

## Claims we may use

- Cost model: solver C_solver(N) = N C_s; learned workflow C_learned(N) = C_0 + N(C_q + C_a), with prediction cost C_q and per-case adaptation cost C_a. Break-even N > C_0/(C_s - C_q - C_a) if C_s > C_q + C_a; no crossover otherwise (Sec. 5).
- Setup cost C_0 "includes data generation, preprocessing, architecture searches, unsuccessful runs, and final training" (Sec. 5). A reusable classical setup cost goes on the other side (Sec. 5).
- Hardware, parallelism, batch sizes and output quantities must be comparable (Sec. 5).
- Hypothetical example, labelled "hypothetical arithmetic": C_0 = 600 compute-hours, C_s = 2 h per case, C_q = 0.02 h gives a crossover at 304 cases. Adding C_a = 0.5 h moves it to 406. C_a = 2 h gives no crossover (Sec. 5). We checked the arithmetic: 600/1.98 = 303.03 and 600/1.48 = 405.4.
- The denominator should include the probability of an out-of-envelope case that triggers a fallback classical solve, plus maintenance, retraining and verification costs. A surrogate that misses tolerance "should not receive credit merely because its raw query is cheap" (Sec. 5).
- Protocol: fix the physical family, tolerances and expected number of cases before choosing models; use a converged classical reference; give each model family an explicit tuning budget; keep failed initializations; report total cost (Sec. 8).
- Decision rule: "The preferred model is the least costly complete workflow that meets the declared accuracy and feasibility requirements over the intended workload, with failures and maintenance included" (Sec. 8).
- A parameter-conditioned PINN can be reused across a family, so the PINN-versus-operator difference is the input family and its representation, not retraining alone (Sec. 1).

## Relevance to this project

- GC4: states, as a recommendation, that architecture searches, unsuccessful runs and fallback solves belong in the break-even. It measures none of them.
- NC4: gives a decision rule that covers parameter-conditioned PINNs, but its cost unit is compute-hours and it does not use energy.
- GC1, GC2, GC5, NC1, NC2, NC3, NC5: no measured results, so it does not bear on these.
- Our reading: its cost model is our E(N) = S + N e with S_C = 0 and an added per-case adaptation term. The adaptation term is relevant to a warm start, but the paper gives no warm-start measurement.

## Check status and gaps

- New note. All claims are from the full text.
- The author's affiliation and the engrXiv version history were not checked beyond the PDF and Crossref. The PDF does not name a version.
- Unrefereed preprint with no data; cite it only for the cost model and protocol wording.
