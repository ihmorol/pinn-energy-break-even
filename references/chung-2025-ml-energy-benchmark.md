# Chung et al. (2025): the ML.ENERGY Benchmark

## Source

- Title: The ML.ENERGY Benchmark: Toward Automated Inference Energy Measurement and Optimization
- Authors: Jae-Won Chung, Jeff J. Ma, Ruofan Wu, Jiachen Liu, Oh Jun Kweon, Yuxuan Xia, Zhiyu Wu, Mosharaf Chowdhury
- Year and publication or preprint version: 2025, Advances in Neural Information Processing Systems 38 (NeurIPS 2025, Datasets and Benchmarks Track), pp. 121191-121219 (Crossref, checked 2026-11-30). Version read: arXiv:2505.06371v2 (16 Oct 2025), camera-ready format with the checklist and Appendices A-E.
- DOI or source URL: https://doi.org/10.52202/085713-3652 ; https://arxiv.org/abs/2505.06371
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read (not yet read by a human member)
- Access: full text
- Local file: `downloads/chung-2025-ml-energy-benchmark/chung-2025-ml-energy-benchmark.pdf`, SHA-256 9583e03c1c4ed2dc880cce87a7b6de06ce1bfd7ef8d57f39793a9d32ac13aaa5

## Question and setting

A benchmark and tool for measuring the inference energy of generative AI models under realistic serving: 40 models across 6 tasks (LLM chat and code, vision-language chat, text-to-image, text-to-video and image-to-video). Runs used NVIDIA A100 40 GB (AWS p4d.24xlarge) and H100 80 GB (AWS p5.48xlarge) with vLLM and Diffusers. Energy is measured with the Zeus library. No PDEs. Locators are PDF page numbers of arXiv v2.

## Claims we may use

- Four design principles: generalizability and portability; representing real deployments; measuring at the right granularity (one whole response per request); and actionable results. (Section 2, pp. 2-3)
- Boundary is GPU only. The authors chose "software-based GPU energy measurement" because GPUs account for "50-70% of the total provisioned power in the datacenter". GPU models are standard across systems, and software measurement needs no physical access. (Section 2.1, p. 3)
- Energy per batch is divided by batch size B for diffusion models (Eq. 1). For LLMs, per-request energy is the steady-state energy per token times the mean output tokens (Eq. 2). The steady state is the period when the batch is saturated at the maximum batch size; ramp-up and ramp-down are excluded. (Section 3.2, pp. 4-5; Fig. 2, p. 4)
- TDP-based estimates nearly always overestimate. The worst case was a factor of 4.1 (CodeGemma 2B on H100). (Section 4.1, p. 7)
- LLM decoding draws well below TDP because it is memory bound. Diffusion models draw near TDP. (Section 4.2, p. 8; Appendix C, pp. 26-27)
- Configuration alone changes energy without changing the computation. Picking the energy-optimal configuration under a 100 ms time-per-token target saved 44% for Llama 3.1 8B. Under a 5 s latency target, it saved 21% for Stable Diffusion 2.1. (Section 4.3, pp. 9-10; abstract "sometimes more than 40%")
- Using more GPUs for the same Llama 3.1 8B work raised energy beyond 2 GPUs because of communication time. (Appendix B.2, p. 24)
- Batch size and the maximum batched tokens strongly change energy per generation. For example, 559.66 J falls to about 150-160 J as batching grows (Llama 3.1 8B, H100). (Appendix B.4, Table 5, p. 25)
- No repeats: the checklist answers "No" on error bars: "We were not able to run the benchmark multiple times due to the high monetary cost of even a single run." (NeurIPS checklist item 7, p. 18)
- Derived metrics: average power is steady-state energy divided by steady-state duration. Cost and carbon multiply energy by price or carbon intensity. (Section 3.4, p. 6)
- The authors note that MLPerf Power needs physical access to install an analyzer, which limits who can run it. (Section 5, p. 10)
- Limitations: not all tasks, models or hardware are covered; the work mainly supports flagship NVIDIA GPUs. (Appendix E, p. 28)

## Relevance to this project

- GC3, NC1 (method support): the paper is direct support for measuring per-query energy as an amortized steady-state quantity and for not using TDP estimates.
- Our reading: the 44% configuration effect means batch size, precision and GPU count must be frozen and reported for the PINN's e_P. Otherwise e_P, and so N*, depends on a hidden setting. The same holds for solver thread count on the CPU side.
- Our reading: the GPU-only boundary in this paper is not enough for us. Comparing a GPU model with a CPU solver needs CPU and DRAM energy too (RAPL), or a wall meter. With a GPU-only figure, the PINN side would look cheaper because its host CPU would not be counted.
- Our reading: the single-run limitation is a gap we should not copy. Our study plans seeds and repeats.

## Check status and gaps

- Confirmed: the four principles, the measurement tool (Zeus, which reads NVML), the accounting equations and the numbers above.
- The paper does not describe how Zeus handles NVML sampling windows (see [yang-2024-nvml-power-sensor](yang-2024-nvml-power-sensor.md)). It gives no warm-up, idle-subtraction or clock-locking rule beyond the steady-state window.
- Figure-level values on pp. 7-9 were read from captions and text, not from the plotted bars.
