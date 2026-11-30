# Markidis (2021): PINNs as Poisson solvers against PETSc

## Source

- Title: The Old and the New: Can Physics-Informed Deep-Learning Replace Traditional Linear Solvers?
- Authors: Stefano Markidis
- Year and publication or preprint version: 2021, Frontiers in Big Data 4:669097 (online 2021-11-19). Read version: arXiv:2103.09655v2 (2021-07-05), the latest arXiv version. Crossref title search on 2026-11-30 returns DOI 10.3389/fdata.2021.669097, volume 4.
- DOI or source URL: https://doi.org/10.3389/fdata.2021.669097 ; preprint https://arxiv.org/abs/2103.09655
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of the arXiv v2 PDF; not yet read by a human member
- Access: full text (arXiv v2). The published version was not compared.
- Local file: `downloads/markidis-2021-pinn-linear-solvers/markidis-2021-pinn-linear-solvers.pdf`, SHA-256 35e1c4b012e48acbbd96b53c5d379c83aacfe8691f39f4e0716fcb4333e9204c

## Question and setting

Tests PINNs (DeepXDE, TensorFlow) as solvers for the 2D Poisson equation on the unit square with Dirichlet conditions, varying depth, activation, collocation set and transfer learning. Then builds a hybrid: a PINN gives the coarse-grid solution, Gauss-Seidel refines it, and a simple multigrid-style V-cycle of interpolation plus one Gauss-Seidel sweep per finer grid reaches 512 x 512 or 1024 x 1024. Compared with petsc4py conjugate gradient. All runs on one dual-core Intel i5 laptop CPU; no GPU; no energy.

## Claims we may use

- Base PINN (Sec. 2.1, p. 7-8): 4 hidden layers of 50 tanh units, 128 x 128 Sobol points plus 4,000 boundary points (20,384 total), 10,000 Adam epochs at 0.001 then 13,000 L-BFGS-B epochs. Training error falls from 1.08E2 to 2.79E-5; Adam stalls at 5E-3 to 1E-2 after 2,000 epochs.
- Cost (Sec. 2.1, p. 8): training 6,380 s (about 1.5 h) on a dual-core Intel i5 2.9 GHz; petsc4py CG on a 128 x 128 grid on the same system needs 92.28 s "to converge to double-precision machine epsilon". Fig. 2 annotations read 46.4 and 59.9 minutes, which sum to about 6,380 s. The two runs are not at matched accuracy.
- PINN accuracy: maximum pointwise error "approximately 5E-3" (Sec. 2.1, p. 7); later called "approximately 1E-3" (Sec. 5, p. 16). The two statements conflict.
- Characterization (Sec. 3, p. 9-11): networks with four or more hidden layers perform alike in the first 500 epochs; activation is "the most impactful parameter"; LAAF-5 tanh best for smooth source, LAAF-10 sigmoid for non-smooth source; restarting with a larger data set did not reduce error.
- Transfer learning (Sec. 4, p. 11-13): starting from weights trained on another source term, 10 Adam epochs then L-BFGS-B; about two orders lower training error in under 1,000 epochs. The author calls it "a necessary operation to make PINN competitive".
- Hybrid setup (Sec. 5, p. 14-16): pre-trained network (2,000 Adam plus 5,000 L-BFGS-B epochs on another source), 100 x 100 points plus 2,000 boundary points, single precision for the PINN, double for Gauss-Seidel; L-BFGS-B stop at ftol = 1E-4 with at most 1,000 epochs. Loading pre-trained weights is called negligible; the pre-training time is not part of the reported timings.
- Hardware and software (Sec. 5, p. 16): 2.9 GHz dual-core Intel Core i5, 16 GB, macOS 10.15.7, Python 3.7.9, TensorFlow 2.4.0, SciPy 1.5.4, PETSc 3.14.2. Five repeats, arithmetic mean; std under 5% of the mean, so no error bars (p. 16-17).
- Fig. 10 (p. 17): 133 L-BFGS-B epochs reach ftol = 1E-4 in every hybrid run; Gauss-Seidel coarse-grid iterations 2,404 (512 grid, 64 coarse, delta 1E-6), 4,587 and 1,634 (1024 grid, 128 coarse, delta 1E-5 and 1E-4); CG iterations 12 (512, rtol 1E-3), 25 and 19 (1024, two rtol values). Times are shown only as bars (axis 0 to 160 s).
- Result (Sec. 5, p. 17-18): with a 64 x 64 coarse grid, plain Gauss-Seidel beats the PINN coarse solve; with 128 x 128 the hybrid is fastest; hybrid maximum error is of order 1E-4.
- Stated limit: "none of the methods and codes have been optimized nor compared at same accuracy (the stopping criteria are defined differently for different solvers)" (Sec. 5, p. 18).
- Conclusion: PINNs "are still far from competing with HPC solvers, such as PETSc CG" (Sec. 6, p. 18). GPUs were not used; L-BFGS-B in SciPy runs only on CPU.
- Motivation: many codes solve the same Poisson equation with a new source term each time step (Sec. 1, p. 2; Sec. 2, p. 3-4), but no count of solves at which training pays back is given.

## Relevance to this project

- GC1, GC3: time only, no energy; same CPU for both sides.
- GC2, NC1: no break-even; transfer learning is used per new source term, and the pre-training cost is not charged. The author's own limit says solvers were not compared at equal accuracy.
- NC5: the hybrid is a PINN-based coarse-grid start for a multigrid-style refinement, an early form of a physics-trained warm start. Our reading: it does not charge pre-training, measures time only, and its baseline is CG with no stated preconditioner, not AMG. It does not close NC5.
- GC4: five repeats for timings, but no seeds for training and no tuning cost.

## Check status and gaps

- Confirmed from arXiv v2. Corrections to the old note: the 92.28 s CG and 6,380 s PINN are on the same machine and not accuracy-matched (unchanged); added the 5E-3 versus 1E-3 conflict and the hybrid details.
- The PETSc preconditioner is not stated. Bar heights in Fig. 10 were not digitized; the mapping of iteration labels to bars follows the text layout and should be checked on the figure.
- Published version not compared.
