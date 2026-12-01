# Yoo et al. (2026): energy of repeated neural-operator inference for virtual sensing

## Source

- Title: Energy-efficient operation of neural operators for virtual sensing
- Authors: Jason Yoo, Samrendra Roy, Souvik Chakraborty, Syed Bahauddin Alam
- Year and publication or preprint version: 2026 preprint, arXiv:2609.30580v1 [cs.LG], 24 September 2026. A Crossref title search on 2026-11-30 found no published version.
- DOI or source URL: https://arxiv.org/abs/2609.30580
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full main text and Methods. We read Supplementary Notes 1 and 3 for the energy accounting and skimmed the other supplementary notes. No team member has read it yet.
- Access: full text (arXiv PDF, 45 pages)
- Local file: `downloads/yoo-2026-energy-inference/yoo-2026-energy-inference.pdf`, SHA-256 29f1e7f0008af1142b9bcd990a1692e903458f4ed182d373fa542696fbadb344

## Question and setting

The paper asks how much different ways of running a fixed, already trained neural operator lower the energy of repeated field updates. The options are: eager execution, CUDA graph replay, reusing the fixed trunk representation, and standard compiler freezing. The main case is the released MIMONet heat-exchanger checkpoint (a DeepONet-type model trained on CFD data in earlier work), with 3,977 output nodes, 310 CFD test cases and batch size one. Darcy DeepONet and FNO checkpoints serve as controls. There is no retraining and no classical solver run.

## Claims we may use

- Energy method: on the Jetson Orin Nano, power samples at the module input (VDD_IN), summed with the trapezoidal rule, with no idle-power subtraction. On the RTX A2000 and RTX 5060 Ti, the difference in the NVML GPU energy counter (Methods, "Energy, timing and statistical units"; SN3, p26). The authors say these "hardware domains differ" and do not rank the devices (Methods).
- On the RTX cards, sampled power differed from the counter means by up to 4.3 W, so request energy uses the counters (SN3, p26).
- Continuous inference on the Jetson: median energy per request of 108.7, 88.6, 43.0 and 25.8 mJ for eager, graph, reuse, and reuse with graph. Reuse with graph is 76.2% lower (Fig. 1c; Supplementary Table 2).
- Full service at 15 W with fixed clocks and 60 Hz: energy from preparation through closing fell by 22.0 to 22.5% for reuse with graph against eager, including warm-up and waiting (Section 1.2; Fig. 2d). Fixing the clocks raised the reuse-with-graph energy by 9.08 to 9.61% (Section 1.2).
- Cost model: E_a(λ, T) = S_a(λ, T) + T P̄_a(λ, T), so the energy per prediction is S_a/N + P̄_a/λ for N = λT completed requests (Eq. 2, Section 1.4).
- Paying back a one-time cost: building the frozen artifact costs 19.62 to 24.96 J (median 19.79 J). At 10 Hz, the saving is 4.10 to 4.28 J over 10 s and 42.50 to 43.04 J over 120 s, so the build does not pay back within 10 s but does within 120 s. Counting the build in each episode turns a 5.41% saving into a 20.01% increase at 10 s, and gives savings of 3.62% and 6.13% at 120 s and 600 s (Section 1.4; Fig. 4c).
- The saving depends on the request rate. Reuse with graph saves 1.06% at 1 Hz, 6.73% at 10 Hz and 20.05% at 40 Hz against native graph over 120 s. Power when ready but idle is about 4.61 W for all options (Section 1.4; Fig. 4b).
- Accuracy is held fixed, because the outputs are identical byte for byte across the options. The model's own error against CFD is 0.52% to 1.45% mean per channel on the Jetson (Section 1.1; Supplementary Table 1).
- Repeats: three or four blocks per condition, each in a fresh process. Results are medians and observed ranges, "not confidence intervals" (Methods). Failed or incomplete blocks are kept in the records and left out of the paired energy comparisons (Methods; SN2).

## Relevance to this project

- GC1 (metered energy): the paper does not disprove this gap. Energy is measured for neural-operator inference only. No classical solver energy is measured, and training cost is outside the study.
- GC3 (separate energy and runtime break-even): our reading is that this is the clearest measured payback over a number of queries in this group of papers. But it compares two ways of running the same trained model, not a neural model against a solver.
- Methods we can reuse: the split into S + T P̄, fixed clocks, a boundary from preparation to closing, no idle subtraction, and NVML counters instead of sampled power. All of these carry over directly to our energy-per-query protocol. The finding that faster responses can use more energy supports measuring energy and run time separately.
- NC1 and NC4 (full protocol, decision procedure with energy): the paper is not evidence against these. It has no PINN, no physics-only training and no decision rule between a neural model and a solver.

## Check status and gaps

- Checked: the counters and boundaries, the main numbers above, and the payback of the build cost.
- Correction to the earlier note: the earlier note gave a SHA-256 that was one character short (ending "…fadb34"). The full hash is above. The earlier note was based on the abstract. We now know which counters were used (Jetson module input, NVML on the separate GPUs).
- Reference [17] (a companion study) is cited as an unpublished manuscript. We did not check it.
- Not read in full: Supplementary Notes 4 to 11 (memory allocator, recovery and fuel-cell details). They are not about comparing with a solver.
