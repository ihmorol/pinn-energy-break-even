# Karniadakis et al. (2021): Physics-informed machine learning

## Source

- Title: Physics-informed machine learning
- Authors: George Em Karniadakis, Ioannis G. Kevrekidis, Lu Lu, Paris Perdikaris, Sifan Wang, Liu Yang
- Year and publication or preprint version: 2021, Nature Reviews Physics 3(6):422-440 (online 2021-05-24), review article. The Crossref check on 2026-11-30 failed (HTTP 429 twice; we stopped after one retry). The volume, issue and pages come from the earlier Crossref check recorded on 2026-11-12.
- DOI or source URL: https://doi.org/10.1038/s42254-021-00314-5 ; file downloaded from https://www.osti.gov/servlets/purl/2282016
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full text.
- Access: full text. The OSTI link gave a 20-page PDF. It is a ResearchGate copy of the article in journal layout (the cover page says Lu Lu uploaded it on 26 May 2021). It reads "Published online xx xx xxxx" (PDF p. 17), so it was made before the journal page numbers were set, and they are not printed. Page numbers below are PDF pages (p. 1 is the cover page).
- Local file: `downloads/karniadakis-2021-physics-informed-ml/karniadakis-2021-physics-informed-ml.pdf`, SHA-256 5f28df0b345786d9c740ef6479daa5ed7de7faebe5dc9f35ad022706b86e557a

## Question and setting

A review of ways to build physics into machine learning: through the data (observational bias), the network design (inductive bias) or the loss (learning bias). It covers PINNs (Box 3), hybrid methods such as DeepONet with physics, links to kernel methods and classical numerical methods, applications, software, current limits and an outlook. It reports no new cost, run-time or energy measurements and no break-even analysis.

## Claims we may use

- What a PINN is: the PDE residual goes into the loss through automatic differentiation, L = w_data L_data + w_PDE L_PDE, and the network is trained with gradient optimizers such as Adam and L-BFGS until the loss is below a threshold ε (Box 3, p. 5). The loss weights "play an important role in improving the trainability of PINNs" (Box 3, p. 5).
- Forward problems: PINNs "are particularly effective in solving ill-posed and inverse problems, whereas for forward, well-posed problems that do not require any data assimilation the existing numerical grid-based solvers currently outperform PINNs" (Merits of physics-informed learning, p. 8).
- Claimed strengths: PINNs need no mesh, so they avoid costly mesh generation, and the code is easy to write in TensorFlow or PyTorch (p. 8). By combining DeepONets with PINN physics, "it is possible to accomplish real-time accurate predictions" for electro-convection and hypersonics (Hybrid approaches, p. 7).
- No simple rules: "at present there are no rule-of-thumb strategies" for choosing the framework, training algorithm or number of samples, and "some degree of experience is required" (p. 13). The number of samples needed "is typically not known a priori" (p. 14).
- Training is hard: PINN losses are "highly non-convex", the terms "may compete with each other", and "convergence to the global minimum cannot be guaranteed" (New algorithms and computational frameworks, p. 14). For multiscale problems, networks "often may fail to train" (p. 14).
- Network design "is currently done empirically by users, which could be very time-consuming" (p. 14).
- Cost: "The training and optimization of deep learning models is expensive". TensorFlow and PyTorch do not handle higher-order derivatives efficiently, and better support "could greatly reduce the computational cost" (p. 15).
- Benchmarks: the field needs "meaningful benchmarks that test accuracy and speed-up of the new proposed physics-informed algorithms", which is "a non-trivial task" (Data generation and benchmarks, p. 15). The key points list asks for "standardized benchmarks" (p. 3).
- Software in Table 1 (p. 14): DeepXDE, SimNet, PyDEns, NeuroDiffEq and NeuralPDE (solvers); SciANN, ADCME, GPyTorch and Neural Tangents (wrappers).

## Relevance to this project

- Introduction: the review is the standard citation for what physics-informed learning is, and why it is used for inverse problems, problems with little data and high-dimensional parameterized problems.
- GC1 and GC5 (metered energy, two or more accuracy targets): the review says grid-based solvers currently beat PINNs on forward well-posed problems, and it calls for benchmarks of accuracy and speed-up. It reports no energy and no comparison at matched accuracy itself. Our reading: it supports GC1 as an open gap as of 2021 and gives a reason for our measured comparison at matched accuracy.
- GC4 (tuning and failures charged): the review says there are no simple rules for setup, that network design is done by trial and is slow, and that training may fail. All of this suggests that tuning and failed runs are a real part of PINN cost. This is only our reading; the review gives no numbers.
- NC1 to NC5: not covered. There is no break-even, predictor or warm-start cost analysis.

## Check status and gaps

- Checked: we read the full text, focusing on Boxes 1 to 3, Merits, Software, Current limitations, Data generation and benchmarks, New mathematics and Outlook. We searched the application sections (PDF pp. 9 to 12) for claims about cost, speed and energy and found none with numbers.
- Correction to the old note: the old note called the local file the OSTI accepted manuscript. The file is a copy in journal layout with a ResearchGate cover page, not an author manuscript. The old note's claims came from the abstract only, and they have now been replaced by claims from the full text.
- We could not check the journal page numbers (422-440) in the file, because the copy has no journal page numbers. Cite claims by section heading.
