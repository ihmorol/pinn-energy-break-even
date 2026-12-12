# Where each idea comes from

A map from every outside idea, value and term on the methodology sheets and step notes to its source: a paper, a standard method, software, or our own choice. Paper details come from the notes in `references/` (Crossref checked 2026-11-30). Written 2026-12-03 with AI assistance (Claude Code); a member still needs to check it. The printable version is [5-sources.pdf](5-sources.pdf).

**Legend.** ● we use it directly · ○ background or contrast · **core**: a claim or value rests on it · **support**: a design choice or check · **contrast**: closest earlier work we differ from.

**Citation rule (owner, 2026-12-03):** preprints give ideas but are not cited. *Cite* = journal or conference paper; *Idea only* = preprint or thesis, cite the published alternative instead.

## The map

| ID | Source | Type | Venue | Cite? | Weight | Problem | Classical | PINN | Gate, ref. | Energy | Cost, N* | Gap |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 | Liu et al. 2023 (DeepOHeat) | Conference | DAC 2023 | Cite (read published text first) | core | ● |  | ○ |  |  |  | ○ |
| S2 | Yu et al. 2025 (DeepOHeat-v1) | Preprint | arXiv | Idea only, do not cite | core | ● | ○ |  |  |  | ○ | ● |
| S3 | Raissi et al. 2019 | Journal | Journal of Computational Physics | Cite (read published text first) | support | ○ |  | ● |  |  |  |  |
| S4 | Li et al. 2006 (multigrid chip thermal) | Unknown | not found | Find it first | support |  | ○ |  |  |  |  |  |
| S5 | McGreivy & Hakim 2024 | Journal | Nature Machine Intelligence | Cite (read published text first) | core |  | ● |  | ● |  | ○ | ○ |
| S6 | Zhang et al. 2026 | Preprint | arXiv (footer says NeurIPS 2026, no proceedings record yet) | Idea only, do not cite | core |  | ● |  |  |  | ● | ● |
| S7 | Grossmann et al. 2024 | Journal | IMA Journal of Applied Mathematics | Cite (read published text first) | support |  |  | ● | ● |  |  |  |
| S8 | Sun et al. 2020 | Journal | Computer Methods in Applied Mechanics and Engineering | Cite (read published text first) | support |  |  | ● |  |  |  |  |
| S9 | Wang, Wang & Perdikaris 2021 | Journal | Science Advances | Cite (read published text first) | support |  |  | ● |  |  | ○ |  |
| S10 | Wang, Teng & Perdikaris 2021 | Journal | SIAM Journal on Scientific Computing | Cite (read published text first) | support |  |  | ● |  |  |  |  |
| S11 | Wang, Yu & Perdikaris 2022 | Journal | Journal of Computational Physics | Cite (read published text first) | support |  |  | ○ |  |  |  |  |
| S12 | Rathore et al. 2024 | Conference | ICML 2024 | Cite | core |  |  | ● |  |  |  |  |
| S13 | Xu et al. 2025 | Conference | NeurIPS 2025 | Cite | support |  |  | ● |  | ○ |  |  |
| S14 | Markidis 2021 | Journal | Frontiers in Big Data | Cite (read published text first) | support |  | ○ | ● |  |  |  |  |
| S15 | Urbán et al. 2025 | Journal | Journal of Computational Physics | Cite (read published text first) | support |  |  | ● |  |  |  |  |
| S16 | Wu et al. 2023 | Journal | Computer Methods in Applied Mechanics and Engineering | Cite (read published text first) | support |  |  | ● |  |  |  |  |
| S17 | Sukumar & Srivastava 2022 | Journal | Computer Methods in Applied Mechanics and Engineering | Cite (read published text first) | support |  |  | ● |  |  |  |  |
| S18 | Wang et al. 2023 (expert guide) | Preprint | arXiv | Idea only, do not cite | support |  |  | ○ |  |  |  |  |
| S19 | Krishnapriyan et al. 2021 | Conference | NeurIPS 2021 | Cite | support |  |  | ● | ○ |  |  | ○ |
| S20 | Hao et al. 2024 (PINNacle) | Conference | NeurIPS 2024, Datasets and Benchmarks | Cite | support |  |  | ● |  |  |  |  |
| S21 | Chuang & Barba 2022 | Conference | SciPy 2022 proceedings | Cite | core |  |  | ● |  |  | ● |  |
| S22 | Mishra & Molinaro 2022 | Journal | IMA Journal of Numerical Analysis | Cite (read published text first) | support |  |  | ○ |  |  | ● |  |
| S23 | De Ryck et al. 2024 | Conference | ICLR 2024 | Cite | support |  |  | ○ |  |  | ○ |  |
| S24 | Lazareva & Tarakanov 2026 | Preprint | arXiv | Idea only, do not cite | contrast |  |  | ○ |  |  | ○ | ○ |
| S25 | Khan et al. 2018 | Journal | ACM TOMPECS | Cite | core |  |  |  |  | ● |  |  |
| S26 | Yang et al. 2024 | Conference | SC24 | Cite | core |  |  |  |  | ● |  |  |
| S27 | Jay et al. 2023 | Conference | CCGrid 2023 | Cite | core |  |  |  |  | ● |  | ○ |
| S28 | Henderson et al. 2020 | Journal | Journal of Machine Learning Research | Cite | support |  |  |  |  | ● |  |  |
| S29 | Chung et al. 2025 (ML.ENERGY) | Conference | NeurIPS 2025, Datasets and Benchmarks | Cite | support |  |  |  |  | ● |  |  |
| S30 | Patterson et al. 2022 | Journal | IEEE Computer | Cite | support |  |  |  |  | ○ |  | ● |
| S31 | Huang et al. 2026 | Preprint | arXiv | Idea only, do not cite | core |  |  |  |  |  | ● | ● |
| S32 | Shapovalov 2026 | Preprint | engrXiv | Idea only, do not cite | core |  |  |  |  |  | ● | ● |
| S33 | Winkler & Stoll 2026 | Journal | Journal of Computational Science (we read arXiv v2) | Cite (read published text first) | contrast |  |  |  |  |  | ● | ○ |
| S34 | Li et al. 2026 (microfluidic PINN) | Preprint | arXiv | Idea only, do not cite | contrast |  |  |  |  |  | ○ | ● |
| S35 | Jediný 2025 (thesis) | Thesis | Bachelor's thesis, not peer reviewed | Idea only, do not cite | contrast |  |  |  |  | ○ |  | ● |
| S36 | Yoo et al. 2026 | Preprint | arXiv | Idea only, do not cite | contrast |  |  |  |  | ○ |  | ● |
| S37 | Eshaghi et al. 2026 (NOWS) | Journal | Computer Methods in Applied Mechanics and Engineering (we read arXiv v4) | Cite (read published text first) | core |  | ○ |  |  |  | ● | ● |

