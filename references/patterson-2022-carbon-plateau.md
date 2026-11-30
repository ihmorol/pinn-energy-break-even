# Patterson et al. (2022): The carbon footprint of ML training will plateau, then shrink

## Source

- Title: The Carbon Footprint of Machine Learning Training Will Plateau, Then Shrink
- Authors: David Patterson, Joseph Gonzalez, Urs Hölzle, Quoc Le, Chen Liang, Lluis-Miquel Munguia, Daniel Rothchild, David So, Maud Texier, Jeff Dean
- Year and publication or preprint version: 2022, Computer (IEEE) 55(7):18-28; preprint arXiv:2204.05149v1. Crossref check on 2026-11-30: DOI 10.1109/MC.2022.3148714, Computer, volume 55, issue 7, pages 18-28, July 2022, 10 authors.
- DOI or source URL: https://doi.org/10.1109/MC.2022.3148714 ; preprint https://arxiv.org/abs/2204.05149
- Date checked: 2026-11-30
- Reader: Claude Code AI agent, full-text read of the arXiv v1 preprint
- Access: full text of arXiv v1 (12 pages, all sections read). The IEEE Computer version was not read; page numbers below are arXiv page numbers.
- Local file: `downloads/patterson-2022-carbon-plateau/patterson-2022-carbon-plateau.pdf`, SHA-256 99baa6948df14609dcbbc078cbef024bebb2fd62e842c027cb8859e5f5814701

## Question and setting

Industry analysis by Google authors of ML training energy and operational CO2e. It gives an energy and carbon formula, two case studies (Transformer to Evolved Transformer to Primer; GPT-3 vs GLaM), Google-wide measured ML energy share for one week in April of 2019, 2020 and 2021, and a critique of earlier published estimates. Not a PDE paper.

## Claims we may use

- Formula: MWh = (Hours to train × Number of Processors × Average Power per Processor) × PUE; tCO2e = MWh × tCO2e per MWh (Section 2, p. 4). "Processor" includes all server components such as local memory and network links (p. 4).
- Carbon intensity is "harder to obtain" than the other factors; the paper uses Google datacenter values (p. 4). Reference values: average industry PUE in 2020 was 1.58, cloud PUEs about 1.10; average datacenter carbon intensity in 2020 was 0.429 tCO2e per MWh (Section 2, p. 3).
- Operational emissions only; lifecycle (embodied) emissions are left to future work (Section 1, p. 1).
- Google-wide measurement method (Section 5, p. 7): energy of all TPUs and GPUs including dedicated servers and networking, including datacenter overheads, plus CPU inference energy estimated from Google-Wide Profiling and converted to energy "using sensors that measure server power". The authors say this likely overestimates and may double count some host CPUs.
- Result: ML was 10% to 15% of Google's total energy in each measured week, while ML was 70% to 80% of FLOPS (Section 5, p. 7). "About ⅗ of ML energy use is for inference and ⅖ for training", covering research, development, testing and production (p. 7; restated in Section 8, p. 9).
- Error of estimates: published estimates for papers that omitted emissions "have been off 100x-100,000x" (Abstract, p. 1).
- Worked case (Section 7, p. 9): Strubell et al. estimated 284 tCO2e for the Evolved Transformer NAS; the actual figure was 3.2 tCO2e, 88x smaller. Causes: 5x from using older GPUs, average PUE and average carbon intensity instead of Google's real values, and 18.7x from assuming full-size search instead of the small proxy task.
- One-time versus every-time cost: some citing papers confused the one-time NAS cost with the training cost, a difference of more than 1000x. Training the medium Evolved Transformer takes 120 TPUv2 hours, costs $40 and emits 2.4 kg (Section 7, p. 9). Footnote 11 (p. 9): the NAS runs for Evolved Transformer and Primer emit 1347x and 1618x more CO2e than their training.
- "Accuracy is difficult if estimated retrospectively" (Section 7, p. 9).
- NAS payback: the Evolved Transformer NAS used 7.5 MWh; using Evolved Transformer to train Meena saved 15x that energy; "NAS is a net environmental gain if the discovered model is trained more than a few times" (Section 6, p. 8).
- FLOPs critique: "FLOPs is not a good metric, for time and energy can be uncorrelated with FLOPs"; AutoML found faster models using 2.4x as many FLOPs; a DRAM access is about 6000x the energy of a 16-bit FLOP (1300 vs 0.21 pJ) (Section 7, p. 8).
- Recommendations (Section 8, p. 10): datacenter providers should publish PUE, %CFE and CO2e/MWh per location; ML researchers should publish their energy consumption and carbon footprint, which "is difficult to do accurately post-hoc".
- Case study 1 reference point: P100 GPU, average PUE 1.60 (2017), 0.488 tCO2e per MWh; overall reduction 747x in CO2e and 83x in energy (Sections 1 and 3, pp. 2-5).

## Relevance to this project

- Measuring versus estimating: gives a quantified example of estimate error (88x for one NAS; 100x to 100,000x in general) and says accurate accounting is hard after the fact. Our reading: strong support for metering energy during the run rather than reconstructing it.
- Separating per-query and training cost: Google's measured 3/5 inference vs 2/5 training split (one week per year, 2019 to 2021), and the statement that "the combined emissions of training and serving need to be minimized" (Section 8, p. 9).
- Break-even framing: the NAS payback argument (a one-time search cost repaid by cheaper downstream training) and the one-time vs every-time confusion match the S vs N e structure of our cost model. Our reading only; the paper computes no break-even count.
- Carbon labelling: carbon is computed as energy times a stated carbon intensity, with PUE stated separately. Our reading: report PUE (or that none was applied), the carbon factor and its source.
- Cost measure: the FLOPs critique supports metering energy and time instead of using FLOPs as a proxy.

## Check status and gaps

- Confirmed: full text v1 read; published metadata via Crossref.
- Location of the 60/40 split confirmed: arXiv Section 5, p. 7, stated as "about ⅗ ... and ⅖". The IEEE page number was not checked because the published version was not read.
- The Google-wide numbers are internal measurements that outsiders cannot check. The 88x correction relies on Google's own data.
- Correction to the old note: the old note implied the 60/40 split was from "a Google study, 2022" cited in Luccioni et al.; it is this paper's own measurement.
