# Background papers (lower relevance, kept for later)

These papers came up in the literature searches of 2026-11-17. None of them has a paper note. For each one we checked only the abstract or a short passage. Papers that matter for the current gaps have full notes instead and are listed in the [evidence table](../docs/literature/evidence-table.csv).

Rules for this file:

- Every entry was checked in Crossref (published papers) or on its arXiv page (preprints) on 2026-11-17. "What we read" is all we read, usually the abstract. Nothing else from these papers is checked.
- Before you cite an entry in the report, write a full note with the [template](paper-note-template.md) and read the passage you cite.
- An entry here is not a reason to widen the fixed scope.

Citation counts are OpenAlex `cited_by_count` on 2026-11-17.

## Peer-reviewed

### Bouza, Bugeau, Lannelongue (2023)

- Citation: How to estimate carbon footprint when training deep learning models? A guide and review. *Environmental Research Communications* 5(11):115014. [10.1088/2515-7620/acf81b](https://doi.org/10.1088/2515-7620/acf81b). Cited 242 times.
- What we read (abstract): the paper introduces energy-tracking tools and compares their estimates on two image-processing networks across server types. It gives advice on how to choose a tool.
- Use it if the report needs a short reference on carbon-tracking tools. It is not about PDE solvers.

### Anzt, Tomov, Dongarra (2017)

- Citation: On the performance and energy efficiency of sparse linear algebra on GPUs. *International Journal of High Performance Computing Applications* 31(5):375-390 (online 2016). [10.1177/1094342016672081](https://doi.org/10.1177/1094342016672081). Cited 34 times.
- What we read (abstract): the paper compares the speed and energy efficiency of sparse kernels (SpMV, SpMM) and a GPU LOBPCG eigensolver with a multi-threaded CPU version.
- Use it if we discuss whether the classical solver's energy depends on running it on a CPU or a GPU. Our classical solver is CPU SciPy, so this is only background.

### Hesthaven, Rozza, Stamm (2016)

- Citation: *Certified Reduced Basis Methods for Parametrized Partial Differential Equations.* SpringerBriefs in Mathematics. [10.1007/978-3-319-22470-1](https://doi.org/10.1007/978-3-319-22470-1). Cited 1511 times.
- What we read: title and metadata only. The book was not read.
- Use it if the limitations section says that reduced-order models are a classical option for many queries, and that our fixed scope does not test them. Read the relevant chapter first.

### Lu, Meng, Mao, Karniadakis (2021)

- Citation: DeepXDE: A deep learning library for solving differential equations. *SIAM Review* 63(1):208-228. [10.1137/19M1274067](https://doi.org/10.1137/19M1274067). Crossref cited-by 2,470.
- What we read (full text, Section 2): PINN error splits into approximation, optimization, and generalization error. The paper says "for smooth PDE solutions L-BFGS can find a good solution with less iterations than Adam". It proposes residual-based adaptive refinement (RAR).
- Use it if the report needs a citation for the three-part split of PINN error. It moved here on 2026-11-17 from a short-lived note, because Rathore et al. 2024 and Markidis 2021 already cover the optimizer point and Wu et al. 2023 covers sampling.

### Wang, Li, Xu, et al. (2026), FD-Bench

- Citation: Haixin Wang, Ruoyan Li, Fred Xu, Fang Sun, Kaiqiao Han, Zijie Huang, Ching Chang, Xiao Luo, Wei Wang, Yizhou Sun. FD-Bench: A Modular and Fair Benchmark for Data-driven Fluid Simulation. *Proceedings of the 32nd ACM SIGKDD Conference on Knowledge Discovery and Data Mining* (KDD 2026). [10.1145/3770855.3817497](https://doi.org/10.1145/3770855.3817497). Cited 8 times.
- What we read (abstract): a benchmark for data-driven fluid models across 10 flow cases. It claims "the first systematic framework for direct comparison with traditional numerical solvers".
- Use it if we need a recent example of a fair way to compare against numerical solvers. It covers data-driven, time-dependent fluid models, not PINNs, and it does not measure energy.

### Bischof and Kraus (2025)

- Citation: Rafael Bischof, Michael A. Kraus. Multi-Objective Loss Balancing for Physics-Informed Deep Learning. *Computer Methods in Applied Mechanics and Engineering* 439:117914. [10.1016/j.cma.2025.117914](https://doi.org/10.1016/j.cma.2025.117914). Cited 401 times.
- What we read (abstract): the weights given to the different PINN loss terms matter. The paper compares Learning Rate Annealing, GradNorm, and SoftAdapt, and proposes ReLoBRaLo. It tests them on Burgers, a Kirchhoff plate, Helmholtz, and more than 20 PINNacle PDEs.
- Use it if we use soft boundary penalties (Candidate B in the model equations) and need a way to weight the loss terms. It is not needed if the boundary conditions are built into the network.

### Luo et al. (2025)

- Citation: Kuang Luo, Jingshang Zhao, Yingping Wang, Jiayao Li, Junjie Wen, Jiong Liang, Henry Soekmadji, Shaolin Liao. Physics-informed neural networks for PDE problems: a comprehensive review. *Artificial Intelligence Review* 58(10):323. [10.1007/s10462-025-11322-7](https://doi.org/10.1007/s10462-025-11322-7). Cited 385 times.
- What we read (abstract): a review of PINN network designs, resampling, loss and activation functions, and feature embeddings.
- Use it if we want a second recent review. Toscano et al. 2025 is the better choice because it has a full note.

## Preprints (not peer-reviewed, background only)

### Nooraiepour, Both, Kadeethum, Sadeghnejad (2026)

- Citation: Partial Differential Equations in the Age of Machine Learning: A Critical Synthesis of Classical, Machine Learning, and Hybrid Methods. arXiv:2603.07655.
- What we read (abstract): a review that compares classical and machine-learning PDE methods in concept, with an error budget and design rules for hybrid methods. It has no measurements.
- Use it if the introduction needs a recent overview. The peer-reviewed reviews with full notes (Cuomo et al. 2022, Karniadakis et al. 2021) are the better choice.

### Chatain, Rizvi-Martel, Rabusseau, Oberman (2025)

- Citation: Numerical PDE solvers outperform neural PDE solvers. arXiv:2507.21269v1. No published version was found on 2026-11-17 (gap analysis, Section 2).
- What we read (abstract, 2026-11-12): DeepFDM, a differentiable finite-difference model, reaches one to two orders of magnitude lower error than the neural solvers it was tested against, with 10 to 20 times fewer training epochs.
- Use it if the discussion mentions learned solvers built on classical stencils. It moved here on 2026-11-17 because it is a preprint that has not been peer-reviewed, it is about a method we do not use, and no project document cited it. Its note was removed. The PDF hash was df5693b2aa200d0dc39349bca8d0a779772d79fc6d9d3b45c2b380c7cab97ab4.

## Not kept

These came up in the searches, but we could not check them on a primary page: the "PINNs rarely break even" claim credited to arXiv:2511.04576, a Research Square meta-learning PINN preprint (rs-7497594), papers on the energy of neuromorphic FEM, and a Springer chapter on CodeCarbon overestimating energy. Do not cite them from search summaries.
