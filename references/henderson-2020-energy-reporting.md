# Henderson et al. (2020): Systematic reporting of energy and carbon footprints

## Source

- Title: Towards the Systematic Reporting of the Energy and Carbon Footprints of Machine Learning
- Authors: Peter Henderson, Jieru Hu, Joshua Romoff, Emma Brunskill, Dan Jurafsky, Joelle Pineau
- Year and publication or preprint version: 2020, Journal of Machine Learning Research 21(248). The arXiv v2 header (29 Nov 2022) prints "Journal of Machine Learning Research 21 (2020) 1-44". JMLR gives no DOI, so there is no Crossref record to check. We read arXiv:2002.05651v2.
- DOI or source URL: https://www.jmlr.org/papers/v21/20-312.html ; https://arxiv.org/abs/2002.05651
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full text. No team member has read it yet.
- Access: full text, arXiv v2 PDF (44 pages including appendices)
- Local file: `downloads/henderson-2020-energy-reporting/henderson-2020-energy-reporting.pdf`, SHA-256 61a1e2c552f8e3f3ee5bdf67f2d37e9d2c4dd99970670b709f3d8e476a42ef8f

## Question and setting

The paper proposes a way to report energy and carbon. It presents the experiment-impact-tracker tool, which logs CPU, DRAM and GPU power, how much each process uses, the hardware, package versions and the grid region, and turns these into energy (kWh) and carbon (CO2eq) reports. The case studies are image classification inference, machine translation inference and deep reinforcement learning (RL) training. There are no PDEs, no classical solvers and no break-even analysis. Costs measured: energy, run time, FLOPs (the paper calls them FPOs), parameters and carbon.

## Claims we may use

- Where the numbers come from: CPU and DRAM power from Intel RAPL, through the powercap interface or Intel Power Gadget. GPU power from nvidia-smi. CPU use per process from psutil, and GPU use per process from nvidia-smi. (Section 4.3.1, p. 10)
- On a shared Slurm node, RAPL reports the whole machine, including other people's jobs. Without a correction, two jobs on one worker would both count the same CPU energy. (Section 4.3.1, p. 10)
- How energy is shared out: E_total = PUE x sum over processes of (p_dram e_dram + p_cpu e_cpu + p_gpu e_gpu), where p is the process's share of each resource in use. (Eq. 1, Section 4.3.1, p. 10)
- Boundary: only DRAM, CPU and GPU are measured. A PUE factor stands in for everything else. The default PUE is the constant used by Strubell et al. 2019, but the value is not printed in the text we read. (Section 3.1, p. 4; Section 4.3.1, p. 12)
- What is left out: the tool does not record the energy of disk I/O, power conversion losses or voltage-regulator overhead. (Appendix G, p. 44)
- GPU power is sampled from time to time, not read from an energy counter. "In particularly short jobs or highly erratic workloads", a sample can land on an untypical moment. The authors assume jobs are long and steady enough for this to average out. (Appendix G, p. 43)
- Repeat runs: when you compare energy across models, report standard errors over several runs. Mixed-effects models can account for other sources of variation. (Appendix G, p. 43; Appendix H, p. 44) The generated appendices show means with standard errors over experiments. (Section 4.3, p. 10)
- Keeping hardware fixed: "Hardware can also be held relatively constant by using the same machine for all experimental runs." Carbon comparisons need one fixed carbon intensity, not live values. (footnote 19, p. 16; Appendix H, p. 44)
- Tool overhead: less than 1% of run time for 200 epochs of a regression with one hidden layer, and about 0.5% for 500 epochs, on a Mac with only a CPU. In short scripts, start-up and shutdown take most of the cost. (Appendix G, p. 43)
- GPU sensor accuracy is taken from NVIDIA's documentation ("+/- 5 watts"). RAPL and NVML errors depend on the chipset and the workload. (Appendix G, pp. 42-43)
- FLOPs are a poor stand-in for cost across different network types. Over 50,000 inference rounds and 4 seeds, FLOPs against energy gave R^2 = 0.083 (Pearson 0.289), and FLOPs against time gave R^2 = 0.005. Within VGG variants, FLOPs against energy gave R^2 = 0.999. Parameters against energy gave R^2 = 0.002. (Section 5.1, Fig. 3, p. 14; Appendix D, p. 39)
- Estimates from partial information are not reliable. GPU-time x TDP (with utilization 1/3 or 1), GPU-hours x TDP, and PFLOPs-hr / (PFLOPs/TDP) all differed clearly from full tracking on a PPO Pong run. (Section 5.2, Fig. 4, p. 15; Appendix E, p. 40)
- Training and deployment: the paper encourages "reporting of both estimated training and deployment energy costs", so readers can weigh training against inference over the model's life. (Section 7.2, p. 23)
- What is logged: Python packages and versions, CPU and GPU hardware, start and end times, the tool version, grid region, carbon intensity, CPU and GPU package power, use per process, GPU performance states, memory, live CPU frequency and disk write speed. Raw data are kept so the totals can be worked out again. (Sections 4.2-4.3, p. 9)
- How rarely energy is reported: of 100 sampled NeurIPS 2019 papers, 1 measured energy, 45 measured run time and 46 gave the hardware. (Example 1, p. 6)
- Choice of region: running in Quebec gives about 30x lower carbon emissions than running in Estonia (2017 averages). (Section 6.2, p. 18)

## Relevance to this project

- GC1, GC3 and NC1 (metered energy, separate energy and runtime break-even, full protocol). This paper supports our method; it is not evidence for a gap. It supports measuring both methods with counters instead of TDP or FLOPs estimates. It also supports reporting energy and run time separately, since FLOPs predict neither across network types.
- The paper supports how we split cost. It asks for training energy (S) and deployment energy (e) to be reported separately, which is what E(N) = S + N e needs.
- Our reading: on one machine, the GPU model and the CPU sparse solver can both be read through RAPL (package and DRAM) plus NVML. The boundary statement must say that power supply losses, fans, disk and idle devices are left out unless we add a wall meter.
- Our reading: because of the double-counting warning for shared nodes, our runs should have the node to themselves. If they cannot, we must state how energy is shared between processes.
- Our reading: because of the sampling warning, short solver queries should be timed in blocks, not one at a time.

## Check status and gaps

- Every claim above was checked against the full arXiv v2 text.
- Corrections to the old note: the local file is now the arXiv v2 PDF, with a new hash (the old note's hash 798ac1ea... belongs to a file that is not in this worktree). The old note's quote and its R^2 = 0.083 figure are confirmed. The old note gave the page range as 1-43, which does not match the "1-44" printed in the arXiv v2 header. Check the JMLR page before citing page numbers.
- The text does not give the default PUE value. Do not quote one from this paper.
- The paper gives no method for warm-up, fixed clock speeds or subtracting idle power. Those rules must come from other sources.
