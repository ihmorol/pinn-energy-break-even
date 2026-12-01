# Wang, Sankaran, Wang, Perdikaris (2023): An expert's guide to training PINNs

## Source

- Title: An Expert's Guide to Training Physics-informed Neural Networks
- Authors: Sifan Wang, Shyam Sankaran, Hanwen Wang, Paris Perdikaris
- Year and publication or preprint version: 2023 preprint, arXiv:2308.08468v1 (16 Aug 2023). A Crossref title and author search on 2026-11-30 found no published version, so treat it as not peer-reviewed.
- DOI or source URL: https://arxiv.org/abs/2308.08468
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full text. No team member has read it yet.
- Access: full text (36 pages). We read Sections 1 to 8, Appendices A to C and the hyperparameter Tables 6 to 13.
- Local file: `downloads/wang-2023-expert-guide/wang-2023-expert-guide.pdf`, SHA-256 afae5ab4ddf2a59b5fdf00516d0145ab1d0b09491e8d03e32be77610efbe0348

Page numbers below are PDF pages of the arXiv file.

## Question and setting

A recipe for training PINNs: scaling to remove units, Fourier features, random weight factorization (RWF), loss weights from gradient norms or the NTK, causal weights, and curriculum or time-marching training. It tests each part by removing it, on Allen-Cahn, advection (c = 80), Stokes flow, Kuramoto-Sivashinsky, the lid-driven cavity (Re 3200), and Navier-Stokes in a torus and around a cylinder. The code is a JAX library (jaxpi). Each run solves one problem, with no parametric queries. Accuracy is the relative L2 error. Run time in minutes is given for each row of the ablation tables. The GPU model, precision and energy are not reported.

## Claims we may use

- Algorithm 1 (p. 4): scale the problem to remove units; use an MLP with Fourier features and RWF, tanh and Glorot starting weights; use a weighted loss; draw new random points at each step; and set global weights from gradient norms every f steps with a moving average. Defaults: f = 1,000, alpha = 0.9 and epsilon = 1.0 (plus a gamma = 1.0 that is not defined anywhere else). The weights are not trained by back-propagation.
- Scale the problem so that inputs and outputs are of order one (Section 3, p. 3-5). Removing this step in the Stokes ablation raised the error from 5.41e-4 to 9.74e-1 (Table 4, p. 17).
- Recommended width 128 to 512 and depth 3 to 6, with tanh. "ReLU is not suitable since its second-order derivative is zero" (Section 4.1, p. 5).
- Fourier feature scale sigma in [1, 10] (Section 4.2, p. 6). For RWF, the text recommends mu = 0.5 or 1 and sigma = 0.1, while Algorithm 2 lists mu = 1.0, sigma = 0.1 (Section 4.3, p. 6).
- Gradient-norm weighting is the first choice. NTK weighting is more stable but costs more (Section 5.2, p. 8). The extra cost of updating the weights only now and then is very small (p. 8).
- Adam with a starting learning rate of 1e-3 and exponential decay, and no weight decay for forward problems (Section 6.1, p. 9).
- Collocation points are drawn at random in every run. Full-batch training "may result in over-fitting the PDE residuals" (Section 6.2, p. 9).
- Periodic boundary conditions are built in through a Fourier embedding (Section 6.3, p. 9-10). Dirichlet, Neumann and Robin conditions can be built in by changing the output, citing Sukumar and Srivastava (p. 10).
- Ablation defaults: MLP 4 x 256, tanh, Adam with lr 1e-3 and decay 0.9 every 2,000 steps, and a batch of 4,096 uniformly sampled points (Section 7, p. 10-11). The best results come from separate "extensive hyper-parameter sweeps" whose cost is not given (p. 11).
- Run times: Allen-Cahn with the full recipe reaches 5.84e-4 error in 16.26 min, against 12.93 min for the plain PINN (Table 2, p. 13). Advection 1.02e-2 in 9.18 min (Table 3, p. 15). Stokes 5.41e-4 in 9.51 min (Table 4, p. 17). KS 1.42e-4 in 13.33 min (Table 5, p. 19). Lid-driven cavity 1.34e-1 in 58.86 min (Table 11, p. 34). "GPU run time may vary" (Table 2 caption).
- Best errors (Table 1, p. 11): Allen-Cahn 5.37e-5, advection 6.88e-4, Stokes 8.04e-5, KS 1.61e-1, lid-driven cavity 1.58e-1 and NS torus 2.45e-1. The best setups use 200,000 to 300,000 training steps, batch 8,192, and a modified MLP of 4 to 5 x 256 (Tables 6 to 13, p. 31-36).
- Time-marching costs "considerably larger than one-shot learning" (Section 7.4, p. 18). Weak scaling is shown up to 256 GPUs, with 10,000 iterations and a batch of 40,960 per GPU (Fig. 2, p. 11).

## Relevance to this project

- It gives a default Adam schedule, input scaling, random resampling of points and a fallback for balancing the loss on the PINN side.
- GC4 (tuning and failures charged): the best results depend on hyperparameter sweeps whose runs and time are not reported. Our reading: this is the cost our cost record must count.
- Run times are given, but without the hardware, so the minutes cannot be compared across studies and give no energy. There is no classical solver. The paper matters for method choices only and does not support or weaken GC1 to GC3, GC5 or NC1 to NC5.
- The width range of 128 to 512 is meant for harder time-dependent flows than steady diffusion, so it is an upper limit for us.

## Check status and gaps

- Still a preprint on 2026-11-30, according to the Crossref search.
- The old note is confirmed. We corrected the RWF default (the text says mu 0.5 or 1; the old note gave only 1.0) and added the run times.
- The paper disagrees with itself in places: Algorithm 1 points to "Algorithm 2" for training, and Table 2 prints the plain-PINN error as "51.74 x 10^-1".
- Not reported: GPU model, floating-point precision, and seeds or repeat counts (single values without spread).
