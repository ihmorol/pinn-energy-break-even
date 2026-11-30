# Krishnapriyan et al. (2021): Characterizing possible failure modes in PINNs

## Source

- Title: Characterizing possible failure modes in physics-informed neural networks
- Authors: Aditi S. Krishnapriyan, Amir Gholami, Shandian Zhe, Robert M. Kirby, Michael W. Mahoney
- Year and publication or preprint version: 2021, 35th Conference on Neural Information Processing Systems (NeurIPS 2021), as printed on p. 1 of the PDF; preprint arXiv:2109.01050v2 (11 Nov 2021). Crossref title search on 2026-11-30 returned no record for this paper (NeurIPS 2021 proceedings are not indexed there); venue taken from the PDF.
- DOI or source URL: https://arxiv.org/abs/2109.01050 (no DOI found)
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read; not yet independently read by a human member
- Access: full text, all 20 pages including Appendices A to E
- Local file: `downloads/krishnapriyan-2021-failure-modes/krishnapriyan-2021-failure-modes.pdf`, SHA-256 677417a271d24f3927090dfc3a1f5430baeb8d9d2943652d06639cd4db7fc30a

## Question and setting

Why plain PINNs fail on simple 1D problems with larger PDE coefficients, and whether the cause is network capacity or optimization. Problems: 1D convection (coefficient beta), 1D reaction (rho, Appendix A) and 1D reaction-diffusion (rho, nu), all periodic. Single-instance solves, no parametric queries. Accuracy is relative and absolute L2 error against analytical or Strang-splitting reference solutions. No runtime, energy or hardware is reported anywhere in the text.

## Claims we may use

- Setup: 4-layer fully connected network, 50 neurons per layer, tanh, random collocation points, L-BFGS with learning rates swept from 1e-4 to 2.0; "at least ten times with different preset random seeds", errors averaged (Section 3, p. 4).
- Footnote 3 (p. 4): L-BFGS worked better than SGD variants for their PINNs, "for reasons that are only partially understood".
- Convection: relative error 7.84e-3 at beta = 1, 1.08e-2 at beta = 10, 7.50e-1 at beta = 20, 8.97e-1 at beta = 30, 9.61e-1 at beta = 40 (Figure 3 table, p. 7). Text: "almost 100%" relative error for beta > 10 (Section 3.1, p. 5).
- Reaction-diffusion: 93% relative error at rho = 5, nu = 5; 50% at nu = 2 (Section 3.2, p. 6).
- Reaction: error "quickly gets to 100%" as rho grows; PINN predicts a near-zero homogeneous field (Appendix A, Figure A.1).
- Failure persists "even after extensive hyperparameter tuning" (Section 1, p. 3), and good results "may require extensive hyperparameter tuning which is often not feasible in practice" (Section 3.1, p. 5). The amount of tuning is not quantified.
- Tuning the loss weight lambda changes error only a little at beta = 30: relative error 1.69, 1.65, 1.00, 1.08, 0.982 across the lambda values tried (Figure E.1).
- Curriculum regularization (warm start from lower beta, then raise it): relative error 9.84e-3 vs 7.50e-1 at beta = 20; 2.02e-2 vs 8.97e-1 at beta = 30; 5.33e-2 vs 9.61e-1 at beta = 40 (Table 1, p. 8). The number of curriculum stages and the extra training cost are not reported.
- Curriculum also lowers the spread of error across 10 seeds (Figure E.2). The caption says "with lowest error per seed", which we read as the best learning rate per seed; the text does not say.
- Sequence-to-sequence (time-marching) training with the same total collocation points: reaction-diffusion rho = 5 relative error drops from 5.07e-1 to 2.04e-2 (dt = 0.05) and 1.18e-2 (dt = 0.1) at nu = 2, and from 9.60e-1 to 2.81e-2 / 2.69e-2 at nu = 6 (Table 2, p. 9). Convection beta = 30: 7.38e-1 to 2.13e-1 / 1.05e-1 with 10,000 collocation points (Table E.1).
- Conditioning estimate: the PDE regularization operator has condition number about O(beta N)^2 for convection and O(nu N^2)^2 for diffusion, N the grid size; error grows faster with nu than with beta (Appendix B and B.1, pp. 14 to 15). The authors call these estimates approximate.

## Relevance to this project

- GC4 and NC1: the paper shows that a plain PINN can fail at modest coefficients, and that rescue needs tuning or curriculum stages whose cost is not reported. Our reading: this supports charging tuning and failed runs to S_P, since published success often hides these costs.
- How cost grows with problem hardness: error, not cost, is reported against beta, rho and nu. The conditioning estimate (O(nu N^2)^2 for diffusion) gives a reason to expect harder training as the diffusion coefficient or resolution grows. Our reading: for a diffusion problem with high coefficient contrast, this predicts a larger S_P or a failed accuracy gate.
- GC1, GC2, GC3, GC5, NC2 to NC5: not addressed. No classical solver cost, no energy, no break-even.
- Seeds: at least 10 per case, which is above our planned three; the spread data in Figure E.2 is one of few published seed-spread plots for PINN error.

## Check status and gaps

Full text read. Corrections to the earlier note: access was abstract-level and is now full text; the reaction-diffusion and convection numbers in the earlier note are confirmed. The proceedings DOI could not be found in Crossref. Not reported in the paper: training time, iteration counts, number of collocation points for most runs (only 1,000 as an example in footnote 4 and 10,000 for Table E.1), hardware, and the cost of curriculum or seq2seq training. Figure values were read from the inline tables, not from plots.
