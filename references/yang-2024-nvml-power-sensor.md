# Yang, Adamek, Armour (2024): accuracy of NVIDIA's built-in power sensor

## Source

- Title: Accurate and Convenient Energy Measurements for GPUs: A Detailed Study of NVIDIA GPU's Built-In Power Sensor (SC24 title). The version read is arXiv:2312.02741v3 (12 Dec 2024), titled "Part-time Power Measurements: nvidia-smi's Lack of Attention".
- Authors: Zeyu Yang, Karel Adámek, Wesley Armour
- Year and publication or preprint version: 2024, SC24: International Conference for High Performance Computing, Networking, Storage and Analysis, pp. 1-17 (Crossref, checked 2026-11-30: proceedings-article, published 2024-11-17). Preprint read: arXiv v3.
- DOI or source URL: https://doi.org/10.1109/SC41406.2024.00028 ; https://arxiv.org/abs/2312.02741
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of the arXiv v3 preprint (not yet read by a human member)
- Access: full text of the preprint. The SC24 text was not read.
- Local file: `downloads/yang-2024-nvml-power-sensor/yang-2024-nvml-power-sensor.pdf`, SHA-256 b7d0013de1acc92094426e42377387f5cd9d4296f4dd9cf405cb044a609813a0

## Question and setting

What does nvidia-smi (and NVML) actually measure, how often, over what window, and how accurate is it? The authors tested over 70 GPUs (over 25 models, 12 architecture generations from Fermi to Hopper, plus a GH200). They compared readings with an external shunt-based Power Measurement Device (PMD) sampled at 5 kHz, using square-wave micro-benchmarks and nine real workloads. No PDEs; this is a measurement-validity study.

## Claims we may use

- NVIDIA's documentation states power.draw is "accurate to within +/- 5 watts". On Ampere and newer devices, power.draw returns an average over 1 s. (Section 2.4, p. 5)
- Power error is proportional, not a flat 5 W. In most cards it is within ±5%, so a 700 W H100 could be off by about ±30-35 W. (pp. 3, 11, 14) An RTX 3090 showed a near-linear relation to the PMD with R^2 = 0.9999. (Fig. 8, p. 10)
- Comparing tasks on the same GPU is still reliable because each card is near-linear. Comparing results across different GPUs is not, because the error is random per card. (Section 4.4, p. 14)
- Update period: mostly 20 ms on a V100 and 101 ms on an A100. (Fig. 6, p. 9) The reading follows a load change at the next update, 0 to 100 ms late. The 1 s average option rises linearly over about 1 s. (Section 4.2, p. 9)
- Averaging window: GTX 1080 Ti 10 ms of 20 ms, A100 25 ms of 100 ms, RTX 3090 100 ms of 100 ms. (Section 4.3, p. 12) On A100 and H100, only 25% of runtime is sampled. On Volta and Pascal, 50% is lost. (Section 5.1 Case 3, p. 17; abstract)
- Behaviour depends on generation and driver. Turing: 100 ms update and 100 ms window. On other Ampere and Ada cards, the window was 1 s before March 2023, 100 ms on driver 530, then 1 s again. On H100, the instant option averages 25 ms and the default and average options average 1 s. (Fig. 14 caption, p. 15)
- Short programs: for some GPUs, the measured power of a short program likely reflects activity from before it ran. (Section 4.2, p. 9)
- With 100 ms loads on an A100 and no correction, the standard deviation of the energy error reached up to 30%. Inserting 25 ms delays cut it below 5%. (Section 5.1, p. 17)
- Good practice (Section 5.1, p. 17): (1) run the target for 32 consecutive iterations or at least 5 s, and insert 8 evenly spaced controlled delays if the averaging window is short; (2) do four separate trials with a random delay between them; (3) discard repetitions during the rise time, and shift the data to line up with GPU activity. The RTX 3090 rise time was about 250 ms. With the 1 s average option, discard the first 1250 ms. (pp. 16-17)
- Real workloads (9 benchmarks including CUBLAS, CUFFT, ResNet-50, BERT): the naive single-run error varied up to 70%. Good practice cut the average error from 39.27% to 4.89%, a fall of 34.38 points. The standard deviation of the good-practice error was 0.25%, 0.28% and 0.21% across the three cases. (Section 5.3, Fig. 18, p. 18)
- The remaining error (-4.70%, -4.53% and -5.43%) matched each card's steady-state shunt error. It can only be removed by calibrating against an external meter. (p. 19)
- Coverage: power.draw is "for the entire board". The PMD itself missed the 3.3 V rail, which can be up to 10 W. (Sections 2.4 and 3.2, pp. 5, 7)
- GH200: the "instant" reading reflects CPU and GPU (and likely DRAM) together. Readings update every 100 ms but cover only the last 20 ms for GPU and 10 ms for CPU activity. (Section 6, p. 20)
- Earlier work cited: Fahad et al. found NVML energy errors up to 73% against a wall meter. (Section 7, p. 20)

## Relevance to this project

- GC1, GC3, NC1 (method support): GPU energy for training (S_P) and per-query inference (e_P) is only trustworthy if NVML sampling gaps are handled. A single short inference read naively can be off by tens of percent.
- Our reading: time per-query GPU inference in blocks of at least 32 iterations or 5 s, run four trials with random gaps, and discard the rise time. A PINN training run of minutes is long enough that window aliasing averages out. Short phases (for example an optimizer switch) should not be read on their own.
- Our reading: the ±5% per-card gain error cancels when we compare runs on the same GPU. It does not cancel in a GPU-versus-CPU comparison, because RAPL has its own different bias. Report a ±5% GPU uncertainty in S_P and e_P unless we calibrate.
- Our reading: record the GPU model, driver version and which NVML field (instant or average) was read, since the window changes with the driver.

## Check status and gaps

- Confirmed from the full arXiv v3 text, including tables, figures and Section 6.
- Correction to the old note: the old note said the "±5%" figure came from a secondary source and was not in the text. In fact the arXiv preprint states it directly (pp. 3, 11, 14). The SC24 wording was still not read.
- Abstract "35%" and Fig. 18 "34.38%" describe the same result (percentage points). Use the Fig. 18 numbers.
- Not read: the SC24 published version. Its numbers may differ from v3.
