# Markidis (2021): PINNs as Poisson solvers against PETSc

## Source

- Title: The Old and the New: Can Physics-Informed Deep-Learning Replace Traditional Linear Solvers?
- Authors: Stefano Markidis
- Year and publication or preprint version: 2021, Frontiers in Big Data 4:669097 (online 2021-11-19). We read arXiv:2103.09655v2 (2021-07-05), the latest arXiv version. A Crossref title search on 2026-11-30 gives DOI 10.3389/fdata.2021.669097, volume 4.
- DOI or source URL: https://doi.org/10.3389/fdata.2021.669097 ; preprint https://arxiv.org/abs/2103.09655
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v2 PDF. No team member has read it yet.
- Access: full text (arXiv v2). We did not compare it with the published version.
- Local file: `downloads/markidis-2021-pinn-linear-solvers/markidis-2021-pinn-linear-solvers.pdf`, SHA-256 35e1c4b012e48acbbd96b53c5d379c83aacfe8691f39f4e0716fcb4333e9204c

## Question and setting

The paper tests PINNs (DeepXDE, TensorFlow) as solvers for the 2D Poisson equation on the unit square with Dirichlet conditions. It changes the depth, activation, set of collocation points and use of transfer learning. It then builds a hybrid: a PINN gives the solution on a coarse grid, Gauss-Seidel improves it, and a simple multigrid-style V-cycle (interpolation plus one Gauss-Seidel sweep on each finer grid) reaches 512 x 512 or 1024 x 1024. The comparison is petsc4py conjugate gradient. All runs are on one dual-core Intel i5 laptop CPU, with no GPU and no energy.

## Claims we may use

- Base PINN (Sec. 2.1, p. 7-8): 4 hidden layers of 50 tanh units, 128 x 128 Sobol points plus 4,000 boundary points (20,384 in total), 10,000 Adam epochs at 0.001 and then 13,000 L-BFGS-B epochs. The training error falls from 1.08E2 to 2.79E-5. Adam stops improving at 5E-3 to 1E-2 after 2,000 epochs.
- Cost (Sec. 2.1, p. 8): training takes 6,380 s (about 1.5 h) on a dual-core Intel i5 at 2.9 GHz. On the same machine, petsc4py CG on a 128 x 128 grid needs 92.28 s "to converge to double-precision machine epsilon". The Fig. 2 labels read 46.4 and 59.9 minutes, which add up to about 6,380 s. The two runs are not at matched accuracy.
- PINN accuracy: the largest pointwise error is "approximately 5E-3" (Sec. 2.1, p. 7). Later it is called "approximately 1E-3" (Sec. 5, p. 16). The two statements disagree.
- Tests of settings (Sec. 3, p. 9-11): networks with four or more hidden layers behave alike in the first 500 epochs. The activation is "the most impactful parameter". LAAF-5 tanh works best for a smooth source and LAAF-10 sigmoid for a non-smooth source. Restarting with a larger data set did not lower the error.
- Transfer learning (Sec. 4, p. 11-13): starting from weights trained on another source term, with 10 Adam epochs and then L-BFGS-B, gives about two orders of magnitude lower training error in fewer than 1,000 epochs. The author calls it "a necessary operation to make PINN competitive".
- Hybrid setup (Sec. 5, p. 14-16): a pre-trained network (2,000 Adam plus 5,000 L-BFGS-B epochs on another source), 100 x 100 points plus 2,000 boundary points, single precision for the PINN and double for Gauss-Seidel. L-BFGS-B stops at ftol = 1E-4 or after at most 1,000 epochs. Loading the pre-trained weights is said to take almost no time. The pre-training time is not part of the reported times.
- Hardware and software (Sec. 5, p. 16): 2.9 GHz dual-core Intel Core i5, 16 GB, macOS 10.15.7, Python 3.7.9, TensorFlow 2.4.0, SciPy 1.5.4, PETSc 3.14.2. Each timing is the mean of five runs. The std is under 5% of the mean, so there are no error bars (p. 16-17).
- Fig. 10 (p. 17): L-BFGS-B reaches ftol = 1E-4 in 133 epochs in every hybrid run. Gauss-Seidel coarse-grid iterations are 2,404 (512 grid, 64 coarse, delta 1E-6), and 4,587 and 1,634 (1024 grid, 128 coarse, delta 1E-5 and 1E-4). CG iterations are 12 (512, rtol 1E-3), and 25 and 19 (1024, two rtol values). Times are shown only as bars (axis 0 to 160 s).
- Result (Sec. 5, p. 17-18): with a 64 x 64 coarse grid, plain Gauss-Seidel beats the PINN coarse solve. With 128 x 128, the hybrid is fastest. The hybrid's largest error is of order 1E-4.
- Limit stated by the author: "none of the methods and codes have been optimized nor compared at same accuracy (the stopping criteria are defined differently for different solvers)" (Sec. 5, p. 18).
- Conclusion: PINNs "are still far from competing with HPC solvers, such as PETSc CG" (Sec. 6, p. 18). GPUs were not used, and L-BFGS-B in SciPy runs only on the CPU.
- Motivation: many codes solve the same Poisson equation with a new source term at every time step (Sec. 1, p. 2; Sec. 2, p. 3-4). But the paper gives no count of solves after which training pays for itself.

## Relevance to this project

- GC1 and GC3 (metered energy, separate energy and runtime break-even): time only, no energy, and the same CPU for both sides.
- GC2 and NC1 (parametric break-even, full protocol): no break-even. Transfer learning is used for each new source term, and the pre-training cost is not counted. The author says the solvers were not compared at equal accuracy.
- NC5 (warm-start break-even with training charged): the hybrid uses a PINN to start a multigrid-style refinement from the coarse grid, an early form of a physics-trained warm start. Our reading: it does not count pre-training, it measures time only, and its baseline is CG with no stated preconditioner, not AMG. It does not close NC5.
- GC4 (tuning and failures charged): the timings are repeated five times, but there are no training seeds and no tuning cost.

## Check status and gaps

- Checked against arXiv v2. The 92.28 s CG run and the 6,380 s PINN run are on the same machine and are not matched in accuracy, as the old note said. We added the 5E-3 against 1E-3 conflict and the hybrid details.
- The PETSc preconditioner is not stated. We did not read the bar heights in Fig. 10. Which iteration label goes with which bar follows the text layout and should be checked on the figure.
- We did not compare the published version.
