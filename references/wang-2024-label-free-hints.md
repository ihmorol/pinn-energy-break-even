# Wang, Chen and Du (2024): A label-free HINTS for PDEs

## Source

- Title: A Label-Free Hybrid Iterative Numerical Transferable Solver for Partial Differential Equations
- Authors: Xinyi Wang, Jingrun Chen, Rui Du (from Crossref and the publisher page metadata)
- Year and publication or preprint version: CSIAM Transactions on Applied Mathematics 5(4), 712-734, published 29 November 2024 (Crossref DOI lookup, checked 2026-11-30). An arXiv API title search on 2026-11-30 found no arXiv version (two queries, no results).
- DOI or source URL: https://doi.org/10.4208/csiam-am.so-2023-0056 ; landing page https://www.global-sci.com/csiam-am/article/view/7870
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, abstract only
- Access: abstract only. On one try, the publisher's citation_pdf_url gave an HTML page asking for a login, not a PDF. We did not try again. The landing page has only the abstract and the reference list.
- Local file: none

## Question and setting

From the abstract: a version of HINTS in which the operator-learning part is trained without solutions ("label-free"). It runs on a grid much coarser than the linear system being solved, and it is paired with classical smoothers (Jacobi, Gauss-Seidel) on the fine grid. The abstract names these tests: Poisson in 2D and 3D, Helmholtz in 2D and 3D, and 2D anisotropic diffusion. Hardware, times, tolerances and costs are not in the abstract.

## Claims we may use

- The operator-learning part is "totally label-free, i.e. we do not need solutions to a given problem, which are typically obtained by classical solvers" (abstract).
- "the resolution of the operator learning component is far coarser than that of the linear system of equations to be solved" (abstract).
- "the success of label-free HINTS depends on whether the high-frequency component of the solution is captured on fine grids or not" (abstract).
- The tests named above (abstract). The authors conclude that it "provides a valuable addition for solving linear systems" (abstract).

## Relevance to this project

- NC5 (warm-start break-even with training charged): a neural part trained on physics only (label-free) inside a hybrid iterative solver already exists, so a claim of "no physics-trained hybrid solver" would be false. From the abstract we cannot tell whether it counts training, reports a break-even or compares with AMG.
- GC1 to GC5: we cannot judge these without the full text.
- The original HINTS paper, read in full, is in `zhang-2024-hints-relaxation.md`. This paper builds on it.

## Check status and gaps

- We read only the abstract. Training cost, times, the strength of the baseline solver, the tolerance, hardware, seeds and any break-even are unknown.
- If a team member has library access to CSIAM Trans. Appl. Math., read the full text before citing anything beyond the abstract.
