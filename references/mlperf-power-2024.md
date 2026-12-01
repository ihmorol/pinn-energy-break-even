# Tschand et al. (2025): MLPerf Power benchmarking methodology

## Source

- Title: MLPerf Power: Benchmarking the Energy Efficiency of Machine Learning Systems from µWatts to MWatts for Sustainable AI
- Authors: Arya Tschand, Arun Tejusve Raghunath Rajan, Sachin Idgunji, Anirban Ghosh, Jeremy Holleman, Csaba Kiraly, Pawan Ambalkar, Ritika Borkar, Ramesh Chukka, Trevor Cockrell, Oliver Curtis, Grigori Fursin, Miro Hodak, Hiwot Kassa, Anton Lokhmotov, Dejan Miskovic, Yuechao Pan, Manu Prasad Manmathan, Liz Raymond, Tom St. John, Arjun Suresh, Rowan Taubitz, Sean Zhan, Scott Wasson, David Kanter, Vijay Janapa Reddi
- Year and publication or preprint version: 2025 IEEE International Symposium on High Performance Computer Architecture (HPCA), pp. 1201-1216 (Crossref, checked 2026-11-30: proceedings-article, published 2025-03). We read arXiv:2410.12032v2 (6 Feb 2025), which has the HPCA 2025 header.
- DOI or source URL: https://doi.org/10.1109/HPCA61900.2025.00092 ; https://arxiv.org/abs/2410.12032
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v2 text. No team member has read it yet.
- Access: full text
- Local file: `downloads/mlperf-power-2024/mlperf-power-2024.pdf`, SHA-256 865ab1673906550ab1500f93132c4761666581c94bc96e84ab75664f27598ec2

## Question and setting

An industry method for measuring how energy-efficient ML systems are, from tiny devices up to datacenter training. It sets measurement rules and analyses 1,841 checked submission results (590 datacenter, 792 edge and 447 tiny inference results, plus 12 training results). There are no PDEs. Page numbers are PDF pages of arXiv v2.

## Claims we may use

- Myth 1: measuring only the accelerator is not enough. Different parts (the accelerator, the network, the CPU while loading data) are busy at different stages, so the power of the whole system is needed. (Section III.C, p. 5)
- Myth 2: TDP and power supply ratings are not power use. They "often grossly overestimate" the real use. (Section III.C, p. 5)
- Myth 3: PUE measures the datacenter, not the ML system, so MLPerf leaves it out. (Section III.C, p. 5)
- Principle 1, whole system: datacenter results include the compute nodes and the links between them. Cooling and storage nodes are not included yet. Drives inside compute blades are included. (Section IV.A, p. 5)
- Principles 2-3, matching power to the run: power is lined up with the part of the run being measured, using hardware pins (tiny devices), software timestamps (larger systems) or the start and stop lines in the run log (training). Data setup and pre-processing are "not accounted for". (Section IV.A, p. 6)
- Principle 4, shortest measurement: if a workload ends in less than 60 s, it is run in a loop until 60 s have passed. Longer workloads are measured to the end, and power is averaged over the valid samples. (Section IV.A, p. 6; Section IV.D, p. 7)
- Measure: inference efficiency is samples/s divided by W, which gives samples per joule. (Section IV.A, p. 6)
- Edge and datacenter inference use a SPEC-approved power analyzer (for example a Yokogawa WT310), NTP time sync, and a first run in "range mode" that sets the analyzer ranges for later runs. (Sections III.A and IV.B, pp. 4, 6-7) Wall (AC) readings on devices under 75 W have larger errors because of the high crest factor. (Section III.A, p. 4)
- Training uses the node's own power readings (IPMI or Redfish), preferably read outside the node's main system. PDU-level data is allowed only if every node on that PDU is part of the job. Submitters must document how accurate their readings are. The energy to train is the power of each node summed and integrated over the run. (Section IV.C, p. 7)
- Accuracy targets are set for each segment, results use one reporting format, and a committee reviews every submission. (Section IV.D, pp. 7-8)
- Using 64x more accelerators for Llama2-70b fine-tuning raised energy 3.8x and cut training time by 93%. So energy and time must be reported separately. (Section I, p. 2; Section V.B, Fig. 6, p. 9)
- On average, datacenter BERT inference at 99.9% of the reference accuracy is half as energy-efficient as at 99%. (Section V.D, Fig. 8, p. 11)
- Changing only the software on the same hardware gave up to 28% better efficiency with less than 1% loss of speed. 89% of such pairs improved, and 18% improved by more than 50%. (Section I, p. 2; Section V.F, pp. 11-12)

## Relevance to this project

- GC1, GC3, GC5 and NC1 (metered energy, separate energy and runtime break-even, several accuracy targets, full protocol). This paper supports our method. It gives an industry rule set we can cite for measured energy (not TDP), measurement windows matched to each part of a run, a 60 s minimum window, and reporting energy and time separately.
- Our reading: the 60 s loop rule fits our per-query cost e. Repeat short PINN inferences and short sparse solves until each block lasts at least 60 s, then divide by the number of queries.
- Our reading: MLPerf leaves data setup out of the measured window. Our break-even must not do that, because our S includes setup and training by design. We should state where we differ from MLPerf.
- Our reading: the BERT result (99.9% accuracy costs about 2x the energy of 99%) is support from another field for measuring break-even at two or more accuracy targets (GC5, NC2).
- Our reading: Myth 1 is a reason to report a wall-power or whole-node figure next to the RAPL plus NVML figure when we compare GPU and CPU methods.

## Check status and gaps

- Correction to the old note: the first author is Arya Tschand, not Vijay Janapa Reddi (the last author). The HPCA DOI and pages are now confirmed. The note's file name stays `mlperf-power-2024`.
- The paper does not give its own numbers for sampling rates or analyzer accuracy. It points to the MLPerf Inference and Training rules for those, and we did not read those rule documents.
- The Figure 11b data are marked as not checked by MLPerf Power (footnote 1, p. 12).
- The paper text gives no rule on repeats and seeds and no rule on idle power.