## A · The problem and the use case

### S1 · Liu et al. 2023 (DeepOHeat)

- **Paper:** *DeepOHeat: Operator Learning-based Ultra-fast Thermal Simulation in 3D-IC Design*. Z. Liu, Y. Li, J. Hu, X. Yu, S. Shiau, X. Ai, Z. Zeng, Z. Zhang. 60th ACM/IEEE Design Automation Conference (DAC), 2023. 10.1109/DAC56929.2023.10247998. Read: arXiv:2302.12949v1 HTML and the released code (read, not run).
- **Type:** Conference (DAC 2023) · **Cite:** Cite (read published text first). We read the arXiv HTML; check section numbers in the proceedings.
- **Note:** none yet · **weight:** core
- **What we took:**
  - Heat equation and boundary conditions: Eqs. (1), (2), (4), (5): convection on top and bottom, insulated sides.
  - The W0 cooling case (Sec. V-B): 1 × 1 × 0.55 mm chip, k = 0.1 W/(m K), HTC range 333.33 to 1000 W/(m² K), 0.000625 W.
  - From the released code: heat layer at 0.25 to 0.30 mm; Robin length range [0.1, 0.3] mm; their scaling T = 293.15 + 25u.
  - The use-case gap: about 2 h training and 1000× faster inference, but training not included in the speedup and no energy.
- **Used in:** Overview 1; equations panels 1 to 3, 10, 12; steps 5, 6, 34; configs/w0-*.toml [problem]
- **Defend:** W0 is their published case, not our invention; we changed only the scaling (θ without offset), which is equivalent.
- **Check:** No note in references/ yet (model-equations Sec. 12 holds the details).

### S2 · Yu et al. 2025 (DeepOHeat-v1)

- **Paper:** *DeepOHeat-v1: Efficient Operator Learning for Fast and Trustworthy Thermal Simulation and Optimization in 3D-IC Design*. X. Yu, Z. Liu, H. Li, Y. Li, X. Ai, Z. Zeng, I. Young, Z. Zhang. arXiv:2504.03955v2, 10 Oct 2025. arXiv 2504.03955. Read: arXiv v2 and the released code (no licence file, so not copied).
- **Type:** Preprint (arXiv) · **Cite:** Idea only, do not cite. Preprint. The W1 chip values come only from here. **Instead cite:** DeepOHeat (S1, conference) for the equations and boundary conditions; describe W1 as our own test chip, not a cited result.
- **Note:** none yet · **weight:** core
- **What we took:**
  - Layered heat equation, Eq. (2), and the three-layer chip (Sec. VI-B1): k = 20, 1, 1 W/(m K), layers 0.10, 0.05, 0.40 mm.
  - Ten sources C0 to C9 at 0.5, 1 and 2 mW, "400 tiles on a 100 × 100 grid"; heat layer at 0.10 to 0.15 mm (code).
  - The many-query use: a 1000-step simulated-annealing floorplan search (Sec. VI-C); W1b comes from it.
  - GMRES + AMG reference on a 101 × 101 × 56 grid; network output as GMRES first guess (Sec. V-C): the idea behind our warm start.
- **Used in:** Overview 1, 14; equations panels 1, 2; steps 5, 6, 55, 64, 72, 77
- **Defend:** W1 is their chip with one fixed layout; pairing it with the DAC HTC range is our choice. Their warm start used an unpreconditioned solver from a random guess; ours starts the error-matched AMG solver.
- **Check:** Preprint, no note in references/ yet; component shape still to check against their data files.

### S3 · Raissi et al. 2019

- **Paper:** *Physics-informed neural networks: A deep learning framework for solving forward and inverse problems involving nonlinear partial differential equations*. M. Raissi, P. Perdikaris, G. E. Karniadakis. Journal of Computational Physics 378:686-707, 2019. 10.1016/j.jcp.2018.10.045. Read: arXiv:1711.10561v1 (Part I only).
- **Type:** Journal (Journal of Computational Physics) · **Cite:** Cite (read published text first). We read the arXiv Part I only.
- **Note:** [references/raissi-2019-pinn.md](../../references/raissi-2019-pinn.md) · **weight:** support
- **What we took:**
  - The PINN idea: a network trained on the residual of the equation and its conditions.
  - The viscous Burgers' setup used for the optional W3.
- **Used in:** Steps 34 to 37, 74; research plan W3
- **Defend:** Standard origin of the method; we do not claim it.

### S4 · Li et al. 2006 (multigrid chip thermal)

- **Paper:** *Cited as an established full-chip multigrid thermal solver*. Li et al.. 2006, as cited in methodology Sec. 4. No DOI recorded.
- **Type:** Unknown (not found) · **Cite:** Find it first. No full citation in the workspace. **Instead cite:** DeepOHeat-v1's AMG reference is a preprint, so a published multigrid chip-thermal source is still needed.
- **Note:** none yet · **weight:** support
- **What we took:**
  - Multigrid is an established full-chip thermal solver, which is why CG + AMG is a strong baseline here.
- **Used in:** Methodology Sec. 4; equation sheet answer 3
- **Defend:** Supports choosing AMG; DeepOHeat-v1's own AMG reference supports it too.
- **Check:** No note and no full citation in the workspace: find and read it before citing.


## B · Fair comparison and the classical baseline

### S5 · McGreivy & Hakim 2024

- **Paper:** *Weak baselines and reporting biases lead to overoptimism in machine learning for fluid-related partial differential equations*. N. McGreivy, A. Hakim. Nature Machine Intelligence 6(10):1256-1269, 2024. 10.1038/s42256-024-00897-5. Read: arXiv:2407.07218v1 with Supplementary Information.
- **Type:** Journal (Nature Machine Intelligence) · **Cite:** Cite (read published text first). We read arXiv v1 with the Supplementary Information.
- **Note:** [references/mcgreivy-hakim-2024-weak-baselines.md](../../references/mcgreivy-hakim-2024-weak-baselines.md) · **weight:** core
- **What we took:**
  - Rule 1: compare at equal accuracy or equal runtime; Rule 2: compare with an efficient numerical method (Sec. 2, p. 3).
  - 60 of 76 articles (79 %) that claimed to beat a standard method used a weak baseline (Table 1).
  - LU was fastest on small elliptic grids, multigrid on large ones (Methods 6.1.4); setup + N × cost formula (Eq. 1).
