# de Hoop, Huang, Qian, Stuart (2022): Cost-accuracy trade-off in operator learning

## Source

- Title: The Cost-Accuracy Trade-Off In Operator Learning With Neural Networks
- Authors: Maarten V. de Hoop (Rice University), Daniel Zhengyu Huang, Elizabeth Qian, Andrew M. Stuart (California Institute of Technology)
- Year and publication or preprint version: Journal of Machine Learning, volume 1, pages 299-341, published 2022-09-22 (Crossref, checked 2026-11-30). We read arXiv:2203.13181v3 [math.NA], 11 Aug 2022, which is in the journal template with placeholder page and issue fields.
- DOI or source URL: https://doi.org/10.4208/jml.220509 ; preprint https://arxiv.org/abs/2203.13181
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v3 PDF (all sections, and the figures through their captions). No team member has read it yet.
- Access: full text of the preprint
- Local file: `downloads/dehoop-2022-cost-accuracy/dehoop-2022-cost-accuracy.pdf`, SHA-256 4641ee8e7d1172274f5d5ee2c4b3cad45562c5c3d8bea85264c8bfefdf089a50

## Question and setting

A numerical study of how test error depends on the amount of training data, the network size and the cost of one evaluation, for four operator networks trained on data: PCA-Net, DeepONet, PARA-Net and FNO (Sec. 1.2, p5-6). There are four problems: 2D Navier-Stokes (forcing to vorticity), Helmholtz (wave speed to field), structural mechanics (load to von Mises stress) and 1D advection (p6). The paper compares the network types with each other only. It does not time a classical solver as a competitor. Cost is counted as FLOPs per evaluation and as the amount of training data. It reports no wall-clock time, energy, hardware or seeds.

## Claims we may use

- There are two kinds of cost: training cost and the cost of each evaluation after training. "For many PDE problems, the training cost is dominated by the cost of generating data", so the paper measures training cost as the amount of training data (Sec. 4.3, p24-26).
- Evaluation cost is a FLOP count worked out by hand for each network type (Table 4.1, p14; App. B.2).
- Training uses stochastic gradient descent with "fixed standard choices of the optimization hyperparameters for all test cases". There is no tuning study (Sec. 1, p2).
- On smooth problems (Navier-Stokes, Helmholtz), error falls with data at a slope near N^-1/2. On non-smooth problems (structural mechanics, advection), it falls more slowly and then levels off (Sec. 4.3.1, p26).
- Fitted FNO power law, test error = a (evaluation cost)^-p, at N = 10000: p = 1.129 (Navier-Stokes), 0.7254 (Helmholtz), 0.0926 (structural mechanics), 0.002506 (advection) (Sec. 4.3.3, p30).
- PARA-Net costs at least ten times more than the others, with similar or worse error (Sec. 4.3.3, p29).
- Inputs from outside the training distribution (covariance 4C) give higher errors, and "the extent to which the cost of training can be amortized" depends on how well the network generalizes (Sec. 4.3.4, p30).
- The authors do not give a final ranking: "our numerical results simply focus on the need for theory" (Sec. 1.2, p6; Sec. 5, p35).

## Relevance to this project

- It gives the idea that methods should be judged by the cost of reaching a given accuracy. Cite it for that idea only.
- GC1 to GC5 and NC1 to NC5: the paper has no classical competitor, no break-even, no energy, no seeds and no PINN, so it does not directly support or weaken these claims.
- Our reading: it uses the amount of data as a stand-in for training cost. That does not work for a physics-trained PINN, which uses no solver data. This is one reason our study measures training cost directly.

## Check status and gaps

- Correction to the earlier note: the earlier note said the paper compares neural-operator and classical approaches. The full text shows it compares neural operator types with each other, and classical solvers are used only to make the data. Access is now full text, not abstract only. The journal issue number was not confirmed (Crossref gives volume 1, pages 299-341).
- We did not read the published journal text. The preprint is v3 in the journal template.
- Most error and cost values are in figures (Fig. 4.12 to 4.14, C.1) and were not copied out.
