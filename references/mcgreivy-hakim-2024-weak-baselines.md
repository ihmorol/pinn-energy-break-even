# McGreivy and Hakim (2024): weak baselines in ML for PDEs

## Source

- Title: Weak baselines and reporting biases lead to overoptimism in machine learning for fluid-related partial differential equations
- Authors: Nick McGreivy, Ammar Hakim
- Year and publication or preprint version: 2024, Nature Machine Intelligence 6(10):1256-1269 (online 2024-09-25). Read version: arXiv:2407.07218v1 (2024-07-09), the only arXiv version, which includes the Supplementary Information. Crossref title search on 2026-11-30 returns DOI 10.1038/s42256-024-00897-5, volume 6, issue 10, pages 1256-1269.
- DOI or source URL: https://doi.org/10.1038/s42256-024-00897-5 ; preprint https://arxiv.org/abs/2407.07218
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of the arXiv v1 PDF (main text, Methods, Supplementary Information entries for the articles cited below); not yet read by a human member
- Access: full text (arXiv v1). The published Nature version was not read, so section numbers below are those of arXiv v1.
- Local file: `downloads/mcgreivy-hakim-2024-weak-baselines/mcgreivy-hakim-2024-weak-baselines.pdf`, SHA-256 65ce0348174cfc893dd4d870e2d798450de2ad157e1ce150ac4dfdabf6f2c20a

## Question and setting

A systematic review of articles that use ML to solve fluid-related PDEs (forward problems) and compare speed with a standard numerical method, plus ten reproductions with stronger baselines and a study of reporting bias. Search closed 2023-04-01. It runs no PINN-versus-solver experiment of its own.

## Claims we may use

- Rule 1: "make comparisons at either equal accuracy or equal runtime"; satisfy it by reducing the standard solver's resolution or iterations until accuracy or runtime is equal, or by showing that further reduction would be worse than the ML solver (Sec. 2, p. 3).
- Rule 2: "compare to an efficient numerical method", judged per PDE (Sec. 2, p. 3). Rule-2 failure counts include: replication with a better baseline (6 articles), weaker baseline in abstract than in results (3), 2D code for a 1D problem (1), slow implementation of a good method (1), implicit where explicit is faster (1), inefficient elliptic baseline (8), inefficient advection baseline (5) (Sec. 2, p. 3).
- The figure: of 82 included articles, 76 claim to outperform, 4 to underperform, 2 similar or mixed; "60/76 (79%)" get an X for rule 1 and/or rule 2 and so compare to a weak baseline; 2/76 (2.6%) get a warning; 14/76 (18.4%) pass (Sec. 2, p. 3-4; Table 1, p. 4-5).
- Why PINNs were excluded: (a) "standard numerical methods are known to outperform PINNs for solving forward problems" (citing Grossmann et al.), (b) the PINN literature is too large to review, (c) the few articles claiming PINN wins compare to weak baselines or "fail to account for the PINN optimization time" (Methods 6.1.2, p. 10; also Sec. 2, p. 3).
- Training cost: speed is "necessary, but not sufficient"; data generation and training costs are "unaccounted for" in speed comparisons (Sec. 1, p. 2).
- Recommendation 1: be cautious comparing general-purpose libraries with specialized ML solvers. Recommendation 2: justify the hardware choice; "Usually, GPU-GPU or TPU-TPU comparisons will be most fair", CPU-GPU can be fair in some contexts. Recommendation 3: report the number of evaluations N from Cdata + Ctrain + N tB/s = N tB, where tB is baseline time per evaluation at equivalent accuracy and s is the speed-up (Methods 6.1.4, p. 11, Eq. 1). These three are recommended, not required.
- Elliptic baselines: for Poisson, Laplace and Helmholtz, direct LU is most efficient for small problems and multigrid for large ones; suggested libraries Eigen (LU) and HYPRE (multigrid) (Methods 6.1.4, p. 11-12).
- Small 2D Poisson evidence: LU took 0.2, 0.4, 3 and 12 ms on 32 x 32, 64 x 64, 128 x 128 and 256 x 256 grids, 500 to 35 times faster than the MGPCG baseline of article 68 (SI, Article 68, p. 32-33); a 256 x 256 FEniCS MINRES with AMG solve of almost 20 s compares with 12 ms for LU (SI, Article 14, p. 18). "Multigrid is a weak baseline relative to direct methods for sufficiently small problems."
- Physics-informed operator examples: physics-informed DeepONet (Wang et al., article 8) claimed up to 10^3 times faster; a finite-volume solver with 100 points gave 1% L2 error in 4.2e-4 s on CPU, and 1000 PDEs in 1.2e-2 s on GPU, an order of magnitude faster than the ML solver (SI, Article 8, p. 17; Table 2: "10x slower"). PINO (Li et al., article 12) passed rule 1 but failed rule 2; a DG solver at 3 x 3 reached 2-3% error in 0.035 s, 7 times slower than PINO (SI, Article 12, p. 17-18; Table 2: "7x faster").
- Reproductions: in 9/10 cases the stronger baseline is at least two orders faster than the original; in 7/10 it beats the ML solver (Sec. 2, p. 5; Table 2, p. 6).
- Reporting bias: 94.8% (220/232) of abstracts mention only positive results (Sec. 3, p. 6). Of a random sample of 60 forward-problem PINN articles, 8% (5/60) report efficiency against standard solvers in the abstract and 12% (7/60) anywhere (Sec. 3, p. 6-7). Eight PINN articles claiming wins were excluded from that sample for weak baselines or not counting optimization time (Methods 6.3, p. 13).
- PINNs on most PDEs take "hours to days" against "a fraction of a second to minutes" for standard methods (Methods 6.3, p. 13).
- Authors' limits: fluid-related forward problems only; reporting bias shown by evidence, not proof; Fig. 1 is an estimate (Sec. 4, p. 7-8). Reforms suggested include preregistration and registered reports (Sec. 5, p. 9).

## Relevance to this project

- GC2, NC1: Recommendation 3 is the break-even count in time units (Eq. 1). It is a recommendation; the review does not report energy or apply it to PINNs. Our reading: our N* is the same formula with setup and per-query energy added.
- GC4: the paper names researcher degrees of freedom and selective reporting, but sets no rule for charging tuning or failed runs.
- NC5 and baseline choice: for small 2D Poisson grids, a direct LU solve may beat AMG; our baseline check should include LU as well as AMG.
- The 79% figure concerns non-PINN ML solvers; PINNs were excluded because they are already known to lose on forward problems. Do not cite 79% as a PINN statistic.

## Check status and gaps

- Confirmed from arXiv v1 including SI. Corrections to the old note: rule quotations now carry section and page locators from arXiv v1; the local file path is now `downloads/mcgreivy-hakim-2024-weak-baselines/` (old note said `mcgreivy-2024-weak-baselines`); the hash matches.
- Wording and section numbering in the Nature version were not checked. The authors changed six Table 1 entries after emailing authors (Methods 6.1.4, p. 12); the published table may differ from v1.
