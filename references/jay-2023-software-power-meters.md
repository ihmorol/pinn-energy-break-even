# Jay et al. (2023): experimental comparison of software-based power meters

## Source

- Title: An experimental comparison of software-based power meters: focus on CPU and GPU
- Authors: Mathilde Jay, Vladimir Ostapenco, Laurent Lefèvre, Denis Trystram, Anne-Cécile Orgerie, Benjamin Fichel
- Year and publication or preprint version: 2023, 2023 IEEE/ACM 23rd International Symposium on Cluster, Cloud and Internet Computing (CCGrid 2023), Bangalore, pp. 106-118 (Crossref, checked 2026-11-30: proceedings-article, May 2023). We read HAL hal-04030223v2 (submitted 3 Apr 2023, CC BY-SA 4.0).
- DOI or source URL: https://doi.org/10.1109/CCGrid57682.2023.00020 ; https://inria.hal.science/hal-04030223v2
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full HAL author version. No team member has read it yet.
- Access: full text (HAL author version; we did not see the IEEE page numbers)
- Local file: `downloads/jay-2023-software-power-meters/jay-2023-software-power-meters.pdf`, SHA-256 89e4c5e4f37c78c33d9be78b3384455607a4ab87172dbb0c8621aa601d066687

## Question and setting

The paper compares nine software power meters with each other and with physical meters. The tools were PowerAPI (SmartWatts), Scaphandre, Energy Scope, Perf, CodeCarbon 2.0.0, Carbon Tracker 1.1.6, Experiment Impact Tracker, Green Algorithms 2.2 and ML CO2 Impact. They were tested on one Grid'5000 Gemini node: an NVIDIA DGX-1 with 2x Intel Xeon E5-2698 v4 (Broadwell, 20 cores each), 512 GiB RAM and 8x V100-SXM2-32GB. The references were an Omegawatt wall meter (up to 50 Hz, 0.1 W precision, used at 1 Hz) and the BMC (0.2 Hz). The workloads were the NAS Parallel Benchmarks EP, MG and LU (plus IS), on the CPU and in CUDA on the GPU. MG is a V-cycle multigrid kernel, and LU is a small CFD-style program that uses Gauss-Seidel. Page numbers are PDF pages of the HAL file (page 1 is the HAL cover).

## Claims we may use

- Setup: hyper-threading and Turbo Boost were turned off, and the CPU frequency was set to its maximum. GPUs used their default power management. (Section IV.A.2, PDF p. 7)
- Setup: there was a one-minute pause between runs to let the parts cool. Every experiment was run ten times. The default PUE multiplier in Experiment Impact Tracker and Carbon Tracker was removed. The whole study used nearly 480 kWh. (Section IV.C, PDF p. 7)
- Default sampling rates: PowerAPI 1 Hz, Scaphandre 0.1 Hz, Energy Scope 2 Hz, Perf 10 Hz, CodeCarbon 1/15 Hz, Experiment Impact Tracker 1 Hz and Carbon Tracker 0.1 Hz. Green Algorithms and ML CO2 Impact are calculators based on TDP. (Table I, PDF p. 6)
- When RAPL and Power Gadget are not available, CodeCarbon takes a TDP value from its own database. (Section III.A.2, PDF p. 4)
- The NVML documentation says nvmlDeviceGetPowerUsage() is accurate "within 5%" for the GPU and the circuits around it. RAPL updates about every 1 ms. On AMD Zen, RAPL comes from a model and can be inconsistent. (Section II.A.3, PDF p. 3)
- What the tools miss: tools based on RAPL and NVML cover only the CPU, DRAM and/or GPU. They miss fans, storage, network and the power supply. In CPU runs, idle GPUs are not counted, so the gap to the wall meter is larger. After GPU runs, wall power stays high for a while (probably the fans), and the tools do not see this. (Section V.A.1, PDF pp. 7-8)
- The correlation of tool power with the wall meter was about 0.95: Energy Scope 0.972, PowerAPI 0.956, Scaphandre 0.947 and Perf 0.93. (Section V.A.2, PDF p. 8)
- The gap between tool and wall is not a constant offset. The regression slopes were 1.17 (CPU runs) and 1.18 (GPU runs). The relation "must be studied for each compute node architecture or even for each individual compute node". (Section V.A.2, PDF p. 8)
- Total energy: the wall meter gave more energy than every tool. On CPU runs most RAPL tools agreed, but CodeCarbon gave "almost twice as high" a value as the other RAPL tools. On GPU runs the tools differed more, which the authors put down to sampling rate. Experiment Impact Tracker varied the most. (Section V.A.3, PDF pp. 8-9)
- The TDP calculators came closer to the wall meter, except on MG. The authors take this to work only for steady workloads with a known average use, and say there is "no guarantee" of quality. (Section V.A.3, PDF p. 9; Section VI, PDF p. 11)
- Overhead: the tools added less than 1% energy on average and about 2% at most. Scaphandre added 0.85%, Carbon Tracker 0.76% and Experiment Impact Tracker 0.68%. CPU overhead was under 2% at default rates, 3.7% for PowerAPI at 10 Hz and about 6% for Scaphandre at 1 Hz. (Section V.A.4, PDF p. 9)
- Highest rates: Energy Scope 50 Hz, Perf 1000 Hz (with a warning about overhead), PowerAPI 10 Hz and Scaphandre 0.5 Hz. (Section V.A.5, PDF p. 9)
- Splitting energy between processes: PowerAPI and Scaphandre agreed for identical parallel jobs but disagreed for different jobs, and there was no reference to tell which was right. (Section V.C, PDF p. 10)
- Conclusion: "No software-based power meter allows one to exactly measure the complete energy or the power consumed by the computing node". Short runs need high sampling rates. (Section VI, PDF p. 11)

## Relevance to this project

- GC1, GC3 and NC1 (metered energy, separate energy and runtime break-even, full protocol). This paper supports our method. It is the closest paper to our setting: one node, CPU and GPU workloads, and a multigrid kernel among the CPU tests. It shows that RAPL plus NVML readings follow wall power, but the tools miss 15-18% or more of each change in power, and the gap is not a constant offset.
- Our reading: if we report only RAPL plus NVML energy, the error comes from what the boundary leaves out, not only from the sensor. This affects GPU and CPU methods differently: idle GPUs during a CPU solve are left out unless we add them. A wall meter or BMC reading on the same node would let us report both boundaries.
- Our reading: do not use CodeCarbon's default 15 s sampling for short solver queries, and check its CPU numbers against raw RAPL. Here its CPU energy was about 2x that of the other RAPL tools.
- Our reading: we can copy their setup for our CPU solver runs (no hyper-threading, no turbo, fixed frequency, a one-minute cool-down and ten repeats).

## Check status and gaps

- New note, written from a full read of the HAL version.
- The paper disagrees with itself on one point: Scaphandre's rate is 0.1 Hz in Table I and 0.2 Hz in the setup text (Section IV.C), but the correlation text says 0.5 Hz (Section V.A.2).
- Possible conflict: CodeCarbon is "almost twice as high" as the other RAPL tools (Section V.A.3), yet it "has the lowest offset in all experiments" (Section VI). Our reading: both can be true if its higher CPU number is closer to the wall meter. We are not sure.
- The results come from one DGX-1 node with Broadwell CPUs and V100 GPUs. The authors list other nodes as future work.
- We did not read the energy bar values in Fig. 2 as numbers. Only the statements in the text are used.
