# Chung et al. (2025): the ML.ENERGY Benchmark

## Source

- Title: The ML.ENERGY Benchmark: Toward Automated Inference Energy Measurement and Optimization
- Authors: Jae-Won Chung, Jeff J. Ma, Ruofan Wu, Jiachen Liu, Oh Jun Kweon, Yuxuan Xia, Zhiyu Wu, Mosharaf Chowdhury
- Year and publication or preprint version: 2025, Advances in Neural Information Processing Systems 38 (NeurIPS 2025, Datasets and Benchmarks Track), pp. 121191-121219 (Crossref, checked 2026-11-30). We read arXiv:2505.06371v2 (16 Oct 2025), in camera-ready format with the checklist and Appendices A-E.
- DOI or source URL: https://doi.org/10.52202/085713-3652 ; https://arxiv.org/abs/2505.06371
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full text. No team member has read it yet.
- Access: full text
- Local file: `downloads/chung-2025-ml-energy-benchmark/chung-2025-ml-energy-benchmark.pdf`, SHA-256 9583e03c1c4ed2dc880cce87a7b6de06ce1bfd7ef8d57f39793a9d32ac13aaa5

## Question and setting

The paper gives a benchmark and a tool for measuring the energy that generative AI models use to answer requests when they are served the way real services run them. It covers 40 models across 6 tasks: LLM chat and code, vision-language chat, text-to-image, text-to-video and image-to-video. The runs used NVIDIA A100 40 GB (AWS p4d.24xlarge) and H100 80 GB (AWS p5.48xlarge) GPUs with vLLM and Diffusers. Energy is measured with the Zeus library. There are no PDEs. Page numbers below are PDF pages of arXiv v2.

## Claims we may use

- Four design principles: the benchmark should be general and portable, it should match real deployments, it should measure at the right level of detail (one whole response per request), and its results should be usable for action. (Section 2, pp. 2-3)
- The measurement boundary is the GPU only. The authors chose "software-based GPU energy measurement" because GPUs take "50-70% of the total provisioned power in the datacenter". GPU models are the same across systems, and software measurement needs no physical access to the machine. (Section 2.1, p. 3)
- For diffusion models, the energy of a batch is divided by the batch size B (Eq. 1). For LLMs, the energy per request is the steady-state energy per token times the mean number of output tokens (Eq. 2). Steady state is the period when the batch is full at the maximum batch size. The ramp-up and ramp-down periods are left out. (Section 3.2, pp. 4-5; Fig. 2, p. 4)
- Estimates based on TDP almost always give too high a value. The worst case was a factor of 4.1 (CodeGemma 2B on H100). (Section 4.1, p. 7)
- LLM decoding draws much less power than the TDP because it is limited by memory. Diffusion models draw close to the TDP. (Section 4.2, p. 8; Appendix C, pp. 26-27)
- Settings alone change energy, even when the computation is the same. Choosing the lowest-energy setting under a 100 ms time-per-token target saved 44% for Llama 3.1 8B. Under a 5 s latency target it saved 21% for Stable Diffusion 2.1. (Section 4.3, pp. 9-10; the abstract says "sometimes more than 40%")
- For the same Llama 3.1 8B work, using more than 2 GPUs raised energy because of the time spent on communication. (Appendix B.2, p. 24)
- Batch size and the maximum number of batched tokens have a large effect on energy per generation. For example, 559.66 J falls to about 150-160 J as batching grows (Llama 3.1 8B, H100). (Appendix B.4, Table 5, p. 25)
- No repeat runs: the checklist answers "No" on error bars and says "We were not able to run the benchmark multiple times due to the high monetary cost of even a single run." (NeurIPS checklist item 7, p. 18)
- Other measures: average power is steady-state energy divided by steady-state time. Cost and carbon are energy times the price or the carbon intensity. (Section 3.4, p. 6)
- The authors point out that MLPerf Power needs physical access to the machine to fit a power analyzer, so fewer people can run it. (Section 5, p. 10)
- Limits stated by the authors: the benchmark does not cover all tasks, models or hardware, and it mainly supports top-end NVIDIA GPUs. (Appendix E, p. 28)

## Relevance to this project

- GC3 and NC1 (separate energy and runtime break-even, full protocol), method support: the paper directly supports measuring energy per query as an average over the steady-state period, and not using TDP estimates.
- Our reading: because settings alone changed energy by 44%, we must fix and report batch size, precision and GPU count for the PINN's e_P. If we do not, e_P, and so N*, depends on a hidden setting. The same applies to the solver's thread count on the CPU side.
- Our reading: the paper's GPU-only boundary is not enough for us. To compare a GPU model with a CPU solver we also need CPU and DRAM energy (RAPL), or a wall meter. With a GPU-only number, the PINN would look cheaper because the CPU that hosts it would not be counted.
- Our reading: we should not copy the single-run limit. Our study plans several seeds and repeat runs.

## Check status and gaps

- Checked: the four principles, the measurement tool (Zeus, which reads NVML), the energy equations and the numbers above.
- The paper does not say how Zeus handles the NVML sampling windows (see [yang-2024-nvml-power-sensor](yang-2024-nvml-power-sensor.md)). Apart from the steady-state window, it gives no rule for warm-up, idle-power subtraction or locking clock speeds.
- Values from the figures on pp. 7-9 were taken from the captions and text, not read off the plotted bars.
