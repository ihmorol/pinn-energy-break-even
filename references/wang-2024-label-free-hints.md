# Wang, Chen and Du (2024): A label-free HINTS for PDEs

## Source

- Title: A Label-Free Hybrid Iterative Numerical Transferable Solver for Partial Differential Equations
- Authors: Xinyi Wang, Jingrun Chen, Rui Du (from Crossref and the publisher page metadata)
- Year and publication or preprint version: CSIAM Transactions on Applied Mathematics 5(4), 712-734, published 29 November 2024 (Crossref DOI lookup, checked 2026-11-30). No arXiv version was found by arXiv API title search on 2026-11-30 (two queries, zero results).
- DOI or source URL: https://doi.org/10.4208/csiam-am.so-2023-0056 ; landing page https://www.global-sci.com/csiam-am/article/view/7870
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, abstract only
- Access: abstract-only. The publisher's citation_pdf_url returned an HTML page with login prompts, not a PDF, on one attempt; not retried. The landing page holds the abstract and reference list only.
- Local file: none

## Question and setting

From the abstract: a version of HINTS in which the operator-learning part is trained without solutions ("label-free"), works on a grid much coarser than the linear system being solved, and is paired with classical smoothers (Jacobi, Gauss-Seidel) on the fine grid. Tests named in the abstract: Poisson in 2D and 3D, Helmholtz in 2D and 3D, and 2D anisotropic diffusion. Hardware, timings, tolerances and costs are not in the abstract.

## Claims we may use

- The operator-learning component is "totally label-free, i.e. we do not need solutions to a given problem, which are typically obtained by classical solvers" (abstract).
- "the resolution of the operator learning component is far coarser than that of the linear system of equations to be solved" (abstract).
- "the success of label-free HINTS depends on whether the high-frequency component of the solution is captured on fine grids or not" (abstract).
- Test set named above (abstract). The authors conclude it "provides a valuable addition for solving linear systems" (abstract).

## Relevance to this project

- NC5: a physics-only (label-free) neural part inside a hybrid iterative solver exists, so "no physics-trained hybrid solver" would be false. Whether it charges training, reports a break-even, or compares with AMG cannot be judged from the abstract.
- GC1 to GC5: cannot be assessed without the full text.
- The full-text HINTS paper is in `zhang-2024-hints-relaxation.md`; this paper builds on it.

## Check status and gaps

- Only the abstract was read. Training cost, timings, baseline solver strength, tolerance, hardware, seeds and any break-even are unknown.
- If a member has library access to CSIAM Trans. Appl. Math., the full text should be read before citing anything beyond the abstract.
