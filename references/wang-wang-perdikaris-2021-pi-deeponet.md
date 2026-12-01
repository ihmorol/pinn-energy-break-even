# Wang, Wang, Perdikaris (2021): physics-informed DeepONets for parametric PDEs

## Source

- Title: Learning the solution operator of parametric partial differential equations with physics-informed DeepONets
- Authors: Sifan Wang, Hanwen Wang, Paris Perdikaris
- Year and publication or preprint version: 2021, Science Advances 7(40):eabi8605. We read the preprint arXiv:2103.10974v1 (19 Mar 2021). A Crossref title search on 2026-11-30 confirms the journal record (DOI 10.1126/sciadv.abi8605, issued 2021-10).
- DOI or source URL: https://doi.org/10.1126/sciadv.abi8605 ; preprint https://arxiv.org/abs/2103.10974
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v1 PDF (Sections 1 to 5, and the captions and tables of Appendices B, C, F and G; Fig. 14 was read from the rendered page). No team member has read it yet. We did not read the Science Advances version.
- Access: full text (arXiv preprint)
- Local file: `downloads/wang-wang-perdikaris-2021-pi-deeponet/wang-wang-perdikaris-2021-pi-deeponet.pdf`, SHA-256 7c3ab418cbab0a449556b28b68e2abc5f43ec4e31cfe1309e336031760bc1b43

## Question and setting

A DeepONet is trained with a PDE-residual loss, so that it learns a solution operator without paired input-output data, apart from initial or boundary conditions.

- Problems: the anti-derivative operator, a 1D parametric ODE (regular and irregular inputs), diffusion-reaction, viscous Burgers (ν = 0.01) and Eikonal (circles, airfoils) (Sec. 4).
- Queries: test sets of 1,000 input functions for most cases, and 500 airfoils (Table 5, p22).
- Reference solvers: second-order implicit finite differences on a 100 × 100 grid (diffusion-reaction, p10), and Chebfun spectral Fourier with ETDRK4 and a time step of 10^-4 (Burgers, p12).
- Hardware: one NVIDIA V100 (Table 8, Fig. 14, p23).
- Costs measured: training hours and inference seconds. No energy.

## Claims we may use

- Physics-informed training times on one V100: 0.15 h (anti-derivative, 1D ODE), 1.37 to 1.61 h (irregular ODE), 2.27 h (diffusion-reaction), 7.61 h (Burgers, MLP), 9.25 h (Burgers, modified MLP), and 0.76 h and 0.38 h (Eikonal) (Table 8, p23).
- Physics-informed training is slower than training the DeepONet on data: 2.27 h against 1.13 h for diffusion-reaction (Table 8).
- The number of iterations per case ranges from 4 × 10^4 to 3 × 10^5 (Table 5, p22). Batch size 10,000, Adam, learning-rate decay of 0.9 every 1,000 steps (p7; App. B, p22).
- The authors write "we tuned these hyper-parameters manually, without attempting to find the absolute best hyper-parameter setting" (App. B, p22). For Burgers, the authors tried a loss weight λ in {1, 5, 10, 20, 50, 100} with two network types. The best mean test error, about 1.38%, came with the modified MLP and λ = 20 (p13).
- Diffusion-reaction test error: about 0.45% ± 0.16% (physics-informed, no paired data) against 1.92% ± 1.12% (DeepONet trained on data), over 1,000 test samples (Fig. 9, p11).
- A trained model predicts a Burgers solution in about 10 ms, and O(10^3) solutions "in a fraction of a second", "up to three orders of magnitude" faster than the spectral solver (p13; App. C, p23; Fig. 14).
- Fig. 14 (p23, read from the plot): the numerical solver takes roughly 0.2 s for one PDE and roughly 2 × 10^2 s for 10^3 PDEs. The caption says the times were "obtained on a single NVIDIA V100 GPU". The plotted values are our reading of a log-scale figure.

## Relevance to this project

- GC2 (parametric break-even): a parametric model trained on physics only, with training time and inference time per query reported, against a classical spectral solver. The speed-up claim covers inference only, and no break-even is stated.
- GC4 (tuning and failures charged): the Burgers λ search (12 setups) is tuning that is not counted in any cost figure.
- GC1 and GC3 (metered energy, separate energy and runtime break-even): no energy.
- Our reading (our own calculation from Table 8 and our reading of Fig. 14, not the authors' result): 9.25 h / about 0.2 s per spectral solve is roughly 1.7 × 10^5 Burgers queries to pay back one training run, before tuning. Accuracy is not matched (a mean error of about 1.4% against a solver good enough to serve as a reference).
- This is an earlier example of training an operator on physics only across a parameter family. The model is a DeepONet, not a plain MLP PINN.

## Check status and gaps

- Checked against the full text: the Table 8 times, the Table 5 iterations, the Burgers λ search and the inference claims.
- Corrections to the earlier note: the iterations are not "40,000 for most examples". They are 4 × 10^4 (3 cases), 8 × 10^4, 1.2 × 10^5 (2 cases), 2 × 10^5 and 3 × 10^5 (Table 5). The case with 300,000 iterations is the irregular-input ODE with Fourier features.
- Not reported: the classical solver's hardware and time per solve as numbers (there is only a plot), training seeds, failed runs and energy.
- The Science Advances version may differ from arXiv v1 in numbers or text. We did not check it.
