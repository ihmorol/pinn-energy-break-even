# McGreivy and Hakim (2024): weak baselines in ML for PDEs

## Source

- Title: Weak baselines and reporting biases lead to overoptimism in machine learning for fluid-related partial differential equations
- Authors: Nick McGreivy, Ammar Hakim
- Year and publication or preprint version: 2024, Nature Machine Intelligence 6(10):1256-1269 (online 2024-09-25). We read arXiv:2407.07218v1 (2024-07-09), the only arXiv version, which includes the Supplementary Information. A Crossref title search on 2026-11-30 gives DOI 10.1038/s42256-024-00897-5, volume 6, issue 10, pages 1256-1269.
- DOI or source URL: https://doi.org/10.1038/s42256-024-00897-5 ; preprint https://arxiv.org/abs/2407.07218
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v1 PDF (main text, Methods, and the Supplementary Information entries for the articles cited below). No team member has read it yet.
- Access: full text (arXiv v1). We did not read the published Nature version, so the section numbers below are those of arXiv v1.
- Local file: `downloads/mcgreivy-hakim-2024-weak-baselines/mcgreivy-hakim-2024-weak-baselines.pdf`, SHA-256 65ce0348174cfc893dd4d870e2d798450de2ad157e1ce150ac4dfdabf6f2c20a

## Question and setting

A systematic review of articles that use ML to solve fluid-related PDEs (forward problems) and compare speed with a standard numerical method. It also repeats ten studies with stronger baselines and studies reporting bias. The search closed on 2023-04-01. The paper runs no PINN-against-solver experiment of its own.

## Claims we may use

- Rule 1: "make comparisons at either equal accuracy or equal runtime". You meet it by lowering the standard solver's resolution or iterations until accuracy or run time is equal, or by showing that lowering it further would make it worse than the ML solver (Sec. 2, p. 3).
- Rule 2: "compare to an efficient numerical method", judged for each PDE (Sec. 2, p. 3). Ways articles broke rule 2 include: a repeat study with a better baseline (6 articles), a weaker baseline in the abstract than in the results (3), 2D code for a 1D problem (1), a slow implementation of a good method (1), an implicit method where an explicit one is faster (1), an inefficient elliptic baseline (8) and an inefficient advection baseline (5) (Sec. 2, p. 3).
- The headline figure: of 82 included articles, 76 claim to beat the standard method, 4 claim to do worse and 2 report similar or mixed results. "60/76 (79%)" fail rule 1 and/or rule 2 and so compare against a weak baseline. 2/76 (2.6%) get a warning, and 14/76 (18.4%) pass (Sec. 2, p. 3-4; Table 1, p. 4-5).
- Why PINNs were left out: (a) "standard numerical methods are known to outperform PINNs for solving forward problems" (citing Grossmann et al.), (b) there are too many PINN papers to review, and (c) the few articles that claim PINN wins compare against weak baselines or "fail to account for the PINN optimization time" (Methods 6.1.2, p. 10; also Sec. 2, p. 3).
- Training cost: speed is "necessary, but not sufficient", and the costs of making data and training are "unaccounted for" in speed comparisons (Sec. 1, p. 2).
- Advice 1: take care when comparing general-purpose libraries with ML solvers built for one job. Advice 2: explain the choice of hardware. "Usually, GPU-GPU or TPU-TPU comparisons will be most fair", and CPU-GPU can be fair in some cases. Advice 3: report the number of evaluations N from Cdata + Ctrain + N tB/s = N tB, where tB is the baseline time per evaluation at the same accuracy and s is the speed-up (Methods 6.1.4, p. 11, Eq. 1). These three are advice, not rules.
- Elliptic baselines: for Poisson, Laplace and Helmholtz, a direct LU solve is fastest for small problems and multigrid for large ones. The suggested libraries are Eigen (LU) and HYPRE (multigrid) (Methods 6.1.4, p. 11-12).
- Evidence on small 2D Poisson problems: LU took 0.2, 0.4, 3 and 12 ms on 32 x 32, 64 x 64, 128 x 128 and 256 x 256 grids, 500 to 35 times faster than the MGPCG baseline of article 68 (SI, Article 68, p. 32-33). A 256 x 256 FEniCS MINRES solve with AMG took almost 20 s, against 12 ms for LU (SI, Article 14, p. 18). "Multigrid is a weak baseline relative to direct methods for sufficiently small problems."
- Physics-informed operator examples: physics-informed DeepONet (Wang et al., article 8) claimed to be up to 10^3 times faster. A finite-volume solver with 100 points gave 1% L2 error in 4.2e-4 s on a CPU, and solved 1000 PDEs in 1.2e-2 s on a GPU, which is ten times faster than the ML solver (SI, Article 8, p. 17; Table 2: "10x slower"). PINO (Li et al., article 12) passed rule 1 but failed rule 2. A DG solver at 3 x 3 reached 2-3% error in 0.035 s, 7 times slower than PINO (SI, Article 12, p. 17-18; Table 2: "7x faster").
- Repeat studies: in 9 of 10 cases the stronger baseline is at least 100 times faster than the original baseline, and in 7 of 10 it beats the ML solver (Sec. 2, p. 5; Table 2, p. 6).
- Reporting bias: 94.8% (220/232) of abstracts mention only positive results (Sec. 3, p. 6). In a random sample of 60 forward-problem PINN articles, 8% (5/60) report efficiency against standard solvers in the abstract and 12% (7/60) anywhere in the paper (Sec. 3, p. 6-7). Eight PINN articles that claimed wins were left out of that sample because of weak baselines or because they did not count optimization time (Methods 6.3, p. 13).
- On most PDEs, PINNs take "hours to days", against "a fraction of a second to minutes" for standard methods (Methods 6.3, p. 13).
- Limits stated by the authors: fluid-related forward problems only, reporting bias is supported by evidence but not proven, and Fig. 1 is an estimate (Sec. 4, p. 7-8). The suggested changes include preregistration and registered reports (Sec. 5, p. 9).

## Relevance to this project

- GC2 and NC1 (parametric break-even, full protocol): Advice 3 is the break-even count in units of time (Eq. 1). It is advice only, and the review does not report energy or apply it to PINNs. Our reading: our N* is the same formula, with setup energy and per-query energy added.
- GC4 (tuning and failures charged): the paper names the choices researchers are free to make and selective reporting, but it gives no rule for counting tuning or failed runs.
- NC5 and the choice of baseline: for small 2D Poisson grids, a direct LU solve may beat AMG, so our baseline check should include LU as well as AMG.
- The 79% figure is about ML solvers that are not PINNs. PINNs were left out because they are already known to lose on forward problems. Do not cite 79% as a PINN statistic.

## Check status and gaps

- Checked against arXiv v1, including the SI. Corrections to the old note: the rule quotes now have section and page locations from arXiv v1. The local file path is now `downloads/mcgreivy-hakim-2024-weak-baselines/` (the old note said `mcgreivy-2024-weak-baselines`), and the hash matches.
- We did not check the wording and section numbers in the Nature version. The authors changed six Table 1 entries after emailing the authors of those articles (Methods 6.1.4, p. 12), so the published table may differ from v1.
