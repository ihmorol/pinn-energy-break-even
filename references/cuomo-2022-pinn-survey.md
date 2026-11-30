# Cuomo et al. (2022): Scientific machine learning through PINNs (survey)

## Source

- Title: Scientific Machine Learning Through Physics-Informed Neural Networks: Where we are and What's next
- Authors: Salvatore Cuomo, Vincenzo Schiano Di Cola, Fabio Giampaolo, Gianluigi Rozza, Maziar Raissi, Francesco Piccialli
- Year and publication or preprint version: 2022, Journal of Scientific Computing 92(3), article 88 (Crossref check 2026-11-30: published 2022-07-26; author order as above). Version read: arXiv:2201.05624v4 (7 Jun 2022).
- DOI or source URL: https://doi.org/10.1007/s10915-022-01939-z ; preprint https://arxiv.org/abs/2201.05624
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read; not yet independently read by a human member
- Access: full text (85 pages). Sections 1, 2.1 to 2.3, 3.4, 5 and 6 read; Sections 2.4, 3.1 to 3.3 and 4 skimmed by keyword for cost, hardware, optimizer, sampling and failure statements; reference list not read.
- Local file: `downloads/cuomo-2022-pinn-survey/cuomo-2022-pinn-survey.pdf`, SHA-256 a32e1bfb31012801d8b7e12cbec52a8d14444c563d3571becfe0bf83114d02b9

Page numbers below are PDF pages of the arXiv file.

## Question and setting

Narrative review of PINNs (Scopus search, focus on the Brown CRUNCH group and PhILMs center): architectures, loss construction, training, theory, problem classes, software, open issues. Includes one small worked example (1D nonlinear Schrödinger) with 10 repeated runs. No energy or classical-solver timing of its own.

## Claims we may use

- Most PINN studies use feed-forward networks with hand-tuned depth and width; examples range from 4 x 20 to 5 x 250 (Section 2.1.1, p. 11-12). Most authors use tanh (p. 13).
- Training commonly uses Adam and L-BFGS; He et al. (2020) use Adam then L-BFGS-B, reported as faster and cheaper with few training points (Section 2.3, p. 24). Secondary claim, not checked.
- Soft boundary terms need weights and "no theory exists to guide determining the weights at this time" (Section 2.2, p. 23).
- Worked example (Section 3.4, Table 2, p. 42-45): Schrödinger with a 4 x 100 network, Adam (lr 1e-3, 9,000 epochs) then L-BFGS, PyTorch; relative L2 0.025 +/- 0.003 with N0 = 40 initial points and 0.006 +/- 0.002 with N0 = 80; "All errors ... are average over 10 runs" (Table 2 caption, p. 45). Error grows with time, 5e-4 at t = 0 to 0.009 at t = 0.79 (Table 2b). No timing or hardware given.
- Cites Blechschmidt and Ernst (2021) for counting successful runs (training loss below a threshold) over ten runs per network topology (Section 5.1, p. 56). Secondary claim; source not read.
- "One of the key disadvantages is the requirement to train the NN, which may take significantly longer time than more extensively used numerical methods" (Section 5.3, p. 60). The same paragraph cites Markidis (2021) on PINNs as linear solvers next to PETSc solvers. No numbers given.
- States that PINN cost does not grow exponentially with dimension and that no formal explanation exists (Section 5.1, p. 57).

## Relevance to this project

- Context only: it records, without numbers, that training time is a main drawback against classical methods. Our reading: supports the motivation for GC1 and GC2 but supplies no measured comparison, so it neither confirms nor weakens any gap.
- The 10-run averaging in its own example and the cited success-count protocol are precedents for reporting repeats and failure rates (GC4), but no cost is attached.
- No energy, break-even, predictor or warm-start content (NC1 to NC5 not addressed).

## Check status and gaps

- Correction to the old note: the third author is Fabio Giampaolo (PDF and Crossref), not "Fabiano". Old note recorded abstract-level access; the full text has now been read with the limits above.
- Secondary claims (He et al. 2020, Blechschmidt and Ernst 2021, Markidis 2021) were not checked against their sources.
- Hardware and run time for the worked example are not reported.
