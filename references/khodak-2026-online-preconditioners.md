# Khodak et al. (2026): One-shot acceleration of transient PDE solvers via online-learned preconditioners

## Source

- Title: One-shot acceleration of transient PDE solvers via online-learned preconditioners
- Authors: Mikhail Khodak, Min Ki Jung, Brian Wynne, Edmond Chow, Egemen Kolemen
- Year and publication or preprint version: arXiv:2509.08765v4 (20 Jul 2026), read. The arXiv record and a Crossref title search on 2026-11-30 both give Computer Physics Communications 327 (2026) 110304, issued October 2026. The journal text was not read.
- DOI or source URL: https://doi.org/10.1016/j.cpc.2026.110304 ; https://arxiv.org/abs/2509.08765
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of arXiv v4 (main text and Appendix A); not yet read by a human member
- Access: full text (arXiv v4, 27 PDF pages)
- Local file: `downloads/khodak-2026-online-preconditioners/khodak-2026-online-preconditioners.pdf`, SHA-256 8a693875ee3795114e770e0e16426fce50d2bcda22b37e805211ce63ba228d22

## Question and setting

Can a solver learn, during one transient simulation, which preconditioner to use at each time step, using only its own wall-clock feedback? PCGBandit is an adversarial bandit (Tsallis-INF with reduced-variance cost estimates) built into OpenFOAM's PCG solver for SPD systems. There is no neural network and no pretraining: "the number of samples required is zero" (Sec. 1, p. 2). The search space has d = 33 configurations: IC(0), ICT with eight drop thresholds from 10^-4 to 10^-0.5, and 24 settings of OpenFOAM's geometric agglomerated algebraic multigrid (four smoothers, coarsest level 10/100/1000 cells, merge levels on or off) (Sec. 3.3, p. 10). Six simulations: 3D DNS turbulence, 2D Pitz-Daily RANS, a Stefan problem, a dam-break, and two FreeMHD liquid-metal flows (Shercliff flow, fringing B-field), with n from 3.2e3 to 7.8e6 unknowns and T from 2.5e3 to 1.1e6 linear solves (Table 1, p. 12). Cost is wall-clock only.

## Claims we may use

- Baselines are IC(0) and OpenFOAM multigrid with the tutorials' most common smoother (IC(0)+Gauss-Seidel), both given the same backstop and with agglomeration caching off (Sec. 4, p. 12). Random configurations and the best fixed configuration in hindsight are also shown where cost allows (p. 13).
- Hardware: "ten trials each on 2.8 GHz Intel Cascade Lake CPUs" (Sec. 4.1, p. 13); 1 CPU for the four OpenFOAM tutorials, 16 CPUs for the two FreeMHD cases (Table 1, p. 12). Learner and baselines run on the same machine type.
- Learning cost is inside the measured wall-clock and is "so negligible that they are not discernible on the graphs" (Sec. 4.1, p. 14). The learner's cost is O(d) per step and does not grow with n (Sec. 3.2, p. 9).
- Failed solves are charged: when a configuration hits the PCG iteration cap, PCG is rerun with IC(0) and "this additional cost is counted towards the cost of the original configuration" (Sec. 3.4, p. 11).
- Break-even is defined as "the timestep after which the learner's cumulative cost is smaller than that of both baselines (IC(0) and multigrid) for the rest of the simulation" (Fig. 6 caption, p. 16). PCGBandit "usually breaks even around a thousand timesteps, and often needs a hundred or less" (Fig. 6, p. 16). Values are shown per seed in a figure; no table of numbers.
- Break-even typically grows with the number of configurations d on the harder cases (Sec. 4.4 and Fig. 12, p. 19-20).
- Results: up to 1.5× wall-clock reduction vs fixed preconditioners, "while always being at least as fast as default settings" (Sec. 1, p. 3); IC(0) and multigrid are "around 1.5× or more slower on three tasks each" in total wall-clock, and PCGBandit can be "more than 4× faster" on PCG time alone (Sec. 4.1, p. 14). It does not beat the baselines on 3D DNS, where IC(0) is near optimal (p. 14).
- A FLOP-style cost estimate (Eq. 4) in place of wall-clock gives reproducible runs and is "at most 1.2× worse on every task" (Sec. 4.3, p. 19-20). A FLOP-based multigrid estimate "did not correlate well-enough with wallclock time" (footnote, p. 19).
- Accuracy: the same OpenFOAM convergence criterion is used for all preconditioners; no numeric tolerance is printed. Solutions under different preconditioners can drift apart for ill-conditioned cases (Fig. A.14, p. 27).
- The authors note the wall-clock feedback makes runs not reproducible even with a fixed seed (Sec. 3.4, p. 11).

## Relevance to this project

- NC5: this is a break-even for a learned solver component that charges all learning cost, includes failed solves, uses an AMG-level baseline (OpenFOAM agglomerated multigrid) and repeats ten trials. It is not neural and not physics-trained, and it measures runtime only. Our reading: it is the closest example of the protocol we want for the warm-start arm, minus energy and minus a trained model.
- GC4: failed solves are charged through the backstop. Tuning of the bandit itself (learning rate, configuration space) is not charged.
- GC1 and GC3: no energy measurement.
- Our reading: the "break-even timestep" is a within-run count, not a count of new parameter queries; it answers a different question from our N*.
- The comment that FLOP estimates track wall-clock for ICT but not for multigrid is useful support for measuring time and energy directly rather than counting operations.

## Check status and gaps

- Confirmed: definitions, hardware, ten trials, backstop charging, d = 33.
- Break-even values are read only from figure text ("around a thousand", "a hundred or less"); exact per-case numbers are not printed.
- Numeric solver tolerances are not given in the paper (they follow the OpenFOAM tutorial files).
- Journal version (CPC 327, 110304) not read.
