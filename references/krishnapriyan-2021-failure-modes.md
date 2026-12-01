# Krishnapriyan et al. (2021): Characterizing possible failure modes in PINNs

## Source

- Title: Characterizing possible failure modes in physics-informed neural networks
- Authors: Aditi S. Krishnapriyan, Amir Gholami, Shandian Zhe, Robert M. Kirby, Michael W. Mahoney
- Year and publication or preprint version: 2021, 35th Conference on Neural Information Processing Systems (NeurIPS 2021), as printed on p. 1 of the PDF. Preprint arXiv:2109.01050v2 (11 Nov 2021). A Crossref title search on 2026-11-30 found no record for this paper (Crossref does not index the NeurIPS 2021 proceedings), so the venue is taken from the PDF.
- DOI or source URL: https://arxiv.org/abs/2109.01050 (no DOI found)
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full text. No team member has read it yet.
- Access: full text, all 20 pages including Appendices A to E
- Local file: `downloads/krishnapriyan-2021-failure-modes/krishnapriyan-2021-failure-modes.pdf`, SHA-256 677417a271d24f3927090dfc3a1f5430baeb8d9d2943652d06639cd4db7fc30a

## Question and setting

The paper asks why plain PINNs fail on simple 1D problems when the PDE coefficients get larger, and whether the cause is the size of the network or the training. The problems are 1D convection (coefficient beta), 1D reaction (rho, Appendix A) and 1D reaction-diffusion (rho, nu), all periodic. Each run solves one instance, with no parametric queries. Accuracy is the relative and absolute L2 error against exact solutions or Strang-splitting reference solutions. The text reports no run time, energy or hardware anywhere.

## Claims we may use

- Setup: a fully connected network with 4 layers of 50 neurons, tanh, random collocation points, and L-BFGS with learning rates tried from 1e-4 to 2.0. Each case is run "at least ten times with different preset random seeds", and the errors are averaged (Section 3, p. 4).
- Footnote 3 (p. 4): L-BFGS worked better than SGD variants for their PINNs, "for reasons that are only partially understood".
- Convection: relative error 7.84e-3 at beta = 1, 1.08e-2 at beta = 10, 7.50e-1 at beta = 20, 8.97e-1 at beta = 30 and 9.61e-1 at beta = 40 (Figure 3 table, p. 7). The text says the relative error is "almost 100%" for beta > 10 (Section 3.1, p. 5).
- Reaction-diffusion: 93% relative error at rho = 5, nu = 5, and 50% at nu = 2 (Section 3.2, p. 6).
- Reaction: the error "quickly gets to 100%" as rho grows, and the PINN predicts an almost-zero flat field (Appendix A, Figure A.1).
- The failure stays "even after extensive hyperparameter tuning" (Section 1, p. 3), and good results "may require extensive hyperparameter tuning which is often not feasible in practice" (Section 3.1, p. 5). The paper does not say how much tuning was done.
- Changing the loss weight lambda changes the error only a little at beta = 30: relative error 1.69, 1.65, 1.00, 1.08 and 0.982 across the lambda values tried (Figure E.1).
- Curriculum training (start from a lower beta, then raise it): relative error 9.84e-3 against 7.50e-1 at beta = 20, 2.02e-2 against 8.97e-1 at beta = 30, and 5.33e-2 against 9.61e-1 at beta = 40 (Table 1, p. 8). The number of curriculum stages and the extra training cost are not reported.
- Curriculum training also narrows the spread of error across 10 seeds (Figure E.2). The caption says "with lowest error per seed", which we take to mean the best learning rate for each seed. The text does not say.
- Sequence-to-sequence training (stepping forward in time) with the same total number of collocation points: for reaction-diffusion with rho = 5, the relative error drops from 5.07e-1 to 2.04e-2 (dt = 0.05) and 1.18e-2 (dt = 0.1) at nu = 2, and from 9.60e-1 to 2.81e-2 / 2.69e-2 at nu = 6 (Table 2, p. 9). For convection with beta = 30, it drops from 7.38e-1 to 2.13e-1 / 1.05e-1 with 10,000 collocation points (Table E.1).
- Conditioning estimate: the PDE regularization operator has a condition number of about O(beta N)^2 for convection and O(nu N^2)^2 for diffusion, where N is the grid size. So error grows faster with nu than with beta (Appendix B and B.1, pp. 14 to 15). The authors call these estimates rough.

## Relevance to this project

- GC4 and NC1 (tuning and failures charged, full protocol): the paper shows that a plain PINN can fail at modest coefficients, and that fixing it needs tuning or curriculum stages whose cost is not reported. Our reading: this supports adding tuning and failed runs to S_P, since published successes often hide these costs.
- How cost grows as the problem gets harder: the paper reports error, not cost, against beta, rho and nu. The conditioning estimate (O(nu N^2)^2 for diffusion) gives a reason to expect harder training as the diffusion coefficient or the resolution grows. Our reading: for a diffusion problem with a high coefficient contrast, this predicts a larger S_P or a failure to reach the accuracy target.
- Not covered: GC1, GC2, GC3, GC5, NC2 to NC5. There is no classical solver cost, no energy and no break-even.
- Seeds: at least 10 per case, more than our planned three. The spread data in Figure E.2 is one of the few published plots of how PINN error varies across seeds.

## Check status and gaps

We read the full text. Corrections to the earlier note: access was abstract only and is now full text. The reaction-diffusion and convection numbers in the earlier note are confirmed. We could not find the proceedings DOI in Crossref. The paper does not report training time, iteration counts, the number of collocation points for most runs (only 1,000 as an example in footnote 4, and 10,000 for Table E.1), hardware, or the cost of curriculum or seq2seq training. Values were read from the tables in the text, not from the plots.
