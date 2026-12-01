# de Hoop, Huang, Qian, Stuart (2022): Cost-accuracy trade-off in operator learning

## Source

- Title: The Cost-Accuracy Trade-Off In Operator Learning With Neural Networks
- Authors: Maarten V. de Hoop (Rice University), Daniel Zhengyu Huang, Elizabeth Qian, Andrew M. Stuart (California Institute of Technology)
- Year and publication or preprint version: Journal of Machine Learning, volume 1, pages 299-341, published 2022-09-22 (Crossref, checked 2026-11-30). Read version: arXiv:2203.13181v3 [math.NA], 11 Aug 2022, in the journal template with placeholder page and issue fields.
- DOI or source URL: https://doi.org/10.4208/jml.220509 ; preprint https://arxiv.org/abs/2203.13181
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of the arXiv v3 PDF (all sections; figures through captions). Not yet read by a human member.
- Access: full text of the preprint
- Local file: `downloads/dehoop-2022-cost-accuracy/dehoop-2022-cost-accuracy.pdf`, SHA-256 4641ee8e7d1172274f5d5ee2c4b3cad45562c5c3d8bea85264c8bfefdf089a50

## Question and setting

A numerical study of how test error depends on training data volume, network size and online evaluation cost for four data-trained operator networks: PCA-Net, DeepONet, PARA-Net and FNO (Sec. 1.2, p5-6). Four problems: 2D Navier-Stokes (forcing to vorticity), Helmholtz (wavespeed to field), structural mechanics (load to von Mises stress) and 1D advection (p6). The comparison is between network types only. No classical solver is timed as a competitor. Cost is counted in FLOPs per evaluation and in training data volume. No wall-clock, energy, hardware or seeds are reported.

## Claims we may use

- Two cost axes: training cost and online evaluation cost. "For many PDE problems, the training cost is dominated by the cost of generating data", so training cost is measured as training data volume (Sec. 4.3, p24-26).
- Evaluation cost is an analytic FLOP count per architecture (Table 4.1, p14; App. B.2).
- Optimization uses stochastic gradient descent with "fixed standard choices of the optimization hyperparameters for all test cases"; no tuning study (Sec. 1, p2).
- Smooth problems (Navier-Stokes, Helmholtz) show error-data slopes near N^-1/2. Non-smooth problems (structural mechanics, advection) are slower and level out (Sec. 4.3.1, p26).
- Fitted FNO power law, test error = a (evaluation cost)^-p, at N = 10000: p = 1.129 (Navier-Stokes), 0.7254 (Helmholtz), 0.0926 (structural mechanics), 0.002506 (advection) (Sec. 4.3.3, p30).
- PARA-Net costs at least an order of magnitude more than the others at similar or worse error (Sec. 4.3.3, p29).
- Out-of-distribution inputs (covariance 4C) give higher errors, and "the extent to which the cost of training can be amortized" depends on generalization (Sec. 4.3.4, p30).
- The authors reach no definitive ranking: "our numerical results simply focus on the need for theory" (Sec. 1.2, p6; Sec. 5, p35).

## Relevance to this project

- Supplies the framing that methods should be judged by cost to reach a given accuracy. Cite it for that framing only.
- GC1 to GC5, NC1 to NC5: no classical comparator, no break-even, no energy, no seeds and no PINN. It does not bear on these claims directly.
- Our reading: its use of data volume as a proxy for training cost does not fit a physics-trained PINN, which has no solver data. This is one reason our study meters training directly.

## Check status and gaps

- Corrected from the earlier note: the earlier note said the paper compares neural-operator and classical approaches. The full text shows it compares neural operator architectures with each other; classical solvers only generate the data. Access is now full text, not abstract-only. The journal issue number was not confirmed (Crossref gives volume 1, pages 299-341).
- The published journal text was not read; the preprint is v3 in the journal template.
- Error-cost values are mostly in figures (Fig. 4.12 to 4.14, C.1) and were not transcribed.