- **Used in:** Overview 7; Q&A 4; steps 31 to 33; classical sweep
- **Defend:** Our error-matched sweep is how we meet their two rules.

### S6 · Zhang et al. 2026

- **Paper:** *Breakeven complexity: A new perspective on neural partial differential equation solvers*. Y. Zhang, N. Roberts, T. Marwah, et al.. arXiv:2605.15399v2, 2026 (footer: NeurIPS 2026). arXiv 2605.15399.
- **Type:** Preprint (arXiv (footer says NeurIPS 2026, no proceedings record yet)) · **Cite:** Idea only, do not cite. Becomes a conference paper only if a NeurIPS 2026 record appears; recheck. **Instead cite:** McGreivy & Hakim (S5) rule 1 for error matching; Winkler & Stoll (S33) for a published break-even.
- **Note:** [references/zhang-2026-breakeven-complexity.md](../../references/zhang-2026-breakeven-complexity.md) · **weight:** core
- **What we took:**
  - Error-matched classical setting: coarsen by factors of 2 until the cheapest one reaching the learned model's error (Eq. 2).
  - Break-even across six PDE families, data-trained models, same hardware; average and worst-case N\* (Sec. 4.4).
  - Hyperparameter sweeps not counted (App. B): the gap we close for physics-trained models.
- **Used in:** Steps 4, 32, 33, 76, 79; methodology Sec. 4
- **Defend:** Closest work for G3; we do the map for physics-trained models, in energy, with tuning counted.
- **Check:** Preprint: recheck for a published version before submission.

### S7 · Grossmann et al. 2024

- **Paper:** *Can Physics-Informed Neural Networks beat the Finite Element Method?*. T. G. Grossmann, U. J. Komorowska, J. Latz, C.-B. Schönlieb. IMA Journal of Applied Mathematics 89(1):143-174, 2024. 10.1093/imamat/hxae011.
- **Type:** Journal (IMA Journal of Applied Mathematics) · **Cite:** Cite (read published text first). We read arXiv v1.
- **Note:** [references/grossmann-2024-pinn-vs-fem.md](../../references/grossmann-2024-pinn-vs-fem.md) · **weight:** support
- **What we took:**
  - Training loss as mean squared PDE, boundary and initial residuals (Sec. 2.2).
  - Relative L2 error on one common mesh (Sec. 3.1).
  - Adam with points resampled each epoch, then L-BFGS on one fixed point set.
- **Used in:** Equations panels 7, 8, 9; steps 37, 42, 43
- **Defend:** Our loss and error measure follow this peer-reviewed PINN-versus-FEM study.


## C · The PINN and how it is trained

### S8 · Sun et al. 2020

- **Paper:** *Surrogate Modeling for Fluid Flows Based on Physics-Constrained Deep Learning Without Simulation Data*. L. Sun, H. Gao, S. Pan, J.-X. Wang. Computer Methods in Applied Mechanics and Engineering 361:112732, 2020. 10.1016/j.cma.2019.112732.
- **Type:** Journal (Computer Methods in Applied Mechanics and Engineering) · **Cite:** Cite (read published text first). We read the arXiv preprint.
- **Note:** [references/sun-2020-surrogate-no-data.md](../../references/sun-2020-surrogate-no-data.md) · **weight:** support
- **What we took:**
  - Parameters as extra network inputs, trained from physics only, no simulation data: our parametric PINN design.
  - Small tanh/Swish networks (3 × 20).
- **Used in:** Overview 8; steps 35, 37
- **Defend:** Parametric physics-only PINNs are established; we do not claim them.

### S9 · Wang, Wang & Perdikaris 2021

- **Paper:** *Learning the solution operator of parametric partial differential equations with physics-informed DeepONets*. S. Wang, H. Wang, P. Perdikaris. Science Advances 7(40):eabi8605, 2021. 10.1126/sciadv.abi8605.
- **Type:** Journal (Science Advances) · **Cite:** Cite (read published text first). We read the arXiv preprint.
- **Note:** [references/wang-wang-perdikaris-2021-pi-deeponet.md](../../references/wang-wang-perdikaris-2021-pi-deeponet.md) · **weight:** support
- **What we took:**
  - Adam with learning-rate decay of 0.9 every 1000 steps (our lr_decay_rate and lr_decay_steps).
  - Physics-only parametric training took 0.15 to 9.25 GPU-hours; the 1000× claim is inference only.
- **Used in:** Equations panel 8; configs [train]; step 42
- **Defend:** Shows why inference speedups alone are not a break-even.

### S10 · Wang, Teng & Perdikaris 2021

- **Paper:** *Understanding and Mitigating Gradient Flow Pathologies in Physics-Informed Neural Networks*. S. Wang, Y. Teng, P. Perdikaris. SIAM Journal on Scientific Computing 43(5):A3055-A3081, 2021. 10.1137/20M1318043.
- **Type:** Journal (SIAM Journal on Scientific Computing) · **Cite:** Cite (read published text first). We read the arXiv preprint.
- **Note:** [references/wang-2021-gradient-pathologies.md](../../references/wang-2021-gradient-pathologies.md) · **weight:** support
- **What we took:**
  - Soft boundary terms make loss terms compete; weights are hard to pick (Sec. 2.2 to 2.5).
  - tanh networks, rate 10⁻³ with decay; stiffness limits the rate.
- **Used in:** Training pipeline C1, C9; steps 37, 42
- **Defend:** Why loss weights are a declared, counted tuning setting.

### S11 · Wang, Yu & Perdikaris 2022

- **Paper:** *When and why PINNs fail to train: A neural tangent kernel perspective*. S. Wang, X. Yu, P. Perdikaris. Journal of Computational Physics 449:110768, 2022. 10.1016/j.jcp.2021.110768.
- **Type:** Journal (Journal of Computational Physics) · **Cite:** Cite (read published text first). We read the arXiv preprint.
- **Note:** [references/wang-2022-pinn-ntk-failure.md](../../references/wang-2022-pinn-ntk-failure.md) · **weight:** support
- **What we took:**
  - Boundary and residual terms converge at different rates (Sec. 3 to 6).
- **Used in:** Training pipeline C1
- **Defend:** Background for soft-constraint risk.

### S12 · Rathore et al. 2024

- **Paper:** *Challenges in Training PINNs: A Loss Landscape Perspective*. P. Rathore, W. Lei, Z. Frangella, L. Lu, M. Udell. ICML 2024, PMLR 235. no DOI (arXiv 2402.01868).
- **Type:** Conference (ICML 2024) · **Cite:** Cite.
- **Note:** [references/rathore-2024-loss-landscape.md](../../references/rathore-2024-loss-landscape.md) · **weight:** core
- **What we took:**
  - Adam then L-BFGS does better than either alone (Sec. 6); L-BFGS memory 100, strong Wolfe line search.
  - L-BFGS can stop on a failed line search with the gradient still large: our optimizer_stalled label.
  - Good error needs near-zero loss; loss alone does not certify error (Sec. 4).
