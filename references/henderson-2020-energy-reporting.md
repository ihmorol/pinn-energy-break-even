# Henderson et al. (2020): Systematic reporting of energy and carbon footprints

## Source

- Title: Towards the Systematic Reporting of the Energy and Carbon Footprints of Machine Learning
- Authors: Peter Henderson, Jieru Hu, Joshua Romoff, Emma Brunskill, Dan Jurafsky, Joelle Pineau
- Year and publication or preprint version: 2020, Journal of Machine Learning Research 21(248). The arXiv v2 header (29 Nov 2022) prints "Journal of Machine Learning Research 21 (2020) 1-44". JMLR assigns no DOI, so there is no Crossref record to check. Version read: arXiv:2002.05651v2.
- DOI or source URL: https://www.jmlr.org/papers/v21/20-312.html ; https://arxiv.org/abs/2002.05651
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read (not yet read by a human member)
- Access: full text, arXiv v2 PDF (44 pages including appendices)
- Local file: `downloads/henderson-2020-energy-reporting/henderson-2020-energy-reporting.pdf`, SHA-256 61a1e2c552f8e3f3ee5bdf67f2d37e9d2c4dd99970670b709f3d8e476a42ef8f

## Question and setting

A framework paper. It presents the experiment-impact-tracker tool, which logs CPU, DRAM and GPU power, per-process use, hardware, package versions and grid region, and turns them into energy (kWh) and carbon (CO2eq) reports. Case studies cover image classification inference, machine translation inference and deep reinforcement learning (RL) training. There are no PDEs, no classical solvers and no break-even analysis. Cost measures: energy, runtime, FLOPs (the paper calls them FPOs), parameters and carbon.

## Claims we may use

- Sources: CPU and DRAM power come from Intel RAPL through the powercap interface or from Intel Power Gadget. GPU power comes from nvidia-smi. Per-process CPU use comes from psutil, and per-process GPU use comes from nvidia-smi. (Section 4.3.1, p. 10)
- On a shared Slurm node, RAPL reports the whole machine, including other jobs. Without a correction, two jobs on one worker would double-count CPU energy. (Section 4.3.1, p. 10)
- Attribution rule: E_total = PUE x sum over processes of (p_dram e_dram + p_cpu e_cpu + p_gpu e_gpu), where p is the process's share of each resource in use. (Eq. 1, Section 4.3.1, p. 10)
- Boundary: only DRAM, CPU and GPU are measured. A PUE factor stands in for everything else. The default PUE is the constant used by Strubell et al. 2019; the value is not printed in the text we read. (Section 3.1, p. 4; Section 4.3.1, p. 12)
- Missing parts: the tool does not record disk I/O energy, power conversion or voltage-regulator overhead. (Appendix G, p. 44)
- GPU power is polled, not read from an energy counter. "In particularly short jobs or highly erratic workloads", a poll can land on an unrepresentative sample. The authors assume workloads are long and steady enough for this to average out. (Appendix G, p. 43)
- Repeats: when energy is compared across models, report standard errors over several runs. Mixed-effects models can control for other sources of variation. (Appendix G, p. 43; Appendix H, p. 44) Generated appendices show means with standard error over experiments. (Section 4.3, p. 10)
- Holding hardware fixed: "Hardware can also be held relatively constant by using the same machine for all experimental runs." Carbon comparisons need one fixed carbon intensity, not live values. (footnote 19, p. 16; Appendix H, p. 44)
- Tool overhead: under 1% runtime for 200 epochs of a one-hidden-layer regression and about 0.5% for 500 epochs, on a CPU-only Mac. Start-up and shutdown costs dominate in short scripts. (Appendix G, p. 43)
- GPU sensor accuracy is taken from NVIDIA's documentation ("+/- 5 watts"). RAPL and NVML errors depend on chipset and workload. (Appendix G, pp. 42-43)
- FLOPs are a poor proxy across architectures. Over 50,000 inference rounds and 4 seeds, FLOPs against energy gave R^2 = 0.083 (Pearson 0.289) and FLOPs against time gave R^2 = 0.005. Within VGG variants, FLOPs against energy gave R^2 = 0.999. Parameters against energy gave R^2 = 0.002. (Section 5.1, Fig. 3, p. 14; Appendix D, p. 39)
- Partial-information estimates are unreliable. GPU-time x TDP (utilization 1/3 or 1), GPU-hours x TDP, and PFLOPs-hr / (PFLOPs/TDP) all differed significantly from full tracking on a PPO Pong run. (Section 5.2, Fig. 4, p. 15; Appendix E, p. 40)
- Training and deployment: the paper encourages "reporting of both estimated training and deployment energy costs", so that the trade-off between training and lifetime inference can be judged. (Section 7.2, p. 23)
- Logged items: Python packages and versions, CPU and GPU hardware, start and end times, tool version, grid region, carbon intensity, CPU and GPU package power, per-process use, GPU performance states, memory, real-time CPU frequency and disk write speed. Raw data are kept so the accounting can be redone. (Sections 4.2-4.3, p. 9)
- Reporting rarity: in 100 sampled NeurIPS 2019 papers, 1 measured energy, 45 measured runtime and 46 gave hardware. (Example 1, p. 6)
- Region choice: running in Quebec gives about 30x lower carbon emissions than Estonia (2017 averages). (Section 6.2, p. 18)

## Relevance to this project

- GC1, GC3, NC1 (method support, not gap evidence): this paper supports metering both methods with counters rather than TDP or FLOPs estimates. It also supports reporting energy and runtime as separate quantities, since FLOPs predict neither across architectures.
- The paper backs our cost-model split. It asks for training (S) and deployment (e) energy to be reported separately, which is what E(N) = S + N e needs.
- Our reading: on one machine, the GPU model and the CPU sparse solver can both be read through RAPL (package and DRAM) plus NVML. The boundary sentence must say that PSU loss, fans, disk and idle devices are excluded unless a wall meter is added.
- Our reading: the shared-node double counting warning means our runs should hold the node exclusively. If they cannot, per-process attribution must be stated.
- Our reading: the polling caveat means short solver queries should be timed in blocks, not one by one.

## Check status and gaps

- Confirmed from the full arXiv v2 text: all claims above.
- Corrected from the old note: the local file is now the arXiv v2 PDF with a new hash (the old note's hash 798ac1ea... is for a file not present in this worktree). The old note's quote and its R^2 = 0.083 figure are confirmed. The page range 1-43 in the old note conflicts with "1-44" printed on the arXiv v2 header. Check the JMLR page before citing pages.
- The default PUE value is not given in the text; do not quote one from this paper.
- The paper gives no protocol for warm-up, fixed clocks or idle subtraction. Those rules must come from other sources.
