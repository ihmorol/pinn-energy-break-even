# Cuomo et al. (2022): Scientific machine learning through PINNs (survey)

## Source

- Title: Scientific Machine Learning Through Physics-Informed Neural Networks: Where we are and What's next
- Authors: Salvatore Cuomo, Vincenzo Schiano Di Cola, Fabio Giampaolo, Gianluigi Rozza, Maziar Raissi, Francesco Piccialli
- Year and publication or preprint version: 2022, Journal of Scientific Computing 92(3), article 88 (Crossref check on 2026-11-30: published 2022-07-26, author order as above). We read arXiv:2201.05624v4 (7 Jun 2022).
- DOI or source URL: https://doi.org/10.1007/s10915-022-01939-z ; preprint https://arxiv.org/abs/2201.05624
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full text. No team member has read it yet.
- Access: full text (85 pages). We read Sections 1, 2.1 to 2.3, 3.4, 5 and 6. We searched Sections 2.4, 3.1 to 3.3 and 4 by keyword for statements on cost, hardware, optimizers, sampling and failures. We did not read the reference list.
- Local file: `downloads/cuomo-2022-pinn-survey/cuomo-2022-pinn-survey.pdf`, SHA-256 a32e1bfb31012801d8b7e12cbec52a8d14444c563d3571becfe0bf83114d02b9

Page numbers below are PDF pages of the arXiv file.

## Question and setting

A written review of PINNs, based on a Scopus search and focused on the Brown CRUNCH group and the PhILMs center. It covers network designs, how the loss is built, training, theory, problem types, software and open problems. It has one small worked example (1D nonlinear Schrödinger) with 10 repeat runs. It does not measure energy and does not time a classical solver.

## Claims we may use

- Most PINN studies use feed-forward networks whose depth and width are tuned by hand. Examples range from 4 x 20 to 5 x 250 (Section 2.1.1, p. 11-12). Most authors use tanh (p. 13).
- Training usually uses Adam and L-BFGS. He et al. (2020) use Adam and then L-BFGS-B, which is reported to be faster and cheaper with few training points (Section 2.3, p. 24). This is a claim about another paper, which we did not check.
- Soft boundary terms need weights, and "no theory exists to guide determining the weights at this time" (Section 2.2, p. 23).
- Worked example (Section 3.4, Table 2, p. 42-45): Schrödinger with a 4 x 100 network, Adam (lr 1e-3, 9,000 epochs) and then L-BFGS, in PyTorch. The relative L2 error is 0.025 +/- 0.003 with N0 = 40 initial points and 0.006 +/- 0.002 with N0 = 80. "All errors ... are average over 10 runs" (Table 2 caption, p. 45). Error grows with time, from 5e-4 at t = 0 to 0.009 at t = 0.79 (Table 2b). No run time or hardware is given.
- The paper cites Blechschmidt and Ernst (2021) for counting successful runs (training loss below a threshold) over ten runs for each network shape (Section 5.1, p. 56). This is a claim about another paper, which we did not read.
- "One of the key disadvantages is the requirement to train the NN, which may take significantly longer time than more extensively used numerical methods" (Section 5.3, p. 60). The same paragraph cites Markidis (2021) on PINNs as linear solvers next to PETSc solvers. No numbers are given.
- The paper says PINN cost does not grow exponentially with dimension and that there is no formal explanation for this yet (Section 5.1, p. 57).

## Relevance to this project

- Background only. The paper says, without numbers, that training time is a main drawback of PINNs against classical methods. Our reading: this supports the motivation for GC1 and GC2 (metered energy, parametric break-even), but the paper gives no measured comparison, so it neither confirms nor weakens any gap.
- The 10-run average in its own example and the cited success-count method are earlier examples of reporting repeat runs and failure rates (GC4, tuning and failures charged). Neither puts a cost on the runs.
- It has nothing on energy, break-even, predictors or warm starts (NC1 to NC5 are not covered).

## Check status and gaps

- Correction to the old note: the third author is Fabio Giampaolo (PDF and Crossref), not "Fabiano". The old note recorded only abstract access. We have now read the full text, within the limits above.
- Claims about other papers (He et al. 2020, Blechschmidt and Ernst 2021, Markidis 2021) were not checked against those papers.
- The worked example reports no hardware and no run time.