- **Used in:** Equations panel 8; Q&A 12; steps 43, 44
- **Defend:** Our two-phase recipe and stop labels come from here.

### S13 · Xu et al. 2025

- **Paper:** *FP64 is All You Need: Rethinking Failure Modes in Physics-Informed Neural Networks*. C. Xu, D. Liu, A. Nassereldine, J. Xiong. NeurIPS 2025, pp. 158613-158634. 10.52202/085713-4785.
- **Type:** Conference (NeurIPS 2025) · **Cite:** Cite.
- **Note:** [references/xu-2025-fp64.md](../../references/xu-2025-fp64.md) · **weight:** support
- **What we took:**
  - In FP32, PyTorch L-BFGS stops on rounding noise (tolerance below FP32 epsilon) (Sec. 5.2).
  - FP64 overhead of 1.1 to 1.3× was on an H100 (Sec. 5.5).
- **Used in:** Equations answer 6; step 19; configs tolerance_grad, tolerance_change
- **Defend:** Why we train in float64 and measure the FP32/FP64 step cost on our GPU.

### S14 · Markidis 2021

- **Paper:** *The Old and the New: Can Physics-Informed Deep-Learning Replace Traditional Linear Solvers?*. S. Markidis. Frontiers in Big Data 4:669097, 2021. 10.3389/fdata.2021.669097.
- **Type:** Journal (Frontiers in Big Data) · **Cite:** Cite (read published text first). We read arXiv v2.
- **Note:** [references/markidis-2021-pinn-linear-solvers.md](../../references/markidis-2021-pinn-linear-solvers.md) · **weight:** support
- **What we took:**
  - On 2D Poisson, Adam plateaus near 5 × 10⁻³ to 10⁻² training error; L-BFGS-B takes it to 2.79 × 10⁻⁵.
  - Sobol collocation points.
- **Used in:** Equations answer 6; step 42
- **Defend:** Evidence that the second-order phase does the accuracy work.

### S15 · Urbán et al. 2025

- **Paper:** *Unveiling the optimization process of Physics Informed Neural Networks: How accurate and competitive can PINNs be?*. J. F. Urbán, P. Stefanou, J. A. Pons. Journal of Computational Physics 523:113656, 2025. 10.1016/j.jcp.2024.113656.
- **Type:** Journal (Journal of Computational Physics) · **Cite:** Cite (read published text first). We read arXiv v3.
- **Note:** [references/urban-2025-optimization.md](../../references/urban-2025-optimization.md) · **weight:** support
- **What we took:**
  - Small networks (2 to 3 × 20 to 30) reach high accuracy with a better optimizer.
- **Used in:** Equations panel 5 (3 × 32 candidate); step 35
- **Defend:** Why a small network is a fair, strong start (it also keeps e_P low).

### S16 · Wu et al. 2023

- **Paper:** *A comprehensive study of non-adaptive and residual-based adaptive sampling for physics-informed neural networks*. C. Wu, M. Zhu, Q. Tan, Y. Kartha, L. Lu. Computer Methods in Applied Mechanics and Engineering 403:115671, 2023. 10.1016/j.cma.2022.115671.
- **Type:** Journal (Computer Methods in Applied Mechanics and Engineering) · **Cite:** Cite (read published text first). We read arXiv v1.
- **Note:** [references/wu-2023-adaptive-sampling.md](../../references/wu-2023-adaptive-sampling.md) · **weight:** support
- **What we took:**
  - Grids sample worst; low-discrepancy (Sobol) and resampling work well for smooth solutions.
- **Used in:** Equations panel 8; steps 42, 43
- **Defend:** Basis for resampling in Adam and a Sobol set for L-BFGS.

### S17 · Sukumar & Srivastava 2022

- **Paper:** *Exact imposition of boundary conditions with distance functions in physics-informed deep neural networks*. N. Sukumar, A. Srivastava. Computer Methods in Applied Mechanics and Engineering 389:114333, 2022. 10.1016/j.cma.2021.114333.
- **Type:** Journal (Computer Methods in Applied Mechanics and Engineering) · **Cite:** Cite (read published text first). We read arXiv v2.
- **Note:** [references/sukumar-2022-exact-bc.md](../../references/sukumar-2022-exact-bc.md) · **weight:** support
- **What we took:**
  - Building conditions into the network output instead of the loss.
- **Used in:** Loss panel 7 ("the cos map"); pinn.Model sides = transform
- **Defend:** Our −cos(πt) side map is a simple case of exact imposition for the insulated sides.

### S18 · Wang et al. 2023 (expert guide)

- **Paper:** *An Expert's Guide to Training Physics-informed Neural Networks*. S. Wang, S. Sankaran, H. Wang, P. Perdikaris. arXiv:2308.08468v1, 2023. arXiv 2308.08468.
- **Type:** Preprint (arXiv) · **Cite:** Idea only, do not cite. Preprint. **Instead cite:** Wang, Teng & Perdikaris (S10) for tanh and rate decay; Glorot & Bengio 2010 for the initialization.
- **Note:** [references/wang-2023-expert-guide.md](../../references/wang-2023-expert-guide.md) · **weight:** support
- **What we took:**
  - Scale inputs to order one; tanh, Glorot; gradient-norm weights as a fallback.
- **Used in:** Equations panel 5 (input map to [−1, 1]); training pipeline C10
- **Defend:** Preprint: used only for detail, the rule rests on peer-reviewed sources.
- **Check:** Preprint.

### S19 · Krishnapriyan et al. 2021

- **Paper:** *Characterizing possible failure modes in physics-informed neural networks*. A. S. Krishnapriyan, A. Gholami, S. Zhe, R. M. Kirby, M. W. Mahoney. NeurIPS 2021. no DOI (arXiv 2109.01050).
- **Type:** Conference (NeurIPS 2021) · **Cite:** Cite.
- **Note:** [references/krishnapriyan-2021-failure-modes.md](../../references/krishnapriyan-2021-failure-modes.md) · **weight:** support
- **What we took:**
  - Failure grows with the PDE coefficient (convection error 1.08 × 10⁻² to 9.61 × 10⁻¹ as β goes 10 to 40).
  - At least 10 seeds in their study.
- **Used in:** Q&A 2 (corners in the held-out set); steps 26, 74
- **Defend:** Why the hardest corner of the parameter box is always tested.

