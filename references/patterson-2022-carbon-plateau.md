# Patterson et al. (2022): The carbon footprint of ML training will plateau, then shrink

## Source

- Title: The Carbon Footprint of Machine Learning Training Will Plateau, Then Shrink
- Authors: David Patterson, Joseph Gonzalez, Urs Hölzle, Quoc Le, Chen Liang, Lluis-Miquel Munguia, Daniel Rothchild, David So, Maud Texier, Jeff Dean
- Year and publication or preprint version: 2022, Computer (IEEE) 55(7):18-28. Preprint arXiv:2204.05149v1. Crossref check on 2026-11-30: DOI 10.1109/MC.2022.3148714, Computer, volume 55, issue 7, pages 18-28, July 2022, 10 authors.
- DOI or source URL: https://doi.org/10.1109/MC.2022.3148714 ; preprint https://arxiv.org/abs/2204.05149
- Date checked: 2026-11-30
- Reader: Claude Code AI agent read the full arXiv v1 preprint.
- Access: full text of arXiv v1 (12 pages, all sections read). We did not read the IEEE Computer version, so the page numbers below are arXiv page numbers.
- Local file: `downloads/patterson-2022-carbon-plateau/patterson-2022-carbon-plateau.pdf`, SHA-256 99baa6948df14609dcbbc078cbef024bebb2fd62e842c027cb8859e5f5814701

## Question and setting

Google authors look at the energy and the operational CO2e of ML training. The paper gives a formula for energy and carbon, two case studies (Transformer to Evolved Transformer to Primer, and GPT-3 against GLaM), Google's measured share of energy used by ML for one week in April of 2019, 2020 and 2021, and a critique of earlier published estimates. It is not a PDE paper.

## Claims we may use

- Formula: MWh = (Hours to train × Number of Processors × Average Power per Processor) × PUE, and tCO2e = MWh × tCO2e per MWh (Section 2, p. 4). "Processor" covers all server parts, such as local memory and network links (p. 4).
- Carbon intensity is "harder to obtain" than the other factors, and the paper uses Google datacenter values (p. 4). Reference values: the average industry PUE in 2020 was 1.58 and cloud PUEs were about 1.10. The average datacenter carbon intensity in 2020 was 0.429 tCO2e per MWh (Section 2, p. 3).
- Only emissions from running are counted. Life-cycle (embodied) emissions are left for future work (Section 1, p. 1).
- How Google measured its whole fleet (Section 5, p. 7): the energy of all TPUs and GPUs, including their dedicated servers, networking and datacenter overheads, plus CPU inference energy. The CPU part is estimated from Google-Wide Profiling and turned into energy "using sensors that measure server power". The authors say this probably overestimates and may count some host CPUs twice.
- Result: ML was 10% to 15% of Google's total energy in each measured week, while ML was 70% to 80% of FLOPS (Section 5, p. 7). "About ⅗ of ML energy use is for inference and ⅖ for training", covering research, development, testing and production (p. 7; repeated in Section 8, p. 9).
- How wrong estimates can be: published estimates for papers that did not report emissions "have been off 100x-100,000x" (Abstract, p. 1).
- Worked case (Section 7, p. 9): Strubell et al. estimated 284 tCO2e for the Evolved Transformer NAS. The actual figure was 3.2 tCO2e, 88x smaller. The reasons: 5x from using older GPUs, an average PUE and an average carbon intensity instead of Google's real values, and 18.7x from assuming a full-size search instead of the small stand-in task.
- One-time cost against every-time cost: some papers that cited this work mixed up the one-time NAS cost with the training cost, a difference of more than 1000x. Training the medium Evolved Transformer takes 120 TPUv2 hours, costs $40 and emits 2.4 kg (Section 7, p. 9). Footnote 11 (p. 9): the NAS runs for Evolved Transformer and Primer emit 1347x and 1618x more CO2e than their training.
- "Accuracy is difficult if estimated retrospectively" (Section 7, p. 9).
- NAS pays for itself: the Evolved Transformer NAS used 7.5 MWh, and using Evolved Transformer to train Meena saved 15x that energy. "NAS is a net environmental gain if the discovered model is trained more than a few times" (Section 6, p. 8).
- On FLOPs: "FLOPs is not a good metric, for time and energy can be uncorrelated with FLOPs". AutoML found faster models that used 2.4x as many FLOPs. One DRAM access uses about 6000x the energy of a 16-bit FLOP (1300 against 0.21 pJ) (Section 7, p. 8).
- Advice (Section 8, p. 10): datacenter providers should publish PUE, %CFE and CO2e/MWh for each location. ML researchers should publish their energy use and carbon footprint, which "is difficult to do accurately post-hoc".
- Case study 1 reference point: P100 GPU, average PUE 1.60 (2017), 0.488 tCO2e per MWh. The overall drop was 747x in CO2e and 83x in energy (Sections 1 and 3, pp. 2-5).

## Relevance to this project

- Measuring against estimating: the paper gives a sized example of how wrong an estimate can be (88x for one NAS, and 100x to 100,000x in general) and says accurate accounting is hard after the fact. Our reading: strong support for measuring energy during the run instead of working it out afterwards.
- Per-query cost and training cost: Google's measured split of 3/5 inference and 2/5 training (one week per year, 2019 to 2021), and the statement that "the combined emissions of training and serving need to be minimized" (Section 8, p. 9).
- Break-even: the NAS argument (a one-time search cost paid back by cheaper training later) and the mix-up between one-time and every-time costs match the S against N e structure of our cost model. This is our reading only; the paper computes no break-even count.
- Carbon labels: carbon is energy times a stated carbon intensity, with PUE given separately. Our reading: report the PUE (or that none was applied), the carbon factor and where it came from.
- Cost measure: the critique of FLOPs supports measuring energy and time instead of using FLOPs as a stand-in.

## Check status and gaps

- Checked: we read the full v1 text and confirmed the published details through Crossref.
- Location of the 60/40 split confirmed: arXiv Section 5, p. 7, worded as "about ⅗ ... and ⅖". We did not check the IEEE page number, because we did not read the published version.
- The fleet-wide Google numbers are internal measurements that outsiders cannot check. The 88x correction depends on Google's own data.
- Correction to the old note: the old note suggested the 60/40 split came from "a Google study, 2022" cited in Luccioni et al. It is this paper's own measurement.
