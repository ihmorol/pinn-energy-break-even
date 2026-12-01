# Tschand et al. (2025): MLPerf Power benchmarking methodology

## Source

- Title: MLPerf Power: Benchmarking the Energy Efficiency of Machine Learning Systems from µWatts to MWatts for Sustainable AI
- Authors: Arya Tschand, Arun Tejusve Raghunath Rajan, Sachin Idgunji, Anirban Ghosh, Jeremy Holleman, Csaba Kiraly, Pawan Ambalkar, Ritika Borkar, Ramesh Chukka, Trevor Cockrell, Oliver Curtis, Grigori Fursin, Miro Hodak, Hiwot Kassa, Anton Lokhmotov, Dejan Miskovic, Yuechao Pan, Manu Prasad Manmathan, Liz Raymond, Tom St. John, Arjun Suresh, Rowan Taubitz, Sean Zhan, Scott Wasson, David Kanter, Vijay Janapa Reddi
- Year and publication or preprint version: 2025 IEEE International Symposium on High Performance Computer Architecture (HPCA), pp. 1201-1216 (Crossref, checked 2026-11-30: proceedings-article, published 2025-03). Version read: arXiv:2410.12032v2 (6 Feb 2025), which carries the HPCA 2025 header.
- DOI or source URL: https://doi.org/10.1109/HPCA61900.2025.00092 ; https://arxiv.org/abs/2410.12032
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of arXiv v2 (not yet read by a human member)
- Access: full text
- Local file: `downloads/mlperf-power-2024/mlperf-power-2024.pdf`, SHA-256 865ab1673906550ab1500f93132c4761666581c94bc96e84ab75664f27598ec2

## Question and setting

An industry methodology for measuring ML system energy efficiency from tiny devices to datacenter training. It sets measurement rules and analyses 1,841 verified submission results (590 datacenter, 792 edge and 447 tiny inference results, plus 12 training results). No PDEs. Locators are PDF page numbers of arXiv v2.

## Claims we may use

- Myth 1: measuring only the accelerator is not enough. Different components (accelerator, network, CPU during data loading) are active at different stages, so full-system power is needed. (Section III.C, p. 5)
- Myth 2: TDP and PSU ratings are not power use. They "often grossly overestimate" real consumption. (Section III.C, p. 5)
- Myth 3: PUE measures the datacenter, not the ML system, so MLPerf excludes it. (Section III.C, p. 5)
- Principle 1, full system: datacenter results include compute nodes and interconnect. Cooling devices and storage nodes are not yet included. Drives inside compute blades are included. (Section IV.A, p. 5)
- Principles 2-3, phase alignment: power is aligned with the execution phase using hardware pins (tiny devices), software timestamps (larger systems) or run start and stop log lines (training). Data setup and pre-processing are "not accounted for". (Section IV.A, p. 6)
- Principle 4, minimum duration: if a workload finishes before 60 s, it is run in a loop until 60 s. Longer workloads are measured to completion, and power is averaged over valid samples. (Section IV.A, p. 6; Section IV.D, p. 7)
- Metric: inference efficiency is samples/s divided by W, which gives samples per joule. (Section IV.A, p. 6)
- Edge and datacenter inference use a SPEC-approved analyzer (for example a Yokogawa WT310), an NTP time sync, and a "range mode" first run that fixes the analyzer ranges for later runs. (Sections III.A and IV.B, pp. 4, 6-7) AC wall readings on devices under 75 W have larger error because of the high crest factor. (Section III.A, p. 4)
- Training uses the node's own telemetry (IPMI or Redfish), preferably out of band. PDU-level data is allowed only if every node on that PDU is in the job. Submitters must document telemetry accuracy. Energy to train is the sum of per-node power integrated over the run window. (Section IV.C, p. 7)
- Accuracy is set per segment, reporting uses one format, and every submission is reviewed by a committee. (Section IV.D, pp. 7-8)
- Scaling the number of accelerators 64x for Llama2-70b fine-tuning raised energy 3.8x and cut training time 93%. Energy and time must be reported separately. (Section I, p. 2; Section V.B, Fig. 6, p. 9)
- On average, datacenter BERT inference at 99.9% of reference accuracy is half as energy efficient as at 99%. (Section V.D, Fig. 8, p. 11)
- Software-only changes on identical hardware gave up to 28% efficiency gain with under 1% performance loss. 89% of such pairs improved, and 18% improved by more than 50%. (Section I, p. 2; Section V.F, pp. 11-12)

## Relevance to this project

- GC1, GC3, GC5, NC1 (method support): the paper gives a citable industry rule set. It supports metered (not TDP) energy, phase-aligned windows, a 60 s minimum measurement window, and separate energy and time.
- Our reading: the 60 s loop rule fits our per-query cost e. Repeat short PINN inferences and short sparse solves until each block lasts at least 60 s, then divide by the number of queries.
- Our reading: MLPerf excludes data setup from the measured window. Our break-even must not do this: our S includes setup and training by design, so we should state where we depart from MLPerf.
- Our reading: the BERT result (99.9% accuracy costs about 2x the energy of 99%) is outside-domain support for measuring break-even at two or more accuracy targets (GC5, NC2).
- Our reading: Myth 1 argues for a wall-power or full-node figure next to the RAPL plus NVML figure when GPU and CPU methods are compared.

## Check status and gaps

- Correction to the old note: the first author is Arya Tschand, not Vijay Janapa Reddi (last author). The HPCA DOI and pages are now confirmed. The note key stays `mlperf-power-2024`.
- The paper does not give its own numbers for sampling rates or analyzer accuracy. It refers to the MLPerf Inference and Training rules for those. Those rule documents were not read.
- Figure 11b data are marked unverified by MLPerf Power (footnote 1, p. 12).
- No repeats-and-seeds rule and no idle-power rule are stated in the paper text.
