# Chuang and Barba (2022): PINN pitfalls against a finite-difference solver

## Source

- Title: Experience report of physics-informed neural networks in fluid simulations: pitfalls and frustration
- Authors: Pi-Yueh Chuang, Lorena A. Barba
- Year and publication or preprint version: 2022, Proceedings of the 21st Python in Science Conference (SciPy 2022), pp. 28-36. Read version: arXiv:2205.14249v3 (2022-07-23), which carries the proceedings header and a DRAFT watermark. Crossref title search on 2026-11-30 returns DOI 10.25080/majora-212e5952-005, pages 28-36.
- DOI or source URL: https://doi.org/10.25080/majora-212e5952-005 ; preprint https://arxiv.org/abs/2205.14249
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of the arXiv v3 PDF; not yet read by a human member
- Access: full text (arXiv v3). The final proceedings PDF was not compared line by line.
- Local file: `downloads/chuang-barba-2022-pinn-pitfalls/chuang-barba-2022-pinn-pitfalls.pdf`, SHA-256 cf4080c2a83f542b4a9ca9d76bb179dfeb8bdf202e310334f6673b6ddb4d74c1

## Question and setting

Data-free PINNs (NVIDIA Modulus, PyTorch) used as a replacement for a classical CFD solver on two 2D incompressible Navier-Stokes cases: Taylor-Green vortex at Re = 100 and cylinder flow at Re = 200. The classical solver is PetIBM, a staggered-grid finite-difference code with MPI and GPU support. Single flow conditions only. Cost is wall-clock time; no energy.

## Claims we may use

- PINN: 6 hidden layers of 256 neurons, SiLU, Adam with PyTorch defaults, ExponentialLR with gamma 0.95^(1/10000); hyperparameters mostly Modulus defaults; "we did not conduct hyperparameter optimization, given the computational cost" (Sec. 3.2, p. 4).
- Taylor-Green PINN: 18,432 residual points and 18,432 initial-condition points per iteration, drawn from 18,432,000 pre-generated points each; trained up to 1 million iterations on 1, 2, 4 or 8 A100 80GB GPUs of one DGX-A100 node, weak scaling (Sec. 3.2, p. 4).
- Table 1 (p. 5): 85.0, 87.7, 89.1, 90.1 s per 1,000 iterations on 1, 2, 4, 8 GPUs; weak-scaling efficiency 100, 97, 95, 94%. More GPUs (more points) "did not accelerate the convergence" (Sec. 3.3, p. 4).
- PetIBM baseline: 1 K40 GPU and 6 CPU cores (Intel i7-5930K); 7 grids 2^k x 2^k, k = 4 to 10, time step 0.1/2^(k-4) (Sec. 3.2, p. 4). PINN in single precision, PetIBM in double; authors say this does not change their conclusions.
- Accuracy: L2 error norm on a 512 x 512 cell-center mesh against the analytical solution; only u is shown (Eq. 10, Fig. 4, p. 4-5). The PINN accuracy is "similar to that of the 16 x 16 simulation" (p. 4).
- Abstract: about 32 hours of PINN training to match a 16 x 16 finite-difference run that took under 20 seconds.
- Fig. 5 (p. 4-5): an accuracy of 1e-3 at t = 2 needs under 1 second with PetIBM (1 K40, 6 cores) but more than 8 hours for the PINN with at least 1 A100.
- Stop rule: training stopped "without a quantitative criterion or justification" (Sec. 3.3, p. 4).
- Authors limit the conclusion to one flow condition: PetIBM outperforms the PINN "for a specific flow condition"; a PINN can in principle cover several flow parameters in one run, which the study did not test (Sec. 3.4, p. 5).
- Fairness: problem size and workload for a PINN are not clearly defined, so a fair size match is unclear; the PINN ran on A100 GPUs while PetIBM ran on a 2013 K40 (Sec. 3.4, p. 6).
- Cylinder flow (failed run): two networks (256 and 512 neurons per layer), manual learning-rate changes, 8 A100 GPUs, 327,680 residual points per iteration in total, up to 64 hours wall time each; no vortex shedding; loss not converged (Sec. 4.2-4.3, p. 6-7). PetIBM run at 1485 x 720, time step 0.005, about 1.7 hours on 1 K40 and 6 cores (p. 7).
- Table 2 (p. 7): drag coefficient PetIBM 1.38, PINN 0.95; literature unsteady 1.25 and 1.34, steady 0.97 and 0.83. The PINN behaves like a steady solver.
- A design-of-experiments search was "not affordable for us" given cost and the number of hyperparameters (Sec. 4.4, p. 8).

## Relevance to this project

- GC1, GC3: wall-clock only, no energy, single flow condition.
- GC2, NC1: no parameter queries and no break-even; the PINN and baseline use different, unmatched hardware (A100 versus K40).
- GC4: the paper reports a failed case (cylinder flow, 2 x 64 GPU-hours on 8 GPUs) and states that tuning was not done for cost reasons, but no cost of failure or tuning is charged into any comparison. Our reading: it is direct evidence that failed-run cost can be large.
- GC5: Fig. 5 gives error against wall time, so several accuracy levels are visible; only the 1e-3 example and the 16 x 16 match are stated in text.
- Our reading: the 32 hours versus under 20 s figure is a time ratio of about 5,800 at matched accuracy, on different hardware.

## Check status and gaps

- Confirmed from the arXiv v3 full text. Correction to the old note: the solver is now confirmed as PetIBM; hardware for both sides is now recorded.
- Where the "32 hours" comes from (which GPU count) is not stated in the text; Fig. 5 shows only the 8-GPU PINN. Exact values in Fig. 4 and 5 were not digitized.
- Seeds and repeats are not reported.
