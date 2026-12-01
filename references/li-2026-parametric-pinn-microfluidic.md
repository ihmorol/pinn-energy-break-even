# Li, Jiang and Song (2026): parameterized PINN for embedded microfluidic chip cooling

## Source

- Title: Parameterized Physics-Informed Neural Networks for Efficient Simulation of Embedded Microfluidic Chip Cooling
- Authors: Weiheng Li, Zhiyao Jiang, Bai Song (School of Mechanics and Engineering Science, Peking University; Bai Song also National Key Laboratory of Advanced Micro and Nano Manufacture Technology)
- Year and publication or preprint version: 2026 preprint, arXiv:2611.10666v1 (7 Nov 2026; PDF dated 10 Nov 2026). A Crossref title search on 2026-11-30 found no published version.
- DOI or source URL: https://doi.org/10.48550/arxiv.2611.10666
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv PDF (all sections, Tables I and II, Figs. 1 to 8). No team member has read it yet.
- Access: full text (arXiv PDF)
- Local file: `downloads/li-2026-parametric-pinn-microfluidic/li-2026-parametric-pinn-microfluidic.pdf`, SHA-256 d1a50e56a2bd6c66d06db099e2a243cf194e6ceba727cf6d18305971ea304f43

## Question and setting

The paper asks whether one PINN can cover a 4-parameter space of shapes for 3D conjugate heat transfer in an embedded manifold microchannel cooler with jets, and whether its training cost is paid back against FEM.

- PDEs: steady incompressible Navier-Stokes and the fluid energy equation in water, heat conduction in silicon, and continuity of temperature and heat flux at the interface (Sec. II A, p5-6).
- Parameters: jet inlet width Win in [40, 50] µm, jet outlet width Wout in [90, 110] µm, channel width Wmc in [45, 55] µm and channel height Hmc in [140, 160] µm (p5).
- Training: physics only. The loss has PDE residual, boundary, interface and extra terms (Eqs. 21-42, p9-12). The network is a PirateNet with Fourier features and a built-in geometric form, trained with the SOAP optimizer (schedule-free), a curriculum on the Prandtl number and conductivity ratio, and dynamic gradient normalization, for 200,000 steps in JAX (p6-12).
- Classical solver: COMSOL Multiphysics 6.3 FEM, one-way coupled, with an extra-fine mesh of about 2.3 × 10^6 elements chosen from a mesh study in the authors' earlier work (p13).
- Test set: all 5^4 = 625 combinations, solved with FEM, with 10,000 random points each (p13).
- Hardware: the PINN on one NVIDIA RTX 4090D, and FEM on 56 of the 112 cores of a dual-socket Xeon 8570 node (p17).
- Costs measured: wall-clock time and hardware rental price. No energy.

## Claims we may use

- FEM takes 122.53 s per design on 56 CPU cores (p17; Table II, p26).
- PINN training takes 3 h 40 min (Table II gives 3.67 h) on one RTX 4090D, with a peak memory of about 20 GB. Predicting a new design takes 9.3 ms (p12, p17; Table II).
- The speed-up per design is about 1.32 × 10^4 (p17; Table II).
- "Based on wall-clock time, the training cost is amortized after approximately 108 design evaluations" (p17). Fig. 8 (p25) plots the running total of time for both methods with "Breakeven: 108 designs".
- With rental prices of about 9 CNY/h (CPU node) and 2 CNY/h (one RTX 4090D), the break-even on price is about 24 designs (p17; Table II).
- The authors take wall-clock time as the main measure (p17) and say that the two methods run on different hardware (p17).
- Accuracy over the 625 FEM cases: relative MSE of 0.66% (velocity) and 0.31% (temperature), and relative L2 error of 8.12% and 5.58% (Table I, p25; the text on p13 rounds these to 8.1% and 5.6%).
- Ablations change the error a lot. Without SOAP, the temperature relative L2 error is 12.19%. Without the geometric form, it is 99.95% (Table I, p25). Training loss is not a reliable sign of how accurate the fields are (p16).
- The FEM baseline uses the one-way coupled form, which the authors say keeps it from being "artificially disadvantaged" (p13, p17).

## Relevance to this project

- GC2 (parametric break-even): this is a physics-only parametric PINN with a stated break-even count (108 designs) against a classical solver, with training included. So the broad form of GC2 is false. The narrow form still holds: accuracy is not matched (FEM is the reference, and the PINN is 5.6% to 8.1% off), the hardware differs, and there is no energy or seed data.
- GC1 and GC3 (metered energy, separate energy and runtime break-even): no energy is measured. Run time and rental price give two break-evens, but neither is measured energy.
- GC4 (tuning and failures charged): one training run is counted. The 6 ablation runs, the tuning that led to the final setup and the 625 FEM checking runs are not counted. Our reading: the FEM checking runs alone take 625 × 122.53 s, about 21.3 h, which is more than the 3.67 h of training.
- GC5 and NC2 (several accuracy targets, break-even map): one accuracy level and one problem.
- Our reading: FEM is run on a mesh fine enough to serve as the reference. A coarser FEM mesh at the PINN's 5-8% error would cost less per design and would push the break-even higher. The paper does not test this.

## Check status and gaps

- Checked against the full text: the break-even numbers, hardware, training time, errors and loss terms. The Table II values match the text (3.67 h, 122.53 s, 9.3 ms, 108, 24).
- Our check of the arithmetic: 13,200 s / (122.53 s - 0.0093 s) is about 108, which matches.
- Not reported: random seeds, repeat runs, failed runs, tuning cost, energy, and the FEM solver settings (linear solver, tolerance).
- Corrections to the earlier note: the caption for the loss terms is Fig. 3 (p21). The 625-case check is on p13 and in Table I (p25), not on p17-18.
