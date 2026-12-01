# Khodak et al. (2026): One-shot acceleration of transient PDE solvers via online-learned preconditioners

## Source

- Title: One-shot acceleration of transient PDE solvers via online-learned preconditioners
- Authors: Mikhail Khodak, Min Ki Jung, Brian Wynne, Edmond Chow, Egemen Kolemen
- Year and publication or preprint version: we read arXiv:2509.08765v4 (20 Jul 2026). The arXiv record and a Crossref title search on 2026-11-30 both give Computer Physics Communications 327 (2026) 110304, issued October 2026. We did not read the journal text.
- DOI or source URL: https://doi.org/10.1016/j.cpc.2026.110304 ; https://arxiv.org/abs/2509.08765
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v4 text (main text and Appendix A). No team member has read it yet.
- Access: full text (arXiv v4, 27 PDF pages)
- Local file: `downloads/khodak-2026-online-preconditioners/khodak-2026-online-preconditioners.pdf`, SHA-256 8a693875ee3795114e770e0e16426fce50d2bcda22b37e805211ce63ba228d22

## Question and setting

The paper asks whether a solver can learn, during one time-dependent simulation, which preconditioner to use at each time step, using only its own wall-clock times as feedback. PCGBandit is an adversarial bandit (Tsallis-INF with lower-variance cost estimates) built into OpenFOAM's PCG solver for SPD systems. There is no neural network and no pretraining: "the number of samples required is zero" (Sec. 1, p. 2).

The choices are d = 33 settings: IC(0), ICT with eight drop thresholds from 10^-4 to 10^-0.5, and 24 settings of OpenFOAM's geometric agglomerated algebraic multigrid (four smoothers, coarsest level of 10/100/1000 cells, merge levels on or off) (Sec. 3.3, p. 10). There are six simulations: 3D DNS turbulence, 2D Pitz-Daily RANS, a Stefan problem, a dam-break, and two FreeMHD liquid-metal flows (Shercliff flow, fringing B-field). They range from n = 3.2e3 to 7.8e6 unknowns and from T = 2.5e3 to 1.1e6 linear solves (Table 1, p. 12). Cost is wall-clock time only.

## Claims we may use

- The baselines are IC(0) and OpenFOAM multigrid with the smoother used most often in the tutorials (IC(0)+Gauss-Seidel). Both get the same backstop, and agglomeration caching is off (Sec. 4, p. 12). Random settings and the best fixed setting in hindsight are also shown where the cost allows (p. 13).
- Hardware: "ten trials each on 2.8 GHz Intel Cascade Lake CPUs" (Sec. 4.1, p. 13). The four OpenFOAM tutorials use 1 CPU, and the two FreeMHD cases use 16 CPUs (Table 1, p. 12). The learner and the baselines run on the same machine type.
- The learning cost is inside the measured wall-clock time and is "so negligible that they are not discernible on the graphs" (Sec. 4.1, p. 14). The learner costs O(d) per step and does not grow with n (Sec. 3.2, p. 9).
- Failed solves are counted. When a setting hits the PCG iteration limit, PCG is run again with IC(0), and "this additional cost is counted towards the cost of the original configuration" (Sec. 3.4, p. 11).
- Break-even timesteps are defined as the step "after which the learner's cumulative cost is smaller than that of both baselines (IC(0) and multigrid) for the rest of the simulation" (Fig. 6 caption, p. 16). PCGBandit "usually breaks even around a thousand timesteps, and often needs a hundred or less" (Fig. 6, p. 16). The values are shown per seed in a figure, not in a table of numbers.
- On the harder cases, break-even usually grows with the number of settings d (Sec. 4.4 and Fig. 12, p. 19-20).
- Results: up to 1.5× less wall-clock time than fixed preconditioners, "while always being at least as fast as default settings" (Sec. 1, p. 3). In total wall-clock time, IC(0) and multigrid are each "around 1.5× or more slower on three tasks each", and on PCG time alone PCGBandit can be "more than 4× faster" (Sec. 4.1, p. 14). It does not beat the baselines on 3D DNS, where IC(0) is close to the best choice (p. 14).
- Using a FLOP-style cost estimate (Eq. 4) instead of wall-clock time makes runs repeatable and is "at most 1.2× worse on every task" (Sec. 4.3, p. 19-20). A FLOP-based estimate for multigrid "did not correlate well-enough with wallclock time" (footnote, p. 19).
- Accuracy: every preconditioner uses the same OpenFOAM convergence rule, but no tolerance value is printed. For ill-conditioned cases, solutions with different preconditioners can drift apart (Fig. A.14, p. 27).
- The authors note that using wall-clock feedback makes runs not repeatable, even with a fixed seed (Sec. 3.4, p. 11).

## Relevance to this project

- NC5 (warm-start break-even with training charged): this is a break-even for a learned solver part that counts all the learning cost, includes failed solves, uses a baseline at the level of AMG (OpenFOAM agglomerated multigrid) and repeats ten trials. But it is not neural, not trained on physics, and it measures run time only. Our reading: it is the closest example of the protocol we want for the warm-start part of our study, except that it has no energy and no trained model.
- GC4 (tuning and failures charged): failed solves are counted through the backstop. Tuning of the bandit itself (learning rate, set of choices) is not counted.
- GC1 and GC3 (metered energy, separate energy and runtime break-even): no energy is measured.
- Our reading: the "break-even timestep" counts steps within one run, not new parameter queries, so it answers a different question from our N*.
- The remark that FLOP estimates follow wall-clock time for ICT but not for multigrid supports measuring time and energy directly instead of counting operations.

## Check status and gaps

- Checked: the definitions, hardware, ten trials, how failed solves are counted, and d = 33.
- Break-even values come only from the figure text ("around a thousand", "a hundred or less"). Exact numbers for each case are not printed.
- The paper gives no solver tolerance values (they follow the OpenFOAM tutorial files).
- We did not read the journal version (CPC 327, 110304).
