# Jediný (2025): PINN against FDM for plasma reaction-diffusion, with estimated energy

## Source

- Title: Machine Learning Approach to the Solution of Reaction-Diffusion Equations in Low-Temperature Plasma
- Authors: Filip Jediný. Supervisor: Štěpán Roučka (Department of Surface and Plasma Science).
- Year and publication or preprint version: 2025 bachelor's thesis, Charles University, Faculty of Mathematics and Physics, Prague. Not peer reviewed. Crossref title search on 2026-11-30 found no record (expected for a thesis).
- DOI or source URL: http://hdl.handle.net/20.500.11956/202974 (thesis text is bitstream sequence 1, "Text práce", 2.333 MB)
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read. Not yet read by a human member.
- Access: full text. The repository returned HTTP 429 on the first PDF request and HTTP 200 on the single allowed retry. No bot check was met.
- Local file: `downloads/jediny-2025-pinn-fdm-plasma-thesis/jediny-2025-pinn-fdm-plasma-thesis.pdf`, SHA-256 fc41cbe0ab28428befd92714a28ca1c930ffd9c3e016dffbccb60ba8b2b975d3 (same bytes as the file read on 2026-11-26)

## Question and setting

Can a PINN solve the 2D cylindrical (r, z) reaction-diffusion equation for electron density in afterglow plasma, and how does it compare with a finite-difference method (FDM) in accuracy, energy and time? One fixed parameter set (all dimensionless coefficients 1.0, final time 0.1). No parametric queries.

- Classical solver: second-order FDM with Strang splitting and ADI half-steps (Thomas algorithm), Python with NumPy and SciPy, on one core of an Intel Xeon E5-2650 v3 (105 W TDP) in a sandboxed cloud node (p28).
- PINN: fully connected network, best 3 layers of 128 with GELU, 30,000 epochs, fixed loss weights (PDE 2, IC 256, BC 512), cosine learning-rate schedule, on an Nvidia T4 GPU (72 W TDP) in the same sandboxed environment (p36-37).
- Cost axis: N = number of points per spatial dimension, with the number of time steps tied to it (Ntemporal = Nspatial = N).

## Claims we may use

- Energy method: CPU and GPU utilization multiplied by each device's TDP and integrated over time with the trapezoidal rule, because the author had no physical access to the machine (p25). The author calls it "a relatively coarse approximation" (p25).
- PINN energy is the sum of CPU and GPU energy over training and inference (p36).
- FDM benchmark covers N = 100 to 300 only, 15 trials per point (Table 3.1, p29). Example: N = 300 takes 10.2 ± 1.0 s and 1068 ± 105 J; N = 100 takes 0.33 ± 0.16 s and 22 ± 17 J.
- FDM fits (Figs. 3.1 and 3.2, p30): time t = (2.46 ± 3.6) × 10⁻⁷ N^(3.07 ± 0.26) s, R² = 1.000; energy E = (1.26 ± 2.0) × 10⁻⁵ N^(3.20 ± 0.28) J, R² = 0.999. The author links the near-cubic growth to O(N) time steps each costing O(N²) (p31).
- Best PINN (3 × 128, GELU): training time 1253 s, time to best loss 1021 s, inference 0.18 s, E_GPU 47 kJ, E_CPU 70 kJ, MSE against FDM 0.31 × 10⁻⁷, R² = 1.000 (Table 3.2, p37). 47 + 70 = 117 kJ.
- Break-even statement: the best PINN "would break even with FDM at N = 1253 in terms of simulation time and N = 1303 in terms of energy use" (p38). Repeated in the discussion as Nspatial = 1253 and 1303 (p41). The abstract and conclusion round both to about 1300 (Abstract; p42).
- The PINN was evaluated on the N = 100 grid only (p37). The PINN inference cost at N near 1300 was not measured; the author states inference "also scales cubically" (p38).
- Each hyperparameter setting was run once (p40). The sweep covered widths 32 to 1024, depths 1 to 3 (Tanh), then ReLU, GELU and SiLU, plus an extended ReLU sweep (p36, p38). Tables 3.2 to 3.4 list 15 runs, each 93 to 252 kJ (p37-38).
- Limitations stated by the author: both energy figures are TDP-based approximations; measuring at the power outlet "exceeded our resource budget" (p40-41); a GPU FDM and adaptive meshing "would likely shift our break-even prediction" (p42); FDM ran on one CPU core against a GPU-trained PINN (p40).

## Relevance to this project

- GC1 and GC3: the only paper in this group that reports a PINN against a classical solver with an energy break-even and a time break-even given separately. It does not meet our protocol: energy is TDP times utilization, not metered; the two methods use different hardware (one CPU core against a T4 GPU plus host CPU); one seed per setting.
- GC2 and NC2: the break-even axis is grid resolution for one fixed problem, not repeated parameter queries. One problem, one accuracy level. Accuracy is agreement with the FDM output at N = 100 (MSE, R²), not both methods matched to a reference at a target error.
- GC4: only the final run (117 kJ) is charged. Our reading: the 15 tabulated sweep runs alone sum to about 1994 kJ (our sum of E_GPU + E_CPU in Tables 3.2 to 3.4); charging them with the printed energy fit would move the energy break-even from N ≈ 1303 to about N ≈ 3160. This is our arithmetic, not the author's.
- Our reading: the break-even values are extrapolations from fits over N = 100 to 300 to N ≈ 1300, more than four times past the largest measured grid, with exponent uncertainty of ±0.26 to ±0.28.
- Our reading: the implied FDM average power is about 105 W (1068 J over 10.2 s at N = 300), which is the full 105 W package TDP charged to a single-core run. The PINN average is about 93 W. The energy comparison therefore depends mostly on the TDP values chosen.

## Check status and gaps

- Confirmed from the full text: energy method, hardware, Table 3.1, fit equations in Figs. 3.1 and 3.2, Table 3.2 values, break-even sentence, limitations.
- Time break-even check (Fig. 3.1 read from the rendered page): solving 2.46 × 10⁻⁷ N^3.07 = 1253 s gives N ≈ 1452, not 1253. Solving the energy fit 1.26 × 10⁻⁵ N^3.20 = 117,000 J gives N ≈ 1303, which matches the thesis. Our reading: the time break-even "N = 1253" is most likely a copy of the training time (1253 s), so the time figure should not be quoted as printed. Rounding of the printed fit coefficients moves the time result only within about N = 1430 to 1470. Using the time to best loss (1021 s) instead gives about N = 1358, still not 1253.
- Correction to the earlier note: the earlier note gave the best-model MSE as 2.12 × 10⁻⁷ (p40). Table 3.2 (p37) gives 0.31 × 10⁻⁷ for the same model. The thesis is internally inconsistent; quote the table value with this caveat.
- Correction to the earlier note: the local file path is now `downloads/jediny-2025-pinn-fdm-plasma-thesis/`; the bytes and hash are unchanged.
- Not read: the supervisor and opponent reviews on the repository record; the source code repository (Attachment A.1).
