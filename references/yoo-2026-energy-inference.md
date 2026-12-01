# Yoo et al. (2026): energy of repeated neural-operator inference for virtual sensing

## Source

- Title: Energy-efficient operation of neural operators for virtual sensing
- Authors: Jason Yoo, Samrendra Roy, Souvik Chakraborty, Syed Bahauddin Alam
- Year and publication or preprint version: 2026 preprint, arXiv:2609.30580v1 [cs.LG], 24 September 2026. Crossref title search on 2026-11-30 found no published version.
- DOI or source URL: https://arxiv.org/abs/2609.30580
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of the main text and Methods; Supplementary Notes 1 and 3 read for energy accounting; other supplementary notes skimmed. Not yet read by a human member.
- Access: full text (arXiv PDF, 45 pages)
- Local file: `downloads/yoo-2026-energy-inference/yoo-2026-energy-inference.pdf`, SHA-256 29f1e7f0008af1142b9bcd990a1692e903458f4ed182d373fa542696fbadb344

## Question and setting

How much do execution choices (eager, CUDA graph replay, reuse of the fixed trunk representation, standard compiler freezing) reduce the energy of repeated field updates from a fixed, already trained neural operator? Main case: the released MIMONet heat-exchanger checkpoint (a DeepONet-type model trained on CFD data in earlier work), 3,977 output nodes, 310 CFD test cases, batch size one. Controls: Darcy DeepONet and FNO checkpoints. No retraining and no classical solver run.

## Claims we may use

- Energy method: on the Jetson Orin Nano, module-input (VDD_IN) power samples integrated with the trapezoidal rule, no idle subtraction; on RTX A2000 and RTX 5060 Ti, cumulative NVML GPU energy-counter differences (Methods, "Energy, timing and statistical units"; SN3, p26). The authors state these "hardware domains differ" and do not rank devices (Methods).
- Polled power on RTX cards differed from counter means by up to 4.3 W, so request energy uses the counters (SN3, p26).
- Continuous inference on Jetson: median energy per request 108.7, 88.6, 43.0 and 25.8 mJ for eager, graph, reuse and reuse with graph; 76.2% lower for reuse with graph (Fig. 1c; Supplementary Table 2).
- Full service at 15 W fixed clocks and 60 Hz: energy from preparation through closure fell by 22.0 to 22.5% for reuse with graph against eager, including warmup and waiting (Section 1.2; Fig. 2d). Fixing clocks raised reuse-with-graph energy by 9.08 to 9.61% (Section 1.2).
- Cost model: E_a(λ, T) = S_a(λ, T) + T P̄_a(λ, T), so energy per prediction is S_a/N + P̄_a/λ for N = λT completed arrivals (Eq. 2, Section 1.4).
- Amortization of a one-time cost: building the frozen artifact costs 19.62 to 24.96 J (median 19.79 J). At 10 Hz, the saving is 4.10 to 4.28 J over 10 s and 42.50 to 43.04 J over 120 s, so the build does not pay back within 10 s but does within 120 s. Charging the build per episode turns a 5.41% saving into a 20.01% increase at 10 s, and gives 3.62% and 6.13% savings at 120 s and 600 s (Section 1.4; Fig. 4c).
- Saving depends on request rate: reuse with graph saves 1.06% at 1 Hz, 6.73% at 10 Hz and 20.05% at 40 Hz against native graph over 120 s; ready-idle power is about 4.61 W for all paths (Section 1.4; Fig. 4b).
- Accuracy is held fixed by byte-identical outputs across execution paths; the model's own error against CFD is 0.52% to 1.45% mean per channel on Jetson (Section 1.1; Supplementary Table 1).
- Repeats: three or four fresh-process blocks per condition; results are medians and observed ranges, "not confidence intervals" (Methods). Failed or incomplete blocks are kept in the records and excluded from paired energy contrasts (Methods; SN2).

## Relevance to this project

- GC1: does not falsify it. Energy is metered for neural-operator inference only; no classical solver energy is measured, and training cost is outside the study.
- GC3: Our reading: this is the clearest metered, query-count style amortization in the group, but it is between two execution paths of the same trained model, not between a neural model and a solver.
- Method reuse: the S + T P̄ split, fixed clocks, preparation-to-closure boundary, no idle subtraction, and NVML counters rather than polled power are directly reusable for our per-query energy protocol. The finding that faster responses can cost more energy supports measuring energy and runtime separately.
- NC1 and NC4: not applicable as evidence against; there is no PINN, no physics-only training and no decision rule between a neural model and a solver.

## Check status and gaps

- Confirmed: counters and boundaries, the headline numbers above, the build-cost amortization.
- Correction to the earlier note: the earlier note gave a SHA-256 one character short (ending "…fadb34"); the full hash is above. The earlier note was abstract-level; the counter is now known (Jetson module input, NVML on discrete GPUs).
- Reference [17] (companion study) is cited as an unpublished manuscript; not checked.
- Not read in full: Supplementary Notes 4 to 11 (allocator, recovery and fuel-cell details); they do not bear on solver comparison.
