# Background papers (lower relevance, kept for later)

These papers came up in the 2026-11-17 literature searches. They have no paper note and only their abstract or a short passage was checked. Papers that matter for the current gaps have full notes instead and are listed in the [evidence table](../docs/literature/evidence-table.csv).

Rules for this file:

- Every entry was checked in Crossref (published papers) or on its arXiv page (preprints) on 2026-11-17. "Checked claim" is all we read, usually the abstract. Nothing else from these papers is verified.
- Before citing an entry in the report, write a full note using the [template](paper-note-template.md), and read the passage being cited.
- Adding an entry here is not a reason to widen the fixed scope.

Citation counts are OpenAlex `cited_by_count` on 2026-11-17.

## Peer-reviewed


### Bouza, Bugeau, Lannelongue (2023)

- **Citation:** How to estimate carbon footprint when training deep learning models? A guide and review. *Environmental Research Communications* 5(11):115014. [10.1088/2515-7620/acf81b](https://doi.org/10.1088/2515-7620/acf81b). Cites 242.
- **Checked claim (abstract):** Introduces and compares energy-tracking tools, comparing their estimates on two image-processing networks across server types, with advice on choosing a tool.
- **Use it if:** the report needs a short reference on carbon-tracking tools. Not about PDE solvers.

### Anzt, Tomov, Dongarra (2017)

- **Citation:** On the performance and energy efficiency of sparse linear algebra on GPUs. *International Journal of High Performance Computing Applications* 31(5):375-390 (online 2016). [10.1177/1094342016672081](https://doi.org/10.1177/1094342016672081). Cites 34.
- **Checked claim (abstract):** Compares performance and energy efficiency of sparse kernels (SpMV, SpMM) and a GPU LOBPCG eigensolver against a multi-threaded CPU version.
- **Use it if:** we discuss whether the classical solver's energy depends on CPU or GPU placement. Our classical solver is CPU SciPy, so this is context.

### Hesthaven, Rozza, Stamm (2016)

- **Citation:** *Certified Reduced Basis Methods for Parametrized Partial Differential Equations.* SpringerBriefs in Mathematics. [10.1007/978-3-319-22470-1](https://doi.org/10.1007/978-3-319-22470-1). Cites 1511.
- **Checked claim:** Title and metadata only; not read.
- **Use it if:** the report's limitations section notes that reduced-order models are a classical many-query alternative that our fixed scope does not test. Read the relevant chapter first.

### Lu, Meng, Mao, Karniadakis (2021)

- **Citation:** DeepXDE: A deep learning library for solving differential equations. *SIAM Review* 63(1):208-228. [10.1137/19M1274067](https://doi.org/10.1137/19M1274067). Crossref cited-by 2,470.
- **Checked claim (full text, Section 2):** PINN error splits into approximation, optimization, and generalization error; "for smooth PDE solutions L-BFGS can find a good solution with less iterations than Adam". Proposes residual-based adaptive refinement (RAR).
- **Use it if:** the report needs a citation for the three-part PINN error split. Moved here on 2026-11-17 from a short-lived note: Rathore et al. 2024 and Markidis 2021 already cover the optimizer point, and Wu et al. 2023 covers sampling.

### Wang, Li, Xu, et al. (2026), FD-Bench

- **Citation:** Haixin Wang, Ruoyan Li, Fred Xu, Fang Sun, Kaiqiao Han, Zijie Huang, Ching Chang, Xiao Luo, Wei Wang, Yizhou Sun. FD-Bench: A Modular and Fair Benchmark for Data-driven Fluid Simulation. *Proceedings of the 32nd ACM SIGKDD Conference on Knowledge Discovery and Data Mining* (KDD 2026). [10.1145/3770855.3817497](https://doi.org/10.1145/3770855.3817497). Cites 8.
- **Checked claim (abstract):** A benchmark for data-driven fluid models that claims "the first systematic framework for direct comparison with traditional numerical solvers", across 10 flow scenarios.
- **Use it if:** we need a recent example of a fair-comparison protocol against numerical solvers. It covers data-driven, time-dependent fluid models, not PINNs or energy.

### Bischof and Kraus (2025)

- **Citation:** Rafael Bischof, Michael A. Kraus. Multi-Objective Loss Balancing for Physics-Informed Deep Learning. *Computer Methods in Applied Mechanics and Engineering* 439:117914. [10.1016/j.cma.2025.117914](https://doi.org/10.1016/j.cma.2025.117914). Cites 401.
- **Checked claim (abstract):** Weighting of competing PINN loss terms matters; compares Learning Rate Annealing, GradNorm, and SoftAdapt, and proposes ReLoBRaLo, tested on Burgers, Kirchhoff plate, Helmholtz, and over 20 PINNacle PDEs.
- **Use it if:** we use soft boundary penalties (model-equations Candidate B) and need a loss-weighting method. Not needed with hard boundary enforcement.

### Luo et al. (2025)

- **Citation:** Kuang Luo, Jingshang Zhao, Yingping Wang, Jiayao Li, Junjie Wen, Jiong Liang, Henry Soekmadji, Shaolin Liao. Physics-informed neural networks for PDE problems: a comprehensive review. *Artificial Intelligence Review* 58(10):323. [10.1007/s10462-025-11322-7](https://doi.org/10.1007/s10462-025-11322-7). Cites 385.
- **Checked claim (abstract):** Review of PINN architectures, resampling, loss and activation functions, and feature embeddings.
- **Use it if:** a second recent review is wanted. Prefer Toscano et al. 2025 (which has a full note).

## Preprints (not peer-reviewed; context only)

### Nooraiepour, Both, Kadeethum, Sadeghnejad (2026)

- **Citation:** Partial Differential Equations in the Age of Machine Learning: A Critical Synthesis of Classical, Machine Learning, and Hybrid Methods. arXiv:2603.07655.
- **Checked claim (abstract):** Conceptual review contrasting classical and ML PDE methods, with an error budget and hybrid design principles. No measurements.
- **Use it if:** the introduction needs a recent overview. Prefer the peer-reviewed reviews that have full notes (Cuomo et al. 2022, Karniadakis et al. 2021).

### Chatain, Rizvi-Martel, Rabusseau, Oberman (2025)

- **Citation:** Numerical PDE solvers outperform neural PDE solvers. arXiv:2507.21269v1. No published version found on 2026-11-17 (gap analysis, Section 2).
- **Checked claim (abstract, 2026-11-12):** DeepFDM, a differentiable finite-difference model, reaches one to two orders of magnitude lower error than tested neural solvers with 10 to 20 times fewer training epochs.
- **Use it if:** the discussion mentions learned solvers built on classical stencils. Moved here on 2026-11-17: it is an unrefereed preprint about a method we do not use, and no project document cited it. Its note was removed; the PDF hash was df5693b2aa200d0dc39349bca8d0a779772d79fc6d9d3b45c2b380c7cab97ab4.

## Not kept

These came up in the searches but could not be checked on a primary page: the "PINNs rarely break even" claim attributed to arXiv:2511.04576, a Research Square meta-learning PINN preprint (rs-7497594), neuromorphic FEM energy papers, and a Springer chapter on CodeCarbon overestimation. Do not cite them from search summaries.
