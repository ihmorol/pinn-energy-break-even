# Karniadakis et al. (2021): Physics-informed machine learning

## Source

- Title: Physics-informed machine learning
- Authors: George Em Karniadakis, Ioannis G. Kevrekidis, Lu Lu, Paris Perdikaris, Sifan Wang, Liu Yang
- Year and publication or preprint version: 2021, Nature Reviews Physics 3(6):422-440 (online 2021-05-24), review article. Crossref check on 2026-11-30 failed (HTTP 429 twice, stopped after one retry). The volume, issue and pages come from the earlier Crossref check recorded on 2026-11-12.
- DOI or source URL: https://doi.org/10.1038/s42254-021-00314-5 ; file downloaded from https://www.osti.gov/servlets/purl/2282016
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read
- Access: full text. The OSTI link served a 20-page PDF that is a ResearchGate copy (cover page says uploaded by Lu Lu on 26 May 2021) of the journal-layout article. It reads "Published online xx xx xxxx" (PDF p. 17), so it is a pre-pagination version; journal page numbers are not printed. Page numbers below are PDF pages (p. 1 is the cover page).
- Local file: `downloads/karniadakis-2021-physics-informed-ml/karniadakis-2021-physics-informed-ml.pdf`, SHA-256 5f28df0b345786d9c740ef6479daa5ed7de7faebe5dc9f35ad022706b86e557a

## Question and setting

Review of ways to embed physics in machine learning: observational, inductive and learning biases; PINNs (Box 3); hybrid methods such as DeepONet with physics; links to kernel and classical numerical methods; applications; software; current limitations; outlook. It reports no new cost, runtime or energy measurements and no break-even analysis.

## Claims we may use

- PINN definition: the PDE residual is put in the loss through automatic differentiation, L = w_data L_data + w_PDE L_PDE, and the network is trained with gradient optimizers such as Adam and L-BFGS until the loss is below a threshold ε (Box 3, p. 5). The loss weights "play an important role in improving the trainability of PINNs" (Box 3, p. 5).
- Forward problems: PINNs "are particularly effective in solving ill-posed and inverse problems, whereas for forward, well-posed problems that do not require any data assimilation the existing numerical grid-based solvers currently outperform PINNs" (Merits of physics-informed learning, p. 8).
- Claimed merits: mesh-free, without computationally expensive mesh generation; code easy to write in TensorFlow or PyTorch (p. 8). Combining DeepONets with PINN physics "it is possible to accomplish real-time accurate predictions" for electro-convection and hypersonics (Hybrid approaches, p. 7).
- No rule of thumb: "at present there are no rule-of-thumb strategies" for choosing the framework, training algorithm or number of samples, and "some degree of experience is required" (p. 13). Sample complexity "is typically not known a priori" (p. 14).
- Training difficulty: PINN losses are "highly non-convex"; terms "may compete with each other"; "convergence to the global minimum cannot be guaranteed" (New algorithms and computational frameworks, p. 14). For multiscale problems networks "often may fail to train" (p. 14).
- Architecture design "is currently done empirically by users, which could be very time-consuming" (p. 14).
- Cost: "The training and optimization of deep learning models is expensive"; higher-order derivatives are not efficiently supported in TensorFlow and PyTorch, and better support "could greatly reduce the computational cost" (p. 15).
- Benchmarks: the field needs "meaningful benchmarks that test accuracy and speed-up of the new proposed physics-informed algorithms", which is "a non-trivial task" (Data generation and benchmarks, p. 15). Key points list asks for "standardized benchmarks" (p. 3).
- Software listed in Table 1 (p. 14): DeepXDE, SimNet, PyDEns, NeuroDiffEq, NeuralPDE (solvers); SciANN, ADCME, GPyTorch, Neural Tangents (wrappers).

## Relevance to this project

- Introduction context: the review is the standard citation for what physics-informed learning is and why it is used for inverse, data-scarce and high-dimensional parameterized problems.
- GC1 and GC5: the review states that grid-based solvers currently outperform PINNs for forward well-posed problems and calls for benchmarks of accuracy and speed-up. It reports no energy or matched-accuracy comparison itself. Our reading: it supports GC1 as an open gap as of 2021 and motivates our matched-accuracy, metered comparison.
- GC4: no rule of thumb for setup, empirical and time-consuming architecture design, and possible failure to train all imply that tuning and failed runs are a real part of PINN cost. Our reading only; the review gives no numbers.
- NC1 to NC5: not applicable; no break-even, predictor or warm-start cost analysis.

## Check status and gaps

- Confirmed: full text read, with focus on Boxes 1 to 3, Merits, Software, Current limitations, Data generation and benchmarks, New mathematics and Outlook. The application sections (PDF pp. 9 to 12) were checked for cost, speed and energy claims; none with numbers were found.
- Correction to the old note: the old note called the local file the OSTI accepted manuscript. The file served is a journal-layout copy with a ResearchGate cover page, not an author manuscript layout. The old note's claims came from the abstract only; they are now replaced by full-text claims.
- Journal page numbers (422-440) were not checked in the file because the copy is pre-pagination; cite claims by section heading.
