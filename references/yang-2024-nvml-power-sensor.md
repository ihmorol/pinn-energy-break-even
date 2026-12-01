# Yang, Adamek, Armour (2024): accuracy of NVIDIA's built-in power sensor

## Source

- Title: Accurate and Convenient Energy Measurements for GPUs: A Detailed Study of NVIDIA GPU's Built-In Power Sensor (SC24 title). The version we read is arXiv:2312.02741v3 (12 Dec 2024), titled "Part-time Power Measurements: nvidia-smi's Lack of Attention".
- Authors: Zeyu Yang, Karel Adámek, Wesley Armour
- Year and publication or preprint version: 2024, SC24: International Conference for High Performance Computing, Networking, Storage and Analysis, pp. 1-17 (Crossref, checked 2026-11-30: proceedings-article, published 2024-11-17). We read the arXiv v3 preprint.
- DOI or source URL: https://doi.org/10.1109/SC41406.2024.00028 ; https://arxiv.org/abs/2312.02741
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v3 preprint. No team member has read it yet.
- Access: full text of the preprint. We did not read the SC24 text.
- Local file: `downloads/yang-2024-nvml-power-sensor/yang-2024-nvml-power-sensor.pdf`, SHA-256 b7d0013de1acc92094426e42377387f5cd9d4296f4dd9cf405cb044a609813a0

## Question and setting

The paper asks what nvidia-smi (and NVML) actually measures, how often, over what time window, and how accurately. The authors tested more than 70 GPUs (more than 25 models from 12 generations, Fermi to Hopper, plus a GH200). They compared the readings with an external shunt-based Power Measurement Device (PMD) sampled at 5 kHz, using square-wave micro-benchmarks and nine real workloads. There are no PDEs. This is a study of whether the measurements can be trusted.

## Claims we may use

- NVIDIA's documentation says power.draw is "accurate to within +/- 5 watts". On Ampere and newer devices, power.draw returns an average over 1 s. (Section 2.4, p. 5)
- The power error is a percentage, not a fixed 5 W. On most cards it is within ±5%, so a 700 W H100 could be off by about ±30-35 W. (pp. 3, 11, 14) An RTX 3090 followed the PMD in a near-straight line with R^2 = 0.9999. (Fig. 8, p. 10)
- Comparing tasks on the same GPU is still reliable, because each card is close to linear. Comparing results across different GPUs is not, because each card has its own random error. (Section 4.4, p. 14)
- Update period: mostly 20 ms on a V100 and 101 ms on an A100. (Fig. 6, p. 9) The reading picks up a change in load at the next update, 0 to 100 ms late. The 1 s average option rises in a straight line over about 1 s. (Section 4.2, p. 9)
- Averaging window: GTX 1080 Ti averages 10 ms of every 20 ms, A100 25 ms of every 100 ms, and RTX 3090 100 ms of every 100 ms. (Section 4.3, p. 12) On A100 and H100, only 25% of the run time is sampled. On Volta and Pascal, 50% is missed. (Section 5.1 Case 3, p. 17; abstract)
- The behaviour depends on the GPU generation and the driver. Turing: 100 ms update and 100 ms window. On other Ampere and Ada cards, the window was 1 s before March 2023, 100 ms on driver 530, and then 1 s again. On H100, the instant option averages 25 ms, and the default and average options average 1 s. (Fig. 14 caption, p. 15)
- Short programs: for some GPUs, the power measured for a short program probably reflects activity from before it ran. (Section 4.2, p. 9)
- With 100 ms loads on an A100 and no correction, the standard deviation of the energy error reached up to 30%. Adding 25 ms delays brought it below 5%. (Section 5.1, p. 17)
- Good practice (Section 5.1, p. 17): (1) run the target for 32 iterations in a row or for at least 5 s, and add 8 evenly spaced delays if the averaging window is short; (2) do four separate trials with a random delay between them; (3) throw away the repetitions during the rise time, and shift the data so it lines up with GPU activity. The RTX 3090 rise time was about 250 ms. With the 1 s average option, throw away the first 1250 ms. (pp. 16-17)
- Real workloads (9 benchmarks, including CUBLAS, CUFFT, ResNet-50 and BERT): the error of a naive single run varied by up to 70%. Good practice cut the average error from 39.27% to 4.89%, a drop of 34.38 points. With good practice, the standard deviation of the error was 0.25%, 0.28% and 0.21% across the three cases. (Section 5.3, Fig. 18, p. 18)
- The error that remained (-4.70%, -4.53% and -5.43%) matched each card's steady-state error against the shunt. Only calibrating against an external meter can remove it. (p. 19)
- What is covered: power.draw is "for the entire board". The PMD itself missed the 3.3 V rail, which can draw up to 10 W. (Sections 2.4 and 3.2, pp. 5, 7)
- GH200: the "instant" reading covers the CPU and GPU together (and probably DRAM). Readings update every 100 ms but cover only the last 20 ms of GPU activity and the last 10 ms of CPU activity. (Section 6, p. 20)
- Earlier work cited: Fahad et al. found NVML energy errors of up to 73% against a wall meter. (Section 7, p. 20)

## Relevance to this project

- GC1, GC3 and NC1 (metered energy, separate energy and runtime break-even, full protocol). This paper supports our method. GPU energy for training (S_P) and for inference per query (e_P) can only be trusted if the gaps in NVML sampling are handled. One short inference read naively can be off by tens of percent.
- Our reading: time GPU inference per query in blocks of at least 32 iterations or 5 s, run four trials with random gaps between them, and throw away the rise time. A PINN training run that lasts minutes is long enough for the window effects to average out. Short phases (for example the switch between optimizers) should not be read on their own.
- Our reading: the ±5% error of each card cancels when we compare runs on the same GPU. It does not cancel when we compare a GPU with a CPU, because RAPL has its own, different bias. Report a ±5% GPU uncertainty on S_P and e_P unless we calibrate.
- Our reading: record the GPU model, the driver version and which NVML field (instant or average) was read, since the window changes with the driver.

## Check status and gaps

- Checked against the full arXiv v3 text, including the tables, figures and Section 6.
- Correction to the old note: the old note said the "±5%" figure came from another source and was not in the text. In fact the arXiv preprint states it directly (pp. 3, 11, 14). We still have not read the SC24 wording.
- The "35%" in the abstract and the "34.38%" in Fig. 18 describe the same result (in percentage points). Use the Fig. 18 numbers.
- Not read: the published SC24 version. Its numbers may differ from v3.