### S20 · Hao et al. 2024 (PINNacle)

- **Paper:** *PINNacle: A Comprehensive Benchmark of Physics-Informed Neural Networks for Solving PDEs*. Z. Hao, J. Yao, C. Su, et al.. NeurIPS 2024 Datasets and Benchmarks, pp. 76721-76774. 10.52202/079017-2442.
- **Type:** Conference (NeurIPS 2024, Datasets and Benchmarks) · **Cite:** Cite.
- **Note:** [references/hao-2024-pinnacle.md](../../references/hao-2024-pinnacle.md) · **weight:** support
- **What we took:**
  - 3 seeds per setting; rate 10⁻² spikes, 10⁻³ is stable; parametric cases retrain per parameter.
- **Used in:** Steps 42, 45 (at least 3 seeds)
- **Defend:** Our seed minimum matches a standard benchmark; we report failure counts, not rates.

### S21 · Chuang & Barba 2022

- **Paper:** *Experience report of physics-informed neural networks in fluid simulations: pitfalls and frustration*. P.-Y. Chuang, L. A. Barba. Proceedings of SciPy 2022, pp. 28-36. 10.25080/majora-212e5952-005.
- **Type:** Conference (SciPy 2022 proceedings) · **Cite:** Cite.
- **Note:** [references/chuang-barba-2022-pinn-pitfalls.md](../../references/chuang-barba-2022-pinn-pitfalls.md) · **weight:** core
- **What we took:**
  - Training was stopped "without a quantitative criterion" (by judgment).
  - A failed run of 64 hours on 8 A100 GPUs was reported but not counted.
- **Used in:** Steps 44, 45; training pipeline C15, C16
- **Defend:** Why our stop rule is frozen and failed runs are counted (G2).

### S22 · Mishra & Molinaro 2022

- **Paper:** *Estimates on the generalization error of Physics Informed Neural Networks (PINNs) for approximating PDEs*. S. Mishra, R. Molinaro. IMA Journal of Numerical Analysis 43(1):1-43, 2023. 10.1093/imanum/drab093.
- **Type:** Journal (IMA Journal of Numerical Analysis) · **Cite:** Cite (read published text first). We read arXiv v3.
- **Note:** [references/mishra-molinaro-2022-generalization.md](../../references/mishra-molinaro-2022-generalization.md) · **weight:** support
- **What we took:**
  - 360 settings × 5 retrains, keeping the lowest training loss: selection has a cost.
- **Used in:** Training pipeline C16; step 39
- **Defend:** Tuning and selection are real costs, so they enter S_P.

### S23 · De Ryck et al. 2024

- **Paper:** *An operator preconditioning perspective on training in physics-informed machine learning*. T. De Ryck, F. Bonnet, S. Mishra, E. de Bézenac. ICLR 2024. no DOI (arXiv 2310.05801).
- **Type:** Conference (ICLR 2024) · **Cite:** Cite.
- **Note:** [references/deryck-2024-operator-preconditioning.md](../../references/deryck-2024-operator-preconditioning.md) · **weight:** support
- **What we took:**
  - Training steps to a tolerance grow like κ ln(1/ε) in a linear model (Thm. 2.3).
- **Used in:** Methodology Sec. 8 (candidate predictor input); training pipeline C8
- **Defend:** Why tightening 10⁻² to 10⁻³ can raise S_P sharply; a candidate predictor input.

### S24 · Lazareva & Tarakanov 2026

- **Paper:** *Loss-Conditional PINNs for Parametric PDE Families*. A. Lazareva, A. Tarakanov. arXiv:2606.04420v1, 2026. 10.48550/arxiv.2606.04420.
- **Type:** Preprint (arXiv) · **Cite:** Idea only, do not cite. Preprint; used only as contrast. **Instead cite:** none needed (contrast only).
- **Note:** [references/lazareva-2026-loss-conditional-pinn.md](../../references/lazareva-2026-loss-conditional-pinn.md) · **weight:** contrast
- **What we took:**
  - Physics-only break-even of K* ≈ 3.5 to 58 instances with 4 seeds, against retrained PINNs, not a classical solver (Table 8).
  - FiLM conditioning as an alternative to input concatenation.
- **Used in:** Q&A 8; training pipeline C14
- **Defend:** Shows break-even is studied for PINNs, but not against a classical solver or in energy.
- **Check:** docs/training-pipeline.md C14 says FiLM gave about 10 times lower error; the current note does not show that figure. Recheck the paper before citing it (the Q&A sheet no longer states it).


## D · Measuring energy

### S25 · Khan et al. 2018

- **Paper:** *RAPL in Action: Experiences in Using RAPL for Power Measurements*. K. N. Khan, M. Hirki, T. Niemi, J. K. Nurminen, Z. Ou. ACM TOMPECS 3(2), article 9, 2018. 10.1145/3177754.
- **Type:** Journal (ACM TOMPECS) · **Cite:** Cite. Read the accepted manuscript.
- **Note:** [references/khan-2018-rapl-in-action.md](../../references/khan-2018-rapl-in-action.md) · **weight:** core
- **What we took:**
  - RAPL-to-plug regression error (MAPE) 1.7 to 4.3 % on Haswell and Sandy Bridge (Table 3).
  - "A two-minute warm up period should be enough" (Sec. 5.3).
  - Counter wraps about every 52 min at 84 W (Sec. 6.2): we poll and add wraps.
- **Used in:** Equations panel 10; Q&A 3; steps 15 to 17
- **Defend:** Why RAPL is an acceptable meter and how we avoid wrap errors.
- **Check:** Intel CPUs: our AMD CPU's RAPL is model-based (see S27).

### S26 · Yang et al. 2024

- **Paper:** *Accurate and Convenient Energy Measurements for GPUs: A Detailed Study of NVIDIA GPU's Built-In Power Sensor*. Z. Yang, K. Adámek, W. Armour. SC24, pp. 1-17, 2024. 10.1109/SC41406.2024.00028.
- **Type:** Conference (SC24) · **Cite:** Cite. We read arXiv v3; the SC24 title differs.
- **Note:** [references/yang-2024-nvml-power-sensor.md](../../references/yang-2024-nvml-power-sensor.md) · **weight:** core
- **What we took:**
  - The GPU power sensor samples only part of the runtime.
  - Run at least 5 s, do four trials with random delays, drop the rise-time samples (Sec. 5.1).
- **Used in:** Equations panel 10; Q&A 14; steps 54
- **Defend:** Our GPU block rules are their published mitigation.

### S27 · Jay et al. 2023

