# Chuang and Barba (2022): PINN pitfalls against a finite-difference solver

## Source

- Title: Experience report of physics-informed neural networks in fluid simulations: pitfalls and frustration
- Authors: Pi-Yueh Chuang, Lorena A. Barba
- Year and publication or preprint version: 2022, Proceedings of the 21st Python in Science Conference (SciPy 2022), pp. 28-36. We read arXiv:2205.14249v3 (2022-07-23), which has the proceedings header and a DRAFT watermark. A Crossref title search on 2026-11-30 gives DOI 10.25080/majora-212e5952-005, pages 28-36.
- DOI or source URL: https://doi.org/10.25080/majora-212e5952-005 ; preprint https://arxiv.org/abs/2205.14249
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v3 PDF. No team member has read it yet.
- Access: full text (arXiv v3). We did not compare it line by line with the final proceedings PDF.
- Local file: `downloads/chuang-barba-2022-pinn-pitfalls/chuang-barba-2022-pinn-pitfalls.pdf`, SHA-256 cf4080c2a83f542b4a9ca9d76bb179dfeb8bdf202e310334f6673b6ddb4d74c1

## Question and setting

The authors try data-free PINNs (NVIDIA Modulus, PyTorch) in place of a classical CFD solver on two 2D incompressible Navier-Stokes cases: the Taylor-Green vortex at Re = 100 and flow past a cylinder at Re = 200. The classical solver is PetIBM, a finite-difference code on a staggered grid that runs with MPI and on GPUs. Each case uses one flow condition only. Cost is wall-clock time. Energy is not measured.

## Claims we may use

- PINN setup: 6 hidden layers of 256 neurons, SiLU, Adam with PyTorch defaults, ExponentialLR with gamma 0.95^(1/10000). Most hyperparameters are Modulus defaults. The authors say "we did not conduct hyperparameter optimization, given the computational cost" (Sec. 3.2, p. 4).
- Taylor-Green PINN: each iteration uses 18,432 residual points and 18,432 initial-condition points, drawn from 18,432,000 points generated beforehand for each set. Training ran for up to 1 million iterations on 1, 2, 4 or 8 A100 80GB GPUs of one DGX-A100 node, with weak scaling (Sec. 3.2, p. 4).
- Table 1 (p. 5): 85.0, 87.7, 89.1 and 90.1 s per 1,000 iterations on 1, 2, 4 and 8 GPUs, a weak-scaling efficiency of 100, 97, 95 and 94%. More GPUs, and so more points, "did not accelerate the convergence" (Sec. 3.3, p. 4).
- PetIBM baseline: 1 K40 GPU and 6 CPU cores (Intel i7-5930K), on 7 grids of 2^k x 2^k with k = 4 to 10 and time step 0.1/2^(k-4) (Sec. 3.2, p. 4). The PINN runs in single precision and PetIBM in double. The authors say this does not change their conclusions.
- Accuracy is the L2 error norm against the analytical solution on a 512 x 512 cell-center mesh. Only u is shown (Eq. 10, Fig. 4, p. 4-5). The PINN's accuracy is "similar to that of the 16 x 16 simulation" (p. 4).
- The abstract says the PINN needed about 32 hours of training to match a 16 x 16 finite-difference run that took less than 20 seconds.
- Fig. 5 (p. 4-5): to reach an error of 1e-3 at t = 2, PetIBM needs less than 1 second (1 K40, 6 cores), while the PINN needs more than 8 hours on at least 1 A100.
- Stopping: training was stopped "without a quantitative criterion or justification" (Sec. 3.3, p. 4).
- The authors limit their conclusion to one flow condition. PetIBM beats the PINN "for a specific flow condition". They note that a PINN could cover several flow parameters in one training run, but the study did not test this (Sec. 3.4, p. 5).
- Fairness: it is not clear how to define problem size and workload for a PINN, so it is hard to match sizes fairly. The PINN also ran on A100 GPUs while PetIBM ran on a K40 from 2013 (Sec. 3.4, p. 6).
- Cylinder flow, which failed: two networks (256 and 512 neurons per layer), learning rate changed by hand, 8 A100 GPUs, 327,680 residual points per iteration in total, and up to 64 hours of wall time each. Neither showed vortex shedding, and the loss did not converge (Sec. 4.2-4.3, p. 6-7). PetIBM ran at 1485 x 720 with time step 0.005 and took about 1.7 hours on 1 K40 and 6 cores (p. 7).
- Table 2 (p. 7): drag coefficient is 1.38 for PetIBM and 0.95 for the PINN. Published values are 1.25 and 1.34 for unsteady flow and 0.97 and 0.83 for steady flow. The PINN behaves like a steady-flow solver.
- A design-of-experiments search was "not affordable for us" because of the cost and the number of hyperparameters (Sec. 4.4, p. 8).

## Relevance to this project

- GC1 and GC3 (metered energy, separate energy and runtime break-even): the paper reports wall-clock time only, with no energy, for one flow condition.
- GC2 and NC1 (parametric break-even, full protocol): there are no parameter queries and no break-even. The PINN and the baseline run on different hardware that is not matched (A100 against K40).
- GC4 (tuning and failures charged): the paper reports a failed case (cylinder flow, 2 x 64 hours on 8 GPUs) and says tuning was skipped because of cost. It does not add the cost of the failure or of tuning to any comparison. Our reading: this is direct evidence that a failed run can cost a lot.
- GC5 (two or more accuracy targets): Fig. 5 plots error against wall time, so several accuracy levels can be seen. The text states only the 1e-3 example and the 16 x 16 match.
- Our reading: 32 hours against less than 20 s is a time ratio of about 5,800 at matched accuracy, on different hardware.

## Check status and gaps

- Checked against the full arXiv v3 text. Correction to the old note: the solver is now confirmed as PetIBM, and the hardware for both sides is now recorded.
- The text does not say which GPU count the "32 hours" comes from. Fig. 5 shows only the 8-GPU PINN. We did not read exact values off Fig. 4 and Fig. 5.
- Seeds and repeat runs are not reported.
