# Wang, Sankaran, Wang, Perdikaris (2023): An expert's guide to training PINNs

## Source

- Title: An Expert's Guide to Training Physics-informed Neural Networks
- Authors: Sifan Wang, Shyam Sankaran, Hanwen Wang, Paris Perdikaris
- Year and publication or preprint version: 2023 preprint, arXiv:2308.08468v1 (16 Aug 2023). Crossref title and author search on 2026-11-30 found no published version; treat as unrefereed.
- DOI or source URL: https://arxiv.org/abs/2308.08468
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read; not yet independently read by a human member
- Access: full text (36 pages); Sections 1 to 8, Appendices A to C and hyperparameter Tables 6 to 13 read
- Local file: `downloads/wang-2023-expert-guide/wang-2023-expert-guide.pdf`, SHA-256 afae5ab4ddf2a59b5fdf00516d0145ab1d0b09491e8d03e32be77610efbe0348

Page numbers below are PDF pages of the arXiv file.

## Question and setting

A training recipe for PINNs (non-dimensionalization, Fourier features, random weight factorization (RWF), gradient-norm or NTK loss weights, causal weights, curriculum or time-marching), with ablations on Allen-Cahn, advection (c = 80), Stokes flow, Kuramoto-Sivashinsky, lid-driven cavity (Re 3200), Navier-Stokes in a torus and around a cylinder. JAX library (jaxpi). Single solves, no parametric queries. Accuracy is relative L2 error. Run time in minutes is reported per ablation row; GPU model, precision and energy are not reported.

## Claims we may use

- Algorithm 1 (p. 4): non-dimensionalize; MLP with Fourier features and RWF, tanh, Glorot init; weighted loss; random sampling of points at each step; global weights from gradient norms every f steps with moving average. Defaults f = 1,000, alpha = 0.9, epsilon = 1.0 (also a gamma = 1.0 that is not defined elsewhere). Weights are not back-propagated.
- Non-dimensionalize so inputs and outputs are of order one (Section 3, p. 3-5). Removing it in the Stokes ablation raised error from 5.41e-4 to 9.74e-1 (Table 4, p. 17).
- Width 128 to 512 and depth 3 to 6 recommended; tanh; "ReLU is not suitable since its second-order derivative is zero" (Section 4.1, p. 5).
- Fourier feature scale sigma in [1, 10] (Section 4.2, p. 6). RWF: text recommends mu = 0.5 or 1 and sigma = 0.1; Algorithm 2 lists mu = 1.0, sigma = 0.1 (Section 4.3, p. 6).
- Gradient-norm weighting is the first choice; NTK weighting is more stable but costs more (Section 5.2, p. 8). Overhead of infrequent weight updates is negligible (p. 8).
- Adam with initial learning rate 1e-3 and exponential decay; no weight decay for forward problems (Section 6.1, p. 9).
- Random sampling of collocation points in all runs; full-batch training "may result in over-fitting the PDE residuals" (Section 6.2, p. 9).
- Hard periodic boundary conditions via Fourier embedding (Section 6.3, p. 9-10); Dirichlet, Neumann and Robin can be hard-enforced by output modification, citing Sukumar and Srivastava (p. 10).
- Ablation defaults: MLP 4 x 256, tanh, Adam lr 1e-3 with decay 0.9 every 2,000 steps, batch 4,096 uniformly sampled points (Section 7, p. 10-11). Best results come from separate "extensive hyper-parameter sweeps" that are not costed (p. 11).
- Run times: Allen-Cahn full pipeline 5.84e-4 error in 16.26 min versus plain PINN 12.93 min (Table 2, p. 13); advection 1.02e-2 in 9.18 min (Table 3, p. 15); Stokes 5.41e-4 in 9.51 min (Table 4, p. 17); KS 1.42e-4 in 13.33 min (Table 5, p. 19); lid-driven cavity 1.34e-1 in 58.86 min (Table 11, p. 34). "GPU run time may vary" (Table 2 caption).
- Best errors (Table 1, p. 11): Allen-Cahn 5.37e-5, advection 6.88e-4, Stokes 8.04e-5, KS 1.61e-1, lid-driven cavity 1.58e-1, NS torus 2.45e-1. Best configurations use 200,000 to 300,000 training steps, batch 8,192, modified MLP 4 to 5 x 256 (Tables 6 to 13, p. 31-36).
- Time-marching cost is "considerably larger than one-shot learning" (Section 7.4, p. 18). Weak scaling shown up to 256 GPUs, 10,000 iterations, batch 40,960 per GPU (Fig. 2, p. 11).

## Relevance to this project

- Default Adam schedule, input scaling, random resampling and loss-balancing fallback for the PINN side.
- GC4: the best results rely on hyperparameter sweeps whose runs and time are not reported. Our reading: this is the cost our ledger must charge.
- Run time is reported but without hardware, so the minutes are not comparable across studies and give no energy; no classical comparator. No bearing on GC1 to GC3, GC5 or NC1 to NC5 beyond method choice.
- The 128 to 512 width range targets harder time-dependent flows than steady diffusion; it is an upper bracket for us.

## Check status and gaps

- Still a preprint at 2026-11-30 per Crossref search.
- Old note confirmed; corrected the RWF default (text says mu 0.5 or 1; old note gave only 1.0) and added run times.
- Internal inconsistencies: Algorithm 1 refers to "Algorithm 2" for training, and Table 2 prints the plain-PINN error as "51.74 x 10^-1".
- Not reported: GPU model, floating-point precision, seeds or repeat counts (single values without spread).