- **Paper:** *An experimental comparison of software-based power meters: focus on CPU and GPU*. M. Jay, V. Ostapenco, L. Lefèvre, D. Trystram, A.-C. Orgerie, B. Fichel. CCGrid 2023, pp. 106-118. 10.1109/CCGrid57682.2023.00020.
- **Type:** Conference (CCGrid 2023) · **Cite:** Cite. We read the HAL version.
- **Note:** [references/jay-2023-software-power-meters.md](../../references/jay-2023-software-power-meters.md) · **weight:** core
- **What we took:**
  - On AMD Zen, RAPL values come from a model.
  - RAPL/NVML tools miss part of wall power (slope 1.17 to 1.18 against a wall meter).
  - CodeCarbon gave "almost twice" the CPU energy of other RAPL tools.
- **Used in:** Q&A 3; steps 15, 18
- **Defend:** Why we use counters directly, label AMD RAPL as model-based, and want a wall-meter check.

### S28 · Henderson et al. 2020

- **Paper:** *Towards the Systematic Reporting of the Energy and Carbon Footprints of Machine Learning*. P. Henderson, J. Hu, J. Romoff, E. Brunskill, D. Jurafsky, J. Pineau. Journal of Machine Learning Research 21(248), 2020. jmlr.org/papers/v21/20-312.
- **Type:** Journal (Journal of Machine Learning Research) · **Cite:** Cite.
- **Note:** [references/henderson-2020-energy-reporting.md](../../references/henderson-2020-energy-reporting.md) · **weight:** support
- **What we took:**
  - On a shared node RAPL reports the whole machine, including other people's jobs.
  - Report what the measurement covers (boundary and accounting).
- **Used in:** Steps 18, 49
- **Defend:** Why no other jobs run during trials and why we declare one boundary.

### S29 · Chung et al. 2025 (ML.ENERGY)

- **Paper:** *The ML.ENERGY Benchmark: Toward Automated Inference Energy Measurement and Optimization*. J.-W. Chung, J. J. Ma, R. Wu, et al.. NeurIPS 2025 Datasets and Benchmarks, pp. 121191-121219. 10.52202/085713-3652.
- **Type:** Conference (NeurIPS 2025, Datasets and Benchmarks) · **Cite:** Cite.
- **Note:** [references/chung-2025-ml-energy-benchmark.md](../../references/chung-2025-ml-energy-benchmark.md) · **weight:** support
- **What we took:**
  - Energy of a batch divided by its size (Eq. 1): our per-query cost = block energy ÷ queries.
- **Used in:** Equations panel 10, 11; step 59
- **Defend:** The block-average method is published practice; their GPU-only boundary is not ours.

### S30 · Patterson et al. 2022

- **Paper:** *The Carbon Footprint of Machine Learning Training Will Plateau, Then Shrink*. D. Patterson et al.. IEEE Computer 55(7):18-28, 2022. 10.1109/MC.2022.3148714.
- **Type:** Journal (IEEE Computer) · **Cite:** Cite.
- **Note:** [references/patterson-2022-carbon-plateau.md](../../references/patterson-2022-carbon-plateau.md) · **weight:** support
- **What we took:**
  - An earlier carbon estimate was 88× too high against the measured value (284 against 3.2 tCO2e).
- **Used in:** Gap analysis G1
- **Defend:** Why estimates are not enough: the case for metering (G1).


## E · Break-even, cost accounting and the gaps

### S31 · Huang et al. 2026

- **Paper:** *Classical, Machine Learning, and Hybrid Solvers for Partial Differential Equations: An Evidence-Weighted Review and Decision Framework*. Y. Huang, X. Wang, S. Yao, F. Zeng, W. Peng. arXiv:2610.32911v1, 2026. arXiv 2610.32911.
- **Type:** Preprint (arXiv) · **Cite:** Idea only, do not cite. Preprint. Formula, tuning cost and the low advance estimate come from here. **Instead cite:** McGreivy & Hakim (S5, Eq. 1) and Winkler & Stoll (S33, Eqs. 26, 27) for the formula; Mishra & Molinaro (S22) for selection cost; the low advance estimate has no published source.
- **Note:** [references/huang-2026-solver-review.md](../../references/huang-2026-solver-review.md) · **weight:** core
- **What we took:**
  - The break-even form cost(N) = setup + N × per-query cost (Eq. 1); decision rules (Sec. 6).
  - A hyperparameter search multiplies training cost (Sec. 4.5).
  - Their own advance estimate was about 3 to 30 times too low against measurement.
- **Used in:** Equations panel 11; steps 4, 24, 41, 65, 79
- **Defend:** We cite the formula as theirs (not ours); their low estimate motivates checking our predictor (G4).
- **Check:** Preprint.

### S32 · Shapovalov 2026

- **Paper:** *Selecting PINNs and neural operators for repeated engineering analysis*. V. Shapovalov. engrXiv preprint, 2026. 10.31224/8628.
- **Type:** Preprint (engrXiv) · **Cite:** Idea only, do not cite. Preprint. **Instead cite:** Chuang & Barba (S21) and Mishra & Molinaro (S22) show failed and selection runs cost real compute.
- **Note:** [references/shapovalov-2026-selecting-pinns-operators.md](../../references/shapovalov-2026-selecting-pinns-operators.md) · **weight:** core
- **What we took:**
  - Setup cost "includes data generation, preprocessing, architecture searches, unsuccessful runs, and final training" (Sec. 5).
  - Choose "the least costly complete workflow that meets the declared accuracy", failures included (Sec. 8).
- **Used in:** Equations panel 11 (S_P); steps 4, 58, 79
- **Defend:** Recommends our full ledger but does not measure it: we measure it (G2).
- **Check:** Preprint.

### S33 · Winkler & Stoll 2026

- **Paper:** *No Free Lunch in Flow Surrogates under Time-Varying Boundary Conditions: A Two-Regime Study*. G. Winkler, M. Stoll. arXiv:2607.23667v2; Journal of Computational Science 102:103075 (2027 issue). 10.1016/j.jocs.2026.103075.
- **Type:** Journal (Journal of Computational Science (we read arXiv v2)) · **Cite:** Cite (read published text first). Published version found by Crossref; we read only arXiv v2.
- **Note:** [references/winkler-stoll-2026-flow-surrogates.md](../../references/winkler-stoll-2026-flow-surrogates.md) · **weight:** contrast
- **What we took:**
  - Break-even formula (Eqs. 26, 27); break-even near 70 and 646 queries with training simulations counted, configuration search not (Table 4).
- **Used in:** Steps 4, 79; gap analysis G2
- **Defend:** Another existing break-even; ours adds matched accuracy, energy and counted tuning.

### S34 · Li et al. 2026 (microfluidic PINN)

