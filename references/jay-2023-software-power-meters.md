# Jay et al. (2023): experimental comparison of software-based power meters

## Source

- Title: An experimental comparison of software-based power meters: focus on CPU and GPU
- Authors: Mathilde Jay, Vladimir Ostapenco, Laurent Lefèvre, Denis Trystram, Anne-Cécile Orgerie, Benjamin Fichel
- Year and publication or preprint version: 2023, 2023 IEEE/ACM 23rd International Symposium on Cluster, Cloud and Internet Computing (CCGrid 2023), Bangalore, pp. 106-118 (Crossref, checked 2026-11-30: proceedings-article, May 2023). Version read: HAL hal-04030223v2 (submitted 3 Apr 2023, CC BY-SA 4.0).
- DOI or source URL: https://doi.org/10.1109/CCGrid57682.2023.00020 ; https://inria.hal.science/hal-04030223v2
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of the HAL author version (not yet read by a human member)
- Access: full text (HAL author version; the IEEE pagination was not seen)
- Local file: `downloads/jay-2023-software-power-meters/jay-2023-software-power-meters.pdf`, SHA-256 89e4c5e4f37c78c33d9be78b3384455607a4ab87172dbb0c8621aa601d066687

## Question and setting

How do nine software power meters compare with each other and with physical meters? The tools were PowerAPI (SmartWatts), Scaphandre, Energy Scope, Perf, CodeCarbon 2.0.0, Carbon Tracker 1.1.6, Experiment Impact Tracker, Green Algorithms 2.2 and ML CO2 Impact. They were tested on one Grid'5000 Gemini node: an NVIDIA DGX-1 with 2x Intel Xeon E5-2698 v4 (Broadwell, 20 cores each), 512 GiB RAM and 8x V100-SXM2-32GB. References were an Omegawatt wall meter (max 50 Hz, 0.1 W precision, used at 1 Hz) and the BMC (0.2 Hz). Workloads were the NAS Parallel Benchmarks EP, MG and LU (plus IS) on CPU and in CUDA on GPU. MG is a V-cycle multigrid kernel and LU is a Gauss-Seidel CFD pseudo-application. Locators are PDF page numbers of the HAL file (page 1 is the HAL cover).

## Claims we may use

- Protocol: hyper-threading and Turbo Boost were turned off and the CPU frequency was set to maximum. GPUs used the default power management. (Section IV.A.2, PDF p. 7)
- Protocol: there was a one-minute pause between runs to let components cool. Every experiment was run ten times. The default PUE multiplier in Experiment Impact Tracker and Carbon Tracker was removed. The whole study used nearly 480 kWh. (Section IV.C, PDF p. 7)
- Default sampling rates: PowerAPI 1 Hz, Scaphandre 0.1 Hz, Energy Scope 2 Hz, Perf 10 Hz, CodeCarbon 1/15 Hz, Experiment Impact Tracker 1 Hz, Carbon Tracker 0.1 Hz. Green Algorithms and ML CO2 Impact are TDP-based calculators. (Table I, PDF p. 6)
- CodeCarbon retrieves a TDP value from an internal database when RAPL and Power Gadget are not available. (Section III.A.2, PDF p. 4)
- NVML documentation states nvmlDeviceGetPowerUsage() is accurate "within 5%" of the GPU and its associated circuitry. RAPL updates about every 1 ms. AMD Zen RAPL is model-based and can be inconsistent. (Section II.A.3, PDF p. 3)
- Coverage gap: RAPL- and NVML-based tools cover only CPU, DRAM and/or GPU. Fans, storage, network and the PSU are missed. In CPU runs, idle GPUs are not counted, so the gap to the wall meter is larger. After GPU runs, wall power stays high for a while (likely fans), which the tools do not see. (Section V.A.1, PDF pp. 7-8)
- Correlation of tool power with the wall meter was about 0.95: Energy Scope 0.972, PowerAPI 0.956, Scaphandre 0.947 and Perf 0.93. (Section V.A.2, PDF p. 8)
- The tool-to-wall relation is not a constant offset. Regression slopes were 1.17 (CPU runs) and 1.18 (GPU runs). It "must be studied for each compute node architecture or even for each individual compute node". (Section V.A.2, PDF p. 8)
- Energy totals: the wall meter reported more energy than all tools. On CPU runs, most RAPL tools agreed, but CodeCarbon reported "almost twice as high" as other RAPL-based tools. On GPU runs, tools differed more, which the authors tie to sampling rate. Experiment Impact Tracker varied most. (Section V.A.3, PDF pp. 8-9)
- The TDP calculators came closer to the wall meter, except on MG. The authors read this as working only for constant workloads with known average use, with "no guarantee" of quality. (Section V.A.3, PDF p. 9; Section VI, PDF p. 11)
- Overhead: energy overhead was under 1% on average and about 2% at most. Scaphandre was 0.85%, Carbon Tracker 0.76% and Experiment Impact Tracker 0.68%. CPU overhead was under 2% at default rates, PowerAPI 3.7% at 10 Hz and Scaphandre about 6% at 1 Hz. (Section V.A.4, PDF p. 9)
- Maximum rates: Energy Scope 50 Hz, Perf 1000 Hz (with an overhead warning), PowerAPI 10 Hz and Scaphandre 0.5 Hz. (Section V.A.5, PDF p. 9)
- Process-level split: PowerAPI and Scaphandre agreed for identical parallel jobs but differed for unlike jobs, with no reference to judge them. (Section V.C, PDF p. 10)
- Conclusion: "No software-based power meter allows one to exactly measure the complete energy or the power consumed by the computing node". Short runs need high sampling rates. (Section VI, PDF p. 11)

## Relevance to this project

- GC1, GC3, NC1 (method support): this is the closest paper to our setting. It has one node, CPU and GPU workloads, and a multigrid kernel among the CPU tests. It shows that RAPL plus NVML readings track wall power but miss 15-18% or more at the margin, with a slope that is not constant.
- Our reading: if we report RAPL plus NVML energy only, the error is in the boundary, not only in the sensor. It affects GPU and CPU methods differently: idle GPUs during a CPU solve are excluded unless we add them. A wall meter or BMC reading on the same node would let us report both boundaries.
- Our reading: do not use CodeCarbon's default 15 s sampling for short solver queries, and check its CPU figures against raw RAPL. Its CPU energy differed about 2x from other RAPL tools here.
- Our reading: the protocol (no hyper-threading, no turbo, fixed frequency, one-minute cool-down, ten repeats) can be copied for our CPU solver runs.

## Check status and gaps

- New note, written from a full read of the HAL version.
- Internal inconsistency: Scaphandre's rate is 0.1 Hz in Table I and 0.2 Hz in the configuration text (Section IV.C), but the correlation text says 0.5 Hz (Section V.A.2).
- Possible tension: CodeCarbon is "almost twice as high" as other RAPL tools (Section V.A.3), yet it "has the lowest offset in all experiments" (Section VI). Our reading: both can hold if its higher CPU figure sits closer to the wall meter. This is uncertain.
- Results come from one DGX-1 node with Broadwell CPUs and V100 GPUs. The authors list other nodes as future work.
- Energy bar values in Fig. 2 were not read as numbers. Only the text statements are used.