- **Paper:** *Parameterized Physics-Informed Neural Networks for Efficient Simulation of Embedded Microfluidic Chip Cooling*. W. Li, Z. Jiang, B. Song. arXiv:2611.10666v1, 2026. 10.48550/arxiv.2611.10666.
- **Type:** Preprint (arXiv) · **Cite:** Idea only, do not cite. Preprint; closest PINN break-even (contrast). **Instead cite:** Winkler & Stoll (S33) as the published break-even to contrast with.
- **Note:** [references/li-2026-parametric-pinn-microfluidic.md](../../references/li-2026-parametric-pinn-microfluidic.md) · **weight:** contrast
- **What we took:**
  - Physics-only parametric PINN covers its training cost "after approximately 108 design evaluations" by wall-clock against COMSOL (p. 17).
- **Used in:** Step 3; gap analysis G2
- **Defend:** Closest PINN break-even: accuracy not matched (5.6 to 8.1 % off), different hardware, no energy, no seeds.
- **Check:** Preprint.

### S35 · Jediný 2025 (thesis)

- **Paper:** *Machine Learning Approach to the Solution of Reaction-Diffusion Equations in Low-Temperature Plasma*. F. Jediný. Bachelor's thesis, Charles University, 2025. hdl 20.500.11956/202974.
- **Type:** Thesis (Bachelor's thesis, not peer reviewed) · **Cite:** Idea only, do not cite. Not peer reviewed; treated like a preprint (owner to confirm). **Instead cite:** Patterson et al. (S30) and Jay et al. (S27) show why estimates are not enough.
- **Note:** [references/jediny-2025-pinn-fdm-plasma-thesis.md](../../references/jediny-2025-pinn-fdm-plasma-thesis.md) · **weight:** contrast
- **What we took:**
  - PINN against finite differences with energy estimated from chip power ratings (TDP), GPU against one CPU core.
- **Used in:** Steps 3, 15; Q&A 3
- **Defend:** The closest PINN energy comparison, and it is estimated, not metered: G1.

### S36 · Yoo et al. 2026

- **Paper:** *Energy-efficient operation of neural operators for virtual sensing*. J. Yoo, S. Roy, S. Chakraborty, S. B. Alam. arXiv:2609.30580v1, 2026. arXiv 2609.30580.
- **Type:** Preprint (arXiv) · **Cite:** Idea only, do not cite. Preprint; contrast only. **Instead cite:** Jay et al. (S27) and Yang et al. (S26) for counter use.
- **Note:** [references/yoo-2026-energy-inference.md](../../references/yoo-2026-energy-inference.md) · **weight:** contrast
- **What we took:**
  - Hardware-counter energy, but only for neural-operator inference, with no classical solver.
- **Used in:** Gap analysis G1
- **Defend:** Shows counters are used, but never for both methods: G1.
- **Check:** Preprint.

### S37 · Eshaghi et al. 2026 (NOWS)

- **Paper:** *NOWS: Neural Operator Warm Starts for Accelerating Iterative Solvers*. M. S. Eshaghi, C. Anitescu, N. Valizadeh, Y. Wang, X. Zhuang, T. Rabczuk. Computer Methods in Applied Mechanics and Engineering 458:118989, 2026. 10.1016/j.cma.2026.118989.
- **Type:** Journal (Computer Methods in Applied Mechanics and Engineering (we read arXiv v4)) · **Cite:** Cite (read published text first). Published version found by Crossref; we read only arXiv v4.
- **Note:** [references/eshaghi-2026-nows-warm-start.md](../../references/eshaghi-2026-nows-warm-start.md) · **weight:** core
- **What we took:**
  - Network output as the CG first guess; runtime break-even of 14 to 434 solves (Tables S4, S5).
- **Used in:** Overview 14, 16; steps 55, 64, 77
- **Defend:** Warm starts exist; ours is physics-only, in energy, against an AMG-level solver, with seeds (G5).

## F · Standard methods

| Method | What it does here | Type | Reference to cite | Where |
|---|---|---|---|---|
| Fourier's law and Newton cooling | Heat flux −k∇T; convection −k ∂T/∂n = h(T − T_amb): the Robin condition | Textbook | any heat transfer textbook | Equations panels 2, 3 |
| Finite volume with harmonic face k | Two half-cell resistances in series give the conductance across a layer joint | Book | S. V. Patankar, Numerical Heat Transfer and Fluid Flow, Hemisphere, 1980 | Classical panel 6; step 31 |
| Conjugate gradient | Iterative solve for symmetric positive definite systems | Journal | M. R. Hestenes, E. Stiefel, J. Res. Natl. Bur. Stand. 49(6), 1952 | Classical panel 6 |
| Algebraic multigrid (smoothed aggregation) | Preconditioner that makes CG steps few on elliptic problems | Journal | P. Vaněk, J. Mandel, M. Brezina, Computing 56(3), 1996 | Classical panel 6 |
| Method of manufactured solutions | Pick an exact answer, derive its source, check the observed order | Journal | P. J. Roache, J. Fluids Eng. 124(1), 2002 | Steps 20, 21 |
| Richardson extrapolation and GCI | Reference error from three grids; safety factor 1.25 | Journal | L. F. Richardson, Phil. Trans. R. Soc. A 210, 1911; P. J. Roache, J. Fluids Eng. 116(3), 1994 | Equations panel 9; step 29 |
| Relative L2 error | ‖θ − θ_ref‖ / ‖θ_ref‖ on one grid | Standard | standard; Grossmann et al. 2024 (S7) uses it | Equations panel 9 |
| Sobol sequences | Low-discrepancy points for parameter sets and the L-BFGS set | Journal | I. M. Sobol', USSR Comput. Math. Math. Phys. 7(4), 1967 | Equations panel 5, 8 |
| Glorot (Xavier) initialization | Starting weights scaled by layer size | Conference | X. Glorot, Y. Bengio, AISTATS 2010 | Equations panel 5 |
| Adam | First-order optimizer with moving averages | Conference | D. P. Kingma, J. Ba, ICLR 2015 | Equations panel 8 |
| L-BFGS and strong Wolfe line search | Quasi-Newton optimizer from recent curvature; step-length rule | Journal | D. C. Liu, J. Nocedal, Math. Program. 45, 1989; P. Wolfe, SIAM Review 11(2), 1969 | Equations panel 8 |
| Percentile bootstrap | Resample data to get an interval for N\* | Journal | B. Efron, Ann. Statist. 7(1), 1979 | Equations panel 11; step 62 |

## Preprint ideas: what to cite instead

| Idea from | Type | Cite instead |
|---|---|---|
| S2 Yu et al. 2025 (DeepOHeat-v1) | Preprint | DeepOHeat (S1, conference) for the equations and boundary conditions; describe W1 as our own test chip, not a cited result |
| S4 Li et al. 2006 (multigrid chip thermal) | Unknown | DeepOHeat-v1's AMG reference is a preprint, so a published multigrid chip-thermal source is still needed |
| S6 Zhang et al. 2026 | Preprint | McGreivy & Hakim (S5) rule 1 for error matching; Winkler & Stoll (S33) for a published break-even |
| S18 Wang et al. 2023 (expert guide) | Preprint | Wang, Teng & Perdikaris (S10) for tanh and rate decay; Glorot & Bengio 2010 for the initialization |
| S24 Lazareva & Tarakanov 2026 | Preprint | none needed (contrast only) |
| S31 Huang et al. 2026 | Preprint | McGreivy & Hakim (S5, Eq. 1) and Winkler & Stoll (S33, Eqs. 26, 27) for the formula; Mishra & Molinaro (S22) for selection cost; the low advance estimate has no published source |
| S32 Shapovalov 2026 | Preprint | Chuang & Barba (S21) and Mishra & Molinaro (S22) show failed and selection runs cost real compute |
| S34 Li et al. 2026 (microfluidic PINN) | Preprint | Winkler & Stoll (S33) as the published break-even to contrast with |
| S35 Jediný 2025 (thesis) | Thesis | Patterson et al. (S30) and Jay et al. (S27) show why estimates are not enough |
| S36 Yoo et al. 2026 | Preprint | Jay et al. (S27) and Yang et al. (S26) for counter use |

These usual sources are not in `references/` or the evidence table yet. Add a note before citing them.

## G · Software

| Package | What we use | Code |
|---|---|---|
| SciPy 1.18.1 | splu (LU), spilu (ILU), cg with rtol, stats.qmc.Sobol, stats.bootstrap (percentile), optimize.curve_fit, RegularGridInterpolator | classical.py, problems.py, crossover.py |
| PyAMG 5.4.1 | smoothed_aggregation_solver and ruge_stuben_solver as CG preconditioners (V-cycle) | classical.py |
| PyTorch 2.15.0 | nn, Adam, LBFGS (strong Wolfe), autograd, inference_mode, quasirandom.SobolEngine | pinn.py |
| nvidia-ml-py 13.615.71 | NVML total GPU energy (nvmlDeviceGetTotalEnergyConsumption, Volta or newer) | measure.py |
| Linux powercap (kernel v6.18 docs) | RAPL counters energy_uj and max_energy_range_uj; AMD families map to package and core zones | measure.py |
| Zeus v0.17.0 (design only) | window begin and end with GPU sync, RAPL wrap tracking; not a dependency | measure.py design |

## H · Our own choices

| Choice | Why | Status | Where written |
|---|---|---|---|
| Scaled rise θ = (T − T_amb)/ΔT_ref, p = k/h in mm | Rise is 0.3 to 1.8 K on 298.15 K; makes faces homogeneous | Our choice, equivalent to the published equation | model-equations Sec. 3 |
| W1 = DeepOHeat-v1 chip + DAC 2023 HTC range | Two parameters keep Stage 1 small | Our choice (owner approved the use case 2026-12-01) | model-equations Sec. 4.2 |
| Loss as weighted mean squares, interface terms | Adapted from Grossmann (mean squares) and DeepOHeat (plain norms, weights 1) | Our adaptation | model-equations Sec. 7 |
| Two interface candidates (one net, per layer) | A smooth net cannot form the kink at z = 0.10 | Our choice, both counted | step 36 |
| Held-out set: 4 corners + 16 Sobol; 8 validation pairs | Corners are the hardest cases (Krishnapriyan); counts are W0 pilot values | Our choice, pilot value | configs [params] |
| Worst-case gate rule | Stricter of the two candidates | Our choice, still to be confirmed | decision 5 |
| Reference error ≥ 10 × below the tightest target | So reference error cannot decide a close comparison | Our methodology rule | methodology Sec. 3 |
| Error-matched choice by joules and by seconds | Follows S5 and S6, done twice so units never mix | Our application of a published rule | sweep_classical.py |
| S_P = T_tune + T_attempt / p | Expected cost under a retry policy | Our form of the accounting S31 and S32 recommend | methodology Sec. 1 |
| Five outcome classes | No crossing, cheaper from start, measured, extrapolated, cannot tell | Our reporting rule | crossover.outcome |
| Drift check on per-query cost | The linear cost line must hold before N\* is quoted | Our rule | methodology Sec. 10 |
| Predictor: error = a·cost^(−b) + floor | Fit to pilot runs, solved for the cost to each target | Our candidate recipe, still to be confirmed | crossover.predict_n_star |
| Agreement factor (for example 2) | How close a prediction must be | Example only, still to be confirmed | methodology Sec. 8 |
| Boundary: CPU package + GPU board, two values | Fair to a CPU solver and a GPU network | Our proposal, still to be confirmed (decision 4) | methodology Sec. 6 |
| Blocks: 1 warm-up + 10 × 100 queries, gaps 1 to 5 s | Above counter noise; GPU rules from S26 | Placeholder, sized on the W0 pilot | configs/w0-trials.toml |
| Network 3 × 32 tanh, Adam 2 000 steps, L-BFGS ≤ 2 000 | Inside the ranges of S8, S12, S15, S20 | W0 candidate values, not tuned | configs/w0-train.toml |
| Two ledgers (deployment, study electricity) | A user's cost is not the study's total | Our methodology rule | methodology Sec. 5 |

## Where the novelty sits

The formula (S31, S33, S5), the decision rules (S31, S32), parametric physics-only PINNs (S8, S9) and neural warm starts (S2, S37) all come from earlier work and are cited as theirs. What none of the sources does is the measurement: both methods metered in joules over one boundary (G1, closest S35, S36), a physics-trained break-even with tuning, failures and seeds counted at matched accuracy (G2, closest S34, S6), the map across problems and parameter count (G3, closest S6), a predictor written down first and checked (G4, motivated by S31), and a physics-only warm start in energy against an AMG solver (G5, closest S37, S2). That measurement, and the choices in table H that make it fair, is what we defend as ours. Under the citation rule, each gap must be stated with published work only: G1 with Patterson (S30), Jay (S27) and Henderson (S28); G2 with Winkler and Stoll (S33), Chuang and Barba (S21) and McGreivy and Hakim (S5); G5 with NOWS (S37). For G3 and G4 the closest works (S6, S31) are preprints, so state those gaps as not found in the published work we searched, without citing them.
